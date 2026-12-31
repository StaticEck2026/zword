//! The way out of a game. The game ends deep inside its own calls; from there one leap leads back to where it was begun,
//! so that its memory and its thread can be given back. What lies between is passed over without a word: it owns nothing big.
use std::cell::Cell;
thread_local! { static BACK: Cell<usize> = const { Cell::new(0) }; }
#[cfg(target_arch = "x86_64")] std::arch::global_asm!(
    ".globl nfl_ride", "nfl_ride:", "push rbp", "push rbx", "push r12", "push r13", "push r14", "push r15", "sub rsp, 8", "mov [rdx], rsp", "mov rax, rdi", "mov rdi, rsi", "call rax",
    "77:", "add rsp, 8", "pop r15", "pop r14", "pop r13", "pop r12", "pop rbx", "pop rbp", "ret",
    ".globl nfl_leap", "nfl_leap:", "mov rsp, rdi", "jmp 77b");
#[cfg(target_arch = "aarch64")] std::arch::global_asm!(
    ".globl nfl_ride", "nfl_ride:", "sub sp, sp, #160", "stp x19, x20, [sp]", "stp x21, x22, [sp, #16]", "stp x23, x24, [sp, #32]", "stp x25, x26, [sp, #48]", "stp x27, x28, [sp, #64]", "stp x29, x30, [sp, #80]", "stp d8, d9, [sp, #96]", "stp d10, d11, [sp, #112]", "stp d12, d13, [sp, #128]", "stp d14, d15, [sp, #144]",
    "mov x9, sp", "str x9, [x2]", "mov x9, x0", "mov x0, x1", "blr x9",
    "77:", "ldp x19, x20, [sp]", "ldp x21, x22, [sp, #16]", "ldp x23, x24, [sp, #32]", "ldp x25, x26, [sp, #48]", "ldp x27, x28, [sp, #64]", "ldp x29, x30, [sp, #80]", "ldp d8, d9, [sp, #96]", "ldp d10, d11, [sp, #112]", "ldp d12, d13, [sp, #128]", "ldp d14, d15, [sp, #144]", "add sp, sp, #160", "ret",
    ".globl nfl_leap", "nfl_leap:", "mov sp, x0", "b 77b");
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))] extern "C" { fn nfl_ride(f: extern "C" fn(*mut u8), a: *mut u8, save: *mut usize); fn nfl_leap(save: usize) -> !; }

/// does `f` with `a`; comes back when it is done or when `out` is called somewhere within
#[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))] pub fn ride<T>(a: &mut T, f: fn(&mut T)) {
    struct Load<T> { a: *mut T, f: fn(&mut T) } extern "C" fn go<T>(l: *mut u8) { let l = unsafe { &*(l as *const Load<T>) }; (l.f)(unsafe { &mut *l.a }) }
    let l = Load { a: a as *mut T, f }; BACK.with(|b| unsafe { nfl_ride(go::<T>, &l as *const Load<T> as *mut u8, b.as_ptr()) }); BACK.with(|b| b.set(0)) }
#[cfg(not(any(target_arch = "x86_64", target_arch = "aarch64")))] pub fn ride<T>(a: &mut T, f: fn(&mut T)) { f(a) }
/// back to `ride`; rests for ever if there is none
pub fn out() -> ! { let b = BACK.with(|b| b.get()); #[cfg(any(target_arch = "x86_64", target_arch = "aarch64"))] if b != 0 { unsafe { nfl_leap(b) } } let _ = b; loop { std::thread::park() } }

#[cfg(test)] mod tests { use super::*;
    fn deep(n: usize, v: &mut Vec<usize>) { v.push(n); if n == 50 { out() } deep(n + 1, v); v.push(1000) }
    #[test] fn there_and_back() { for _ in 0..100 { let mut v = vec![]; let (a, b) = (std::hint::black_box(3.5f64), std::hint::black_box(7usize)); ride(&mut v, |v| deep(1, v)); assert_eq!(v, (1..=50).collect::<Vec<_>>()); assert_eq!(a * b as f64, 24.5); let mut w = vec![]; ride(&mut w, |w| w.push(1)); assert_eq!(w, [1]) } }
}
