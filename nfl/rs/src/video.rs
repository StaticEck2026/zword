//! Text, CGA, EGA, VGA and the 16-colour SVGA mode of the intro, drawn natively.
use crate::core::*;
pub struct Video {
    pub mode: u16, pub planes: Vec<u8>, // 4 * PL
    pub seq: [u8; 8], pub si: u8, pub gc: [u8; 16], pub gi: u8, pub crt: [u8; 32], pub ci: u8,
    pub at: [u8; 32], pub ai: u8, pub aflip: bool, pub dac: [u8; 768], pub dw: usize, pub dr: usize, pub latch: [u8; 4],
    pub bank: usize, pub cga: u8, pub rows: u8, pub cell: u8, pub scan: u16, pub seen: std::collections::BTreeSet<u16>, pub misc: u8, pub big: Vec<u8>,
}
pub const PL: usize = 0x20000;
const EGA64: fn(u8) -> [u8; 3] = |c| { let f = |h: u8, l: u8| ((c >> h & 1) * 42) + ((c >> l & 1) * 21); [f(2, 5), f(1, 4), f(0, 3)] };
const CGA16: [u8; 16] = [0, 1, 2, 3, 4, 5, 0x14, 7, 0x38, 0x39, 0x3a, 0x3b, 0x3c, 0x3d, 0x3e, 0x3f];
fn vga_dac(i: usize) -> [u8; 3] {
    if i < 32 { let g = [0, 5, 8, 11, 14, 17, 20, 24, 28, 32, 36, 40, 45, 50, 56, 63][i - 16]; return [g; 3]; } if i >= 248 { return [0; 3]; }
    let k = i - 32; let v = k / 72; let sat = k % 72 / 24; let h = k % 24; let hi = [63, 28, 16][v] as i32; let lo = [[0, 31, 45], [0, 14, 20], [0, 8, 11]][v][sat] as i32; let q = |n: i32| lo + (hi - lo) * n / 4;
    let c = |h: usize| -> i32 { match h % 24 { 0..=3 => q(h as i32 % 24), 4..=12 => hi, 13..=15 => q(16 - h as i32 % 24), _ => lo } }; [c(h + 20) as u8, c(h + 12) as u8, c(h + 4) as u8].map(|x| x) }
/// a finished picture; `chars` the letters of the text screen, `coach` what the game keeps about its two coaches
#[derive(Default)] pub struct Frame { pub w: usize, pub h: usize, pub px: Vec<u32>, pub text: bool, pub n: u64, pub chars: Vec<u8>, pub coach: [u8; 3], pub live: crate::live::Live }

