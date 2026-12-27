//! The game for Android. Stage.java starts `play` on a thread of its own, which has the drawing context; every finished
//! picture goes through `begin` (waits while the app rests, says how large the window is) and `end` (shows it).
use host::*;
use std::{collections::HashMap, ffi::{c_char, c_void, CString}, fs::File, os::fd::FromRawFd, sync::{atomic::{AtomicI32, AtomicU32, Ordering::Relaxed}, Mutex}};

#[cfg(target_os = "android")] mod leftover;
/// for trying the app out on a computer: a drawing context without a window, and pictures of what the window would show
#[cfg(feature = "desk")] #[path = "../../desk/src/egl.rs"] mod egl;

/// A Java environment starts with a pointer to its table of functions. The places are fixed by the JNI specification.
type Env = *mut *const [*const c_void; 235];
type Object = *mut c_void;
macro_rules! java { ($env:expr, $place:expr, fn($($t:ty),*) -> $r:ty, $($v:expr),*) => { std::mem::transmute::<*const c_void, extern "C" fn(Env $(, $t)*) -> $r>((**$env)[$place])($env $(, $v)*) }; }
const EXCEPTION_CLEAR: usize = 17; const GET_OBJECT_CLASS: usize = 31; const GET_METHOD_ID: usize = 33; const CALL_INT_METHOD_A: usize = 51; const NEW_STRING: usize = 167; const GET_STRING: usize = 169; const RELEASE_STRING: usize = 170; const EXCEPTION_CHECK: usize = 228; const GET_DIRECT_BUFFER_ADDRESS: usize = 230;

/// what the player does, as Stage.send hands it over: kind, two numbers
static EVENTS: Mutex<Vec<(i32, i32, i32)>> = Mutex::new(vec![]);
/// 1 a menu is open, 2 a cutscene runs, 3 a notice waits for Enter
static STATE: AtomicU32 = AtomicU32::new(0);
/// pictures per second ×10, height drawn at
static SPEED: [AtomicU32; 2] = [AtomicU32::new(0), AtomicU32::new(0)];
/// 0 brightness (100 = the game's own), 1 how fine: 0 by itself, else the height, 2 loudness in percent
static LOOK: [AtomicI32; 3] = [AtomicI32::new(100), AtomicI32::new(0), AtomicI32::new(100)];

struct Java { env: Env, game: Object, begin: *mut c_void, end: *mut c_void, stopped: *mut c_void }
static mut JAVA: Option<Java> = None;
unsafe fn ask(j: &Java, m: *mut c_void, v: &[u64]) -> i32 { let r = java!(j.env, CALL_INT_METHOD_A, fn(Object, *mut c_void, *const u64) -> i32, j.game, m, v.as_ptr()); if java!(j.env, EXCEPTION_CHECK, fn() -> u8,) != 0 { java!(j.env, EXCEPTION_CLEAR, fn() -> (),); return 0 } r }
/// the game has ended (no text) or cannot go on; the app shows it and closes
fn stopped(t: &str) { unsafe { let t: String = t.chars().filter(|c| c.is_ascii()).take(3000).collect(); if let Some(j) = (*(&raw const JAVA)).as_ref() { let c = CString::new(t).unwrap_or_default(); let s = java!(j.env, NEW_STRING, fn(*const c_char) -> Object, c.as_ptr()); ask(j, j.stopped, &[s as u64]); } } }

