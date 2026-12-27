//! The four copying functions that compiled Rust expects from a C library. A crate of its own, because `no_builtins`
//! keeps the compiler from turning these loops into calls of themselves.
#![no_std]
#![no_builtins]
const W: usize = core::mem::size_of::<usize>();

#[no_mangle]
pub unsafe extern "C" fn memcpy(to: *mut u8, from: *const u8, n: usize) -> *mut u8 {
    let mut i = 0;
    while i + W <= n { (to.add(i) as *mut usize).write_unaligned((from.add(i) as *const usize).read_unaligned()); i += W }
    while i < n { *to.add(i) = *from.add(i); i += 1 }
    to
}
#[no_mangle]
pub unsafe extern "C" fn memmove(to: *mut u8, from: *const u8, n: usize) -> *mut u8 {
    if (to as usize).wrapping_sub(from as usize) >= n { return memcpy(to, from, n) }
    let mut i = n;
    while i > 0 { i -= 1; *to.add(i) = *from.add(i) }
    to
}
#[no_mangle]
pub unsafe extern "C" fn memset(to: *mut u8, value: i32, n: usize) -> *mut u8 {
    let word = usize::from_ne_bytes([value as u8; W]);
    let mut i = 0;
    while i + W <= n { (to.add(i) as *mut usize).write_unaligned(word); i += W }
    while i < n { *to.add(i) = value as u8; i += 1 }
    to
}
#[no_mangle]
pub unsafe extern "C" fn memcmp(a: *const u8, b: *const u8, n: usize) -> i32 {
    let mut i = 0;
    while i < n { let d = *a.add(i) as i32 - *b.add(i) as i32; if d != 0 { return d } i += 1 }
    0
}
