// The picture memory: tiles, maps, figures and colours, and how they are drawn.
use alloc::{vec, vec::Vec};
pub struct Video { pub mem: Vec<u8>, pub col: [u16; 64], pub vs: [u16; 40], pub set: [u8; 32], pub at: u32, pub kind: u32, half: Option<u32>, fill: bool, fetch: u16 }
impl Video {
    pub fn new() -> Video { Video { mem: vec![0; 0x10000], col: [0; 64], vs: [0; 40], set: [0; 32], at: 0, kind: 0, half: None, fill: false, fetch: 0 } }
    pub fn control(&mut self, v: u32) -> Option<(u32, u32, u32)> {
        if let Some(h) = self.half.take() {
            self.at = h & 0x3fff | (v & 3) << 14; self.kind = h >> 14 | v >> 2 & 0x3c;
            if v & 0x80 != 0 {
                let n = self.set[19] as u32 | (self.set[20] as u32) << 8; let s = self.set[21] as u32 | (self.set[22] as u32) << 8 | (self.set[23] as u32) << 16;
                if s >> 22 == 2 { self.fill = true; return None; }
                if s >> 22 == 3 { let f = s & 0xffff; for i in 0..n { self.mem[(self.at as usize) & 0xffff] = self.mem[(f + i) as usize & 0xffff]; self.at = self.at.wrapping_add(self.set[15] as u32); } return None; }
                return Some((s << 1, self.at, n));
            }
            return None;
        }
        if v >> 14 == 2 { self.set[(v >> 8 & 31) as usize] = v as u8; } else { self.half = Some(v); }
        None
    }
    pub fn put(&mut self, a: u32, v: u32) {
        match self.kind & 15 {
            1 => { let a = a as usize & 0xffff; self.mem[a] = (v >> 8) as u8; self.mem[a ^ 1] = v as u8; }
            3 => self.col[(a >> 1 & 63) as usize] = v as u16 & 0xeee,
            5 => if let Some(p) = self.vs.get_mut((a >> 1 & 63) as usize) { *p = v as u16 & 0x7ff },
            _ => (),
        }
    }
    pub fn write(&mut self, v: u32) { self.half = None; if self.fill { panic!("fill") } self.put(self.at, v); self.at = self.at.wrapping_add(self.set[15] as u32); }
    pub fn read(&mut self) -> u32 {
        self.half = None; let a = self.at; self.at = self.at.wrapping_add(self.set[15] as u32);
        match self.kind & 15 {
            0 => { let a = a as usize & 0xfffe; (self.mem[a] as u32) << 8 | self.mem[a + 1] as u32 }
            8 => self.col[(a >> 1 & 63) as usize] as u32,
            4 => self.vs.get((a >> 1 & 63) as usize).map_or(0, |v| *v as u32),
            _ => 0,
        }
    }