impl Video {
    pub fn new() -> Self { let mut v = Video { mode: 3, planes: vec![0; PL * 4], seq: [0; 8], si: 0, gc: [0; 16], gi: 0, crt: [0; 32], ci: 0, at: [0; 32], ai: 0, aflip: false, dac: [0; 768], dw: 0, dr: 0, latch: [0; 4], bank: 0, cga: 0, rows: 25, cell: 16, scan: 400, seen: Default::default(), misc: 0, big: vec![] }; v.regs(3); v }
    pub fn text(&self) -> bool { matches!(self.mode, 0..=3 | 7) }
    pub fn regs(&mut self, mode: u16) {
        self.mode = mode; self.seen.insert(mode); self.bank = 0;
        self.seq = [3, 0, 15, 0, 6, 0, 0, 0]; self.gc = [0, 0, 0, 0, 0, 0, 5, 15, 255, 0, 0, 0, 0, 0, 0, 0]; self.crt = [0; 32]; self.at = [0; 32];
        for i in 0..16 { self.at[i] = if matches!(mode, 0x11 | 0x12 | 0x10 | 0..=3 | 7 | 0x102 | 0x104) { CGA16[i] } else if matches!(mode, 0x0d | 0x0e) { [0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 21, 22, 23][i] } else { i as u8 } }
        if mode == 0x105 { self.big = vec![0; 1024 * 1024]; } else { self.big = vec![]; }
        if mode == 0x13 { self.seq[4] = 0x0e; self.crt[0x14] = 0x40; self.crt[0x17] = 0xa3; self.crt[9] = 0x41; } if mode == 0x13 || mode == 0x105 { for i in 16..256 { let c = vga_dac(i); self.dac[i * 3..i * 3 + 3].copy_from_slice(&c); } for i in 0..16 { let c = EGA64(CGA16[i]); self.dac[i * 3..i * 3 + 3].copy_from_slice(&c); } }
        self.at[0x12] = 15; self.at[0x10] = if self.text() { 0x0c } else { 1 };
        if mode != 0x13 && mode != 0x105 { for i in 0..64 { let c = if mode == 0x0d || mode == 0x0e || mode == 4 || mode == 5 || mode == 6 { let k = i as u8 & 7 | (i as u8 & 16) >> 1; EGA64(CGA16[k as usize]) } else { EGA64(i as u8) }; self.dac[i * 3..i * 3 + 3].copy_from_slice(&c); } }
        let (rows, cell, scan) = match mode { 0x11 | 0x12 => (30, 16, 480), 0x10 => (25, 14, 350), 4 | 5 | 6 | 0xd | 0xe | 0x13 => (25, 8, 200), 0x102 => (75, 8, 600), 0x104 | 0x105 => (48, 16, 768), _ => (25, 16, 400) };
        self.rows = rows; self.cell = cell; self.scan = scan;
        self.crt[0x13] = match mode { 0xd | 0..=1 => 20, 0x102 => 50, 0x104 => 64, _ => 40 }; self.crt[9] = if self.text() { cell - 1 } else { 0 } | 0x40; self.crt[0x18] = 255; self.crt[7] = 0x10;
        self.crt[0x0a] = cell - 2; self.crt[0x0b] = cell - 1; self.crt[0x17] = 0xe3;
        if self.text() { self.load_font(16) }
        self.cga = 0x30;
    }
    pub fn font(h: usize) -> &'static [u8] { match h { 8 => &crate::font::F8, 14 => &crate::font::F14, _ => &crate::font::F16 } }
    pub fn load_font(&mut self, h: usize) { let f = Self::font(h); for c in 0..256 { for y in 0..32 { self.planes[2 * PL + c * 32 + y] = if y < h { f[c * h + y] } else { 0 }; } } }
    fn width(&self) -> usize { match self.mode { 0xd | 4 | 5 | 0x13 => 320, 0x102 => 800, 0x104 | 0x105 => 1024, _ => 640 } }
    #[inline] fn off(&self, a: usize) -> usize { ((a & 0xffff) + self.bank * 0x10000) & (PL - 1) }
    pub fn read(&mut self, a: usize) -> u8 {
        if self.mode == 0x105 { let i = self.bank * 0x10000 + (a & 0xffff); return *self.big.get(i).unwrap_or(&0); }
        let o = self.off(a); for p in 0..4 { self.latch[p] = self.planes[p * PL + o]; }
        if self.mode == 0x13 && self.seq[4] & 8 != 0 { return self.planes[(a & 3) * PL + (o & !3)]; }
        if self.gc[5] & 8 != 0 { let mut r = 255; for p in 0..4 { if self.gc[7] >> p & 1 != 0 { let want = if self.gc[2] >> p & 1 != 0 { 255 } else { 0 }; r &= !(self.latch[p] ^ want); } } return r; }
        self.latch[(self.gc[4] & 3) as usize]
    }
    pub fn write(&mut self, a: usize, v: u8) {
        if self.mode == 0x105 { let i = self.bank * 0x10000 + (a & 0xffff); if let Some(b) = self.big.get_mut(i) { *b = v; } return; }
        let o = self.off(a);
        if self.mode == 0x13 && self.seq[4] & 8 != 0 { self.planes[(a & 3) * PL + (o & !3)] = v; return; }
        let rot = v.rotate_right((self.gc[3] & 7) as u32); let mode = self.gc[5] & 3; let mask = if mode == 3 { rot & self.gc[8] } else { self.gc[8] }; let op = self.gc[3] >> 3 & 3;
        for p in 0..4 {
            if self.seq[2] >> p & 1 == 0 { continue; }
            let l = self.latch[p];
            let d = match mode { 1 => { self.planes[p * PL + o] = l; continue; }
                2 => if v >> p & 1 != 0 { 255 } else { 0 },
                3 => if self.gc[0] >> p & 1 != 0 { 255 } else { 0 },
                _ => if self.gc[1] >> p & 1 != 0 { if self.gc[0] >> p & 1 != 0 { 255 } else { 0 } } else { rot } };
            let d = match op { 1 => d & l, 2 => d | l, 3 => d ^ l, _ => d };
            self.planes[p * PL + o] = d & mask | l & !mask;
        }
    }
    pub fn rgb(&self, dac: usize) -> u32 { let c = &self.dac[(dac & 255) * 3..]; let e = |v: u8| ((v & 63) << 2 | (v & 63) >> 4) as u32; 0xff000000 | e(c[0]) << 16 | e(c[1]) << 8 | e(c[2]) }
    fn pal(&self) -> [u32; 16] { let mut p = [0; 16]; for i in 0..16 { let mut d = (self.at[i] & 0x3f) as usize; if self.at[0x10] & 0x80 != 0 { d = d & 15 | ((self.at[0x14] & 3) as usize) << 4; } d |= ((self.at[0x14] as usize) & 0x0c) << 4; p[i] = self.rgb(d); } p }
    pub fn render(&self, mem: &[u8], blink: bool, f: &mut Frame) {
        let w = self.width(); f.text = self.text(); f.n += 1;
        if self.text() {
            let cols = if self.mode < 2 { 40 } else { 80 }; let cell = (self.crt[9] & 31) as usize + 1; let cell = if cell < 4 { 16 } else { cell }; let rows = (self.scan as usize / cell).max(1);
            f.w = cols * 8; f.h = rows * cell; f.px.resize(f.w * f.h, 0); let pal = self.pal();
            let start = ((self.crt[12] as usize) << 8 | self.crt[13] as usize) * 2; let base = if self.mode == 7 { 0xb0000 } else { 0xb8000 };
            let cur = (self.crt[14] as usize) << 8 | self.crt[15] as usize; let (c0, c1) = ((self.crt[10] & 31) as usize, (self.crt[11] & 31) as usize); let con = self.crt[10] & 32 == 0 && blink;
            let fb = { let b = self.seq[3]; let m = (b & 3) as usize | (b >> 2 & 4) as usize; [0usize, 0x4000, 0x8000, 0xc000, 0x2000, 0x6000, 0xa000, 0xe000][m] };
            let bl = self.at[0x10] & 8 != 0;
            for y in 0..rows { for x in 0..cols {
                let o = (start + (y * cols + x) * 2) & 0x7fff; let (ch, at) = (mem[base + o] as usize, mem[base + o + 1]);
                let bg = pal[(if bl { at >> 4 & 7 } else { at >> 4 }) as usize]; let mut fg = pal[(at & 15) as usize]; if bl && at & 0x80 != 0 && !blink { fg = bg; }
                for l in 0..cell { let mut b = self.planes[2 * PL + fb + ch * 32 + l]; if con && start / 2 + y * cols + x == cur && l >= c0 && l <= c1 { b = 255; fg = pal[(at & 15) as usize]; }
                    let row = &mut f.px[(y * cell + l) * f.w + x * 8..][..8]; for i in 0..8 { row[i] = if b & (0x80 >> i) != 0 { fg } else { bg }; } }
            } }
            return;
        }
        let h = match self.mode { 4 | 5 | 6 | 0xd | 0xe | 0x13 => 200, _ => self.scan as usize }; f.w = w; f.h = h; f.px.resize(w * h, 0);
        match self.mode {
            4 | 5 => { let pc = self.pal(); let i = if self.cga & 0x10 != 0 { 8 } else { 0 }; let c = if self.cga & 0x20 != 0 { [self.cga as usize & 15, 3 + i, 5 + i, 7 + i] } else { [self.cga as usize & 15, 2 + i, 4 + i, 6 + i] }; let _ = pc; let p: Vec<u32> = c.iter().map(|&k| { let e = EGA64(CGA16[k]); 0xff000000 | (e[0] as u32) << 18 | (e[1] as u32) << 10 | (e[2] as u32) << 2 }).collect();
                for y in 0..200 { for x in 0..320 { let b = mem[0xb8000 + (y & 1) * 0x2000 + (y >> 1) * 80 + x / 4]; f.px[y * 320 + x] = p[(b >> (6 - (x & 3) * 2) & 3) as usize]; } } }
            6 => for y in 0..200 { for x in 0..640 { let b = mem[0xb8000 + (y & 1) * 0x2000 + (y >> 1) * 80 + x / 8]; f.px[y * 640 + x] = if b & (0x80 >> (x & 7)) != 0 { 0xffffffff } else { 0xff000000 }; } },
            0x105 => { let st = ((self.crt[12] as usize) << 8 | self.crt[13] as usize) * 4; let mut p = [0u32; 256]; for i in 0..256 { p[i] = self.rgb(i); } for i in 0..w * h { f.px[i] = p[self.big[(st + i) & 0xfffff] as usize]; } }
            0x13 => { let ch = self.seq[4] & 8 != 0; let st = (self.crt[12] as usize) << 8 | self.crt[13] as usize; let pitch = self.crt[0x13] as usize * 2; let dbl = if self.crt[9] & 31 == 0 { 1 } else { (self.crt[9] & 31) as usize + 1 }; let _ = dbl; let pan = (self.at[0x13] & 7) as usize / 2;
                for y in 0..200 { for x in 0..320 { let q = x + pan; let i = (st + y * pitch + q / 4) & 0xffff; f.px[y * 320 + x] = self.rgb(self.planes[(q & 3) * PL + if ch { (i * 4) & 0x1fffc } else { i }] as usize); } } }
            _ => { let pal = self.pal(); let st = (self.crt[12] as usize) << 8 | self.crt[13] as usize; let pitch = self.crt[0x13] as usize * 2; let pan = (self.at[0x13] & 7) as usize; let en = self.at[0x12] & 15;
                let split = self.crt[0x18] as usize | (self.crt[7] as usize & 0x10) << 4 | (self.crt[9] as usize & 0x40) << 3;
                for y in 0..h { let (o, pan) = if y > split { ((y - split - 1) * pitch, 0) } else { (st + y * pitch, pan) };
                    for xb in 0..=w / 8 { let q = (o + xb) & (PL - 1); let b = [self.planes[q], self.planes[PL + q], self.planes[2 * PL + q], self.planes[3 * PL + q]];
                        for i in 0..8 { let x = (xb * 8 + i).wrapping_sub(pan); if x < w { let s = 7 - i; let c = (b[0] >> s & 1) | (b[1] >> s & 1) << 1 | (b[2] >> s & 1) << 2 | (b[3] >> s & 1) << 3; f.px[y * w + x] = pal[(c & en) as usize]; } } } } }
        }
    }
    pub fn out(&mut self, port: u16, v: u8) {
        match port {
            0x3c0 => { if !self.aflip { self.ai = v; } else { let i = (self.ai & 31) as usize; self.at[i] = v; } self.aflip = !self.aflip; }
            0x3c2 => self.misc = v, 0x3c4 => self.si = v & 7, 0x3c5 => self.seq[self.si as usize] = v, 0x3c7 => self.dr = v as usize * 3, 0x3c8 => self.dw = v as usize * 3,
            0x3c9 => { self.dac[self.dw] = v & 63; self.dw = (self.dw + 1) % 768; }
            0x3ce => self.gi = v & 15, 0x3cf => self.gc[self.gi as usize] = v, 0x3d4 | 0x3b4 => self.ci = v & 31,
            0x3d5 | 0x3b5 => { let i = self.ci as usize; if i < 8 && self.crt[0x11] & 0x80 != 0 { if i == 7 { self.crt[7] = self.crt[7] & !0x10 | v & 0x10; } } else { self.crt[i] = v; } }
            0x3d9 => self.cga = v, _ => {}
        }
    }
    pub fn inp(&mut self, port: u16) -> u8 {
        match port { 0x3c0 => self.ai, 0x3c1 => self.at[(self.ai & 31) as usize], 0x3c4 => self.si, 0x3c5 => self.seq[self.si as usize], 0x3c6 => 255, 0x3c8 => (self.dw / 3) as u8, 0x3c9 => { let v = self.dac[self.dr]; self.dr = (self.dr + 1) % 768; v }
            0x3cc => 0x67, 0x3ce => self.gi, 0x3cf => self.gc[self.gi as usize], 0x3d4 | 0x3b4 => self.ci, 0x3d5 | 0x3b5 => self.crt[self.ci as usize], _ => 255 }
    }
}

