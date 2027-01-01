//! The game for Android. Stage.java starts `play` on a thread of its own, which has the drawing context; every round
//! asks `begin` (waits while the app rests, says how large the window is), lets the game run for as many beats as have
//! passed, and shows the picture with `end`.
use hockey::{gfx, gl, screen::Screen, snd, sys};
use std::{collections::VecDeque, ffi::{c_char, c_void, CString}, fs::File, path::Path, sync::{atomic::{AtomicI32, AtomicU32, Ordering::Relaxed}, Mutex}, time::Instant};

#[cfg(target_os = "android")] mod leftover;
/// for trying the app out on a computer: a drawing context without a window, and pictures of what the window would show
#[cfg(feature = "desk")] #[path = "../../desk/egl.rs"] mod egl;

/// A Java environment starts with a pointer to its table of functions. The places are fixed by the JNI specification.
type Env = *mut *const [*const c_void; 235];
type Object = *mut c_void;
macro_rules! java { ($env:expr, $place:expr, fn($($t:ty),*) -> $r:ty, $($v:expr),*) => { std::mem::transmute::<*const c_void, extern "C" fn(Env $(, $t)*) -> $r>((**$env)[$place])($env $(, $v)*) }; }
const EXCEPTION_CLEAR: usize = 17; const GET_OBJECT_CLASS: usize = 31; const GET_METHOD_ID: usize = 33; const CALL_INT_METHOD_A: usize = 51; const NEW_STRING: usize = 167; const GET_STRING: usize = 169; const RELEASE_STRING: usize = 170; const EXCEPTION_CHECK: usize = 228; const GET_DIRECT_BUFFER_ADDRESS: usize = 230; const GET_DIRECT_BUFFER_CAPACITY: usize = 231;

/// what the players do, as Stage.send hands it over: kind, player, value
static EVENTS: Mutex<Vec<(i32, i32, i32)>> = Mutex::new(vec![]);
/// 0 before the game shows anything, 1 the menus, 2 a match, 3 a page during one: pause, intermission, replay
static STATE: AtomicU32 = AtomicU32::new(0);
/// not 0 while a page lies over the match
const PAGE: u32 = 0x8004_d728;
/// pictures per second ×10, height drawn at
static SPEED: [AtomicU32; 3] = [AtomicU32::new(0), AtomicU32::new(0), AtomicU32::new(0)];
/// 1 how fine: 0 by itself, else the height, 2 loudness in percent, 3 the whole breadth of the screen
static LOOK: [AtomicI32; 4] = [AtomicI32::new(0), AtomicI32::new(0), AtomicI32::new(100), AtomicI32::new(1)];

struct Java { env: Env, game: Object, begin: *mut c_void, end: *mut c_void, stopped: *mut c_void, shake: *mut c_void }
static mut JAVA: Option<Java> = None;
unsafe fn ask(j: &Java, m: *mut c_void, v: &[u64]) -> i32 { let r = java!(j.env, CALL_INT_METHOD_A, fn(Object, *mut c_void, *const u64) -> i32, j.game, m, v.as_ptr()); if java!(j.env, EXCEPTION_CHECK, fn() -> u8,) != 0 { java!(j.env, EXCEPTION_CLEAR, fn() -> (),); return 0 } r }
/// the game cannot go on; the app shows why
fn stopped(t: &str) { unsafe { let t: String = t.chars().filter(|c| c.is_ascii()).take(3000).collect(); if let Some(j) = (*(&raw const JAVA)).as_ref() { let c = CString::new(t).unwrap_or_default(); let s = java!(j.env, NEW_STRING, fn(*const c_char) -> Object, c.as_ptr()); ask(j, j.stopped, &[s as u64]); } } }

