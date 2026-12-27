//! Objects with tables of methods, as the game knows them from DirectX.
use crate::{iface::*, *};
#[derive(Default)] pub struct Com { pub refs: HashMap<u32, u32> }
pub fn tables(m: *mut u8) { for (k, (_, l)) in ALL.iter().enumerate() { for j in 0..l.len() { unsafe { s32(m, VT + 0x1000 * k as u32 + 4 * j as u32, METHOD | (k as u32) << 12 | j as u32) } } } }
/// an object as the game sees it: its table, our number for it
pub fn new(m: *mut u8, k: u32, id: u32) -> u32 { let a = w().heap.get(16, true); unsafe { s32(m, a, VT + 0x1000 * k); s32(m, a + 4, id) } w().com.refs.insert(a, 1); a }
pub fn add(a: u32) { *w().com.refs.entry(a).or_insert(0) += 1 }
pub fn create(x: &mut X) -> u32 { let g = x.r(x.a(0)); say!("object {g:x}"); match g { 0x3901cc3f | 0x47d4d946 => { let o = new(x.m, I_DSOUND8, 1); x.p(x.a(4), o); 0 } _ => { once(format!("no such object {g:x} {:x}", x.r(x.a(0) + 4))); 0x8004_0154 } } }
pub fn method(x: &mut X, k: u32, j: u32, this: u32, id: u32) -> u32 {
    let n = ALL[k as usize].1[j as usize].0;
    if j == 1 { add(this); return w().com.refs[&this] }
    if j == 2 { return release(this) }
    match k { I_DINPUT8 | I_DINDEVICE8 => input::method(x, k, n, this, id), I_DSOUND8..=I_DSNOTIFY => sound::method(x, k, n, this, id), _ => d3d::method(x, k, n, this, id) }
}
pub fn release(this: u32) -> u32 { let (k, id) = unsafe { ((l32(w().m, this) - VT) >> 12, l32(w().m, this + 4)) }; let r = w().com.refs.entry(this).or_insert(1); *r = r.saturating_sub(1); let r = *r; if r == 0 { w().com.refs.remove(&this); match k { I_DSOUND8..=I_DSNOTIFY => sound::gone(k, id), _ => d3d::gone(k, id) } w().heap.put(this); } r }
