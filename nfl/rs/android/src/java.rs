//! What Stage.java calls, and what is called there. `play` stays for as long as the app lives.
use crate::{app::*, game::Pack, gles::Gles}; use std::{ffi::{c_char, c_void, CString}, path::PathBuf, sync::{atomic::{AtomicBool, Ordering::Relaxed}, Mutex}, time::Instant};
/// A Java environment starts with a pointer to its table of functions. The places are fixed by the JNI specification.
type Env = *mut *const [*const c_void; 235]; type Object = *mut c_void;
macro_rules! java { ($env:expr, $place:expr, fn($($t:ty),*) -> $r:ty, $($v:expr),*) => { std::mem::transmute::<*const c_void, extern "C" fn(Env $(, $t)*) -> $r>((**$env)[$place])($env $(, $v)*) }; }
const EXCEPTION_CLEAR: usize = 17; const GET_OBJECT_CLASS: usize = 31; const GET_METHOD_ID: usize = 33; const CALL_INT_METHOD_A: usize = 51; const NEW_STRING: usize = 167; const GET_STRING: usize = 169; const RELEASE_STRING: usize = 170; const EXCEPTION_CHECK: usize = 228; const GET_DIRECT_BUFFER_ADDRESS: usize = 230; const GET_DIRECT_BUFFER_CAPACITY: usize = 231;
/// kind, id, x or value, y
static EVENTS: Mutex<Vec<(i32, i32, f32, f32)>> = Mutex::new(vec![]); static AWAY: AtomicBool = AtomicBool::new(false);
struct Java { env: Env, game: Object, begin: *mut c_void, end: *mut c_void, stopped: *mut c_void, leave: *mut c_void }
unsafe fn ask(j: &Java, m: *mut c_void, v: &[u64]) -> i32 { let r = java!(j.env, CALL_INT_METHOD_A, fn(Object, *mut c_void, *const u64) -> i32, j.game, m, v.as_ptr()); if java!(j.env, EXCEPTION_CHECK, fn() -> u8,) != 0 { java!(j.env, EXCEPTION_CLEAR, fn() -> (),); return 0 } r }
unsafe fn stopped(j: &Java, t: &str) { let t: String = t.chars().filter(|c| c.is_ascii()).take(3000).collect(); let c = CString::new(t).unwrap_or_default(); let s = java!(j.env, NEW_STRING, fn(*const c_char) -> Object, c.as_ptr()); ask(j, j.stopped, &[s as u64]); }

/// touch: kind 0 to 3, finger, place in the window; 10 a controller's button; 11 a key of a keyboard (its letter, its place)
#[no_mangle] pub extern "C" fn Java_nfl_challenge_Stage_send(_e: Env, _c: Object, kind: i32, id: i32, x: f32, y: f32) { let mut e = EVENTS.lock().unwrap(); if e.len() < 1000 { e.push((kind, id, x, y)) } }
/// the app goes to the background or comes back
#[no_mangle] pub extern "C" fn Java_nfl_challenge_Stage_away(_e: Env, _c: Object, on: u8) { AWAY.store(on != 0, Relaxed) }
/// the next n stereo pairs of sound, 16 bit, into a direct buffer
#[no_mangle] pub unsafe extern "C" fn Java_nfl_challenge_Stage_mix(env: Env, _c: Object, buffer: Object, n: i32, rate: i32) { let p = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, buffer) as *mut i16; if p.is_null() { return } let o = std::slice::from_raw_parts_mut(p, n as usize * 2); o.fill(0); if let Some(s) = SPEAKER.lock().unwrap().as_mut() { s.mix(o, rate as u32, LOUD.load(Relaxed) as f32 / 100.) } }

