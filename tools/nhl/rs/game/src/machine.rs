// Registers, memory and arithmetic with the results the game looks at.
use alloc::{boxed::Box, vec, vec::Vec};
use crate::video::Video;
use crate::calls::call;
pub trait Host {
    fn show(&mut self, m: &mut M);          // a picture is ready; returns when the next one is due
    fn pads(&mut self) -> [u8; 2] { [0, 0] } // up 1, down 2, left 4, right 8, B 16, C 32, A 64, start 128
    fn early(&mut self, _ram: &mut [u8]) {}
    fn stop(&self) -> bool { false }
}
pub struct M {
    pub d: [u32; 8], pub a: [u32; 8], pub n: bool, pub z: bool, pub v: bool, pub c: bool, pub x: bool,
    pub mask: u32, pub ret: u32, pub ram: Vec<u8>, pub rom: Vec<u8>, pub save: Vec<u8>, pub video: Video,
    pub snd: Vec<u8>, pub sound: crate::sound::Sound, asked: bool, pub strict: bool, pub missed: u32, pub seed: u32, pub frames: u64, pub host: Option<Box<dyn Host>>, pub stop: bool,
}
impl M {
    pub fn new(rom: Vec<u8>) -> M {
        M { d: [0; 8], a: [0; 8], n: false, z: false, v: false, c: false, x: false, mask: 7, ret: 0, ram: vec![0; 0x10000], rom,
            save: vec![0; 0x2000], video: Video::new(), snd: vec![0; 0x2000], sound: crate::sound::Sound::new(), asked: false, strict: false, missed: 0, seed: 1, frames: 0, host: None, stop: false }
    }
    pub fn run(&mut self) {
        let mut at = 0x76b8;
        while !self.stop { self.ret = 0; call(self, at); at = self.ret; }
    }
    // one picture: the game's own picture routine, then the screen
    pub fn frame(&mut self) {
        if self.stop { return; }
        if let Some(h) = &mut self.host { h.early(&mut self.ram); }
        let s = self.sr();
        self.push(0); self.a[7] = self.a[7].wrapping_sub(2); self.w16(self.a[7], s);
        let h = self.r32(0xffffb03a);
        call(self, h);
        self.frames += 1;
        let mut t = self.host.take();
        if let Some(h) = &mut t { h.show(self); if h.stop() { self.stop = true; } }
        self.host = t;
    }
    /// A piece of the game that was never translated. The tests stop there; the app takes it for a routine that does nothing, and the game goes on.
    #[cold] pub fn lost(&mut self, a: u32) { if self.strict { panic!("no code at {:x} (from {:x}) picture {}", a, self.ret, self.frames) } self.missed = a; self.rts() }
    /// The sound of one picture's time.
    pub fn hear(&mut self, rate: f64, out: &mut [i16]) { self.sound.fill(&self.snd, &self.rom, rate, out); }
    /// Starts a sound by its number, as the game does.
    pub fn play(&mut self, n: u32) { self.d[0] = n; self.push(0); call(self, 0x1a294); }
    pub fn rts(&mut self) { self.ret = self.r32(self.a[7]); self.a[7] = self.a[7].wrapping_add(4); }
    pub fn rte(&mut self) { let s = self.r16(self.a[7]); self.a[7] = self.a[7].wrapping_add(2); self.rts(); self.set_sr(s); }
    pub fn push(&mut self, v: u32) { self.a[7] = self.a[7].wrapping_sub(4); self.w32(self.a[7], v); }
    pub fn sr(&self) -> u32 { 0x2000 | self.mask << 8 | (self.x as u32) << 4 | (self.n as u32) << 3 | (self.z as u32) << 2 | (self.v as u32) << 1 | self.c as u32 }
    pub fn set_sr(&mut self, v: u32) { self.mask = v >> 8 & 7; self.x = v & 16 != 0; self.n = v & 8 != 0; self.z = v & 4 != 0; self.v = v & 2 != 0; self.c = v & 1 != 0; }