/// Buttons: every change stays for at least four beats, however short the touch, for the game looks only at every second one.
struct Hands { line: [[VecDeque<i32>; 17]; 4], since: [[u64; 17]; 4], at: [[i32; 17]; 4] }
impl Hands {
    fn new() -> Hands { Hands { line: std::array::from_fn(|_| std::array::from_fn(|_| VecDeque::new())), since: [[0; 17]; 4], at: [[0; 17]; 4] } }
    fn beat(&mut self, s: &mut sys::Sys) {
        for (k, p, v) in std::mem::take(&mut *EVENTS.lock().unwrap()) { let p = p as usize & 3; match k {
            // all buttons of one player as they are now
            0 => for b in 0..16 { let n = v >> b & 1; if *self.line[p][b].back().unwrap_or(&self.at[p][b]) != n && self.line[p][b].len() < 4 { self.line[p][b].push_back(n) } },
            // the stick: x in the upper half, y in the lower
            1 => { let l = &mut self.line[p][16]; if l.len() > 2 { l.pop_back(); } l.push_back(v) }
            2 => { s.pad[p].on = v != 0; if v == 0 { s.pad[p].b = 0; s.pad[p].x = 0; s.pad[p].y = 0; for b in 0..17 { self.line[p][b].clear(); self.at[p][b] = 0 } } }
            _ => {} } }
        for p in 0..4 { let mut m = 0u16; for b in 0..17 { if !self.line[p][b].is_empty() && s.frame >= self.since[p][b] { self.at[p][b] = self.line[p][b].pop_front().unwrap(); self.since[p][b] = s.frame + 4 } if b < 16 { m |= (self.at[p][b] as u16) << b } }
            let d = &mut s.pad[p]; if d.on { d.b = m; let v = self.at[p][16]; d.x = (v >> 16) as i8; d.y = v as i8 } }
    }
}

/// How finely to draw: as finely as the screen shows it. Only a tablet that cannot keep up with sixty pictures a second
/// for a good while gets a little less, and tries the full size again later.
struct Fine { height: i32, slow: f32, quick: f32, wait: f32, back: f32 }
const STEPS: [i32; 8] = [720, 800, 900, 1000, 1080, 1200, 1320, 1440];
impl Fine {
    fn next(&mut self, most: i32, dt: f32, spare: bool) -> i32 {
        let want = LOOK[1].load(Relaxed); if want > 0 { self.height = want.clamp(240, 2160); return self.height }
        if dt > 0.3 { return self.height } self.wait -= dt; if self.wait > 0. { return self.height }
        if self.height == 0 { self.height = most; self.wait = 4.; return most }
        // a beat missed weighs as much as two seconds without one
        if dt > 1. / 45. { self.slow += 1. } else { self.slow = (self.slow - dt * 0.5).max(0.) } self.quick = if spare && dt < 1. / 50. { self.quick + dt } else { self.quick.min(0.) };
        let below = STEPS.iter().rev().find(|&&h| h < self.height).copied(); let above = STEPS.iter().find(|&&h| h > self.height).map_or(most, |h| *h.min(&most));
        if self.slow > 12. && below.is_some() { self.height = below.unwrap(); self.slow = 0.; self.back *= 2.; self.quick = -self.back; self.wait = 2. } else if self.quick > 5. && above > self.height { self.height = above; self.quick = 0.; self.slow = 0.; self.wait = 2. }
        self.height
    }
}

/// What the game plays, on its way to the loudspeaker, which has a rate and a clock of its own.
struct Tube { q: VecDeque<[i16; 2]>, rate: u32, at: f64, on: bool, last: [f32; 2] }
static TUBE: Mutex<Tube> = Mutex::new(Tube { q: VecDeque::new(), rate: 22047, at: 0., on: false, last: [0.; 2] });
impl Tube {
    fn put(&mut self, v: &[[i16; 2]], rate: u32) { self.rate = rate.max(4000); self.q.extend(v); let most = self.rate as usize / 4; if self.q.len() > most { let n = self.q.len() - most / 2; self.q.drain(..n); } }
    fn take(&mut self, o: &mut [i16], rate: u32, loud: f32) {
        // about five beats lie ready; a little faster or slower keeps it so
        let aim = self.rate as f64 / 12.; if !self.on && self.q.len() as f64 >= aim { self.on = true; self.at = 0. }
        let bend = ((self.q.len() as f64 - aim) / aim * 0.01).clamp(-0.01, 0.01); let step = self.rate as f64 / rate as f64 * (1. + bend);
        for p in o.chunks_exact_mut(2) {
            if self.on && self.q.len() < 5 { self.on = false }
            if self.on { let t = self.at as f32; for k in 0..2 { let v = |i: usize| self.q[i][k] as f32; let (a, b, c, d) = (v(0), v(1), v(2), v(3)); self.last[k] = b + 0.5 * t * (c - a + t * (2. * a - 5. * b + 4. * c - d + t * (3. * (b - c) + d - a))) } self.at += step; while self.at >= 1. { self.at -= 1.; self.q.pop_front(); } }
            else { for k in 0..2 { self.last[k] *= 0.995 } }
            for k in 0..2 { p[k] = (self.last[k] * loud).clamp(-32768., 32767.) as i16 }
        }
    }
}