    pub fn word(&self, a: usize) -> usize { (self.mem[a & 0xffff] as usize) << 8 | self.mem[(a + 1) & 0xffff] as usize }
    // one dot of a tile: colour number 0-15
    pub fn dot(&self, t: usize, x: usize, y: usize) -> u8 {
        let x = if t & 0x800 != 0 { 7 - x } else { x }; let y = if t & 0x1000 != 0 { 7 - y } else { y };
        let b = self.mem[((t & 0x7ff) * 32 + y * 4 + x / 2) & 0xffff]; if x & 1 == 0 { b >> 4 } else { b & 15 }
    }
    /// Draws the picture, 224 lines of 256 or 320 dots, as red-green-blue numbers; tells how wide it is.
    pub fn draw(&self, out: &mut [u32]) -> usize {
        let wide = if self.set[12] & 1 != 0 { 320 } else { 256 }; let full = wide == 320;
        let pal: Vec<u32> = self.col.iter().map(|c| { let f = |v: u16| (v & 7) as u32 * 255 / 7; f(c >> 1) << 16 | f(c >> 5) << 8 | f(c >> 9) }).collect();
        let s = &self.set; let size = |v: u8| [32usize, 64, 64, 128][v as usize & 3];
        let (pw, ph) = (size(s[16]), size(s[16] >> 4));
        let (a, b) = ((s[2] as usize & 0x38) << 10, (s[4] as usize & 7) << 13);
        let (wn, sp, hs) = ((s[3] as usize & if full { 0x3c } else { 0x3e }) << 10, (s[5] as usize & if full { 0x7e } else { 0x7f }) << 9, (s[13] as usize & 0x3f) << 10);
        let back = s[7] as usize & 63;
        let mut fig = [0u16; 320]; // colour of the figures, with bit 8 for in front
        for y in 0..224usize {
            let row = &mut out[y * wide..y * wide + wide];
            if s[1] & 0x40 == 0 { row.fill(pal[back]); continue; }
            fig.fill(0); self.figures(sp, y, wide, &mut fig);
            let line = match s[11] & 3 { 0 => 0, 2 => y & !7, 3 => y, _ => y & 7 };
            let (ha, hb) = (self.word(hs + line * 4), self.word(hs + line * 4 + 2));
            let wv = s[18] as usize & 31; let wy = if s[18] & 128 != 0 { y / 8 >= wv } else { y / 8 < wv };
            let wh = (s[17] as usize & 31) * 16; let right = s[17] & 128 != 0;
            for x in 0..wide {
                let col = if s[11] & 4 != 0 { x / 16 * 2 } else { 0 };
                let take = |base: usize, h: usize, v: usize| {
                    let px = x.wrapping_sub(h) & (pw * 8 - 1); let py = (y + v) & (ph * 8 - 1);
                    let t = self.word(base + (py / 8 * pw + px / 8) * 2); (t, self.dot(t, px & 7, py & 7))
                };
                let win = wy || if right { x >= wh } else { x < wh };
                let (ta, da) = if win { let t = self.word(wn + (y / 8 * if full { 64 } else { 32 } + x / 8) * 2); (t, self.dot(t, x & 7, y & 7)) } else { take(a, ha, self.vs[col] as usize) };
                let (tb, db) = take(b, hb, self.vs[col + 1] as usize);
                let f = fig[x]; let ca = (ta >> 9 & 48) | da as usize; let cb = (tb >> 9 & 48) | db as usize;
                let (hi_a, hi_b, hi_f) = (ta & 0x8000 != 0 && da != 0, tb & 0x8000 != 0 && db != 0, f & 256 != 0);
                row[x] = pal[if hi_f { f as usize & 63 } else if hi_a { ca } else if hi_b { cb } else if f != 0 { f as usize & 63 } else if da != 0 { ca } else if db != 0 { cb } else { back }];
            }
        }
        wide
    }
    pub fn figures(&self, sp: usize, y: usize, wide: usize, fig: &mut [u16; 320]) {
        let mut i = 0; let mut seen = false;
        for _ in 0..wide / 4 {
            let p = sp + i * 8; let top = self.word(p) & 0x3ff; let sz = self.mem[p + 2] as usize; let next = self.mem[p + 3] as usize & 127;
            let (w, h) = ((sz >> 2 & 3) + 1, (sz & 3) + 1); let l = (y + 128).wrapping_sub(top);
            if l < h * 8 {
                let t = self.word(p + 4); let x = self.word(p + 6) & 0x1ff;
                if x == 0 { if seen { break; } } else { seen = true; }
                let ty = if t & 0x1000 != 0 { h * 8 - 1 - l } else { l };
                for k in 0..w * 8 {
                    let sx = (x + k).wrapping_sub(128); if sx >= wide || fig[sx] != 0 { continue; }
                    let tx = if t & 0x800 != 0 { w * 8 - 1 - k } else { k };
                    let b = self.mem[((t & 0x7ff) * 32 + (tx / 8 * h * 8 + ty) * 4 + (tx & 7) / 2) & 0xffff]; let d = if tx & 1 == 0 { b >> 4 } else { b & 15 };
                    if d != 0 { fig[sx] = (t >> 9 & 48) as u16 | d as u16 | if t & 0x8000 != 0 { 256 } else { 0 }; }
                }
            }
            if next == 0 { break; } i = next;
        }
    }
}