/// Keys and buttons stay down for at least three pictures, however short the touch: the game looks only once per picture.
#[derive(Default)] struct Hands { down: HashMap<(i32, i32), u32>, late: Vec<(u32, i32, i32, i32)>, turn: (f32, f32), rest: (f32, f32) }
impl Hands {
    fn one(&mut self, w: &mut World, f: u32, (k, a, b): (i32, i32, i32)) { match k {
        0 | 1 => { if b != 0 { self.down.insert((k, a), f); if k == 0 { w.input.key(a as u8, true) } else { w.input.button(a as usize & 7, true) } } else { let since = self.down.get(&(k, a)).copied().unwrap_or(0); if f < since + 3 { self.late.push((since + 3, k, a, b)) } else { self.down.remove(&(k, a)); if k == 0 { w.input.key(a as u8, false) } else { w.input.button(a as usize & 7, false) } } } }
        2 => w.input.motion(a, b, 0),
        // a tap in a menu: the pointer goes there, then the button
        3 => { w.point(a as f32 / 65536., b as f32 / 65536.); self.late.push((f + 2, 1, 0, 1)); self.late.push((f + 6, 1, 0, 0)) }
        4 => w.point(a as f32 / 65536., b as f32 / 65536.),
        5 => self.turn = (a as f32 / 1000., b as f32 / 1000.),
        _ => {} } }
    fn picture(&mut self, w: &mut World, dt: f32) {
        let f = w.frame; let now: Vec<_> = { let mut v = vec![]; self.late.retain(|e| if e.0 <= f { v.push((e.1, e.2, e.3)); false } else { true }); v }; for e in now { self.one(w, f, e) }
        let new = std::mem::take(&mut *EVENTS.lock().unwrap()); for e in new { self.one(w, f, e) }
        // a stick held over turns steadily: counts per second
        self.rest.0 += self.turn.0 * dt; self.rest.1 += self.turn.1 * dt; let (x, y) = (self.rest.0.trunc(), self.rest.1.trunc()); self.rest.0 -= x; self.rest.1 -= y; if x != 0. || y != 0. { w.input.motion(x as i32, y as i32, 0) }
    }
}
/// How finely to draw: starts in the middle and goes down when pictures take too long, up again when there is time to spare.
struct Fine { height: u32, slow: f32, quick: f32, wait: f32 }
const STEPS: [u32; 7] = [480, 600, 720, 840, 960, 1080, 1200];
impl Fine {
    fn next(&mut self, most: u32, dt: f32, busy: f32) -> u32 {
        let want = LOOK[1].load(Relaxed); if want > 0 { self.height = (want as u32).clamp(240, 2160); return self.height }
        if dt > 0.3 { return self.height } self.wait -= dt; if self.wait > 0. { return self.height }
        if dt > 1. / 45. { self.slow += dt } else { self.slow = (self.slow - dt * 0.7).max(0.) } if busy < 0.009 && dt < 1. / 50. { self.quick += dt } else { self.quick = 0. }
        let i = STEPS.iter().position(|&h| h >= self.height).unwrap_or(STEPS.len() - 1);
        if self.slow > 1.5 && i > 0 { self.height = STEPS[i - 1]; self.slow = 0.; self.quick = -30.; self.wait = 1. } else if self.quick > 8. && i + 1 < STEPS.len() && STEPS[i + 1] <= most { self.height = STEPS[i + 1]; self.quick = 0.; self.wait = 1. }
        self.height
    }
}

/// something the player did; may come from any thread
#[no_mangle] pub extern "C" fn Java_one_punisher_Stage_send(_env: Env, _class: Object, kind: i32, a: i32, b: i32) { let mut e = EVENTS.lock().unwrap(); if e.len() < 2000 { e.push((kind, a, b)) } }
#[no_mangle] pub extern "C" fn Java_one_punisher_Stage_state(_env: Env, _class: Object) -> i32 { STATE.load(Relaxed) as i32 }
#[no_mangle] pub extern "C" fn Java_one_punisher_Stage_speed(_env: Env, _class: Object, which: i32) -> i32 { SPEED[which as usize & 1].load(Relaxed) as i32 }
#[no_mangle] pub extern "C" fn Java_one_punisher_Stage_look(_env: Env, _class: Object, which: i32, v: i32) { LOOK[(which as usize).min(2)].store(v, Relaxed) }
/// the next n stereo pairs of sound, 16 bit, into a direct buffer
#[no_mangle] pub unsafe extern "C" fn Java_one_punisher_Stage_mix(env: Env, _class: Object, buffer: Object, n: i32, rate: i32) {
    let p = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, buffer) as *mut i16; if p.is_null() { return } let o = std::slice::from_raw_parts_mut(p, n as usize * 2);
    thread_local! { static ROOM: std::cell::RefCell<Vec<f32>> = const { std::cell::RefCell::new(vec![]) } }
    let loud = LOOK[2].load(Relaxed) as f32 / 100. * 32000.; ROOM.with_borrow_mut(|v| { v.clear(); v.resize(o.len(), 0.); if let Ok(mut g) = sound::MIX.try_lock().or_else(|_| sound::MIX.lock()) { if let Some(m) = g.as_mut() { m.render(v, rate as u32) } } for (a, b) in o.iter_mut().zip(v.iter()) { *a = (b * loud) as i16 } })
}

