//! The game for Android: Game.java starts `play` on a thread of its own. The library is complete in itself,
//! it does not even use the system's C library, so it can be built without Google's NDK.
#![no_std]
extern crate alloc;
extern crate rink_copy;
mod memory;
use alloc::{boxed::Box, vec, vec::Vec};
use core::ffi::{c_char, c_void};
use game::{look::Look, Host, M};
static CARTRIDGE: &[u8] = include_bytes!("../../../rom.bin");
static RINK: &[u8] = include_bytes!("../../../rink.dat");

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
const WIDE: usize = 256;
const TALL: usize = 224;
/// What both sides tell each other, one number each.
const ACROSS: usize = 0; // how many dots of the screen a line of the picture covers
const NEW: usize = 1;    // the new rink, not the old one
const SAVED: usize = 2;  // goes up whenever the cartridge's memory has changed
const PADS: usize = 3;   // the buttons of the first pad, and above them those of the second
const NEXT: usize = 4;   // how many samples the next picture should bring
const MOST: usize = 4096;

struct Device { env: Env, game: Object, show: *mut c_void, dots: *mut u32, samples: *mut i16, room: usize, rate: f64, wish: *mut i32, save: *mut u8, blue: bool, look: Look, small: Vec<u32>, cols: Vec<(u16, u16)>, across: usize, pads: [u8; 2], wanted: usize, sound: Vec<i16>, wait: u32 }
impl Device {
    /// Draws the picture wide enough for the screen: every dot equally wide, only the edge between two may be shared.
    fn stretch(&mut self, wide: usize) {
        let across = (unsafe { self.wish.add(ACROSS).read_volatile() } as usize).clamp(WIDE, MOST);
        if across * 1024 + wide != self.across {
            self.across = across * 1024 + wide; self.cols.clear();
            for x in 0..across { let (a, b) = (x * wide * 256 / across, (x + 1) * wide * 256 / across); let i = a >> 8; let cut = (i + 1) << 8; // the share of the next dot
                self.cols.push((i as u16, if b > cut { ((b - cut) * 256 / (b - a).max(1)) as u16 } else { 0 })) }
        }
        let out = unsafe { core::slice::from_raw_parts_mut(self.dots, across * TALL) };
        for y in 0..TALL {
            let from = &self.small[y * wide..y * wide + wide]; let to = &mut out[y * across..y * across + across];
            for (o, &(i, k)) in to.iter_mut().zip(&self.cols) {
                let mut c = from[i as usize];
                if k > 0 && (i as usize) + 1 < wide { let (d, k) = (from[i as usize + 1], k as u32); let odd = (c & 0xff00ff) * (256 - k) + (d & 0xff00ff) * k; let even = (c >> 8 & 0xff) * (256 - k) + (d >> 8 & 0xff) * k; c = odd >> 8 & 0xff00ff | even & 0xff00; }
                *o = 0xff000000 | if self.blue { c } else { (c & 255) << 16 | c & 0xff00 | c >> 16 & 255 };
            }
        }
        unsafe { self.wish.add(ACROSS + 5).write_volatile(across as i32) }
    }
}
impl Host for Device {
    fn pads(&mut self) -> [u8; 2] { self.pads }
    fn show(&mut self, m: &mut M) {
        self.look.on = unsafe { self.wish.add(NEW).read_volatile() } != 0;
        self.look.step(m);
        let wide = self.look.draw(m, &mut self.small);
        self.stretch(wide);
        let n = self.wanted.min(self.room);
        self.sound.clear(); self.sound.resize(n * 2, 0);
        m.hear(self.rate, &mut self.sound);
        unsafe {
            for (i, v) in self.sound.iter().enumerate() { *self.samples.add(i) = *v }
            // what the cartridge remembers: handed over a moment after it has changed
            let kept = core::slice::from_raw_parts_mut(self.save, m.save.len());
            if self.wait > 0 { self.wait -= 1; } else if kept != &m.save[..] { kept.copy_from_slice(&m.save); let p = self.wish.add(SAVED); p.write_volatile(p.read_volatile() + 1); self.wait = 60; }
            let values = [n as u64];
            java!(self.env, CALL_INT_METHOD_A, fn(Object, *mut c_void, *const u64) -> i32, self.game, self.show, values.as_ptr());
            // if something went wrong on the Java side, this one picture is lost, not the game
            if java!(self.env, EXCEPTION_CHECK, fn() -> u8,) != 0 { java!(self.env, EXCEPTION_CLEAR, fn() -> (),); }
            let b = self.wish.add(PADS).read_volatile(); self.pads = [b as u8, (b >> 8) as u8];
            self.wanted = self.wish.add(NEXT).read_volatile() as usize;
        }
    }
}

/// `dots`: room for 4096 x 224 pixels; `samples`: 16 bit samples, left and right in turn; `wish`: 8 numbers; `save`: 8192 bytes; all direct buffers.
#[no_mangle]
pub unsafe extern "C" fn Java_rink_ice_Game_play(env: Env, game: Object, dots: Object, samples: Object, wish: Object, save: Object, room: i32, rate: i32, blue_first: u8) {
    let class = java!(env, GET_OBJECT_CLASS, fn(Object) -> Object, game);
    let show = java!(env, GET_METHOD_ID, fn(Object, *const c_char, *const c_char) -> *mut c_void, class, c"show".as_ptr(), c"(I)I".as_ptr());
    let at = |o: Object| unsafe { java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, o) };
    let (dots, samples, wish, save) = (at(dots) as *mut u32, at(samples) as *mut i16, at(wish) as *mut i32, at(save) as *mut u8);
    if show.is_null() || dots.is_null() || samples.is_null() || wish.is_null() || save.is_null() { return }
    let mut m = Box::new(M::new(CARTRIDGE.to_vec()));
    m.save.copy_from_slice(core::slice::from_raw_parts(save, 8192));
    m.seed = wish.add(6).read_volatile() as u32 | 1;
    m.host = Some(Box::new(Device { env, game, show, dots, samples, room: room as usize, rate: rate as f64, wish, save, blue: blue_first != 0, look: Look::new(RINK), small: vec![0; 320 * TALL], cols: Vec::new(), across: 0, pads: [0; 2], wanted: rate as usize / 60, sound: Vec::new(), wait: 0 }));
    m.run();
}
