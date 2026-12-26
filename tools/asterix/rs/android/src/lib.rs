//! The game for Android: Game.java starts `play` on a thread of its own. The library is complete in itself,
//! it does not even use the system's C library, so it can be built without Google's NDK.
#![no_std]
extern crate alloc;
extern crate asterix_copy;
mod memory;
use alloc::boxed::Box;
use asterix_game::{Host, Input, Screen, Sound, Synth, MOST};
use core::ffi::{c_char, c_void};

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! { loop { core::hint::spin_loop() } }

/// Nothing is ever unwound here, but the ready-made core library mentions it.
#[no_mangle]
extern "C" fn rust_eh_personality() {}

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

struct Device { env: Env, game: Object, show: *mut c_void, dots: *mut u32, samples: *mut i16, room: usize, synth: Synth, wanted: usize, luck: u32, red: u32, view: [u8; MOST] }
impl Host for Device {
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        let (w, h) = screen.paint(&mut self.view);
        for v in sound.orders.drain(..) { self.synth.order(v) }
        let n = self.wanted.min(self.room);
        let answer = unsafe {
            for (i, &c) in self.view[..w * h].iter().enumerate() {
                let part = |shift: u32| (c as u32 >> shift & 3) * 85;
                // a Bitmap in memory: red, green, blue, opaque; or with red and blue the other way round
                *self.dots.add(i) = part(0) << self.red | part(2) << 8 | part(4) << (16 - self.red) | 0xff00_0000;
            }
            for i in 0..n { *self.samples.add(i) = (self.synth.sample() * 32000.0) as i16 }
            // the number of samples, and above it whether this is one of the wide pictures
            let values = [n as u64 | if w == 320 { 1 << 16 } else { 0 }];
            let answer = java!(self.env, CALL_INT_METHOD_A, fn(Object, *mut c_void, *const u64) -> i32, self.game, self.show, values.as_ptr()) as u32;
            // if something went wrong on the Java side, this one picture is lost, not the game
            if java!(self.env, EXCEPTION_CHECK, fn() -> u8,) != 0 { java!(self.env, EXCEPTION_CLEAR, fn() -> (),); (self.wanted as u32) << 16 } else { answer }
        };
        // Game.java gives the buttons, and above them how many samples the next picture needs
        self.wanted = (answer >> 16) as usize;
        let on = |i: u32| answer >> i & 1 != 0;
        Input { up: on(0), down: on(1), left: on(2), right: on(3), one: on(4), two: on(5), pause: on(6), restart: on(7) }
    }
    fn dice(&mut self) -> u8 {
        self.luck ^= self.luck << 13;
        self.luck ^= self.luck >> 17;
        self.luck ^= self.luck << 5;
        (self.luck >> 8) as u8 & 0x7f
    }
}

/// The picture of a button, one number for each dot as Java writes colours; answers width and, above it, height.
/// Only one thread may use this library's memory, so Game.java asks for these before the game begins.
#[no_mangle]
pub unsafe extern "C" fn Java_asterix_game_Game_button(env: Env, _class: Object, which: i32, dots: Object) -> i32 {
    let dots = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, dots) as *mut u32;
    if dots.is_null() { return 0 }
    let (w, h, colours) = asterix_game::button_colours(which as u32);
    for (i, c) in colours.iter().enumerate() { *dots.add(i) = (c[3] as u32) << 24 | (c[0] as u32) << 16 | (c[1] as u32) << 8 | c[2] as u32 }
    (w | h << 16) as i32
}

/// What is at this dot of the board with the settings. Needs no memory, so it may be asked at any time.
#[no_mangle]
pub extern "C" fn Java_asterix_game_Game_choice(_env: Env, _class: Object, x: i32, y: i32) -> i32 { asterix_game::panel_at(x, y) as i32 }

/// `dots`: room for 320 x 192 pixels; `samples`: 16 bit samples; both direct buffers.
#[no_mangle]
pub unsafe extern "C" fn Java_asterix_game_Game_play(env: Env, game: Object, dots: Object, samples: Object, room: i32, rate: i32, luck: i32, blue_first: u8) {
    let class = java!(env, GET_OBJECT_CLASS, fn(Object) -> Object, game);
    let show = java!(env, GET_METHOD_ID, fn(Object, *const c_char, *const c_char) -> *mut c_void, class, c"show".as_ptr(), c"(I)I".as_ptr());
    let dots = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, dots) as *mut u32;
    let samples = java!(env, GET_DIRECT_BUFFER_ADDRESS, fn(Object) -> *mut c_void, samples) as *mut i16;
    if show.is_null() || dots.is_null() || samples.is_null() { return }
    asterix_game::play(Box::new(Device {
        env, game, show, dots, samples, room: room as usize, synth: Synth::new(rate as f64), wanted: rate as usize / 50, luck: luck as u32 | 1, red: if blue_first != 0 { 16 } else { 0 }, view: [0; MOST],
    }))
}
