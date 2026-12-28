//! How the skaters move: they push the way they face, turn in curves, glide a long way and brake with the skates across.
//! The pace of the game stays: full speed is the old one, with and without the puck.
use crate::state::Game;
use libm::{cosf, sinf, sqrtf};
/// Facing in eighths of a turn, clockwise from the right, and the speed in dots for each picture.
#[derive(Clone, Copy, Default)]
pub struct Skate { pub way: f32, pub x: f32, pub y: f32, wrote: [u8; 5], pressed: bool, rest: u8, brake: f32, pub burst: u8 }
const EIGHTH: f32 = core::f32::consts::FRAC_PI_4;
const WANT: [i8; 16] = [-1, 0, 4, -1, 2, 1, 3, -1, 6, 7, 5, -1, -1, -1, -1, -1];
/// the shorter way round, in eighths
pub fn round(mut d: f32) -> f32 { while d > 4.0 { d -= 8.0 } while d < -4.0 { d += 8.0 } d }
fn fixed(v: f32) -> [u8; 2] { ((v * 256.0 + if v < 0.0 { -0.5 } else { 0.5 }) as i16).to_be_bytes() }
fn free(v: [u8; 2]) -> f32 { i16::from_be_bytes(v) as f32 / 256.0 }
impl Skate {
    fn read(&mut self, g: &Game, i: usize) {
        let r = &g.ram; let now = [r[0x3f6 + i], r[0x3e9 + i], r[0x410 + i], r[0x403 + i], r[0x38e + i]];
        // somebody else moved him: a check, a fall, a face-off
        if now[..4] != self.wrote[..4] { self.x = free([now[0], now[1]]); self.y = free([now[2], now[3]]) }
        if now[4] != self.wrote[4] { self.way = now[4] as f32 }
    }
    fn write(&mut self, g: &mut Game, i: usize) {
        let (x, y) = (fixed(self.x), fixed(self.y)); let w = (self.way + 0.5) as u8 & 7;
        self.wrote = [x[0], x[1], y[0], y[1], w];
        for (a, v) in [0x3f6, 0x3e9, 0x410, 0x403, 0x38e].iter().zip(self.wrote) { g.ram[a + i] = v }
    }
}
/// One picture of skating for one of the ten, before he is moved.
pub fn skate(g: &mut Game, i: usize) {
    let mut s = g.skate[i]; s.read(g, i);
    let keys = g.ram[0x42a + i]; let want = WANT[keys as usize & 15];
    let own = g.ram[0x1c] == 0 && (i & 1 == 0 || g.ram[0x1d] != 0) && g.ram[0x602 + (i & 1)] as usize == i;
    let (puck, busy) = (g.ram[0x437 + i] != 0, g.ram[0x49f + i] & 0x0f);
    let mut top: f32 = if puck { 541.0 / 256.0 } else { 672.0 / 256.0 };
    let v = sqrtf(s.x * s.x + s.y * s.y);
    // the second button without the puck: a few hard strides
    let b = keys & 0x40 != 0;
    if own && b && !s.pressed && !puck && busy == 0 && s.rest == 0 { s.burst = 16; s.rest = 70 }
    s.pressed = b; s.rest = s.rest.saturating_sub(1);
    let mut push = 0.128; if s.burst > 0 { s.burst -= 1; push = 0.2; top *= 1.25 }
    // the ice takes very little; who lies on it is stopped sooner
    let mut slow = 1.0 - 1.0 / 64.0; let mut stop = if busy == 3 || busy == 4 { 0.094 } else { 0.006 };
    s.brake = 0.0;
    if want >= 0 {
        let off = round(want as f32 - s.way);
        let (fx, fy) = (cosf(s.way * EIGHTH), sinf(s.way * EIGHTH)); let ahead = s.x * fx + s.y * fy;
        if (off > 2.9 || off < -2.9) && ahead > 0.9 {
            // back where he came from: skates across, then round
            s.brake = off.signum(); stop = 0.115; s.way += off.signum() * 0.05;
        } else {
            let k = (v / 2.63).min(1.0); let step = 0.46 - 0.26 * k;
            s.way += off.clamp(-step, step);
            let (fx, fy) = (cosf(s.way * EIGHTH), sinf(s.way * EIGHTH));
            // the edges hold: sideways drift turns into the new way
            let side = -s.x * fy + s.y * fx; let keep = side * 0.045;
            s.x += fy * keep; s.y -= fx * keep;
            let gain = 0.6 * if keep < 0.0 { -keep } else { keep };
            // the more he still has to turn, the less he can push
            let p = push * (1.0 - 0.18 * if off < 0.0 { -off } else { off }).max(0.25) + gain;
            let was = sqrtf(s.x * s.x + s.y * s.y); s.x += fx * p; s.y += fy * p;
            let now = sqrtf(s.x * s.x + s.y * s.y); let most = top.max(was);
            if now > most { s.x *= most / now; s.y *= most / now }
        }
    } else if !own && busy == 0 { stop = 0.094 }
    if s.way < 0.0 { s.way += 8.0 } if s.way >= 8.0 { s.way -= 8.0 }
    let v = sqrtf(s.x * s.x + s.y * s.y); if v > top { slow = 0.96 }
    let n = v * slow - stop; if n <= 0.02 { s.x = 0.0; s.y = 0.0 } else { s.x *= n / v; s.y *= n / v }
    s.write(g, i);
    g.ram[0x514 + i] = if n > top * 0.92 { 0xff } else { 0 }; g.ram[0x451 + i] = 0;
    g.skate[i] = s; g.screen.skaters[i] = [s.way, s.brake, if s.burst > 0 { 1.0 } else { 0.0 }];
}
fn place(g: &Game, i: usize) -> (f32, f32) { let r = &g.ram; (u16::from_be_bytes([r[0x3b5 + i], r[0x3a8 + i]]) as f32 + r[0x39b + i] as f32 / 256.0, r[0x3cf + i] as f32 + r[0x3c2 + i] as f32 / 256.0) }
pub fn before(g: &Game, i: usize) -> (f32, f32) { place(g, i) }
/// After the move: the boards take the speed that went into them.
pub fn after(g: &mut Game, i: usize, was: (f32, f32)) {
    if g.ram[0x4ed + i] == 0 { return }
    let p = place(g, i); let (dx, dy) = (p.0 - was.0, p.1 - was.1); let mut s = g.skate[i];
    let n = |v: f32, d: f32| if (v - d) * (v - d) < 0.3 { v } else if v * d <= 0.0 { v * 0.4 } else { d.clamp(-2.7, 2.7) };
    s.x = n(s.x, dx); s.y = n(s.y, dy); s.write(g, i); g.skate[i] = s;
}
/// Is this a moment in which the players skate freely?
pub fn on(g: &Game, i: usize) -> bool { g.fixes && g.smooth && i < 10 && g.ram[0x18] == 5 && g.ram[0x30] == 7 }
