//! The puck off the ice. It rises, bounces and drops, rings on the bar, hits the glass or flies into the stands.
//! Shots go to one of nine places of the goal: up and down on the pad choose the post, towards the goal is high and away
//! from it is low; the button held longer is the slap shot. Passes go to the mate who stands where the pad points, ahead
//! of him if he skates, and over a stick that is in the way.
use crate::players::*;
use crate::course::*;
use crate::state::Game;
use libm::{atan2f, fabsf as abs, sqrtf, cosf, sinf};

/// how fast it falls
pub const FALL: f32 = 0.045;
/// heights in dots: the bar of the goal, the top of the boards and of the glass
pub const BAR: f32 = 20.0; const BOARD: f32 = 15.5; const GLASS: f32 = 37.0;
const ROW: [f32; 3] = [2.0, 9.5, 16.0]; const COLUMN: [f32; 3] = [138.5, 147.0, 155.5];
pub const BODY: u8 = 1; pub const PUCK: u8 = 2; pub const MAN_OUT: u8 = 3; pub const PUCK_OUT: u8 = 4; pub const RING: u8 = 5; pub const OVER: u8 = 6;
/// something that happened at the boards: what, who, where, how hard, and which way it went
#[derive(Clone, Copy, Default, Debug)]
pub struct Event { pub kind: u8, pub who: u8, pub x: f32, pub y: f32, pub z: f32, pub force: f32, pub vx: f32, pub vy: f32 }
#[derive(Clone, Copy, Default, Debug)]
pub struct Puck { pub z: f32, pub vz: f32, above: bool, dice: u32, /** how long each has been swinging */ wound: [u8; 12], held: [bool; 12], quick: [bool; 12], /** whom a pass is meant for, one more than his number */ to: u8,
    /** the shot button while the puck is still on its way: he takes it at once */ once: [u8; 2], down: [bool; 2], /** this shot came straight off a pass */ pub first: bool }
