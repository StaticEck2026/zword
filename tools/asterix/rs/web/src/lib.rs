//! The game for the browser: page.html calls these and shows what they leave in memory.
use asterix_game::{Dof, Host, Input, Screen, Sound, Synth, MOST};
#[link(wasm_import_module = "page")]
extern "C" {
    /// Goes back to the page until the next picture is due; gives the buttons held then.
    fn next() -> u32;
}
static mut PICTURE: [u8; MOST] = [0; MOST];
static mut COLOURS: [u32; MOST] = [0; MOST];
static mut DOF: Option<Dof> = None;
static mut WIDTH: usize = 256;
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
/// The picture as the page wants it: red, green, blue, opaque. `soft`: what lies far behind is a very little softer.
#[no_mangle]
pub extern "C" fn picture(soft: bool) -> *const u32 {
    unsafe {
        let (dots, to) = (&*std::ptr::addr_of!(PICTURE), &mut *std::ptr::addr_of_mut!(COLOURS));
        let n = WIDTH * if WIDTH == 320 { 180 } else { 192 };
        (*std::ptr::addr_of_mut!(DOF)).get_or_insert_with(Dof::new).colours(&dots[..n], WIDTH, to, 0, soft);
        to.as_ptr()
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
/// What is at this dot of the board with the settings.
#[no_mangle]
pub extern "C" fn choice(x: i32, y: i32) -> u32 { asterix_game::panel_at(x, y) }
/// One of the things to touch in red, green, blue and how solid; which is which stands in plates.rs. Its size is in `button_size`.
#[no_mangle]
pub extern "C" fn button(which: u32) -> *const u8 {
    unsafe {
        let (w, h, colours) = asterix_game::button_colours(which);
        BUTTON_SIZE = w | h << 16;
        let o = &mut *std::ptr::addr_of_mut!(BUTTON);
        for (to, c) in o.iter_mut().zip(&colours) { *to = *c }
        o.as_ptr() as *const u8
    }
}
static mut BUTTON: [[u8; 4]; 168 * 134] = [[0; 4]; 168 * 134];
static mut BUTTON_SIZE: usize = 0;
#[no_mangle]
pub extern "C" fn button_size() -> usize { unsafe { BUTTON_SIZE } }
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