impl M {
    pub fn vread(&mut self, a: usize) -> u8 { if a >= 0xb0000 { self.mem[a] } else { self.sys.v.read(a) } }
    pub fn vwrite(&mut self, a: usize, v: u8) { self.sys.dirty = true; if a >= 0xb0000 { self.mem[a] = v } else { self.sys.v.write(a, v) } }
    fn cols(&self) -> usize { self.mem[0x44a] as usize }
    fn cell_at(&self, r: usize, c: usize) -> usize { 0xb8000 + (r * self.cols() + c) * 2 }
    fn curs(&mut self) { let (c, r) = (self.mem[0x450] as usize, self.mem[0x451] as usize); let p = r * self.cols() + c; self.sys.v.crt[14] = (p >> 8) as u8; self.sys.v.crt[15] = p as u8; self.sys.dirty = true; }
    pub fn set_mode(&mut self, m: u16, clear: bool) {
        self.sys.v.regs(m); self.sys.dirty = true;
        if clear { if self.sys.v.text() { for i in 0..0x4000 { self.mem[0xb8000 + i * 2] = 32; self.mem[0xb8001 + i * 2] = 7; } } else { for b in &mut self.mem[0xb8000..0xc0000] { *b = 0; } let f = &mut self.sys.v.planes; f.iter_mut().for_each(|b| *b = 0); } }
        let cols = match m { 0 | 1 | 4 | 5 | 0xd | 0x13 => 40, 0x102 => 100, 0x104 => 128, _ => 80 };
        self.mem[0x449] = m as u8; self.mem[0x44a] = cols; self.mem[0x44b] = 0; self.mem[0x44c] = 0; self.mem[0x44d] = 0x10; self.mem[0x44e] = 0; self.mem[0x44f] = 0; for i in 0..16 { self.mem[0x450 + i] = 0; }
        self.mem[0x460] = 7; self.mem[0x461] = 6; self.mem[0x462] = 0; self.mem[0x463] = 0xd4; self.mem[0x464] = 3; self.mem[0x465] = 0x29; self.mem[0x466] = 0x30; self.mem[0x484] = self.sys.v.rows - 1; self.mem[0x485] = self.sys.v.cell; self.mem[0x486] = 0; self.mem[0x487] = 0x60; self.mem[0x488] = 0xf9; self.mem[0x489] = 0x51; self.mem[0x48a] = 8;
        self.curs();
    }
    fn scroll(&mut self, up: bool, n: u8, at: u8, r0: usize, c0: usize, r1: usize, c1: usize) {
        let r1 = r1.min(self.mem[0x484] as usize); let c1 = c1.min(self.cols() - 1); if r0 > r1 || c0 > c1 { return; }
        self.sys.dirty = true; let h = r1 - r0 + 1; let n = if n == 0 || n as usize > h { h } else { n as usize };
        if !self.sys.v.text() { if self.sys.v.mode != 0x12 && self.sys.v.mode != 0x10 { return; } let ch = self.sys.v.cell as usize; let pitch = self.cols(); for k in 0..h { let r = if up { r0 + k } else { r1 - k }; for l in 0..ch { for c in c0..=c1 { for p in 0..4 { let d = p * PL + (r * ch + l) * pitch + c; self.sys.v.planes[d] = if k + n < h { let q = if up { r + n } else { r - n }; self.sys.v.planes[p * PL + (q * ch + l) * pitch + c] } else if at >> p & 1 != 0 { 255 } else { 0 }; } } } } return; }
        for k in 0..h { let r = if up { r0 + k } else { r1 - k }; for c in c0..=c1 { let d = self.cell_at(r, c); if k + n < h { let q = if up { r + n } else { r - n }; let s = self.cell_at(q, c); self.mem[d] = self.mem[s]; self.mem[d + 1] = self.mem[s + 1]; } else { self.mem[d] = 32; self.mem[d + 1] = at; } } }
    }
    fn glyph(&mut self, r: usize, c: usize, ch: u8, col: u8) { // graphics modes
        self.sys.dirty = true; let h = self.sys.v.cell as usize; let f = crate::video::Video::font(h); let bits: Vec<u8> = f[ch as usize * h..][..h].to_vec(); let pitch = self.cols();
        match self.sys.v.mode {
            4 | 5 => for l in 0..8 { let y = r * 8 + l; let mut w = 0u16; for i in 0..8 { if bits[l] >> (7 - i) & 1 != 0 { w |= (col as u16 & 3) << (14 - i * 2); } } let a = 0xb8000 + (y & 1) * 0x2000 + (y >> 1) * 80 + c * 2; let x = col & 0x80 != 0; for (k, b) in [(w >> 8) as u8, w as u8].into_iter().enumerate() { self.mem[a + k] = if x { self.mem[a + k] ^ b } else { b }; } },
            6 => for l in 0..8 { let y = r * 8 + l; let a = 0xb8000 + (y & 1) * 0x2000 + (y >> 1) * 80 + c; self.mem[a] = if col & 0x80 != 0 { self.mem[a] ^ bits[l] } else { bits[l] }; },
            _ => for l in 0..h { let o = (r * h + l) * pitch + c; for p in 0..4 { let q = &mut self.sys.v.planes[p * PL + o]; let b = if col >> p & 1 != 0 { bits[l] } else { 0 }; *q = if col & 0x80 != 0 { *q ^ b } else { b }; } },
        }
    }
    pub fn tty(&mut self, ch: u8, col: u8) {
        let (mut c, mut r) = (self.mem[0x450] as usize, self.mem[0x451] as usize);
        match ch { 7 => {} 8 => c = c.saturating_sub(1), 10 => r += 1, 13 => c = 0,
            _ => { if self.sys.v.text() { let a = self.cell_at(r, c); self.mem[a] = ch; } else { self.glyph(r, c, ch, col); } c += 1; if c >= self.cols() { c = 0; r += 1; } } }
        let last = self.mem[0x484] as usize; if r > last { r = last; let at = if self.sys.v.text() { let a = self.cell_at(last, 0); self.mem[a + 1] } else { 0 }; self.scroll(true, 1, at, 0, 0, last, 255); }
        self.mem[0x450] = c as u8; self.mem[0x451] = r as u8; self.curs();
    }
    pub fn int10(&mut self) {
        let (ah, al, bh, bl, ch, cl, dh, dl) = (self.b(4), self.b(0), self.b(7), self.b(3), self.b(5), self.b(1), self.b(6), self.b(2)); self.sys.dirty = true;
        match ah {
            0 => { self.set_mode(al as u16 & 0x7f, al & 0x80 == 0); }
            1 => { self.mem[0x461] = ch; self.mem[0x460] = cl; let k = self.sys.v.cell / 8; let (s, e) = (ch & 31, cl & 31); let (s, e) = if s <= 8 && e <= 8 && k >= 2 && ch & 0x20 == 0 { if s + 2 >= e && s >= 5 { (s * 2 + 1 - (s & 1) + (s & 1), e * 2 + 1 - 0) } else { (s * 2, e * 2 + 1) } } else { (s, e) }; let e = e.min(self.sys.v.cell - 1); self.sys.v.crt[10] = s.min(self.sys.v.cell - 1) | ch & 0x20; self.sys.v.crt[11] = e; }
            2 => { self.mem[0x450] = dl; self.mem[0x451] = dh; self.curs(); }
            3 => { let (c, r) = (self.mem[0x450], self.mem[0x451]); self.sb(2, c); self.sb(6, r); let (a, b) = (self.mem[0x460], self.mem[0x461]); self.sb(1, a); self.sb(5, b); }
            5 => {}
            6 | 7 => self.scroll(ah == 6, al, bh, ch as usize, cl as usize, dh as usize, dl as usize),
            8 => { let a = self.cell_at(self.mem[0x451] as usize, self.mem[0x450] as usize); if self.sys.v.text() { let v = self.mem[a] as u16 | (self.mem[a + 1] as u16) << 8; self.sw(AX, v); } }
            9 | 10 => { let (mut c, mut r) = (self.mem[0x450] as usize, self.mem[0x451] as usize); for _ in 0..self.w(CX) { if self.sys.v.text() { let a = self.cell_at(r, c); if a >= 0xc0000 { break; } self.mem[a] = al; if ah == 9 { self.mem[a + 1] = bl; } } else { if r > self.mem[0x484] as usize { break; } self.glyph(r, c, al, bl); } c += 1; if c >= self.cols() { c = 0; r += 1; } } }
            0xb => if bh == 0 { self.sys.v.cga = self.sys.v.cga & 0xe0 | bl & 31; } else { self.sys.v.cga = self.sys.v.cga & 0xdf | (bl & 1) << 5; },
            0xe => self.tty(al, bl),
            0xf => { let v = self.mem[0x449]; self.sb(0, v); let c = self.mem[0x44a]; self.sb(4, c); self.sb(7, 0); }
            0x10 => match al { 0 => self.sys.v.at[(bl & 31) as usize] = bh, 1 => self.sys.v.at[0x11] = bh, 2 => { for i in 0..17 { let v = self.l8(ES, self.w(DX).wrapping_add(i)); self.sys.v.at[if i == 16 { 0x11 } else { i as usize }] = v; } }
                3 => { let v = &mut self.sys.v.at[0x10]; *v = *v & !8 | (bl & 1) << 3; } 7 => { let v = self.sys.v.at[(bl & 31) as usize]; self.sb(7, v); }
                0x10 => { let i = self.w(BX) as usize & 255; let d = &mut self.sys.v.dac[i * 3..]; d[0] = dh & 63; d[1] = ch & 63; d[2] = cl & 63; }
                0x12 => { let (b, n) = (self.w(BX) as usize, self.w(CX) as usize); for i in 0..n * 3 { let v = self.l8(ES, self.w(DX).wrapping_add(i as u16)); if b * 3 + i < 768 { self.sys.v.dac[b * 3 + i] = v & 63; } } }
                0x15 => { let i = (bl as usize) * 3; let d = [self.sys.v.dac[i], self.sys.v.dac[i + 1], self.sys.v.dac[i + 2]]; self.sb(6, d[0]); self.sb(5, d[1]); self.sb(1, d[2]); }
                0x17 => { let (b, n) = (self.w(BX) as usize, self.w(CX) as usize); for i in 0..n * 3 { let v = self.sys.v.dac[(b * 3 + i) % 768]; let o = self.w(DX).wrapping_add(i as u16); self.s8(ES, o, v); } }
                0x13 => if bl == 0 { let v = &mut self.sys.v.at[0x10]; *v = *v & 0x7f | bh << 7; } else { self.sys.v.at[0x14] = bh; }, _ => self.sys.note(format!("int10 ax={:04x} bx={:04x}", self.w(AX), self.w(BX))) },
            0x11 => match al { 0x30 => { let h = match bh { 2 => 14, 3 | 4 => 8, 5 => 14, _ => 16 }; let (s, o) = match (bh, h) { (4, _) => (0xc100u16, 0x400u16), (_, 8) => (0xc100, 0), (_, 14) => (0xc200, 0), _ => (0xc300, 0) }; self.s[ES] = s; self.sw(BP, o); let c = self.sys.v.cell as u16; self.sw(CX, c); let r = self.mem[0x484]; self.sb(2, r); }
                0 | 0x10 => { let (n, d, h) = (self.w(CX) as usize, self.w(DX) as usize, bh as usize); let bp = self.w(BP); for i in 0..n { for y in 0..h { let v = self.l8(ES, bp.wrapping_add((i * h + y) as u16)); self.sys.v.planes[2 * PL + (d + i) * 32 + y] = v; } } if al == 0x10 { self.cells(bh); } }
                1 | 0x11 => { self.sys.v.load_font(14); if al >= 0x10 { self.cells(14); } } 2 | 0x12 => { self.sys.v.load_font(8); if al >= 0x10 { self.cells(8); } } 4 | 0x14 => { self.sys.v.load_font(16); if al >= 0x10 { self.cells(16); } } 3 => self.sys.v.seq[3] = bl,
                _ => self.sys.note(format!("int10 ax={:04x} bx={:04x}", self.w(AX), self.w(BX))) },
            0x12 => match bl { 0x10 => { self.sb(7, 0); self.sb(3, 3); self.sw(CX, 9); } 0x30 => { self.sys.v.scan = [200, 350, 400][al.min(2) as usize]; self.sb(0, 0x12); } 0x34..=0x36 => self.sb(0, 0x12), _ => self.sys.note(format!("int10 ax={:04x} bx={:04x}", self.w(AX), self.w(BX))) },
            0x13 => { let (n, bp) = (self.w(CX), self.w(BP)); let save = (self.mem[0x450], self.mem[0x451]); self.mem[0x450] = dl; self.mem[0x451] = dh; let mut o = bp; for _ in 0..n { let c = self.l8(ES, o); o = o.wrapping_add(1); let at = if al & 2 != 0 { let v = self.l8(ES, o); o = o.wrapping_add(1); v } else { bl }; if self.sys.v.text() && !matches!(c, 7 | 8 | 10 | 13) { let a = self.cell_at(self.mem[0x451] as usize, self.mem[0x450] as usize); self.mem[a + 1] = at; } self.tty(c, at); } if al & 1 == 0 { self.mem[0x450] = save.0; self.mem[0x451] = save.1; self.curs(); } }
            0x1a => if al == 0 { self.sb(0, 0x1a); self.sw(BX, 8); } else { self.sb(0, 0x1a); },
            0x4f => self.vbe(),
            _ => self.sys.note(format!("int10 ax={:04x} bx={:04x}", self.w(AX), self.w(BX))),
        }
    }
    fn cells(&mut self, h: u8) { self.sys.v.cell = h; self.sys.v.crt[9] = self.sys.v.crt[9] & 0xe0 | (h - 1); let rows = (self.sys.v.scan / h as u16) as u8; self.sys.v.rows = rows; self.mem[0x484] = rows - 1; self.mem[0x485] = h; self.sys.v.crt[10] = h - 2; self.sys.v.crt[11] = h - 1; }
    fn vbe(&mut self) {
        let (al, bx) = (self.b(0), self.w(BX)); if self.sys.trace { eprintln!("vbe ax={:04x} bx={:04x} cx={:04x} dx={:04x}", self.w(AX), bx, self.w(CX), self.w(DX)); }
        match al {
            0 => { let a = self.lin(ES, self.w(DI)); self.mem[a..a + 256].fill(0); self.mem[a..a + 6].copy_from_slice(b"VESA\x02\x01"); self.q16(a + 0x12, 16); let (s, o) = (self.s[ES], self.w(DI)); self.q16(a + 0xe, o + 0x80); self.q16(a + 0x10, s); for (i, m) in [0x102u16, 0x104, 0x105, 0xffff].iter().enumerate() { self.q16(a + 0x80 + i * 2, *m); } self.sw(AX, 0x4f); }
            1 => { let m = self.w(CX) & 0x1ff; let a = self.lin(ES, self.w(DI)); self.mem[a..a + 256].fill(0); let d = match m { 0x102 => (800, 600, 100), 0x104 => (1024, 768, 128), 0x105 => (1024, 768, 1024), _ => { self.sw(AX, 0x14f); return; } };
                self.q16(a, 0x1f); self.mem[a + 2] = 7; self.q16(a + 4, 64); self.q16(a + 6, 64); self.q16(a + 8, 0xa000); self.q16(a + 0x10, d.2); self.q16(a + 0x12, d.0); self.q16(a + 0x14, d.1); self.mem[a + 0x16] = 8; self.mem[a + 0x17] = 16; self.mem[a + 0x18] = 4; self.mem[a + 0x19] = 4; self.mem[a + 0x1a] = 1; self.mem[a + 0x1b] = 3; self.mem[a + 0x1d] = 1; self.mem[a + 0x1e] = 1; if m == 0x105 { self.mem[a + 0x18] = 1; self.mem[a + 0x19] = 8; self.mem[a + 0x1b] = 4; } self.sw(AX, 0x4f); }
            2 => { let m = bx & 0x1ff; if m == 0x102 || m == 0x104 || m == 0x105 || m < 0x14 { self.set_mode(m, true); self.sw(AX, 0x4f); } else { self.sw(AX, 0x14f); } }
            3 => { let m = self.sys.v.mode; self.sw(BX, m); self.sw(AX, 0x4f); }
            5 => { if self.b(7) == 0 { self.sys.v.bank = self.w(DX) as usize; } else { let b = self.sys.v.bank as u16; self.sw(DX, b); } self.sw(AX, 0x4f); }
            _ => { self.sys.note(format!("vbe ax={:04x} bx={:04x}", self.w(AX), bx)); self.sw(AX, 0x14f); }
        }
    }
}
