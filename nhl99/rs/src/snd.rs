//! Plays the game's sound lists: samples unpacked, pitched, faded, echoed and mixed.
use crate::sys::Sys;
pub struct Snd { b: Box<[i16; 0x800]>, book: [i16; 256], lup: u32, io: [usize; 3], far: [usize; 3], vol: [i16; 2], to: [i16; 2], rate: [i32; 2], dry: i16, wet: i16, pub odd: u64 }
impl Default for Snd { fn default() -> Self { Snd { b: Box::new([0; 0x800]), book: [0; 256], lup: 0, io: [0; 3], far: [0; 3], vol: [0; 2], to: [0; 2], rate: [0; 2], dry: 0, wet: 0, odd: 0 } } }
fn c(v: i32) -> i16 { v.clamp(-32768, 32767) as i16 }
impl Snd {
    fn load(&mut self, s: &Sys, d: usize, a: u32, n: usize) { for i in 0..n.div_ceil(2) { self.b[(d / 2 + i) & 0x7ff] = s.lh(a + i as u32 * 2) } }
    fn save(&self, s: &mut Sys, d: usize, a: u32, n: usize) { for i in 0..n.div_ceil(2) { s.sh(a + i as u32 * 2, self.b[(d / 2 + i) & 0x7ff]) } }
    fn byte(&self, a: usize) -> u8 { let v = self.b[a / 2 & 0x7ff] as u16; if a & 1 == 0 { (v >> 8) as u8 } else { v as u8 } }
    fn adpcm(&mut self, s: &mut Sys, fl: u32, out: usize, mut i: usize, n: usize, a: u32) {
        let mut l = [0i16; 16]; if fl & 1 == 0 { let q = if fl & 2 != 0 { self.lup } else { a }; for k in 0..16 { l[k] = s.lh(q + k as u32 * 2) } }
        let mut o = out / 2; let put = |b: &mut [i16; 0x800], o: usize, l: &[i16; 16]| for k in 0..16 { b[(o + k) & 0x7ff] = l[k] }; put(&mut self.b, o, &l); o += 16;
        for _ in 0..n.div_ceil(32) {
            let h = self.byte(i); let sh = (h >> 4) as u32; let bk = (h as usize & 15) * 16; let mut f = [0i32; 16];
            for k in 0..8 { let v = self.byte(i + 1 + k); let r = if sh < 12 { 12 - sh } else { 0 }; f[k * 2] = ((v as u16 & 0xf0) << 8) as i16 as i32 >> r; f[k * 2 + 1] = ((v as u16 & 15) << 12) as i16 as i32 >> r } i += 9;
            for half in [0, 8] { let (l1, l2) = (l[(half + 14) & 15] as i32, l[(half + 15) & 15] as i32); for k in 0..8 {
                let mut v = (f[half + k] << 11) + self.book[bk + k] as i32 * l1 + self.book[bk + 8 + k] as i32 * l2; for j in 0..k { v = v.wrapping_add(self.book[bk + 8 + j] as i32 * f[half + k - 1 - j]) } l[half + k] = c(v >> 11) } }
            put(&mut self.b, o, &l); o += 16
        }
        for k in 0..16 { s.sh(a + k as u32 * 2, l[k]) }
    }
    fn resample(&mut self, s: &mut Sys, lut: u32, fresh: bool, out: usize, i: usize, n: usize, pitch: u32, a: u32) {
        let mut p = (i / 2).wrapping_sub(4); let mut f = 0u32; if fresh { for k in 0..4 { self.b[(p + k) & 0x7ff] = 0 } } else { for k in 0..4 { self.b[(p + k) & 0x7ff] = s.lh(a + k as u32 * 2) } f = s.lh(a + 8) as u16 as u32 }
        for k in 0..n.next_multiple_of(16) / 2 { let t = lut + (f >> 10) * 8; let m = |j: usize| c((self.b[(p + j) & 0x7ff] as i32 * s.lh(t + j as u32 * 2) as i32 + 0x4000) >> 15); self.b[out / 2 + k] = m(0).saturating_add(m(1)).saturating_add(m(2).saturating_add(m(3))); f += pitch; p += (f >> 16) as usize; f &= 0xffff }
        for k in 0..4 { s.sh(a + k as u32 * 2, self.b[(p + k) & 0x7ff]) } s.sh(a + 8, f as i16)
    }
    /// volume of one voice, sliding towards its target, into the dry and the echo mix
    fn fade(&mut self, s: &mut Sys, fl: u32, a: u32) {
        let (mut v, mut to, mut rate, mut q, mut step) = ([0i32; 2], [0i32; 2], [0i32; 2], [0i32; 2], [0i32; 2]);
        if fl & 1 != 0 { for k in 0..2 { v[k] = (self.vol[k] as i32) << 16; to[k] = (self.to[k] as i32) << 16; rate[k] = self.rate[k]; q[k] = (self.vol[k] as i32).wrapping_mul(rate[k]) } }
        else { self.wet = s.lh(a); self.dry = s.lh(a + 2); for k in 0..2 { let o = a + 4 + k as u32 * 4; to[k] = s.lw(o) as i32; rate[k] = s.lw(o + 8) as i32; q[k] = s.lw(o + 16) as i32; v[k] = s.lw(o + 24) as i32 } }
        for k in 0..2 { step[k] = to[k].wrapping_sub(v[k]) }
        let (i, n) = (self.io[0] / 2, self.io[2].next_multiple_of(16) / 2); let out = [self.io[1] / 2, self.far[0] / 2, self.far[1] / 2, self.far[2] / 2]; let all = if fl & 8 != 0 { 4 } else { 2 };
        for o in (0..n).step_by(8) {
            for k in 0..2 { if step[k] != 0 { q[k] = (q[k] as i64 * rate[k] as i64 >> 16) as i32; step[k] = q[k].wrapping_sub(v[k]) >> 3 } }
            for x in o..o + 8 {
                for k in 0..2 { if step[k] != 0 { v[k] = v[k].wrapping_add(step[k]); if if step[k] <= 0 { v[k] <= to[k] } else { v[k] >= to[k] } { v[k] = to[k]; step[k] = 0 } } }
                let m = self.b[(i + x) & 0x7ff] as i32; for g in 0..all { let u = c((v[g & 1] >> 16) * if g < 2 { self.dry } else { self.wet } as i32 + 0x4000 >> 15) as i32; let d = &mut self.b[(out[g] + x) & 0x7ff]; *d = c(*d as i32 + (m * u + 0x4000 >> 15)) }
            }
        }
        s.sh(a, self.wet); s.sh(a + 2, self.dry); for k in 0..2 { let o = a + 4 + k as u32 * 4; s.sw(o, to[k] as u32); s.sw(o + 8, rate[k] as u32); s.sw(o + 16, q[k] as u32); s.sw(o + 24, v[k] as u32) }
    }
    fn filter(&mut self, s: &mut Sys, fresh: bool, g: i32, a: u32) {
        let (mut l1, mut l2) = if fresh { (0, 0) } else { (s.lh(a + 4) as i32, s.lh(a + 6) as i32) }; let (i, o, n) = (self.io[0] / 2, self.io[1] / 2, self.io[2].next_multiple_of(16) / 2);
        let h: [i32; 16] = std::array::from_fn(|k| self.book[k] as i32); for k in 8..16 { self.book[k] = (h[k] * g >> 14) as i16 } if n == 0 { return }
        for q in (0..n).step_by(8) { let f: [i32; 8] = std::array::from_fn(|k| self.b[(i + q + k) & 0x7ff] as i32); let r: [i16; 8] = std::array::from_fn(|k| { let mut v = f[k] * g + h[k] * l1 + h[8 + k] * l2; for j in 0..k { v = v.wrapping_add(self.book[8 + j] as i32 * f[k - 1 - j]) } c(v >> 14) }); for k in 0..8 { self.b[(o + q + k) & 0x7ff] = r[k] } l1 = r[6] as i32; l2 = r[7] as i32 }
        for k in 0..4 { s.sh(a + k as u32 * 2, self.b[(o + n - 4 + k) & 0x7ff]) }
    }
    pub fn run(&mut self, s: &mut Sys, t: u32) {
        let (p, n, lut) = (s.lw(t + 0x30), s.lw(t + 0x34) / 8, s.lw(t + 0x18) + self.lut(s, s.lw(t + 0x18)));
        for i in 0..n { let (a, b) = (s.lw(p + i * 8), s.lw(p + i * 8 + 4)); let ad = b & 0xffffff; let fl = a >> 16 & 255; let (al, bh, bl) = ((a & 0xffff) as usize, (b >> 16) as usize, (b & 0xffff) as usize); let [from, out, len] = self.io; match a >> 24 {
            0 | 7 => {} 1 => self.adpcm(s, fl, out, from, len, ad),
            2 => for k in 0..bl.next_multiple_of(16) / 2 { self.b[(al / 2 + k) & 0x7ff] = 0 },
            3 => self.fade(s, fl, ad), 4 => if len > 0 { self.load(s, from, ad, len) }, 6 => if len > 0 { self.save(s, out, ad, len) },
            5 => self.resample(s, lut, fl & 1 != 0, out, from, len, (a & 0xffff) << 1, ad),
            8 => if fl & 8 != 0 { self.far = [al, bh, bl] } else { self.io = [al, bh, bl] },
            9 => { let k = (fl & 2 == 0) as usize; if fl & 8 != 0 { self.dry = a as i16; self.wet = b as i16 } else if fl & 4 != 0 { self.vol[k] = a as i16 } else { self.to[k] = a as i16; self.rate[k] = b as i32 } }
            10 => for j in 0..bl.next_multiple_of(16) / 2 { self.b[(bh / 2 + j) & 0x7ff] = self.b[(al / 2 + j) & 0x7ff] },
            11 => for k in 0..(a & 0xffff) / 2 { self.book[k as usize & 255] = s.lh(ad + k * 2) },
            12 => { let g = a as i16 as i32; for k in 0..len.next_multiple_of(16) / 2 { let d = (bl / 2 + k) & 0x7ff; self.b[d] = c(self.b[d] as i32 + (self.b[(bh / 2 + k) & 0x7ff] as i32 * g + 0x4000 >> 15)) } }
            13 => for k in 0..len / 2 { let (l, r) = (self.b[(bh / 2 + k) & 0x7ff], self.b[(bl / 2 + k) & 0x7ff]); self.b[(out / 2 + k * 2) & 0x7ff] = l; self.b[(out / 2 + k * 2 + 1) & 0x7ff] = r },
            14 => self.filter(s, fl & 1 != 0, a as i16 as i32, ad), 15 => self.lup = ad,
            _ => { self.odd += 1; if self.odd < 9 { eprintln!("sound: unknown {a:08x} {b:08x}") } }
        } }
    }
    /// where the pitching curve lies in the sound data
    fn lut(&self, s: &Sys, d: u32) -> u32 { for o in (0..0x800).step_by(8) { if s.lw(d + o) == 0x0c39_66ad && s.lw(d + o + 4) == 0x0d46_ffdf { return o } } 0 }
}
