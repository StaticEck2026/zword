//! The game for the browser: page.html calls these and shows what they leave in memory.
use sw_game::{Dof, Host, Input, Screen, Sound, Synth, TALL, WIDE};
#[link(wasm_import_module = "page")]
extern "C" {
    /// Goes back to the page until the next picture is due; gives the buttons held then.
    fn next() -> u32;
}
const ALL: usize = WIDE * TALL;
static mut PICTURE: Vec<u32> = Vec::new();
static mut COLOURS: [u32; ALL] = [0; ALL];
static mut DOF: Option<Dof> = None;
static mut SAMPLES: [f32; 4096] = [0.0; 4096];
static mut SYNTH: Option<Synth> = None;
struct Page;
impl Host for Page {
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input {
        let b = unsafe {
            std::mem::swap(&mut *std::ptr::addr_of_mut!(PICTURE), &mut screen.wide);
            if let Some(s) = &mut *std::ptr::addr_of_mut!(SYNTH) { for v in sound.orders.drain(..) { s.order(v) } }
            next()
        };
        let on = |i: u32| b >> i & 1 != 0;
        Input { up: on(0), down: on(1), left: on(2), right: on(3), b: on(4), a: on(5), start: on(6), select: on(7) }
    }
}
#[no_mangle]
pub extern "C" fn start(rate: f64) { unsafe { SYNTH = Some(Synth::new(rate)) } }
#[no_mangle]
pub extern "C" fn play() { sw_game::play(Box::new(Page)) }
/// The picture as the page wants it: red, green, blue, opaque. `soft`: what lies far behind is a very little softer.
#[no_mangle]
pub extern "C" fn picture(soft: bool) -> *const u32 {
    unsafe {
        let (dots, to) = (&*std::ptr::addr_of!(PICTURE), &mut *std::ptr::addr_of_mut!(COLOURS));
        (*std::ptr::addr_of_mut!(DOF)).get_or_insert_with(Dof::new).colours(dots, WIDE, to, 0, soft);
        to.as_ptr()
    }
}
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
pub extern "C" fn choice(x: i32, y: i32) -> u32 { sw_game::panel_at(x, y) }
/// One of the things to touch in red, green, blue and how solid; which is which stands in touch.rs. Its size is in `button_size`.
#[no_mangle]
pub extern "C" fn button(which: u32) -> *const u8 {
    unsafe {
        let (w, h, colours) = sw_game::button_colours(which);
        BUTTON_SIZE = w | h << 16;
        let o = &mut *std::ptr::addr_of_mut!(BUTTON);
        for (to, c) in o.iter_mut().zip(&colours) { *to = *c }
        o.as_ptr() as *const u8
    }
}
static mut BUTTON: [[u8; 4]; 168 * 172] = [[0; 4]; 168 * 172];
static mut BUTTON_SIZE: usize = 0;
#[no_mangle]
pub extern "C" fn button_size() -> usize { unsafe { BUTTON_SIZE } }
/// Room for the browser build to put the stack aside while the page shows a picture.
static mut ASIDE: [u32; 262144] = [0; 262144];
#[no_mangle]
pub extern "C" fn aside() -> *mut u32 {
    unsafe {
        let p = std::ptr::addr_of_mut!(ASIDE) as *mut u32;
        *p = p.add(2) as u32;
        *p.add(1) = p.add(262144) as u32;
        p
    }
}
