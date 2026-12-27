//! OpenGL ES without a window.
use std::ffi::{c_char, c_void, CString};
#[link(name = "dl")] extern "C" { fn dlopen(n: *const c_char, f: i32) -> *mut c_void; fn dlsym(h: *mut c_void, n: *const c_char) -> *mut c_void; }
type P = *mut c_void;
pub unsafe fn start() -> impl Fn(&str) -> *const c_void {
    let h = dlopen(c"libEGL.so.1".as_ptr(), 2); assert!(!h.is_null()); let f = |n: &str| { let c = CString::new(n).unwrap(); let p = dlsym(h, c.as_ptr()); assert!(!p.is_null(), "{n}"); p };
    let get: extern "C" fn(*const c_char) -> P = std::mem::transmute(f("eglGetProcAddress")); let plat: extern "C" fn(u32, P, *const i32) -> P = std::mem::transmute(get(c"eglGetPlatformDisplayEXT".as_ptr())); let init: extern "C" fn(P, *mut i32, *mut i32) -> u32 = std::mem::transmute(f("eglInitialize"));
    let bind: extern "C" fn(u32) -> u32 = std::mem::transmute(f("eglBindAPI")); let choose: extern "C" fn(P, *const i32, *mut P, i32, *mut i32) -> u32 = std::mem::transmute(f("eglChooseConfig")); let ctx: extern "C" fn(P, P, P, *const i32) -> P = std::mem::transmute(f("eglCreateContext")); let cur: extern "C" fn(P, P, P, P) -> u32 = std::mem::transmute(f("eglMakeCurrent")); let surf: extern "C" fn(P, P, *const i32) -> P = std::mem::transmute(f("eglCreatePbufferSurface"));
    let d = plat(0x31dd, std::ptr::null_mut(), std::ptr::null()); let (mut a, mut b) = (0, 0); assert!(init(d, &mut a, &mut b) != 0, "eglInitialize"); bind(0x30a0); let mut c = std::ptr::null_mut(); let mut n = 0; assert!(choose(d, [0x3033, 1, 0x3040, 0x40, 0x3024, 8, 0x3038].as_ptr(), &mut c, 1, &mut n) != 0 && n > 0, "eglChooseConfig");
    let x = ctx(d, c, std::ptr::null_mut(), [0x3098, 3, 0x30fb, 0, 0x3038].as_ptr()); assert!(!x.is_null(), "eglCreateContext"); let (sw, sh) = std::env::var("WINDOW").ok().and_then(|v| v.split_once('x').map(|(a, b)| (a.parse().unwrap(), b.parse().unwrap()))).unwrap_or((16, 16)); let s = surf(d, c, [0x3057, sw, 0x3056, sh, 0x3038].as_ptr()); assert!(cur(d, s, s, x) != 0, "eglMakeCurrent");
    move |n: &str| { let c = CString::new(n).unwrap(); get(c.as_ptr()) as *const c_void }
}
pub fn png(path: &str, w: u32, h: u32, d: &[u8]) {
    let mut raw = vec![]; for y in 0..h as usize { raw.push(0); for x in 0..w as usize { raw.extend(&d[(y * w as usize + x) * 4..][..3]) } }
    let mut z = vec![0x78, 1]; for (i, c) in raw.chunks(65535).enumerate() { let last = (i + 1) * 65535 >= raw.len(); z.push(last as u8); z.extend((c.len() as u16).to_le_bytes()); z.extend((!(c.len() as u16)).to_le_bytes()); z.extend(c) } let (mut a, mut b) = (1u32, 0u32); for &v in &raw { a = (a + v as u32) % 65521; b = (b + a) % 65521 } z.extend((b << 16 | a).to_be_bytes());
    let crc = |d: &[u8]| { let mut c = !0u32; for &v in d { c ^= v as u32; for _ in 0..8 { c = if c & 1 != 0 { c >> 1 ^ 0xedb88320 } else { c >> 1 } } } !c }; let mut o = b"\x89PNG\r\n\x1a\n".to_vec(); let mut put = |t: &[u8], d: &[u8]| { o.extend((d.len() as u32).to_be_bytes()); let q = [t, d].concat(); o.extend(&q); o.extend(crc(&q).to_be_bytes()) };
    put(b"IHDR", &[&w.to_be_bytes()[..], &h.to_be_bytes()[..], &[8, 2, 0, 0, 0]].concat()); put(b"IDAT", &z); put(b"IEND", &[]); std::fs::write(path, o).unwrap()
}