/// something a player did; may come from any thread
#[no_mangle] pub extern "C" fn Java_hockey_ninetynine_Stage_send(_env: Env, _class: Object, kind: i32, a: i32, b: i32) { let mut e = EVENTS.lock().unwrap(); if e.len() < 2000 { e.push((kind, a, b)) } }
#[no_mangle] pub extern "C" fn Java_hockey_ninetynine_Stage_state(_env: Env, _class: Object) -> i32 { STATE.load(Relaxed) as i32 }
#[no_mangle] pub extern "C" fn Java_hockey_ninetynine_Stage_speed(_env: Env, _class: Object, which: i32) -> i32 { SPEED[(which as usize).min(2)].load(Relaxed) as i32 }
#[no_mangle] pub extern "C" fn Java_hockey_ninetynine_Stage_look(_env: Env, _class: Object, which: i32, v: i32) { LOOK[(which as usize).min(3)].store(v, Relaxed) }
/// the next n stereo pairs of sound, 16 bit, into a direct buffer
#[no_mangle] pub unsafe extern "C" fn Java_hockey_ninetynine_Stage_mix(env: Env, _class: Object, buffer: Object, n: i32, rate: i32) {
    let p = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, buffer) as *mut i16; if p.is_null() { return } let o = std::slice::from_raw_parts_mut(p, n as usize * 2);
    TUBE.lock().unwrap().take(o, rate as u32, LOOK[2].load(Relaxed) as f32 / 100.)
}

/// whole or not at all: first beside it, then in its place
fn write(p: &Path, d: &[u8]) { let t = p.with_extension("new"); if std::fs::write(&t, d).is_ok() { let _ = std::fs::rename(&t, p); } }
fn save(dir: &Path) { let s = sys::sys(); s.saved = false; write(&dir.join("game.sav"), &s.sram); for (i, p) in s.paks.iter().enumerate() { if p.len() == 0x8000 { write(&dir.join(format!("pak{}.sav", i + 1)), p) } } }

