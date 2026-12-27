//! What the turned-over program stands on: registers, memory, floating point stack. Nothing here interprets instructions.
#![allow(clippy::missing_safety_doc)]
pub type Routine = unsafe fn(&mut Cpu, *mut u8);
#[repr(C)]
pub struct Cpu {
    pub eax: u32, pub ecx: u32, pub edx: u32, pub ebx: u32, pub esp: u32, pub ebp: u32, pub esi: u32, pub edi: u32,
    pub fsw: u32, pub cw: u32, pub fs: u32, pub id: u32, pub df: bool,
    pub top: usize, pub st: [f64; 48],
    pub routines: *const Option<Routine>, pub first: u32, pub count: u32,
    pub outside: unsafe fn(&mut Cpu, *mut u8, u32), pub bad: unsafe fn(&mut Cpu, u32), pub clock: fn() -> u64,
    pub trail: [u32; 64], pub step: usize, pub seen: u32,
}
#[cfg(feature = "trail")]
#[inline(always)] pub unsafe fn enter(c: &mut Cpu, a: u32) { c.trail[c.step & 63] = a; c.step += 1; leak(c, a) }
/// finds the routine that leaves values on the float stack: (routine, its esp, top) for everything still running
#[cfg(feature = "trail")] pub static mut OPEN: Vec<(u32, u32, usize)> = vec![];
#[cfg(feature = "trail")] pub static mut LEAKS: Vec<(u32, u32, isize)> = vec![];
#[cfg(feature = "trail")]
unsafe fn leak(c: &mut Cpu, a: u32) {
    let o = &mut *(&raw mut OPEN); let mut last = None;
    while let Some(&(f, e, t)) = o.last() { if e <= c.esp { last = Some((f, t)); o.pop(); } else { break } }
    // a routine came back and the next one starts with more than one value above what was there before
    if let Some((f, t)) = last { let d = t as isize - c.top as isize; if d > 0 { let l = &mut *(&raw mut LEAKS); if let Some(x) = l.iter_mut().find(|x| x.0 == f && x.2 == d) { x.1 += 1 } else { l.push((f, 1, d)) } } }
    if c.esp > 0x1800000 && c.esp < 0x1c00000 { o.push((a, c.esp, c.top)) }
}
#[cfg(not(feature = "trail"))]
#[inline(always)] pub unsafe fn enter(_c: &mut Cpu, _a: u32) {}
#[cold] #[inline(never)] pub unsafe fn bad(c: &mut Cpu, a: u32) { (c.bad)(c, a) }
/// a routine whose place is only known now
#[inline] pub unsafe fn call(c: &mut Cpu, m: *mut u8, t: u32) {
    let k = t.wrapping_sub(c.first);
    if k < c.count { if let Some(f) = *c.routines.add(k as usize) { return f(c, m) } }
    (c.outside)(c, m, t)
}
macro_rules! memory { ($($l:ident $s:ident $t:ty),*) => { $(
    #[inline(always)] pub unsafe fn $l(m: *mut u8, a: u32) -> $t { (m.wrapping_add(a as usize) as *const $t).read_unaligned() }
    #[inline(always)] pub unsafe fn $s(m: *mut u8, a: u32, v: $t) { (m.wrapping_add(a as usize) as *mut $t).write_unaligned(v) }
)* } }
memory!(l8 s8 u8, l16 s16 u16, l32 s32 u32, l64 s64 u64, lf32 sf32 f32, lf64 sf64 f64);
#[inline(always)] pub fn even(v: u8) -> bool { v.count_ones() & 1 == 0 }
#[inline(always)] pub unsafe fn st(c: &mut Cpu, k: usize) -> &mut f64 { &mut *c.st.as_mut_ptr().add(c.top + k) }
#[inline(always)] pub unsafe fn push(c: &mut Cpu, v: f64) { c.top -= 1; *c.st.as_mut_ptr().add(c.top) = v; }
#[inline(always)] pub fn compare(a: f64, b: f64) -> u32 { if a > b { 0 } else if a < b { 0x100 } else if a == b { 0x4000 } else { 0x4500 } }
#[inline(always)] pub fn round(c: &Cpu, v: f64) -> f64 { match c.cw >> 10 & 3 { 0 => v.round_ties_even(), 1 => v.floor(), 2 => v.ceil(), _ => v.trunc() } }
#[inline(always)] pub fn to16(v: f64) -> u16 { if v >= -32768.0 && v <= 32767.0 { v as i32 as u16 } else { 0x8000 } }
#[inline(always)] pub fn to32(v: f64) -> u32 { if v > -2147483649.0 && v < 2147483648.0 { v as i32 as u32 } else { 0x8000_0000 } }
#[inline(always)] pub fn to64(v: f64) -> u64 { if v >= -9223372036854775808.0 && v < 9223372036854775808.0 { v as i64 as u64 } else { 1 << 63 } }
pub fn sin(v: f64) -> f64 { v.sin() }
pub fn cos(v: f64) -> f64 { v.cos() }
pub fn scale(a: f64, b: f64) -> f64 { let n = b.trunc().clamp(-3000.0, 3000.0) as i32; a * 2f64.powi(n / 2) * 2f64.powi(n - n / 2) }
pub unsafe fn fprem(c: &mut Cpu, near: bool) {
    let (a, b) = (*st(c, 0), *st(c, 1));
    let q = if near { (a / b).round_ties_even() } else { (a / b).trunc() };
    let r = if near { a - b * q } else { a % b };
    *st(c, 0) = r; let k = q.abs() as u64;
    c.fsw = (k as u32 & 1) << 9 | (k as u32 >> 1 & 1) << 14 | (k as u32 >> 2 & 1) << 8;
}
pub unsafe fn fxtract(c: &mut Cpu) { let v = *st(c, 0); let e = if v == 0.0 { f64::NEG_INFINITY } else { v.abs().log2().floor() }; *st(c, 0) = e; push(c, if v == 0.0 { v } else { scale(v, -e) }) }
pub unsafe fn fxam(c: &mut Cpu) { let v = *st(c, 0); c.fsw = if v.is_sign_negative() { 0x200 } else { 0 } | if v.is_nan() { 0x100 } else if v.is_infinite() { 0x500 } else if v == 0.0 { 0x4000 } else if v.is_normal() { 0x400 } else { 0x4400 } }
pub unsafe fn lf80(m: *mut u8, a: u32) -> f64 {
    let (f, e) = (l64(m, a), l16(m, a + 8)); let s = if e & 0x8000 != 0 { -1.0 } else { 1.0 }; let e = (e & 0x7fff) as i32;
    if f == 0 { return 0.0 * s } if e == 0x7fff { return if f << 1 == 0 { f64::INFINITY * s } else { f64::NAN } }
    s * scale(f as f64, (e - 16383 - 63) as f64)
}
pub unsafe fn sf80(m: *mut u8, a: u32, v: f64) {
    let b = v.to_bits(); let s = (b >> 63 << 15) as u16; let e = (b >> 52 & 0x7ff) as i32; let f = b & ((1 << 52) - 1);
    let (f, e) = if e == 0x7ff { (1 << 63 | f << 11, 0x7fff) } else if e == 0 { if f == 0 { (0, 0) } else { let z = f.leading_zeros(); (f << z, (16383 - 1022 - 52 + 63 - z as i32) as u16) } } else { (1 << 63 | f << 11, (e - 1023 + 16383) as u16) };
    s64(m, a, f); s16(m, a + 8, s | e)
}
#[inline] pub unsafe fn div32(c: &mut Cpu, v: u32) { let a = (c.edx as u64) << 32 | c.eax as u64; if v == 0 || a / v as u64 >> 32 != 0 { return bad(c, 0xd1) } c.eax = (a / v as u64) as u32; c.edx = (a % v as u64) as u32 }
#[inline] pub unsafe fn idiv32(c: &mut Cpu, v: u32) { let a = ((c.edx as u64) << 32 | c.eax as u64) as i64; let v = v as i32 as i64; if v == 0 || a == i64::MIN { return bad(c, 0xd2) } let q = a / v; if q != q as i32 as i64 { return bad(c, 0xd3) } c.eax = q as u32; c.edx = (a % v) as u32 }
#[inline] pub unsafe fn movs(c: &mut Cpu, m: *mut u8, z: u32, rep: bool) {
    let n = if rep { c.ecx } else { 1 }; let b = n.wrapping_mul(z);
    if n != 0 {
        if !c.df {
            if c.edi.wrapping_sub(c.esi) >= b { core::ptr::copy(m.add(c.esi as usize), m.add(c.edi as usize), b as usize) } else { for k in 0..b { s8(m, c.edi.wrapping_add(k), l8(m, c.esi.wrapping_add(k))) } }
            c.esi = c.esi.wrapping_add(b); c.edi = c.edi.wrapping_add(b)
        } else {
            for k in 0..n { let k = k.wrapping_mul(z); match z { 1 => s8(m, c.edi.wrapping_sub(k), l8(m, c.esi.wrapping_sub(k))), 2 => s16(m, c.edi.wrapping_sub(k), l16(m, c.esi.wrapping_sub(k))), _ => s32(m, c.edi.wrapping_sub(k), l32(m, c.esi.wrapping_sub(k))) } }
            c.esi = c.esi.wrapping_sub(b); c.edi = c.edi.wrapping_sub(b)
        }
    }
    if rep { c.ecx = 0 }
}
#[inline] pub unsafe fn stos(c: &mut Cpu, m: *mut u8, z: u32, rep: bool) {
    let n = if rep { c.ecx } else { 1 }; let d = if c.df { z.wrapping_neg() } else { z };
    if !c.df && (z == 1 || c.eax == 0) { core::ptr::write_bytes(m.add(c.edi as usize), c.eax as u8, (n * z) as usize) }
    else { for k in 0..n { let e = c.edi.wrapping_add(k.wrapping_mul(d)); match z { 1 => s8(m, e, c.eax as u8), 2 => s16(m, e, c.eax as u16), _ => s32(m, e, c.eax) } } }
    c.edi = c.edi.wrapping_add(n.wrapping_mul(d)); if rep { c.ecx = 0 }
}
#[inline] pub unsafe fn lods(c: &mut Cpu, m: *mut u8, z: u32) { let e = c.esi; match z { 1 => c.eax = c.eax & 0xffffff00 | l8(m, e) as u32, 2 => c.eax = c.eax & 0xffff0000 | l16(m, e) as u32, _ => c.eax = l32(m, e) } c.esi = if c.df { e.wrapping_sub(z) } else { e.wrapping_add(z) } }
unsafe fn any(m: *mut u8, a: u32, z: u32) -> u32 { match z { 1 => l8(m, a) as u32, 2 => l16(m, a) as u32, _ => l32(m, a) } }
/// rep: 0 once, 1 as long as equal, 2 as long as different
pub unsafe fn cmps(c: &mut Cpu, m: *mut u8, z: u32, rep: u8) -> Option<(u32, u32)> {
    let d = if c.df { z.wrapping_neg() } else { z }; let mut r = None;
    loop { if rep != 0 { if c.ecx == 0 { return r } c.ecx -= 1 } let (a, b) = (any(m, c.esi, z), any(m, c.edi, z)); c.esi = c.esi.wrapping_add(d); c.edi = c.edi.wrapping_add(d); r = Some((a, b)); if rep == 0 || (a == b) != (rep == 1) { return r } }
}
pub unsafe fn scas(c: &mut Cpu, m: *mut u8, z: u32, rep: u8) -> Option<(u32, u32)> {
    let d = if c.df { z.wrapping_neg() } else { z }; let mut r = None; let a = match z { 1 => c.eax & 0xff, 2 => c.eax & 0xffff, _ => c.eax };
    loop { if rep != 0 { if c.ecx == 0 { return r } c.ecx -= 1 } let b = any(m, c.edi, z); c.edi = c.edi.wrapping_add(d); r = Some((a, b)); if rep == 0 || (a == b) != (rep == 1) { return r } }
}
/// a plain processor without the later extensions: the program then uses its ordinary routines
pub unsafe fn cpuid(c: &mut Cpu) { match c.eax { 0 => { c.eax = 1; c.ebx = 0x756e6547; c.edx = 0x49656e69; c.ecx = 0x6c65746e } 1 => { c.eax = 0x673; c.ebx = 0; c.ecx = 0; c.edx = 0x0000_8111 } _ => { c.eax = 0; c.ebx = 0; c.ecx = 0; c.edx = 0 } } }
pub unsafe fn rdtsc(c: &mut Cpu) { let t = (c.clock)(); c.eax = t as u32; c.edx = (t >> 32) as u32 }
#[inline(always)] pub unsafe fn round0(c: &mut Cpu) -> f64 { let v = *st(c, 0); round(c, v) }