/// `data` the game's files in a direct buffer, `folder` for what is written. Does not come back.
#[no_mangle] pub unsafe extern "C" fn Java_nfl_challenge_Stage_play(env: Env, game: Object, data: Object, folder: Object) {
    let class = java!(env, GET_OBJECT_CLASS, fn(Object) -> Object, game); let method = |n: &std::ffi::CStr, s: &std::ffi::CStr| java!(env, GET_METHOD_ID, fn(Object, *const c_char, *const c_char) -> *mut c_void, class, n.as_ptr(), s.as_ptr());
    let j = Java { env, game, begin: method(c"begin", c"()I"), end: method(c"end", c"()I"), stopped: method(c"stopped", c"(Ljava/lang/String;)I"), leave: method(c"leave", c"()I") }; if j.begin.is_null() || j.end.is_null() || j.stopped.is_null() || j.leave.is_null() { return } let j = &j;
    let p = java!(env, GET_STRING, fn(Object, *mut u8) -> *const c_char, folder, std::ptr::null_mut()); let dir = PathBuf::from(std::ffi::CStr::from_ptr(p).to_string_lossy().to_string()); java!(env, RELEASE_STRING, fn(Object, *const c_char) -> (), folder, p);
    let _ = std::fs::create_dir_all(&dir); #[cfg(not(feature = "desk"))] if let Ok(f) = std::fs::File::create(dir.join("last.txt")) { use std::os::fd::AsRawFd; libc::dup2(f.as_raw_fd(), 2); }
    #[cfg(feature = "desk")] let gl = { let get = crate::egl::start(); glow::Context::from_loader_function(|n| get(n) as *const _) };
    #[cfg(not(feature = "desk"))] let gl = { let h = libc::dlopen(c"libGLESv3.so".as_ptr(), libc::RTLD_NOW); if h.is_null() { return stopped(j, "This tablet has no OpenGL ES 3.") } glow::Context::from_loader_function(|n| { let c = CString::new(n).unwrap(); libc::dlsym(h, c.as_ptr()) as *const _ }) };
    let mut g = match Gles::new(gl) { Ok(g) => g, Err(e) => return stopped(j, &e) };
    let b = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, data) as *const u8; let n = java!(env, GET_DIRECT_BUFFER_CAPACITY, fn(Object) -> i64, data) as usize; let Some(pack) = Pack::new(std::slice::from_raw_parts(b, n)) else { return stopped(j, "The game's data is damaged. Please install the app again.") };
    let mut a = App::new(pack, dir, crate::now); let mut last = Instant::now(); let mut resting = false; #[cfg(feature = "desk")] let mut round = 0u32;
    loop {
        // breadth above, height below; 0: no window just now
        let size = ask(j, j.begin, &[]) as u32; let (w, h) = ((size >> 16) as i32, (size & 0xffff) as i32); let dt = last.elapsed().as_secs_f32().min(0.1); last = Instant::now(); #[cfg(feature = "desk")] let dt = { let _ = dt; round += 1; crate::pace() as f32 / 60. };
        if w > 0 { a.ui.layout(w as f32, h as f32) } for (k, i, x, y) in std::mem::take(&mut *EVENTS.lock().unwrap()) { match k { 0..=3 => a.ui.finger(k, i, x, y), 10 => a.ui.button(i), 11 => a.ui.typed(x as u8, y as u8), _ => {} } }
        let away = AWAY.load(Relaxed); if let Some(g) = &a.game { if away || resting { g.rest(away || a.ui.stopped()) } } resting = away;
        if !a.round(dt) { ask(j, j.leave, &[]); } if let Some(w) = a.why.take() { stopped(j, &w) }
        if w > 0 && h > 0 { a.draw(&mut g, w, h); #[cfg(feature = "desk")] if std::env::var("SHOT").is_ok_and(|v| v.split(',').any(|v| v.parse() == Ok(round))) { use glow::HasContext as _; let mut d = vec![0u8; (w * h * 4) as usize]; let c = g.ctx(); c.read_pixels(0, 0, w, h, glow::RGBA, glow::UNSIGNED_BYTE, glow::PixelPackData::Slice(Some(&mut d))); let r = w as usize * 4; let f: Vec<u8> = d.chunks(r).rev().flatten().copied().collect(); crate::egl::png(&format!("{}/{round:05}.png", std::env::var("OUT").unwrap_or(".".into())), w as u32, h as u32, &f) } ask(j, j.end, &[]); }
    }
}