    #[inline] pub fn r8(&mut self, a: u32) -> u32 {
        let a = a & 0xffffff;
        if a >= 0xff0000 { self.ram[a as usize & 0xffff] as u32 } else if a < 0x100000 { self.rom[a as usize] as u32 } else { self.in8(a) }
    }
    #[inline] pub fn r16(&mut self, a: u32) -> u32 {
        let a = a & 0xffffff;
        if a >= 0xff0000 { let p = a as usize & 0xffff; (self.ram[p] as u32) << 8 | self.ram[(p + 1) & 0xffff] as u32 }
        else if a < 0xfffff { let p = a as usize; (self.rom[p] as u32) << 8 | self.rom[p + 1] as u32 } else { self.in16(a) }
    }
    #[inline] pub fn r32(&mut self, a: u32) -> u32 { self.r16(a) << 16 | self.r16(a.wrapping_add(2)) }
    #[inline] pub fn w8(&mut self, a: u32, v: u32) {
        let a = a & 0xffffff;
        if a >= 0xff0000 { self.ram[a as usize & 0xffff] = v as u8 } else { self.out8(a, v & 255) }
    }
    #[inline] pub fn w16(&mut self, a: u32, v: u32) {
        let a = a & 0xffffff;
        if a >= 0xff0000 { let p = a as usize & 0xffff; self.ram[p] = (v >> 8) as u8; self.ram[(p + 1) & 0xffff] = v as u8; } else { self.out16(a, v & 0xffff) }
    }
    #[inline] pub fn w32(&mut self, a: u32, v: u32) { self.w16(a, v >> 16); self.w16(a.wrapping_add(2), v); }

    fn chance(&mut self) -> u32 { // the picture beam's place, which the game uses as its dice
        self.seed = self.seed.wrapping_mul(1103515245).wrapping_add(12345);
        let l = (self.seed >> 16 & 255) % 235; let p = (self.seed >> 24 & 255) % 210;
        l << 8 | if p > 0xb6 { p + 0x2d } else { p }
    }
    fn in8(&mut self, a: u32) -> u32 {
        match a >> 16 {
            0x20 => self.save.get(((a & 0xffff) >> 1) as usize).map_or(0, |v| *v as u32),
            0xa0 => self.snd[a as usize & 0x1fff] as u32,
            0xc0 => { let v = self.in16(a & !1); if a & 1 == 0 { v >> 8 } else { v & 255 } }
            _ => 0,
        }
    }
    fn in16(&mut self, a: u32) -> u32 {
        match a { 0xc00000..=0xc00003 => self.video.read(), 0xc00004..=0xc00007 => 0x3400, 0xc00008..=0xc0000f => self.chance(),
            _ => { let v = self.in8(a); v << 8 | self.in8(a + 1) } }
    }
    fn out8(&mut self, a: u32, v: u32) {
        match a >> 16 {
            0x20 => if let Some(p) = self.save.get_mut(((a & 0xffff) >> 1) as usize) { *p = v as u8 },
            0xa0 => { self.snd[a as usize & 0x1fff] = v as u8; if a & 0x1fff == 0x97 { self.asked = true; } }
            _ => (),
        }
    }
    fn out16(&mut self, a: u32, v: u32) {
        match a >> 16 {
            0xc0 => if a & 4 == 0 { self.video.write(v) } else if let Some((from, to, n)) = self.video.control(v) {
                for i in 0..n { let w = self.r16(from + i * 2); self.video.put(to.wrapping_add(i * 2), w); }
            },
            0x20 => self.out8(a + 1, v & 255),
            0xa1 => if a == 0xa11100 && v == 0 && self.asked { // the list of changes is complete
                self.asked = false; let k = self.snd[0x96]; self.sound.ask(&self.snd, &self.rom, k); self.snd[0x97] = 0; self.snd[0x96] = 0x7d;
            },
            _ => (),
        }
    }

    #[inline] pub fn nz1(&mut self, v: u32) { self.n = v & 0x80 != 0; self.z = v & 0xff == 0; self.v = false; self.c = false; }
    #[inline] pub fn nz2(&mut self, v: u32) { self.n = v & 0x8000 != 0; self.z = v & 0xffff == 0; self.v = false; self.c = false; }
    #[inline] pub fn nz4(&mut self, v: u32) { self.n = v >> 31 != 0; self.z = v == 0; self.v = false; self.c = false; }
    pub fn divu(&mut self, v: u32, d: u32) -> u32 {
        self.c = false; if v == 0 { self.v = false; return d; }
        let q = d / v; if q > 0xffff { self.v = true; self.n = true; return d; }
        self.nz2(q); q | (d % v) << 16
    }
    pub fn divs(&mut self, v: u32, d: u32) -> u32 {
        self.c = false; let v = v as u16 as i16 as i64; if v == 0 { self.v = false; return d; }
        let d1 = d as i32 as i64; let q = d1 / v; if q < -32768 || q > 32767 { self.v = true; self.n = true; return d; }
        self.nz2(q as u32); (q as u32 & 0xffff) | ((d1 % v) as u32) << 16
    }
    fn after(&mut self, r: u32, w: u32) { self.n = r >> (w - 1) & 1 != 0; self.z = r == 0; self.v = false; }
    fn mk(w: u32) -> u32 { if w == 32 { !0 } else { (1 << w) - 1 } }
    pub fn lsl(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let r = ((v as u128) << s) as u128; self.c = s > 0 && s <= w && r >> w & 1 != 0; if s > 0 { self.x = self.c; }
        let r = r as u32 & Self::mk(w); self.after(r, w); r
    }
    pub fn asl(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let r = self.lsl(v, s, w); let t = (v as u64) << (64 - w); let k = s.min(w) + 1;
        let top = if k >= 64 { t } else { t >> (64 - k) }; let all = if k >= 64 { !0 } else { (1u64 << k) - 1 };
        self.v = if s >= w { v != 0 && s > 0 } else { top != 0 && top != all }; r
    }
    pub fn lsr(&mut self, v: u32, s: u32, w: u32) -> u32 {
        self.c = s > 0 && s <= w && (v as u64) >> (s - 1) & 1 != 0; if s > 0 { self.x = self.c; }
        let r = ((v as u64) >> s) as u32; self.after(r, w); r
    }
    pub fn asr(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let e = ((v << (32 - w)) as i32 >> (32 - w)) as i64; self.c = s > 0 && e >> (s - 1).min(63) & 1 != 0; if s > 0 { self.x = self.c; }
        let r = (e >> s) as u32 & Self::mk(w); self.after(r, w); r
    }
    pub fn rol(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let k = s % w; let r = if k == 0 { v } else { (v << k | v >> (w - k)) & Self::mk(w) }; self.after(r, w); self.c = s > 0 && r & 1 != 0; r
    }
    pub fn ror(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let k = s % w; let r = if k == 0 { v } else { (v >> k | v << (w - k)) & Self::mk(w) }; self.after(r, w); self.c = s > 0 && r >> (w - 1) & 1 != 0; r
    }
    pub fn roxl(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let mut r = v; for _ in 0..s { let o = r >> (w - 1) & 1 != 0; r = (r << 1 | self.x as u32) & Self::mk(w); self.x = o; } self.after(r, w); self.c = self.x; r
    }
    pub fn roxr(&mut self, v: u32, s: u32, w: u32) -> u32 {
        let mut r = v; for _ in 0..s { let o = r & 1 != 0; r = r >> 1 | (self.x as u32) << (w - 1); self.x = o; } self.after(r, w); self.c = self.x; r
    }
}
macro_rules! arith { ($a:ident,$s:ident,$c:ident,$n:expr) => { impl M {
    #[inline] pub fn $a(&mut self, v: u32, w: u32) -> u32 {
        let m = Self::mk($n); let t = v as u64 + w as u64; let r = t as u32 & m; self.after(r, $n);
        self.v = (v ^ r) & (w ^ r) & (1 << ($n - 1)) != 0; self.c = t >> $n != 0; self.x = self.c; r
    }
    #[inline] pub fn $c(&mut self, v: u32, w: u32) -> u32 {
        let r = w.wrapping_sub(v) & Self::mk($n); self.after(r, $n);
        self.v = (v ^ w) & (r ^ w) & (1 << ($n - 1)) != 0; self.c = v > w; r
    }
    #[inline] pub fn $s(&mut self, v: u32, w: u32) -> u32 { let r = self.$c(v, w); self.x = self.c; r }
} } }
arith!(add1, sub1, cmp1, 8); arith!(add2, sub2, cmp2, 16); arith!(add4, sub4, cmp4, 32);
