//! How the skaters move: they push the way they face, turn in curves, glide a long way and brake with the skates across.
//! The pace of the game stays: full speed is the old one, with and without the puck.
use crate::state::Game;
use libm::{atan2f, cosf, sinf, sqrtf};
/// Facing in eighths of a turn, clockwise from the right, and the speed in dots for each picture.
#[derive(Clone, Copy, Default)]
pub struct Skate { pub way: f32, pub x: f32, pub y: f32, wrote: [u8; 5], pressed: bool, rest: u8, brake: f32, spin: f32, pub burst: u8, down: bool, hits: u8 }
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
        if now[4] != self.wrote[4] { self.way = now[4] as f32; self.spin = 0.0 }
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
    let keys = g.ram[0x42a + i]; let mut want = WANT[keys as usize & 15] as f32;
    let own = g.ram[0x1c] == 0 && (i & 1 == 0 || g.ram[0x1d] != 0) && g.ram[0x602 + (i & 1)] as usize == i;
    // the finer way of a thumb or stick, if it belongs to these keys
    let n = g.input[i & 1]; if own && want >= 0.0 && n.aim != 0 { let a = (n.aim - 1) as f32 / 16.0; let d = round(a - want); if d > -1.01 && d < 1.01 { want = a } }
    let (puck, busy) = (g.ram[0x437 + i] != 0, g.ram[0x49f + i] & 0x0f);
    // a check takes him along the way of who hit him
    if busy == 3 && !s.down {
        let me = place(g, i); let hit = (0..10).filter(|j| j & 1 != i & 1 && g.ram[0x301 + j] != 0).map(|j| { let q = place(g, j); let (x, y) = (me.0 - q.0, (me.1 - q.1) * 1.57); (sqrtf(x * x + y * y).max(1.0), x, y, j) }).min_by(|a, b| a.0.total_cmp(&b.0));
        if let Some((d, x, y, j)) = hit { if d < 26.0 {
            let o = g.skate[j]; let v = sqrtf(o.x * o.x + o.y * o.y); let p = 0.9 + 0.35 * v; s.x = s.x * 0.3 + o.x * 0.55 + x / d * p; s.y = s.y * 0.3 + o.y * 0.55 + y / d * p * 0.7;
            let n = sqrtf(s.x * s.x + s.y * s.y); if n > 3.6 { s.x *= 3.6 / n; s.y *= 3.6 / n }
            // close to the boards he goes into them with all his weight
            if v > 1.4 && g.ram[0x30] == 7 { let line = 96.0 - 0.36 * (me.1 - 135.0); let hard = 2.3 + 0.35 * v;
                if me.1 < 112.0 && s.y < -0.3 { s.y = s.y.min(-hard) } else if me.1 > 208.0 && s.y > 0.3 { s.y = s.y.max(hard) } else if me.0 < line && s.x < -0.3 { s.x = s.x.min(-hard) } else if me.0 > 925.0 - line - 96.0 && s.x > 0.3 { s.x = s.x.max(hard) } } } }
    }
    s.down = busy == 3;
    let mut top: f32 = if puck { 541.0 / 256.0 } else { 672.0 / 256.0 };
    let v = sqrtf(s.x * s.x + s.y * s.y);
    // the second button without the puck: a few hard strides
    let b = keys & 0x40 != 0;
    if own && b && !s.pressed && !puck && busy == 0 && s.rest == 0 { s.burst = 20; s.rest = 60 }
    s.pressed = b; s.rest = s.rest.saturating_sub(1);
    let mut push = 0.128; if s.burst > 0 { s.burst -= 1; push = 0.2; top *= 1.25 }
    // the ice takes very little; who lies on it is stopped sooner
    let mut slow = 1.0 - 1.0 / 64.0; let mut stop = if busy == 3 || busy == 4 { 0.094 } else { 0.006 };
    s.brake = 0.0;
    if want >= 0.0 {
        let off = round(want - s.way);
        let (fx, fy) = (cosf(s.way * EIGHTH), sinf(s.way * EIGHTH)); let ahead = s.x * fx + s.y * fy;
        if (off > 3.4 || off < -3.4) && ahead > 0.9 {
            // back where he came from: skates across, then round
            s.brake = if s.spin < 0.0 { -1.0 } else if s.spin > 0.0 { 1.0 } else { off.signum() }; stop = 0.115; s.way += s.brake * 0.05; s.spin = s.brake * 0.05;
        } else {
            // the body swings into a turn and out of it again; at speed the curve is wider
            let k = (v / 2.63).min(1.0); let most = 0.52 - 0.31 * k; let ease = 0.13 - 0.085 * k;
            let to = (off * 0.27).clamp(-most, most);
            s.spin += (to - s.spin).clamp(-ease, ease); s.way += s.spin;
            let (fx, fy) = (cosf(s.way * EIGHTH), sinf(s.way * EIGHTH));
            // the edges carve: the way he slides follows the way he faces, and most of the speed goes round with it
            let v = sqrtf(s.x * s.x + s.y * s.y);
            if v > 0.05 {
                let (along, side) = (s.x * fx + s.y * fy, s.y * fx - s.x * fy); let slip = atan2f(side, along);
                let t = if slip > 1.75 || slip < -1.75 { 0.0 } else { (slip * 0.2).clamp(-0.17, 0.17) }; let (c, n) = (cosf(t), sinf(t));
                let hold = 1.0 - 0.035 * if t < 0.0 { -t } else { t } / 0.17; let (x, y) = (s.x, s.y); s.x = (x * c + y * n) * hold; s.y = (y * c - x * n) * hold;
                if t == 0.0 { s.x *= 0.95; s.y *= 0.95 }
            }
            let p = push * (1.0 - 0.14 * if off < 0.0 { -off } else { off }).max(0.4);
            let was = sqrtf(s.x * s.x + s.y * s.y); s.x += fx * p; s.y += fy * p;
            let now = sqrtf(s.x * s.x + s.y * s.y); let most = top.max(was);
            if now > most { s.x *= most / now; s.y *= most / now }
        }
    } else if !own && busy == 0 { stop = 0.094 }
    if want < 0.0 { s.spin *= 0.8; if s.spin > 0.02 || s.spin < -0.02 { s.way += s.spin } }
    if s.way < 0.0 { s.way += 8.0 } if s.way >= 8.0 { s.way -= 8.0 }
    let v = sqrtf(s.x * s.x + s.y * s.y); if v > top { slow = if busy == 3 { 0.985 } else { 0.96 } }
    let n = v * slow - stop; if n <= 0.02 { s.x = 0.0; s.y = 0.0 } else { s.x *= n / v; s.y *= n / v }
    s.write(g, i);
    g.ram[0x514 + i] = if n > top * 0.92 { 0xff } else { 0 }; g.ram[0x451 + i] = 0;
    g.skate[i] = s; g.screen.skaters[i] = [s.way, s.brake, if s.burst > 0 { 1.0 } else { 0.0 }, want];
}
fn place(g: &Game, i: usize) -> (f32, f32) { let r = &g.ram; (u16::from_be_bytes([r[0x3b5 + i], r[0x3a8 + i]]) as f32 + r[0x39b + i] as f32 / 256.0, r[0x3cf + i] as f32 + r[0x3c2 + i] as f32 / 256.0) }
pub fn before(g: &Game, i: usize) -> (f32, f32) { place(g, i) }
/// The body check: with hard strides into an opponent. Who is hit goes down and loses the puck.
fn check(g: &mut Game, i: usize) {
    if g.ram[0x1c] == 0 && g.ram[0x49f + i] & 15 == 0 && g.ram[0x437 + i] == 0 && g.skate[i].hits == 0 {
        let s = g.skate[i]; let me = place(g, i); let own = (i & 1 == 0 || g.ram[0x1d] != 0) && g.ram[0x602 + (i & 1)] as usize == i;
        if !own && i & 1 == 1 && g.ram[0x1d] == 0 && s.rest == 0 {
            // the computer goes for the body now and then, more often on the harder levels
            let j = g.ram[0xac] as usize; if j < 10 && j & 1 == 0 && g.ram[0x54] & 0x80 == 0 { let q = place(g, j); let (x, y) = (q.0 - me.0, (q.1 - me.1) * 1.57); let d = sqrtf(x * x + y * y); let v = sqrtf(s.x * s.x + s.y * s.y);
                if d < 44.0 && d > 14.0 && v > 1.6 && (x * s.x + y * s.y) / (d * v) > 0.8 && g.puck.chance() < 0.014 + 0.010 * (g.ram[0x28].min(2)) as f32 { g.skate[i].burst = 26; g.skate[i].rest = 150 } }
        }
        if s.burst > 0 { for j in (0..10).filter(|j| j & 1 != i & 1) {
            if g.ram[0x301 + j] == 0 || g.ram[0x49f + j] & 15 != 0 { continue }
            let q = place(g, j); let (x, y) = (q.0 - me.0, (q.1 - me.1) * 1.57); let d = sqrtf(x * x + y * y).max(1.0); if d > 16.0 { continue }
            let o = g.skate[j]; let v = ((s.x - o.x) * x + (s.y - o.y) * 1.57 * y) / d; if v < 1.3 { continue }
            let had = g.ram[0x437 + j] != 0; g.y = j as u8; crate::players::a_93e2(g); if had { g.ram[0xa1] = j as u8; crate::puck::spill(g, o.x * 0.6 + s.x * 0.5, o.y * 0.6 + s.y * 0.5) }
            g.skate[i].x *= 0.45; g.skate[i].y *= 0.45; g.skate[i].burst = 0; g.skate[i].hits = 40; let k = g.skate[i]; let mut k = k; k.write(g, i); g.skate[i] = k; crate::puck::bump(g, i, j, v); g.x = i as u8; break
        } }
    }
    g.skate[i].hits = g.skate[i].hits.saturating_sub(1);
}
/// After the move: the boards take the speed that went into them.
pub fn after(g: &mut Game, i: usize, was: (f32, f32)) {
    check(g, i);
    if g.ram[0x4ed + i] == 0 { return }
    let p = place(g, i); let (dx, dy) = (p.0 - was.0, p.1 - was.1); let mut s = g.skate[i];
    let n = |v: f32, d: f32| if (v - d) * (v - d) < 0.3 { v } else if v * d <= 0.0 { v * 0.4 } else { d.clamp(-2.7, 2.7) };
    let v = (s.x, s.y); s.x = n(s.x, dx); s.y = n(s.y, dy); s.write(g, i); g.skate[i] = s;
    crate::puck::boards(g, i, v, (s.x, s.y));
}
/// Is this a moment in which the players skate freely?
pub fn on(g: &Game, i: usize) -> bool { g.fixes && g.smooth && i < 10 && g.ram[0x18] == 5 && g.ram[0x30] == 7 }