/// `rom` the game's data in a direct buffer, `folder` for what the game saves, the window's size. Does not come back.
#[no_mangle] pub unsafe extern "C" fn Java_hockey_ninetynine_Stage_play(env: Env, game: Object, rom: Object, folder: Object) {
    let class = java!(env, GET_OBJECT_CLASS, fn(Object) -> Object, game); let method = |n: &std::ffi::CStr, s: &std::ffi::CStr| java!(env, GET_METHOD_ID, fn(Object, *const c_char, *const c_char) -> *mut c_void, class, n.as_ptr(), s.as_ptr());
    let j = Java { env, game, begin: method(c"begin", c"()I"), end: method(c"end", c"()I"), stopped: method(c"stopped", c"(Ljava/lang/String;)I"), shake: method(c"shake", c"(I)I") }; if j.begin.is_null() || j.end.is_null() || j.stopped.is_null() || j.shake.is_null() { return } JAVA = Some(j); let j = (*(&raw const JAVA)).as_ref().unwrap();
    let p = java!(env, GET_STRING, fn(Object, *mut u8) -> *const c_char, folder, std::ptr::null_mut()); let dir = std::path::PathBuf::from(std::ffi::CStr::from_ptr(p).to_string_lossy().to_string()); java!(env, RELEASE_STRING, fn(Object, *const c_char) -> (), folder, p);
    // everything the port has to say about itself goes into a small file
    let _ = std::fs::create_dir_all(&dir); #[cfg(not(feature = "desk"))] if let Ok(f) = File::create(dir.join("last.txt")) { use std::os::fd::AsRawFd; libc::dup2(f.as_raw_fd(), 2); } #[cfg(feature = "desk")] let _ = File::open(".");
    // a word from another thread than this one cannot reach Java; it waits here for the next round
    static WORD: Mutex<Option<String>> = Mutex::new(None); std::panic::set_hook(Box::new(|i| { eprintln!("{i}"); if std::thread::current().name().is_some_and(|n| n.starts_with("game") && n.len() > 4) { *WORD.lock().unwrap() = Some(format!("{i}")); loop { std::thread::park() } } stopped(&format!("{i}")) }));
    #[cfg(feature = "desk")] let mut gl = { let get = egl::start(); gl::Gl::new(glow::Context::from_loader_function(|n| get(n) as *const _)) };
    #[cfg(not(feature = "desk"))] let mut gl = { let h = libc::dlopen(c"libGLESv3.so".as_ptr(), libc::RTLD_NOW); if h.is_null() { stopped("This tablet has no OpenGL ES 3.") } gl::Gl::new(glow::Context::from_loader_function(|n| { let c = CString::new(n).unwrap(); libc::dlsym(h, c.as_ptr()) as *const _ })) };
    let ms = gl.samples(4); if ms < 0 { stopped("no picture") }
    let data = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, rom) as *const u8; let size = java!(env, GET_DIRECT_BUFFER_CAPACITY, fn(Object) -> i64, rom) as usize; let data = std::slice::from_raw_parts(data, size).to_vec();
    sys::boot(data); let s = sys::sys(); s.pad[0].on = true;
    if let Ok(d) = std::fs::read(dir.join("game.sav")) { if d.len() == s.sram.len() { s.sram = d } } for i in 0..4 { if let Ok(d) = std::fs::read(dir.join(format!("pak{}.sav", i + 1))) { if d.len() == 0x8000 { s.paks[i] = d } } }
    let g = Box::leak(Box::new(gfx::Gfx::default())) as *mut gfx::Gfx; s.gfx = Some(Box::new(move |s, t| (*g).run(s, t, Screen::fill(s)))); let q = Box::leak(Box::new(snd::Snd::default())) as *mut snd::Snd; s.snd = Some(Box::new(move |s, t| (*q).run(s, t)));
    let mut hands = Hands::new(); let mut fine = Fine { height: 0, slow: 0., quick: 0., wait: 0., back: 10. }; let mut screen = Screen::default(); let mut shown = 0; let mut last = Instant::now(); let mut owed = 0f32; let (mut n, mut since, mut seen, mut change, mut shaken, mut height) = (0u64, Instant::now(), 0u64, 0, 0, 720);
    loop {
        // has the chip finished the last picture already?
        let spare = gl.finished();
        // breadth above, height below; 0: no window just now
        let size = ask(j, j.begin, &[]) as u32; let (a, b) = ((size >> 16) as i32, (size & 0xffff) as i32); if let Some(t) = WORD.lock().unwrap().take() { stopped(&t) }
        // the game's clock: sixty beats a second, whatever the screen does
        let now = Instant::now(); let dt = now.duration_since(last).as_secs_f32(); last = now; owed += if (dt - 1. / 60.).abs() < 0.0025 { 1. / 60. } else { dt }; if owed > 0.1 { owed = 1. / 60. }
        #[cfg(feature = "desk")] { owed = 1. / 60. }
        let shape = if a > 0 && b > 0 { a as f32 / b as f32 } else { 4. / 3. };
        while owed > 1. / 60. - 0.001 { owed -= 1. / 60.; hands.beat(s); sys::beat(); TUBE.lock().unwrap().put(&s.sound, s.ai_rate); { let wide = if sys::half() == 2 && LOOK[3].load(Relaxed) != 0 { (shape * 0.75).clamp(1., 1.75) } else { 1. }; shown = screen.beat(s, &mut *g, &mut gl, height, ms, wide); { let p = s.pad[0]; SPEED[2].store((p.x as u8 as u32) << 24 | (p.y as u8 as u32) << 16 | p.b as u32, Relaxed) } STATE.store(match sys::half() as u32 { 2 if s.lw(PAGE) != 0 => 3, v => v }, Relaxed) }
            if s.saved { s.saved = false; change = s.frame } if change > 0 && s.frame > change + 60 { change = 0; save(&dir) } }
        let r = s.rumble.iter().enumerate().fold(0, |a, (i, v)| a | (*v as i32) << i); if r != shaken { shaken = r; ask(j, j.shake, &[r as u64]); }
        if a > 0 && b > 0 { let (w, h) = gl.size(shown).unwrap_or((4, 3)); let k = w as f32 / h as f32; let (w, h) = if a as f32 > b as f32 * k { ((b as f32 * k).round() as i32, b) } else { (a, (a as f32 / k).round() as i32) }; gl.show(shown, (a - w) / 2, (b - h) / 2, w, h, s.black);
            #[cfg(feature = "desk")] if std::env::var("SHOT").is_ok_and(|v| v.split(',').any(|v| v.parse() == Ok(s.frame))) { use glow::HasContext as _; let mut d = vec![0u8; (a * b * 4) as usize]; let c = gl.ctx(); c.bind_framebuffer(glow::FRAMEBUFFER, None); c.read_pixels(0, 0, a, b, glow::RGBA, glow::UNSIGNED_BYTE, glow::PixelPackData::Slice(Some(&mut d))); let l = a as usize * 4; let o: Vec<u8> = (0..b as usize).rev().flat_map(|y| d[y * l..][..l].to_vec()).collect(); egl::png(&format!("{}/{:06}.png", std::env::var("OUT").unwrap(), s.frame), a as u32, b as u32, &o) }
            gl.mark(); ask(j, j.end, &[]); }
        if since.elapsed().as_secs_f32() > 1. { n = screen.n - seen; seen = screen.n; SPEED[0].store((n as f32 * 10. / since.elapsed().as_secs_f32()) as u32, Relaxed); n = 0; since = Instant::now() }
        height = fine.next(b.clamp(480, 1440), dt.min(0.5), spare); SPEED[1].store(height as u32, Relaxed);
    }
}