impl Puck { pub fn chance(&mut self) -> f32 { let mut d = self.dice | 1; d ^= d << 13; d ^= d >> 17; d ^= d << 5; self.dice = d; (d >> 8 & 0xffff) as f32 / 65536.0 } }
fn free(a: u8, b: u8) -> f32 { i16::from_be_bytes([a, b]) as f32 / 256.0 }
fn place(g: &Game, i: usize) -> (f32, f32) { let r = &g.ram; (r[0x3a8 + i] as f32 + r[0x3b5 + i] as f32 * 256.0, r[0x3cf + i] as f32) }
fn pace(g: &Game, i: usize) -> (f32, f32) { let r = &g.ram; (free(r[0x3f6 + i], r[0x3e9 + i]), free(r[0x410 + i], r[0x403 + i])) }
fn spot(g: &Game) -> (f32, f32) { let r = &g.ram; (r[0x96] as f32 + r[0x97] as f32 * 256.0 + r[0x95] as f32 / 256.0, r[0x99] as f32 + r[0x98] as f32 / 256.0) }
fn speed(g: &Game) -> (f32, f32) { let r = &g.ram; (free(r[0x9c], r[0x9b]), free(r[0x9e], r[0x9d])) }
pub fn on(g: &Game) -> bool { g.fixes && g.smooth && g.ram[0x18] == 5 && g.ram[0x30] == 7 }
/// Is this man led by a player?
fn own(g: &Game, i: usize) -> bool { i < 10 && g.ram[0x1c] == 0 && (i & 1 == 0 || g.ram[0x1d] != 0) && g.ram[0x602 + (i & 1)] as usize == i }
/// where his keys point, in eighths clockwise from the right
fn points(g: &Game, i: usize) -> Option<f32> {
    let w = [-1, 0, 4, -1, 2, 1, 3, -1, 6, 7, 5, -1, -1, -1, -1, -1][g.ram[0x42a + i] as usize & 15]; if w < 0 { return None }
    let a = g.input[i & 1].aim; if a != 0 { let a = (a - 1) as f32 / 16.0; if abs(crate::skate::round(a - w as f32)) < 1.01 { return Some(a) } }
    Some(w as f32)
}
/// one of the nine places: column 0 far post to 2 near post, row 0 low to 2 high
fn aim(g: &Game, i: usize, right: bool) -> (usize, usize) {
    let k = g.ram[0x42a + i] & 15; let c = if k & 8 != 0 { 0 } else if k & 4 != 0 { 2 } else { 1 };
    let (to, from) = if right { (1, 2) } else { (2, 1) }; (c, if k & to != 0 { 2 } else if k & from != 0 { 0 } else { 1 })
}
/// what the picture shows: height, and where he who leads the puck is aiming
pub fn tell(g: &mut Game) {
    if !on(g) && g.ram[0x30] != 8 { g.puck.z = 0.0; g.puck.vz = 0.0 }
    if g.ram[0x54] & 0x80 == 0 { g.puck.z = 0.0; g.puck.vz = 0.0; g.puck.to = 0 }
    // in the net it drops to the ice
    if g.fixes && g.smooth && g.ram[0x30] == 8 && g.puck.z > 0.0 { let p = &mut g.puck; p.vz = p.vz.min(0.0) - FALL * 1.6; p.z += p.vz; if p.z <= 0.0 { p.z = 0.0; p.vz = 0.0 } }
    g.screen.air = g.puck.z; g.screen.aim = [-1; 3]; let i = g.ram[0xac] as usize;
    if on(g) && g.ram[0x54] & 0x80 == 0 && own(g, i) { let right = g.ram[0x444 + i] & 1 == 0; let x = place(g, i).0; if if right { x > 470.0 } else { x < 360.0 } { let (c, r) = aim(g, i, right); g.screen.aim = [right as i8, c as i8, r as i8] } }
}
fn note(g: &mut Game, e: Event) {
    let l = |v: f32| (v * 255.0).clamp(0.0, 255.0) as u8; let f = e.force; use crate::sound::*;
    match e.kind { BODY => { g.sound.order(THUD, l(f * 0.26)); if f > 2.0 { g.sound.order(RATTLE, l((f - 1.2) * 0.3)) } } PUCK => if e.z > BOARD { g.sound.order(RATTLE, l(f * 0.16)) } else { g.sound.order(THUD, l(f * 0.08)) }, MAN_OUT | PUCK_OUT => { g.sound.order(THUD, 255); g.sound.order(CRASH, 255) } RING => g.sound.order(CLANG, 220), CHECK => g.sound.order(THUD, l(f * 0.3)), _ => {} }
    let n = g.screen.count as usize % 8; g.screen.events[n] = e; g.screen.count = g.screen.count.wrapping_add(1) }