/// `fd` the disc image, `folder` for what the game saves, the window's size. Comes back only when the game cannot start.
#[no_mangle] pub unsafe extern "C" fn Java_one_punisher_Stage_play(env: Env, game: Object, fd: i32, folder: Object, wi: i32, h: i32) {
    let class = java!(env, GET_OBJECT_CLASS, fn(Object) -> Object, game); let method = |n: &std::ffi::CStr, s: &std::ffi::CStr| java!(env, GET_METHOD_ID, fn(Object, *const c_char, *const c_char) -> *mut c_void, class, n.as_ptr(), s.as_ptr());
    let j = Java { env, game, begin: method(c"begin", c"()I"), end: method(c"end", c"()I"), stopped: method(c"stopped", c"(Ljava/lang/String;)I") }; if j.begin.is_null() || j.end.is_null() || j.stopped.is_null() { return } JAVA = Some(j);
    let p = java!(env, GET_STRING, fn(Object, *mut u8) -> *const c_char, folder, std::ptr::null_mut()); let dir = std::path::PathBuf::from(std::ffi::CStr::from_ptr(p).to_string_lossy().to_string()); java!(env, RELEASE_STRING, fn(Object, *const c_char) -> (), folder, p);
    // everything the port has to say about itself goes into a small file
    let _ = std::fs::create_dir_all(&dir); if let Ok(f) = File::create(dir.join("last.txt")) { use std::os::fd::AsRawFd; libc::dup2(f.as_raw_fd(), 2); }
    ONFAIL = Some(stopped); std::panic::set_hook(Box::new(|i| { eprintln!("{i}"); stopped(&format!("{i}")) }));
    let iso = File::from_raw_fd(fd); let Some((_, exe)) = files::program(&iso) else { stopped("NO GAME"); return };
    let mut hands = Hands::default(); let mut fine = Fine { height: 720, slow: 0., quick: 0., wait: 4. }; let mut last = std::time::Instant::now(); let mut after = last; let (mut n, mut since) = (0, last); let mut quiet = 0u32;
    let shape = (wi as f32 / h as f32).clamp(4. / 3., 2.4);
    run(&exe, iso, dir.join("game"), Config { log: cfg!(feature = "desk"), fixed_clock: false, width: 640, height: 480, shape }, Box::new(move |w| {
        let j = (*(&raw const JAVA)).as_ref().unwrap(); let busy = after.elapsed().as_secs_f32();
        quiet = if w.menu { 0 } else { quiet + 1 }; STATE.store(if quiet < 8 { 1 } else if w.film { 2 } else if w.note { 3 } else { 0 }, Relaxed); w.d3d.gpu.bright = LOOK[0].load(Relaxed) as f32 / 100.; let before = std::time::Instant::now();
        // height above, breadth below; 0: no window just now
        let size = ask(j, j.begin, &[]) as u32; w.os.rest(before.elapsed()); let (a, b) = ((size >> 16) as i32, (size & 0xffff) as i32);
        // the page of names at the start: two black pictures follow and then the game waits for eight seconds; it stays in view, and three will do
        if w.frame == 1 { w.os.haste(true) } if w.frame == 2 { w.os.haste(false) }
        if a > 0 && b > 0 && w.frame != 2 && w.frame != 3 { let s = w.d3d.gpu.wide.max(1.) * 4. / 3.; let (pw, ph) = if a as f32 > b as f32 * s { ((b as f32 * s).round() as i32, b) } else { (a, (a as f32 / s).round() as i32) }; w.d3d.gpu.show((a - pw) / 2, (b - ph) / 2, pw, ph); #[cfg(feature = "desk")] if std::env::var("SHOT").is_ok_and(|v| v.split(',').any(|v| v.parse() == Ok(w.frame))) { let (x, y, d) = w.d3d.gpu.window(a, b); egl::png(&format!("{}/{:05}.png", std::env::var("OUT").unwrap(), w.frame), x, y, &d) } ask(j, j.end, &[]); }
        after = std::time::Instant::now(); let dt = after.duration_since(last).as_secs_f32().min(0.25); last = after; hands.picture(w, dt);
        n += 1; if since.elapsed().as_secs_f32() > 1. { SPEED[0].store((n as f32 * 10. / since.elapsed().as_secs_f32()) as u32, Relaxed); n = 0; since = std::time::Instant::now() }
        let ph = fine.next(b.max(480) as u32, dt, busy); SPEED[1].store(ph, Relaxed); let k = ph as f32 / 480.; if (w.d3d.gpu.scale - k).abs() > 1e-3 { gpu::finer(&mut w.d3d, k) }
    }), Box::new(move |w| {
        w.d3d.gpu.scale = 1.5;
        #[cfg(feature = "desk")] { let f = egl::start(); w.d3d.gpu.start(gl::Gl::load(&f)) }
        #[cfg(not(feature = "desk"))] { let h = libc::dlopen(c"libGLESv3.so".as_ptr(), libc::RTLD_NOW); if h.is_null() { stopped("This tablet has no OpenGL ES 3.") } w.d3d.gpu.start(gl::Gl::load(&|n| { let c = CString::new(n).unwrap(); libc::dlsym(h, c.as_ptr()) as *const c_void })) }
    }));
    stopped("")
}