#[cfg(test)] mod tests {
    use super::*;
    /// a clean tone goes in in uneven portions, as on a busy tablet, and must come out without gaps or clicks
    #[test] fn tone() {
        let mut t = Tube { q: VecDeque::new(), rate: 28805, at: 0., on: false, last: [0.; 2] }; let (mut n, mut out, mut due) = (0u32, vec![], 0f64); let mut r = 7u32;
        let mut late = 0; for beat in 0..1200 { r = r.wrapping_mul(1103515245).wrapping_add(12345); late += 1; if r >> 16 & 3 != 0 || late > 2 { for _ in 0..late { let v: Vec<_> = (0..480).map(|_| { n += 1; let s = ((n as f64 * 440. * std::f64::consts::TAU / 28805.).sin() * 10000.) as i16; [s, -s] }).collect(); t.put(&v, 28805) } late = 0 }
            due += 48000. / 60.; while due >= 256. { due -= 256.; let mut o = [0i16; 512]; t.take(&mut o, 48000, 1.); if beat > 30 { out.extend(o) } } }
        let l: Vec<f64> = out.chunks(2).map(|p| p[0] as f64).collect(); let step = l.windows(2).map(|w| (w[1] - w[0]).abs()).fold(0., f64::max); let quiet = l.chunks(480).map(|c| c.iter().fold(0f64, |a, v| a.max(v.abs()))).fold(1e9, f64::min);
        println!("largest step {step}, quietest moment {quiet}, waiting {}", t.q.len()); assert!(step < 700. && quiet > 9500.); assert!(out.chunks(2).all(|p| (p[0] as i32 + p[1] as i32).abs() < 3));
    }
    /// a touch shorter than a beat still presses the button long enough, and two of them stay two
    #[test] fn taps() {
        let mut h = Hands::new(); sys::boot(std::fs::read("../../rom/r.z64").unwrap()); let s = sys::sys(); s.pad[0].on = true; let send = |v| EVENTS.lock().unwrap().push((0, 0, v)); s.frame = 100; for v in [0x8000, 0, 0x8000, 0] { send(v) }
        let mut seen = vec![]; for _ in 0..24 { s.frame += 1; h.beat(s); seen.push(s.pad[0].b != 0) } let on = seen.iter().filter(|v| **v).count(); let edges = seen.windows(2).filter(|w| w[0] != w[1]).count(); println!("{seen:?}"); assert_eq!((on, edges), (8, 3));
    }
}
