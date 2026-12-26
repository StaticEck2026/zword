//! Puts the Rust routines beside the original for comparison (used by libcmpr.so only, not part of the game).
use asterix_game::inside::*;
use asterix_game::{Game, Host, Input, Screen, Sound};
include!("list.rs");
extern "C-unwind" {
    static mut r_bc: u16; static mut r_de: u16; static mut r_hl: u16; static mut r_ix: u16; static mut r_iy: u16;
    static mut s_bc: u16; static mut s_de: u16; static mut s_hl: u16; static mut vaddr: u16;
    static mut a: u8; static mut zf: u8; static mut cf: u8; static mut sf: u8; static mut pf: u8; static mut s_a: u8; static mut s_f: [u8; 3];
    static mut skip_caller: i32; static mut ram: [u8; 0x2000]; static mut bank_now: u8; static mut vram: [u8; 0x4000];
    static mut cram: [u8; 32]; static mut vreg: [u8; 16]; static mut vcode: u8; static mut pad1: u8; static mut pad2: u8;
    static mut on_sound: extern "C-unwind" fn(u8); static mut on_wait: extern "C-unwind" fn(); static mut dice: extern "C-unwind" fn() -> u8;
    fn unknown_address(place: u32);
    static mut rpause: i32; static mut rboot: i32; static mut grom: [u8; 0x80000]; static mut orig: [u8; 0x80000];
}
static mut PATCHED: [u8; 0x80000] = [0; 0x80000];
static mut G: Option<Box<Game>> = None;
struct H;
#[allow(static_mut_refs)]
unsafe fn g() -> &'static mut Game {
    if G.is_none() { PATCHED = *DATA; G = Some(Box::new(Game::new(Box::new(H)))); let g = G.as_mut().unwrap(); g.data = &PATCHED; g.fixes = std::env::var("FIXES").is_ok(); g.screen.all_figures = g.fixes }
    // the test starts rooms at any place by changing the table of starting places
    // made-up values can point anywhere, also at the program itself, which is not in the data file
    if std::env::var("FZ").is_ok() { PATCHED = grom; return G.as_mut().unwrap() }
    for i in 0x2c570..0x2c8c0 { PATCHED[i] = if grom[i] != orig[i] { grom[i] } else { DATA[i] } }
    G.as_mut().unwrap()
}
unsafe fn input() -> Input {
    let p = !pad1;
    let i = Input { up: p & 1 != 0, down: p & 2 != 0, left: p & 4 != 0, right: p & 8 != 0, one: p & 16 != 0, two: p & 32 != 0, pause: rpause != 0, restart: pad2 & 16 == 0 };
    rpause = 0;
    i
}
impl Host for H {
    fn show(&mut self, _: &mut Screen, _: &mut Sound) -> Input {
        unsafe { store(g()); on_wait(); input() }
    }
    fn dice(&mut self) -> u8 { unsafe { dice() } }
    fn lost(&mut self, place: u32) { unsafe { unknown_address(place) } }
}
unsafe fn load(g: &mut Game) {
    g.bc = r_bc; g.de = r_de; g.hl = r_hl; g.ix = r_ix; g.iy = r_iy; g.other = [s_bc, s_de, s_hl];
    g.a = a; g.zero = zf != 0; g.carry = cf != 0; g.minus = sf != 0; g.overflow = pf != 0; g.other_result = (s_a, s_f[0] != 0, s_f[1] != 0, s_f[2] != 0);
    g.stop_callers = 0; g.saved.clear(); g.memory = ram; g.bank = bank_now; g.screen.memory = vram; g.screen.colours = cram; g.screen.settings = vreg;
    g.screen.go_to(vaddr as u8, if vcode == 3 { 0xc0 } else { 0x40 } | (vaddr >> 8) as u8 & 63);
    g.sound.orders.clear(); g.input = input();
}
unsafe fn store(g: &mut Game) {
    r_bc = g.bc; r_de = g.de; r_hl = g.hl; r_ix = g.ix; r_iy = g.iy; [s_bc, s_de, s_hl] = g.other;
    a = g.a; zf = g.zero as u8; cf = g.carry as u8; sf = g.minus as u8; pf = g.overflow as u8;
    skip_caller = g.stop_callers as i32; ram = g.memory; bank_now = g.bank; vram = g.screen.memory; cram = g.screen.colours; vreg = g.screen.settings;
    for v in g.sound.orders.drain(..) { on_sound(v) }
}
#[no_mangle]
pub unsafe extern "C-unwind" fn rs_call(f: i32) { let g = g(); load(g); LIST[f as usize](g); store(g) }
#[no_mangle]
pub unsafe extern "C" fn rs_left() -> i32 { g().saved.len() as i32 }
#[no_mangle]
pub unsafe extern "C-unwind" fn rs_main() { let g = g(); load(g); if rboot != 0 { reset(g) } else { main_loop(g) } }
#[no_mangle]
pub static mut draw_all: i32 = 0;
#[no_mangle]
pub unsafe extern "C" fn rs_draw(out: *mut u8) {
    let mut s = Screen::new();
    s.memory = vram; s.colours = cram; s.settings = vreg; s.start_picture();
    if s.has_bar() { s.below_bar(ram[0x18]) }
    s.all_figures = draw_all != 0;
    s.draw(&mut *(out as *mut [u8; 256 * 192]));
}
static mut SYNTH: Option<asterix_game::Synth> = None;
#[no_mangle]
pub unsafe extern "C" fn rs_synth(v: i32, n: i32, out: *mut f32, rate: f64) {
    #[allow(static_mut_refs)]
    let s = SYNTH.get_or_insert_with(|| asterix_game::Synth::new(rate));
    if v >= 0 { s.order(v as u8) }
    for i in 0..n { *out.add(i as usize) = s.sample() }
}