/// The whistle: on with the game from the nearest spot.
fn stop(g: &mut Game, p: (f32, f32)) { let x = p.0 as u16; g.ram[0xaf] = x as u8; g.ram[0xb0] = (x >> 8) as u8; g.ram[0xb1] = p.1 as u8; g.ram[0x71] = 0; h_cfa2(g) }
/// a new way for the puck, exact, with everything the game keeps beside it
fn send(g: &mut Game, vx: f32, vy: f32) {
    let a = (atan2f(vy, vx) / core::f32::consts::TAU * 128.0 + 128.5) as i32 & 127; g.a = a as u8; g.set(0x94, g.a); h_e69e(g);
    let v = (sqrtf(vx * vx + vy * vy) * 256.0) as u16; g.set(0x9f, v as u8); g.set(0xa0, (v >> 8) as u8);
    let (x, y) = (((vx * 256.0) as i16).to_be_bytes(), ((vy * 256.0) as i16).to_be_bytes()); g.ram[0x9c] = x[0]; g.ram[0x9b] = x[1]; g.ram[0x9e] = y[0]; g.ram[0x9d] = y[1];
}
/// Is the shot button still down? (number in `x`)
pub fn hold(g: &mut Game) { let i = g.x as usize; g.puck.held[i] = g.ram[0x42a + i] & 0x80 != 0 }
/// pictures from the button to the puck: a tap is a wrist shot, held it becomes a slap shot, straight off a pass there is hardly a swing
const TAP: u8 = 10; const SWING: u8 = 21; const FIRST: u8 = 5; const THEIRS: u8 = 17;
/// The game's own swing, shorter; called before each picture of a pass or shot, number in `x`.
pub fn tempo(g: &mut Game) {
    let i = g.x as usize; if i > 9 || !on(g) { return } let act = g.ram[0x49f + i]; let step = g.ram[0x41d + i];
    if act & 15 == 1 { if step == 0 { g.ram[0x492 + i] = g.ram[0x492 + i].min(6) } return }
    if act & 15 != 2 { return } if act & 0x80 != 0 || step != 0xff && step > 1 { g.ram[0x492 + i] = g.ram[0x492 + i].min(7); return }
    let mine = own(g, i); let p = &mut g.puck; if step == 0xff { p.wound[i] = 0; p.held[i] = true } p.wound[i] += 1; let w = p.wound[i];
    let (go, kind) = if p.quick[i] { (FIRST, 3) } else if !mine { (THEIRS, 0) } else if w > TAP || p.held[i] { (SWING, if w > TAP { 2 } else { 1 }) } else { (TAP, 1) };
    let now = w >= go || kind == 1 && go == TAP && w >= TAP; g.ram[0x41d + i] = if now || w * 2 >= go { 1 } else { 0 }; g.ram[0x492 + i] = if now { 0 } else { 5 };
    g.screen.wind[i] = ((w as f32 / go as f32).min(1.0), if kind == 0 { 4 } else { kind });
}
/// Before the buttons of a team are looked at (0 or 1 in `x`): somebody who asks for the shot while the pass is still coming shoots as soon as it is there.
pub fn ready(g: &mut Game) {
    let n = g.x as usize & 1; if !on(g) { g.puck.once = [0; 2]; g.puck.quick = [false; 12]; g.puck.to = 0; return }
    let i = g.ram[0x602 + n] as usize; if i > 9 { return } let b = g.ram[0x42a + i] & 0x80 != 0; let new = b && !g.puck.down[n]; g.puck.down[n] = b; if !own(g, i) { return }
    if g.ram[0x49f + i] & 15 != 2 { g.puck.quick[i] = false }
    if g.ram[0x54] & 0x80 != 0 {
        let (p, v, q) = (spot(g), speed(g), place(g, i)); let (dx, dy) = (q.0 - p.0, q.1 - p.1); let d = sqrtf(dx * dx + dy * dy).max(1.0); let c = (v.0 * dx + v.1 * dy) / d;
        if new && (g.puck.to as usize == i + 1 || c > 1.0 && d / c < 40.0) { g.puck.once[n] = 45 } else { g.puck.once[n] = g.puck.once[n].saturating_sub(1) }
    } else if g.ram[0xac] as usize == i { if g.puck.once[n] > 0 && g.ram[0x49f + i] & 15 == 0 { g.ram[0x42a + i] |= 0x80; g.puck.quick[i] = true } g.puck.once[n] = 0 } else { g.puck.once[n] = 0 }
}
/// A pass reaches the man it is meant for (number in `x`): it sticks to his blade.
pub fn mine(g: &Game) -> bool {
    let i = g.x as usize; if !on(g) || g.puck.to as usize != i + 1 || g.ram[0x301 + i] == 0 || g.ram[0x49f + i] & 15 != 0 || g.puck.z > 13.0 { return false }
    let (p, v, q) = (spot(g), speed(g), place(g, i)); let l = v.0 * v.0 + v.1 * v.1; let (dx, dy) = (q.0 - p.0, q.1 - p.1);
    // the nearest point of its way in this picture
    let t = if l > 0.01 { ((dx * v.0 + dy * v.1) / l).clamp(-1.0, 0.0) } else { 0.0 }; let (dx, dy) = (dx - v.0 * t, dy - v.1 * t); dx * dx + dy * dy * 1.6 < 100.0
}
/// a pass finds its man: it bends a little to where he will be
fn follow(g: &mut Game) {
    let j = g.puck.to as usize; if j == 0 || j > 10 { return } let j = j - 1; let (p, v, q, w) = (spot(g), speed(g), place(g, j), pace(g, j)); let l = sqrtf(v.0 * v.0 + v.1 * v.1); if l < 1.0 || g.ram[0x301 + j] == 0 { return }
    let d = sqrtf((q.0 - p.0) * (q.0 - p.0) + (q.1 - p.1) * (q.1 - p.1)); let t = d / l; let (dx, dy) = (q.0 + w.0 * t * 0.9 - p.0, q.1 + w.1 * t * 0.9 - p.1);
    let mut a = atan2f(dy, dx) - atan2f(v.1, v.0); while a > core::f32::consts::PI { a -= core::f32::consts::TAU } while a < -core::f32::consts::PI { a += core::f32::consts::TAU }
    if abs(a) > 0.9 || d < 6.0 { if abs(a) > 1.8 { g.puck.to = 0 } return } let most = if d < 70.0 { 0.030 } else { 0.014 }; let a = a.clamp(-most, most); if abs(a) < 0.002 { return }
    let (c, s) = (cosf(a), sinf(a)); send(g, v.0 * c - v.1 * s, v.0 * s + v.1 * c);
}
/// far enough away for a high one
fn d_ok(x: f32, line: f32) -> bool { abs(line - x) > 70.0 }
/// Shot or pass leaves the stick of `x`.
pub fn release(g: &mut Game) {
    let i = g.x as usize; let me = place(g, i); let (px, py) = spot(g); let mut p = g.puck; p.dice = p.dice.wrapping_add(g.ram[0x26] as u32 * 131 + g.ram[0x95] as u32 * 7 + g.luck); p.z = 0.0; p.vz = 0.0; p.above = false; p.to = 0; p.first = false;
    let team = i & 1; let ab = g.ram[0xab];
    if ab & 0x80 == 0 && i < 10 {
        let right = g.ram[0x59a + (ab as usize & 1)] >= 2; let level = (g.ram[0x28] as f32).min(2.0);
        let (c, r) = if own(g, i) { aim(g, i, right) } else { let c = p.chance(); let a = if c < 0.2 { 1 } else { (c * 50.0) as usize % 2 * 2 }; (a, ((p.chance() * 2.99) as usize).min(2)) };
        let first = p.quick[i]; p.quick[i] = false; p.first = first; let slap = if first { true } else if own(g, i) { p.wound[i] >= SWING } else { p.chance() < 0.45 };
        // some of his own pace goes with it
        let along = pace(g, i).0 * if right { 1.0 } else { -1.0 }; let v = if first { 6.2 } else if slap { 6.5 } else { 5.6 } + (along * 0.16).clamp(-0.2, 0.4);
        // the harder, the farther and the more hurried, the less exact
        let line = |y: f32| { let l = 96.0 - 0.36 * (y - 135.0); if right { 829.0 - l } else { l } };
        let far = abs(line(147.0) - px); let run = pace(g, i); let hurry = sqrtf(run.0 * run.0 + run.1 * run.1);
        let near = (0..10).filter(|j| j & 1 != team && g.ram[0x301 + j] != 0).map(|j| { let q = place(g, j); sqrtf((q.0 - me.0) * (q.0 - me.0) + (q.1 - me.1) * (q.1 - me.1) * 2.4) }).fold(99.0, f32::min);
        let miss = (0.8 + far * 0.012 + hurry * 0.35 + if near < 26.0 { 1.2 } else { 0.0 } + if first { 0.7 } else if slap { 1.1 } else { 0.0 }) * if own(g, i) { 1.0 } else { 1.5 - 0.25 * level };
        let ty = COLUMN[c] + (p.chance() + p.chance() - 1.0) * miss * 1.9; let tz = (ROW[r] + (p.chance() + p.chance() - 1.0) * miss * if r == 0 { 0.6 } else { 2.0 }).max(0.0);
        // a slap shot meant for the top corner sometimes sails over everything into the glass
        let wild = d_ok(px, line(147.0)) && slap && p.chance() < if r == 2 { 0.30 } else { 0.05 }; let tz = if wild { 23.0 + p.chance() * 8.0 } else { tz };
        let (dx, dy) = (line(ty) - px, ty - py); let d = sqrtf(dx * dx + dy * dy).max(1.0); let t = d / v * 1.03;
        send(g, dx / d * v, dy / d * v); p.vz = if tz < 1.2 { 0.0 } else { (tz / t + FALL * t / 2.0).min(if wild { 2.2 } else { 1.75 }) };
    } else {
        // who should have it
        let want = if own(g, i) { points(g, i) } else { None };
        let mut to = if ab & 0x7f < 12 { Some(ab as usize & 0x7f) } else { None };
        if let Some(a) = want {
            to = (0..10).filter(|j| j & 1 == team && *j != i && g.ram[0x301 + j] != 0 && g.ram[0x49f + j] & 15 != 3).map(|j| { let q = place(g, j); let (dx, dy) = (q.0 - me.0, (q.1 - me.1) * 1.57); let off = abs(crate::skate::round(atan2f(dy, dx) / core::f32::consts::FRAC_PI_4 - a)); (j, off, off * 90.0 + sqrtf(dx * dx + dy * dy) * 0.3) })
                .filter(|q| q.1 < 1.3).min_by(|a, b| a.2.total_cmp(&b.2)).map(|q| q.0);
        }
        if let Some(j) = to {
            g.a = j as u8; g.x = team as u8; let k = g.x; g.y = g.a; g.x = k; a_b0ff(g); a_af91(g); g.ram[0x3c] = 1;
            let q = place(g, j); let w = pace(g, j); let (mut tx, mut ty) = q; let mut v = 4.0; let mut t = 1.0; p.to = j as u8 + 1;
            for _ in 0..4 { let d = sqrtf((tx - px) * (tx - px) + (ty - py) * (ty - py)); v = (3.9 + d * 0.0085).min(5.4); t = d / v; tx = (q.0 + w.0 * t * 0.92).clamp(40.0, 790.0); ty = (q.1 + w.1 * t * 0.92).clamp(70.0, 246.0) }
            let (dx, dy) = (tx - px, ty - py); let d = sqrtf(dx * dx + dy * dy).max(1.0); send(g, dx / d * v, dy / d * v);
            // somebody in the way? Then over his stick, and down again before it arrives
            let mut wall = 0.0f32;
            for o in (0..10).filter(|o| o & 1 != team && g.ram[0x301 + o] != 0) { let b = place(g, o); let u = ((b.0 - px) * dx + (b.1 - py) * dy) / d; let s = ((b.0 - px) * dy - (b.1 - py) * dx) / d; if u > 14.0 && u < d - 24.0 && abs(s) < 11.0 { wall = u } }
            if wall > 0.0 && d > 60.0 { p.vz = (FALL * t * 0.40).clamp(0.45, 1.3) }
        } else {
            let a = want.unwrap_or(g.ram[0x38e + i] as f32) * core::f32::consts::FRAC_PI_4; send(g, cosf(a) * 5.0, sinf(a) * 5.0);
        }
    }
    g.puck = p; g.x = i as u8; g.ram[0x10] = i as u8;
}
/// how high it will be in so many pictures
pub fn later(g: &Game, t: f32) -> f32 { (g.puck.z + g.puck.vz * t - FALL * t * t / 2.0).max(0.0) }
/// One picture of the free puck: up and down, the goal, the boards.
pub fn fly(g: &mut Game) {
    follow(g); let mut p = g.puck; let from = spot(g); if let Some(v) = g.host.toss() { p.z = 0.0; p.vz = v } let v = speed(g); let had = g.ram[0x6c];
    if p.z > 0.0 || p.vz > 0.0 { p.z += p.vz; p.vz -= FALL; if p.z <= 0.0 { p.z = 0.0; p.vz = if p.vz < -0.3 { -p.vz * 0.42 } else { 0.0 } } }
    let net = from.1 > 108.0 && from.1 < 168.0 && (from.0 < 106.0 && from.0 > 66.0 || from.0 > 723.0 && from.0 < 763.0);
    if !net { p.above = false } else if had == 0 && p.z > BAR + 1.2 { p.above = true }
    if p.above { if p.z < BAR + 1.0 { p.z = BAR + 1.0; p.vz = 0.0 } g.ram[1] = 0xff } else { h_e450(g) }
    if had == 0 && g.ram[0x6c] & 0x80 != 0 && p.z > BAR - 1.6 {
        // the bar
        g.ram[0x6c] = 0; g.ram[0x92] = 0; let c = p.chance(); p.vz = if c < 0.5 { 0.5 } else { -0.4 }; send(g, -v.0 * 0.42, v.1 * 0.6 + (p.chance() - 0.5) * 1.6);
        note(g, Event { kind: RING, who: 0, x: from.0, y: from.1, z: p.z, force: abs(v.0), vx: v.0, vy: v.1 }); g.ram[1] = 0xff; g.a = 0x10; sound(g); h_e2ce(g); g.puck = p; return
    }
    let post = g.ram[1] & 0x80 == 0;
    if !post { h_e2ce(g); h_e31f(g); g.y = 0 } else { g.a = 0; g.set(0x71, g.a); g.y = 4 }
    let wall = !post && g.ram[1] & 0x80 == 0;
    h_e57a(g);
    if post || wall { p.to = 0 }
    if wall {
        let w = speed(g); let hard = sqrtf((w.0 - v.0) * (w.0 - v.0) + (w.1 - v.1) * (w.1 - v.1)) * 0.5; let at = spot(g); let glass = p.z > BOARD;
        let mut e = Event { kind: PUCK, who: g.ram[0xa1], x: at.0, y: at.1, z: p.z, force: hard, vx: v.0, vy: v.1 };
        if p.z > GLASS { e.kind = OVER } else if glass && hard > 3.4 && p.chance() < 0.40 { e.kind = PUCK_OUT }
        note(g, e); if e.kind != PUCK { stop(g, at); g.ram[0x9f] = 0; g.ram[0xa0] = 0; h_e70c(g); p.z = 0.0; p.vz = 0.0 } else if glass { p.vz = p.vz.min(0.2) }
    }
    g.puck = p;
}
/// Can this skater reach it? (number in `x`)
pub fn reach(g: &Game) -> bool {
    if !on(g) { return true } let z = g.puck.z; if z < 5.0 { return true } if z > 21.0 { return false }
    // above the sticks only a body stops it
    let q = place(g, g.x as usize); let p = spot(g); abs(q.0 - p.0) < 4.5 && abs(q.1 - p.1) < 3.0
}
/// The puck comes loose, a little off the ice
pub fn spill(g: &mut Game, vx: f32, vy: f32) { g.puck.to = 0; g.puck.first = false; send(g, vx, vy); g.puck.z = 1.0; g.puck.vz = 0.4; a_af7f(g) }
pub const CHECK: u8 = 7;
/// two men run into each other
pub fn bump(g: &mut Game, i: usize, j: usize, v: f32) { let (a, b) = (place(g, i), place(g, j)); let s = pace(g, i); note(g, Event { kind: CHECK, who: j as u8, x: (a.0 + b.0) / 2.0, y: (a.1 + b.1) / 2.0, z: 12.0, force: v, vx: s.0, vy: s.1 }) }
/// A skater ran into the boards: `v` his speed before, `w` after.
pub fn boards(g: &mut Game, i: usize, v: (f32, f32), w: (f32, f32)) {
    let hard = sqrtf((v.0 - w.0) * (v.0 - w.0) + (v.1 - w.1) * (v.1 - w.1)); if hard < 1.1 || !on(g) { return }
    let at = place(g, i); let down = g.ram[0x49f + i] & 15 == 3; let c = g.puck.chance();
    let e = Event { kind: if down && hard > 2.0 && c < 0.12 { MAN_OUT } else { BODY }, who: i as u8, x: at.0, y: at.1, z: 0.0, force: hard * if down { 1.5 } else { 1.0 }, vx: v.0, vy: v.1 };
    note(g, e); if e.kind == MAN_OUT { let p = spot(g); stop(g, p) }
}
