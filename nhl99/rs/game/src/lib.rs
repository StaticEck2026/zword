//! The game's routines, one function each (made by tools/emit.py).
#![allow(non_snake_case, non_upper_case_globals, unused_parens, unused_variables, unused_assignments, unused_mut, unreachable_code, dead_code, overflowing_literals, arithmetic_overflow, clippy::all)]
use cpu::{h, C};
pub type F = fn(&mut C);
include!("gen/list.rs");
fn find(t: &[(u32, F)], a: u32) -> Option<F> { t.binary_search_by_key(&a, |e| e.0).ok().map(|i| t[i].1) }
/// a call through a pointer
pub fn at(c: &mut C, a: u32) {
    if a >= 0x8009_6400 { return ovl(c, a) }
    match find(&Tm, a) { Some(f) => f(c), None => c.brk(a, 95) }
}
/// a call into whatever half of the game (match or menus) is loaded
pub fn ovl(c: &mut C, a: u32) {
    let f = match unsafe { cpu::PART } { 1 => find(&Ta, a), 2 => find(&Tb, a), _ => None };
    match f { Some(f) => f(c), None => c.brk(a, 94) }
}
pub fn lookup(part: u8, a: u32) -> Option<F> { match part { 0 => find(&Tm, a), 1 => find(&Ta, a), _ => find(&Tb, a) } }
