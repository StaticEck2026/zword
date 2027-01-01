//! The registers the routines work with and the game's memory (big end first, kept as swapped words).
pub const RAM: usize = 0x80_0000;
pub struct C { pub r: [u32; 32], pub f: [u32; 32], pub hi: u32, pub lo: u32, pub fcr: u32, pub cc: bool, pub m: *mut u8, pub id: usize, /** the last long product */ pub l6: u64, pub h: [u32; 32], /** the upper half of an answer, where a routine looks at it */ pub x2: u32 }
impl C {
    pub fn new(m: *mut u8) -> C { C { r: [0; 32], f: [0; 32], hi: 0, lo: 0, fcr: 0, cc: false, m, id: 0, l6: 0, h: [0; 32], x2: 0 } }
    #[inline(always)] fn p(&self, a: u32) -> *mut u8 { unsafe { self.m.add(a as usize & (RAM - 1)) } }
    #[inline(always)] pub fn lw(&self, a: u32) -> u32 { unsafe { *(self.p(a & !3) as *const u32) } }
    #[inline(always)] pub fn lhu(&self, a: u32) -> u32 { unsafe { *(self.p((a & !1) ^ 2) as *const u16) as u32 } }
    #[inline(always)] pub fn lh(&self, a: u32) -> u32 { self.lhu(a) as u16 as i16 as i32 as u32 }
    #[inline(always)] pub fn lbu(&self, a: u32) -> u32 { unsafe { *self.p(a ^ 3) as u32 } }
    #[inline(always)] pub fn lb(&self, a: u32) -> u32 { self.lbu(a) as u8 as i8 as i32 as u32 }
    #[inline(always)] pub fn sw(&mut self, a: u32, v: u32) { unsafe { *(self.p(a & !3) as *mut u32) = v } }
    #[inline(always)] pub fn sh(&mut self, a: u32, v: u32) { unsafe { *(self.p((a & !1) ^ 2) as *mut u16) = v as u16 } }
    #[inline(always)] pub fn sb(&mut self, a: u32, v: u32) { unsafe { *self.p(a ^ 3) = v as u8 } }
    pub fn lwl(&self, a: u32, t: u32) -> u32 { let k = (a & 3) * 8; let w = self.lw(a); if k == 0 { w } else { w << k | t & ((1 << k) - 1) } }
    pub fn lwr(&self, a: u32, t: u32) -> u32 { let k = 24 - (a & 3) * 8; let w = self.lw(a); if k == 0 { w } else { w >> k | t & !(!0 >> k) } }
    pub fn swl(&mut self, a: u32, t: u32) { let k = (a & 3) * 8; let w = self.lw(a); self.sw(a, if k == 0 { t } else { t >> k | w & !(!0 >> k) }) }
    pub fn swr(&mut self, a: u32, t: u32) { let k = 24 - (a & 3) * 8; let w = self.lw(a); self.sw(a, if k == 0 { t } else { t << k | w & ((1 << k) - 1) }) }
    #[inline(always)] pub fn s(&self, n: usize) -> f32 { f32::from_bits(self.f[n]) }
    #[inline(always)] pub fn d(&self, n: usize) -> f64 { f64::from_bits(self.f[n & !1] as u64 | (self.f[n | 1] as u64) << 32) }
    #[inline(always)] pub fn set_s(&mut self, n: usize, v: f32) { self.f[n] = v.to_bits() }
    #[inline(always)] pub fn set_d(&mut self, n: usize, v: f64) { let b = v.to_bits(); self.f[n & !1] = b as u32; self.f[n | 1] = (b >> 32) as u32 }
    #[inline(always)] pub fn ldc1(&mut self, a: u32, n: usize) { self.f[n | 1] = self.lw(a); self.f[n & !1] = self.lw(a.wrapping_add(4)) }
    #[inline(always)] pub fn sdc1(&mut self, a: u32, n: usize) { self.sw(a, self.f[n | 1]); self.sw(a.wrapping_add(4), self.f[n & !1]) }
    #[inline(always)] pub fn mult(&mut self, a: u32, b: u32) { let v = a as i32 as i64 * b as i32 as i64; self.lo = v as u32; self.hi = (v >> 32) as u32 }
    #[inline(always)] pub fn multu(&mut self, a: u32, b: u32) { let v = a as u64 * b as u64; self.lo = v as u32; self.hi = (v >> 32) as u32 }
    #[inline(always)] pub fn multd(&mut self, a: u32, b: u32) { self.l6 = (a as i32 as i64).wrapping_mul(b as i32 as i64) as u64; self.lo = self.l6 as u32 }
    #[inline(always)] pub fn div(&mut self, a: u32, b: u32) {
        let (x, y) = (a as i32, b as i32);
        if y == 0 { self.lo = if x < 0 { 1 } else { !0 }; self.hi = a } else { self.lo = x.wrapping_div(y) as u32; self.hi = x.wrapping_rem(y) as u32 }
    }
    #[inline(always)] pub fn divu(&mut self, a: u32, b: u32) { if b == 0 { self.lo = !0; self.hi = a } else { self.lo = a / b; self.hi = a % b } }
    /// number to whole number: 0 nearest (even), 1 towards zero, 2 up, 3 down
    #[inline(always)] pub fn to_w(v: f64, how: u32) -> u32 {
        let r = match how { 0 => v.round_ties_even(), 1 => v.trunc(), 2 => v.ceil(), _ => v.floor() };
        if r.is_nan() || r >= 2147483648.0 || r < -2147483648.0 { 0x7fff_ffff } else { r as i32 as u32 }
    }
    #[cold] pub fn brk(&mut self, a: u32, why: u32) { unsafe { BROKE(self, a, why) } }
}
/// the system's calls, filled in by the layer above
pub static mut HOOKS: &[fn(&mut C)] = &[];
pub static mut BROKE: fn(&mut C, u32, u32) = |_, _, _| {};
/// which half of the game is loaded: 1 match, 2 menus
pub static mut PART: u8 = 0;
/// beats of the screen so far; and whether the match hands out its time evenly
pub static mut BEATS: u64 = 0;
pub static mut EVEN: bool = true;
/// a long jump is on its way back to the main loop
pub static mut LEAP: bool = false;
#[inline(always)] pub fn h(c: &mut C, n: usize) { unsafe { HOOKS[n](c) } }
