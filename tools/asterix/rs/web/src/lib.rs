//! The game for the browser: page.html calls these and shows what they leave in memory.
use asterix_game::{Dof, Host, Input, Screen, Sound, Synth, MOST};
#[link(wasm_import_module = "page")]
extern "C" {
    /// Goes back to the page until the next picture is due; gives the buttons held then.
    fn next() -> u32;
}
static mut PICTURE: [u8; MOST] = [0; MOST];
static mut WIDTH: usize = 256;
static mut BACK: [u32; MOST] = [0; MOST];
static mut DOF: Option<Dof> = None;
static mut SAMPLES: [f32; 4096] = [0.0; 4096];
static mut SYNTH: Option<Synth> = None;
static mut LUCK: u32 = 1;
struct Page;
impl Host for Page {
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        let b = unsafe {
            WIDTH = screen.paint_deep(&mut *std::ptr::addr_of_mut!(PICTURE)).0;
            if let Some(s) = &mut *std::ptr::addr_of_mut!(SYNTH) { for v in sound.orders.drain(..) { s.order(v) } }
            next()
        };
        let on = |i: u32| b >> i & 1 != 0;
        Input { up: on(0), down: on(1), left: on(2), right: on(3), one: on(4), two: on(5), pause: on(6), restart: on(7) }
    }
    fn dice(&mut self) -> u8 {
        unsafe {
            LUCK ^= LUCK << 13;
            LUCK ^= LUCK >> 17;
            LUCK ^= LUCK << 5;
            (LUCK >> 8) as u8 & 0x7f
        }
    }
}
#[no_mangle]
pub extern "C" fn start(rate: f64, luck: u32) { unsafe { SYNTH = Some(Synth::new(rate)); LUCK = luck | 1 } }
#[no_mangle]
pub extern "C" fn play() { asterix_game::play(Box::new(Page)) }
#[no_mangle]
pub extern "C" fn picture() -> *const u8 { std::ptr::addr_of!(PICTURE) as *const u8 }
/// The soft picture behind the last one (red, green, blue, opaque), or 0 if nothing in it is far away.
/// It belongs where the dots of `picture` are above 63.
#[no_mangle]
pub extern "C" fn back() -> *const u32 {
    unsafe {
        let n = if WIDTH == 320 { 320 * 180 } else { 256 * 192 };
        let f = (*std::ptr::addr_of_mut!(DOF)).get_or_insert_with(Dof::new);
        let b = &mut *std::ptr::addr_of_mut!(BACK);
        if f.blur(&(&*std::ptr::addr_of!(PICTURE))[..n], WIDTH, &mut b[..n], 0) { b.as_ptr() } else { std::ptr::null() }
    }
}
/// 320 (by 180) in the first level, else 256 (by 192)
#[no_mangle]
pub extern "C" fn width() -> usize { unsafe { WIDTH } }
/// Makes the next n samples (at most 4096).
#[no_mangle]
pub extern "C" fn samples(n: usize) -> *const f32 {
    unsafe {
        let o = &mut *std::ptr::addr_of_mut!(SAMPLES);
        if let Some(s) = &mut *std::ptr::addr_of_mut!(SYNTH) { for x in o.iter_mut().take(n) { *x = s.sample() } }
        o.as_ptr()
    }
}
/// Room for the browser build to put the stack aside while the page shows a picture.
static mut ASIDE: [u32; 65536] = [0; 65536];
#[no_mangle]
pub extern "C" fn aside() -> *mut u32 {
    unsafe {
        let p = std::ptr::addr_of_mut!(ASIDE) as *mut u32;
        *p = p.add(2) as u32;
        *p.add(1) = p.add(65536) as u32;
        p
    }
}
