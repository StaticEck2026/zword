//! What Rust's ready-made library expects from Android's development kit and the tablet itself does not have.
//! Nothing is ever unwound here (panic = abort), these are only mentioned.
use std::ffi::c_void;
type P = *mut c_void;
#[no_mangle] extern "C" fn _Unwind_Resume(_: P) -> ! { std::process::abort() }
#[no_mangle] extern "C" fn _Unwind_Backtrace(_: P, _: P) -> i32 { 5 }
#[no_mangle] extern "C" fn _Unwind_GetIP(_: P) -> usize { 0 }
#[no_mangle] extern "C" fn _Unwind_GetIPInfo(_: P, before: *mut i32) -> usize { unsafe { if !before.is_null() { *before = 0 } } 0 }
#[no_mangle] extern "C" fn _Unwind_GetTextRelBase(_: P) -> usize { 0 }
#[no_mangle] extern "C" fn _Unwind_GetDataRelBase(_: P) -> usize { 0 }
#[no_mangle] extern "C" fn _Unwind_GetRegionStart(_: P) -> usize { 0 }
#[no_mangle] extern "C" fn _Unwind_GetLanguageSpecificData(_: P) -> P { std::ptr::null_mut() }
#[no_mangle] extern "C" fn _Unwind_SetGR(_: P, _: i32, _: usize) {}
#[no_mangle] extern "C" fn _Unwind_SetIP(_: P, _: usize) {}
extern "C" { fn sin(x: f64) -> f64; fn cos(x: f64) -> f64; }
/// older Android versions have no such function
#[no_mangle] unsafe extern "C" fn sincos(x: f64, s: *mut f64, c: *mut f64) { let a = std::hint::black_box(sin(x)); *s = a; *c = cos(std::hint::black_box(x)) }
