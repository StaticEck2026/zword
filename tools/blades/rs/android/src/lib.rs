//! The game for Android: Game.java starts `play` on a thread of its own. The library is complete in itself,
//! it does not even use the system's C library, so it can be built without Google's NDK.
#![no_std]
extern crate alloc;
extern crate blades_copy;
mod memory;
use alloc::boxed::Box;
use blades_look::{layers::{ACROSS, BAR}, play, view::{Moment, View}, Figure, Host, Input, Screen, Sound, Synth};
use core::ffi::{c_char, c_void};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! { loop { core::hint::spin_loop() } }
/// Nothing is ever unwound here, but the ready-made core library mentions it.
#[no_mangle]
extern "C" fn rust_eh_personality() {}
#[no_mangle]
extern "C" fn _Unwind_Resume() -> ! { loop { core::hint::spin_loop() } }

/// A Java environment starts with a pointer to its table of functions. The places are fixed by the JNI specification.
type Env = *mut *const [*const c_void; 235];
type Object = *mut c_void;
const EXCEPTION_CLEAR: usize = 17;
const GET_OBJECT_CLASS: usize = 31;
const GET_METHOD_ID: usize = 33;
const CALL_INT_METHOD_A: usize = 51;
const EXCEPTION_CHECK: usize = 228;
const GET_DIRECT_BUFFER_ADDRESS: usize = 230;
macro_rules! java {
    ($env:expr, $place:expr, fn($($t:ty),*) -> $r:ty, $($v:expr),*) => {
        core::mem::transmute::<*const c_void, extern "C" fn(Env $(, $t)*) -> $r>((**$env)[$place])($env $(, $v)*)
    };
}
/// What both sides tell each other, one number each.
const WIDE: usize = 0;  // how many dots wide and
const HIGH: usize = 1;  // high the picture should be
const DRAWN: usize = 2; // the size it has: width, and above it the height
const PADS: usize = 3;  // the buttons of the first pad, and above them those of the second
const NEXT: usize = 4;  // how many samples the next picture should bring

struct Device { env: Env, game: Object, show: *mut c_void, dots: *mut u32, samples: *mut i16, room: usize, wish: *mut i32, list: *mut i32, blue: bool, view: View, synth: Synth, wanted: usize, choosing: bool }
impl Host for Device {
    fn look(&mut self, ram: &mut [u8; 0x800]) { self.choosing = matches!(ram[0x18], 1 | 3) }
    fn figures(&mut self, placed: &[Figure], ram: &[u8; 0x800], screen: &Screen) {
        unsafe { self.view.wide = self.wish.add(WIDE).read_volatile().clamp(256, 640); self.view.high = self.wish.add(HIGH).read_volatile().clamp(240, 280); }
        self.view.show(&Moment { ram, screen, placed });
    }
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> [Input; 2] {
        if screen.old.is_none() { screen.keep_old() }
        for v in sound.orders.drain(..) { self.synth.order(v) }
        if let Some((v, clocks)) = sound.voice.take() { self.synth.speak(v, clocks) }
        let n = self.wanted.min(self.room);
        let b = unsafe {
            let blue = self.blue;
            let give = |at: usize, p: &[u32]| {
                let out = core::slice::from_raw_parts_mut(self.dots.add(at), p.len());
                if blue { out.copy_from_slice(p) } else { for (o, &c) in out.iter_mut().zip(p) { *o = c & 0xff00_ff00 | (c & 255) << 16 | c >> 16 & 255 } }
            };
            let p = &self.view.picture; let l = &self.view.parts;
            self.list.write_volatile(l.on as i32);
            if l.on {
                // the parts one after the other, and where they belong: in 1024ths of a dot
                let used = l.used().max(1); let n = l.sprites.len().min(120); let f = |v: f32| (v * 1024.0) as i32;
                let mut at = 0; for q in [&l.ground[..], &l.front[..], &l.bar[..], &l.sheet[..(used * ACROSS) as usize]] { give(at, q); at += q.len() }
                for (i, v) in [l.w, l.h, l.x, l.y, f(l.from.0), f(l.from.1), f(l.to.0), f(l.to.1), BAR, used, n as i32].into_iter().enumerate() { self.list.add(1 + i).write_volatile(v) }
                for (i, s) in l.sprites[..n].iter().enumerate() { for (k, v) in [s.ax, s.ay, s.w, s.h, f(s.x0), f(s.y0), f(s.x1), f(s.y1)].into_iter().enumerate() { self.list.add(16 + i * 8 + k).write_volatile(v) } }
                self.wish.add(DRAWN).write_volatile(self.view.wide | self.view.high << 16);
            } else if !p.is_empty() {
                give(0, p);
                self.wish.add(DRAWN).write_volatile(self.view.wide | (p.len() as i32 / self.view.wide) << 16);
            }
            for i in 0..n { *self.samples.add(i) = (self.synth.sample() * 32000.0) as i16 }
            let values = [n as u64];
            java!(self.env, CALL_INT_METHOD_A, fn(Object, *mut c_void, *const u64) -> i32, self.game, self.show, values.as_ptr());
            // if something went wrong on the Java side, this one picture is lost, not the game
            if java!(self.env, EXCEPTION_CHECK, fn() -> u8,) != 0 { java!(self.env, EXCEPTION_CLEAR, fn() -> (),); }
            self.wanted = self.wish.add(NEXT).read_volatile() as usize;
            self.wish.add(PADS).read_volatile() as u32
        };
        let pad = |b: u32, first: bool, aim: u32| {
            let on = |i: u32| b >> i & 1 != 0;
            // the title is worked with SELECT; up and down do the same there
            Input { up: on(0), down: on(1), left: on(2), right: on(3), b: on(4), a: on(5), start: on(6), select: on(7) || first && self.choosing && (on(0) || on(1)), aim: aim as u8 }
        };
        [pad(b, true, b >> 16 & 255), pad(b >> 8, false, b >> 24)]
    }
}

/// `dots`: room for all parts of a picture; `list`: 1024 numbers, where they belong; `samples`: 16 bit samples; `wish`: 8 numbers; all direct buffers.
#[no_mangle]
pub unsafe extern "C" fn Java_blades_steel_Game_play(env: Env, game: Object, dots: Object, samples: Object, wish: Object, list: Object, room: i32, rate: i32, blue_first: u8) {
    let class = java!(env, GET_OBJECT_CLASS, fn(Object) -> Object, game);
    let show = java!(env, GET_METHOD_ID, fn(Object, *const c_char, *const c_char) -> *mut c_void, class, c"show".as_ptr(), c"(I)I".as_ptr());
    let at = |o: Object| unsafe { java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, o) };
    let (dots, samples, wish) = (at(dots) as *mut u32, at(samples) as *mut i16, at(wish) as *mut i32);
    let list = at(list) as *mut i32; let mut view = View::new(); view.whole = false;
    if list.is_null() || show.is_null() || dots.is_null() || samples.is_null() || wish.is_null() { return }
    play(Box::new(Device { env, game, show, dots, samples, room: room as usize, wish, list, blue: blue_first != 0, view, synth: Synth::new(rate as f64), wanted: rate as usize / 60, choosing: false }))
}
