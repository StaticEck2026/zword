//! The goalkeepers: always led by the computer. They stand on the line from the puck to the middle of the goal and come out
//! to make it small, slide from post to post, work out where a shot will cross the line and choose a save for that place,
//! go for the puck on a stick that comes too near, lie down on a loose one, and can be moved out of the way by a good deke.
use crate::players::*;
use crate::course::*;
use crate::state::Game;
use libm::{fabsf as abs, sqrtf, atan2f};

pub const READY: u8 = 0; pub const BUTTERFLY: u8 = 1; pub const KICK: u8 = 2; pub const GLOVE: u8 = 3; pub const BLOCKER: u8 = 4; pub const STICK: u8 = 5;
pub const STRETCH: u8 = 6; pub const STACK: u8 = 7; pub const SMOTHER: u8 = 8; pub const POKE: u8 = 9; pub const HOLD: u8 = 10; pub const PASS: u8 = 11;
/// how many pictures each of them takes until he is up again
const LONG: [u8; 12] = [0, 40, 34, 30, 28, 26, 60, 56, 66, 30, 0, 26];
/// What one of the two is doing. `side`: to his right 1, to his left -1.
#[derive(Clone, Copy, Default, Debug)]
pub struct Keeper { pub x: f32, pub y: f32, pub vx: f32, pub vy: f32, wrote: [u8; 6], pub kind: u8, pub age: u8, pub side: f32, /** the puck has just hit him */ pub hit: u8, /** where he looks, clockwise from the right */ pub look: f32,
    seen: u8, held: u16, rest: u8, think: u8, lead: f32, dice: u32, pub on: bool, /** how late he sees this shot, and how far he misjudges it */ late: f32, off: f32 }
const MID: f32 = 147.0;
/// how much longer a step up the rink is than it looks
const DEEP: f32 = 1.57;
const LATE: f32 = 13.2; const MISS: f32 = 5.0;
fn line(y: f32) -> f32 { 96.0 - 0.36 * (y - 135.0) }
/// how far in front of the goal line of the left or right goal
fn depth(right: bool, x: f32, y: f32) -> f32 { if right { 829.0 - x - line(y) } else { x - line(y) } }
fn across(right: bool, d: f32, y: f32) -> f32 { if right { 829.0 - line(y) - d } else { line(y) + d } }
fn free(a: u8, b: u8) -> f32 { i16::from_be_bytes([a, b]) as f32 / 256.0 }
impl Keeper {
    fn chance(&mut self) -> f32 { let mut d = self.dice | 1; d ^= d << 13; d ^= d >> 17; d ^= d << 5; self.dice = d; (d >> 8 & 0xffff) as f32 / 65536.0 }
    fn read(&mut self, g: &Game, i: usize) {
        let r = &g.ram; let now = [r[0x3a8 + i], r[0x3b5 + i], r[0x39b + i], r[0x3cf + i], r[0x3c2 + i], 1];
        if now != self.wrote { self.x = now[0] as f32 + now[1] as f32 * 256.0 + now[2] as f32 / 256.0; self.y = now[3] as f32 + now[4] as f32 / 256.0; self.vx = 0.0; self.vy = 0.0; self.kind = READY; self.age = 0; self.rest = 0; self.held = 0 }
        self.dice = self.dice.wrapping_add(r[0x26] as u32 * 77 + r[0x95] as u32 + 13 + i as u32);
    }
    fn write(&mut self, g: &mut Game, i: usize) {
        let (x, y) = ((self.x * 256.0) as u32, (self.y * 256.0) as u32); let n = [(x >> 8) as u8, (x >> 16) as u8, x as u8, (y >> 8) as u8, y as u8, 1]; self.wrote = n;
        for (a, v) in [0x3a8, 0x3b5, 0x39b, 0x3cf, 0x3c2].iter().zip(n) { g.ram[a + i] = v }
    }
    fn begin(&mut self, kind: u8, side: f32) { self.kind = kind; self.age = 0; self.side = side }
    fn slide(&mut self, to: (f32, f32), top: f32, push: f32) {
        let f = |v: &mut f32, d: f32, top: f32| { let w = (d * 0.16).clamp(-top, top); *v += (w - *v).clamp(-push, push) };
        f(&mut self.vx, to.0 - self.x, top * 1.3); f(&mut self.vy, to.1 - self.y, top);
    }
}
fn place(g: &Game, i: usize) -> (f32, f32) { let r = &g.ram; (r[0x3a8 + i] as f32 + r[0x3b5 + i] as f32 * 256.0, r[0x3cf + i] as f32) }
fn puck(g: &Game) -> (f32, f32, f32, f32) { let r = &g.ram; (r[0x96] as f32 + r[0x97] as f32 * 256.0 + r[0x95] as f32 / 256.0, r[0x99] as f32 + r[0x98] as f32 / 256.0, free(r[0x9c], r[0x9b]), free(r[0x9e], r[0x9d])) }
fn far(a: (f32, f32), b: (f32, f32)) -> f32 { let (x, y) = (a.0 - b.0, (a.1 - b.1) * DEEP); sqrtf(x * x + y * y) }

/// Is this a moment in which they look after themselves?
pub fn on(g: &Game) -> bool { g.fixes && g.smooth && g.ram[0x18] == 5 && matches!(g.ram[0x30], 5 | 6 | 7) }

/// One picture of goalkeeping; the number of the man (10 or 11) is in `x`.
pub fn step(g: &mut Game) {
    let i = g.x as usize; g.set(0x10, g.x); let n = i & 1; let mut k = g.keepers[n]; k.read(g, i); k.on = true;
    let right = g.ram[0x444 + i] & 1 != 0; let s = if right { -1.0 } else { 1.0 };
    g.ram[0x38e + i] = if right { 4 } else { 0 };
    let play = g.ram[0x30] == 7; let act = g.ram[0x49f + i] & 0x0f;
    k.age = k.age.saturating_add(1); k.hit = k.hit.saturating_sub(1); k.rest = k.rest.saturating_sub(1); k.think = k.think.wrapping_add(1);
    if k.kind != READY && k.kind != HOLD && k.age >= LONG[k.kind as usize] { k.begin(READY, 0.0) }
    let (px, py, pvx, pvy) = puck(g); let loose = g.ram[0x54] & 0x80 != 0; let who = g.ram[0xac] as usize; let holds = g.ram[0x437 + i] != 0;
    let to = (px - k.x, (py - k.y) * DEEP); k.look = if holds { if right { core::f32::consts::PI } else { 0.0 } } else { atan2f(to.1, to.0) };
    // pace: his own a little surer on the easy level, the other's on the hard one
    let level = (g.ram[0x28] as f32).min(2.0); let good = if g.ram[0x1d] != 0 || g.ram[0x1c] != 0 { 1.0 } else if n == 1 { level } else { 2.0 - level * 0.5 };
    if act != 0 {
        if act < 3 { if k.kind != PASS { k.begin(PASS, 0.0) } a_aef2(g); g.x = i as u8 }
        g.ram[0x42a + i] = 0; k.vx = 0.0; k.vy = 0.0; k.held = 0; g.keepers[n] = k; g.screen.keepers = g.keepers; return
    }
    g.ram[0x42a + i] = 0;
    if holds {
        // he waits for a free man and lets the others skate away first
        if k.kind != SMOTHER && k.kind != HOLD && (k.kind == READY || k.age > 16) { k.begin(HOLD, 0.0) }
        if k.kind == HOLD { k.held += 1 }
        k.slide((k.x, k.y), 0.5, 0.1);
        let near = (0..10).filter(|j| j & 1 != n && g.ram[0x301 + j] != 0).map(|j| far(place(g, j), (k.x, k.y))).fold(999.0, f32::min);
        let mate = (0..10).filter(|j| j & 1 == n && g.ram[0x301 + j] != 0).any(|j| { let p = place(g, j); far(p, (k.x, k.y)) < 230.0 && (0..10).filter(|o| o & 1 != n && g.ram[0x301 + o] != 0).all(|o| far(place(g, o), p) > 40.0) });
        if play && k.held > 24 && (mate && near > 34.0 && k.held > 44 || k.held > 150) { g.ram[0x42a + i] = 0x40; k.held = 0 }
    } else {
        k.held = 0; if k.kind == HOLD { k.begin(READY, 0.0) }
        // ---- where to stand
        let pd = depth(right, px, py); let kd = depth(right, k.x, k.y); let far_end = pd > 330.0;
        if k.think & 15 == 0 { k.lead = 5.0 + 4.0 * k.chance() }
        let (lx, ly) = if loose { (px + pvx * k.lead, py + pvy * k.lead) } else { (px, py) };
        let (dx, dy) = ((lx - across(right, 0.0, MID)) * s, (ly - MID) * DEEP); let d = sqrtf(dx * dx + dy * dy) + 1.0;
        let shot = loose && pvx * pvx + pvy * pvy > 9.0; let out = if shot { 19.0 } else if d < 150.0 && !loose { 16.0 } else { 13.5 };
        let mut td = (dx / d * out).max(3.0); let mut ty = MID + dy / d * out * 1.35 / DEEP;
        if far_end || !play { td = 11.0; ty = MID }
        else if pd < 7.0 { td = 3.5; ty = MID + if py < MID { -10.0 } else { 10.0 } }
        let mut top = 0.62 + 0.08 * good; let mut push = 0.06;
        // ---- a puck on its way: where and when does it cross the line, and when does it reach him?
        let close = -(pvx * s + 0.36 * pvy); let mut threat = false;
        if play && loose && close > 0.9 && pd > -2.0 {
            let slow = 1.0 + 0.0016 * pd; let tg = pd / close * slow; let yc = py + pvy * tg; let tk = (pd - kd) / close * slow; let yk = py + pvy * tk; let zk = crate::puck::later(g, tk); let zc = crate::puck::later(g, tg);
            if yc > 129.0 && yc < 164.0 && tg < 55.0 && zc < 24.0 {
                threat = true;
                // he does not see every shot equally well: the more he was on his way, the later
                if k.seen == 0 { let c = k.chance(); k.late = LATE + 9.0 * c * c + 5.0 * abs(k.vy) - 2.0 * good + if g.puck.first { 3.0 } else { 0.0 }; k.off = (k.chance() - k.chance()) * (MISS - 0.8 * good) }
                k.seen = k.seen.saturating_add(1); let wait = k.late;
                // hit from close by: no time to think, he only drops
                if (k.seen as f32) < wait && tk < 5.5 && tk > 0.0 && k.kind == READY && k.seen > 3 && k.chance() < 0.3 { k.begin(BUTTERFLY, 0.0) }
                let yk = yk + k.off * (abs(yk - k.y) / 6.0).clamp(0.25, 1.0);
                if k.seen as f32 >= wait && tk > -1.0 {
                    ty = yk; td = kd.max(td.min(kd + 4.0)); top *= 1.25; push = 0.13;
                    let off = (yk - k.y) * s; // to his right
                    let (a, side) = (abs(off), if off < 0.0 { -1.0 } else { 1.0 }); let v = sqrtf(pvx * pvx + pvy * pvy);
                    let ready = k.kind == READY || k.kind == BUTTERFLY && k.age > 12 || k.kind == PASS && k.age > 12;
                    if ready && tk <= 6.5 + 1.2 * good {
                        let c = k.chance();
                        let high = zk + (k.off * 0.8) > 9.0;
                        let kind = if a > 7.6 { if high && c < 0.4 { if side < 0.0 { GLOVE } else { BLOCKER } } else if v < 4.0 && !high && c < 0.5 { STACK } else { STRETCH } }
                            else if high { if a > 2.6 || side < 0.0 && c < 0.6 { if side < 0.0 { GLOVE } else { BLOCKER } } else { READY } }
                            else if a > 3.4 { if c < 0.75 || zk < 3.0 { KICK } else if side < 0.0 { GLOVE } else { BLOCKER } }
                            else if v < 3.0 && c < 0.75 || c < 0.12 { STICK } else if c > 0.8 && side < 0.0 { GLOVE } else { BUTTERFLY };
                        if kind != READY || k.kind != READY { k.begin(kind, side) } k.vy += side * s * match kind { STRETCH => 1.0, STACK => 0.9, KICK | GLOVE | BLOCKER => 0.35, _ => 0.0 };
                    }
                }
            }
        }
        if !threat { k.seen = 0 }
        // ---- somebody comes with the puck, or it lies in front of him
        let v = sqrtf(pvx * pvx + pvy * pvy); let gap = far((px, py), (k.x, k.y));
        if play && k.kind == READY && k.rest == 0 && kd < 32.0 {
            if !loose && who < 10 && who & 1 != n && pd > 4.0 && pd < 60.0 {
                let c = k.chance(); let hv = free(g.ram[0x410 + who], g.ram[0x403 + who]); let side = if (py - k.y) * s < 0.0 { -1.0 } else { 1.0 };
                if gap < 25.0 && c < 0.035 + 0.012 * good { k.begin(POKE, side); k.rest = 60 }
                else if gap < 40.0 && abs(hv) > 1.0 && c < 0.022 { k.begin(STACK, if hv * s < 0.0 { -1.0 } else { 1.0 }); k.vy += hv.signum() * 0.9; k.rest = 80 }
            } else if loose && v < 1.6 && pd > 2.0 && pd < 40.0 && gap < 40.0 {
                let near = (0..10).filter(|j| j & 1 != n && g.ram[0x301 + j] != 0).map(|j| far(place(g, j), (px, py))).fold(999.0, f32::min);
                if gap < 26.0 && near < 46.0 { k.begin(SMOTHER, 0.0); k.vx += (px - k.x) * 0.085; k.vy += (py - k.y) * 0.085; k.rest = 70 }
                else { td = depth(right, px, py) - 3.0; ty = py }
            }
        }
        // the knock at a puck on somebody's stick
        if k.kind == POKE && (4..=9).contains(&k.age) && !loose && who < 10 && who & 1 != n && gap < 23.0 && g.ram[0x49f + who] & 0x0f == 0 && play {
            g.x = i as u8; a_b2f6(g); g.ram[0xa1] = i as u8; g.ram[0x521 + who] = 14; let c = k.chance();
            send(g, right, (if c < 0.5 { -1.0 } else { 1.0 }) * (0.5 + 0.6 * k.chance()), 2.4); a_af7f(g); k.hit = 8; g.a = 0x0e; sound(g); g.x = i as u8;
        }
        match k.kind {
            READY => k.slide((across(right, td.clamp(2.5, 30.0), ty.clamp(134.0, 163.0)), ty.clamp(134.0, 163.0)), top, push),
            BUTTERFLY | STICK => { let p = (k.x, ty.clamp(134.0, 163.0)); k.slide(p, if threat { 0.55 } else { 0.0 }, 0.06) }
            KICK | GLOVE | BLOCKER if threat => { let p = (k.x, ty.clamp(134.0, 163.0)); k.slide(p, 0.9, 0.07) }
            _ => { k.vx *= 0.92; k.vy *= if k.age < 14 { 0.965 } else { 0.88 } }
        }
    }
    k.x += k.vx; k.y = (k.y + k.vy).clamp(132.0, 166.0);
    let d = depth(right, k.x, k.y); if d < 2.0 { k.x = across(right, 2.0, k.y); k.vx = 0.0 } if d > 46.0 { k.x = across(right, 46.0, k.y); k.vx = 0.0 }
    k.write(g, i); g.keepers[n] = k; g.screen.keepers = g.keepers;
}
/// the puck goes off: away from the goal, turned aside by an angle (to the right of who looks out of the goal)
fn send(g: &mut Game, right: bool, turn: f32, v: f32) {
    let a = if right { core::f32::consts::PI } else { 0.0 } + turn; let t = (a / core::f32::consts::TAU * 128.0) as i32 & 127;
    g.a = t as u8; g.set(0x94, g.a); h_e69e(g); let v = (v * 256.0) as u16; g.set(0x9f, v as u8); g.set(0xa0, (v >> 8) as u8); h_e637(g);
}
/// how far he reaches to his left and to his right with each save, and from which picture on
fn reach(k: &Keeper, z: f32) -> (f32, f32) {
    let (a, b) = arms(k);
    // how much of it is left at this height
    let cut = |r: f32, f: f32| r * f; let s = |f: f32| (cut(a, f), cut(b, f)); let on = |save: f32, body: f32| if k.side < 0.0 { (a * save, b * body) } else { (a * body, b * save) };
    match k.kind {
        READY => s(if z < 2.5 { 0.85 } else if z < 19.0 { 1.0 } else { 0.7 }),
        BUTTERFLY => s(if z < 6.0 { 1.0 } else if z < 15.0 { 0.72 } else { 0.4 }),
        KICK => if z < 7.0 { (a, b) } else if z < 17.0 { on(0.5, 1.3) } else { on(0.3, 0.6) },
        GLOVE | BLOCKER => if z < 3.0 { on(0.6, 1.0) } else { (a, b) },
        STICK => s(if z < 5.0 { 1.0 } else if z < 15.0 { 0.7 } else { 0.3 }),
        STRETCH => if z < 12.0 { (a, b) } else { on(0.6, 0.3) },
        STACK => if z < 12.0 { (a, b) } else { on(0.25, 0.25) },
        SMOTHER => s(if z < 8.0 { 1.0 } else { 0.3 }),
        _ => if z < 19.0 { (a, b) } else { s(0.6) },
    }
}
fn arms(k: &Keeper) -> (f32, f32) {
    let t = (k.age as f32 / 6.0).min(1.0); let up = |r: f32| 3.6 + (r - 3.6) * t; let end = LONG[k.kind as usize] as f32 - k.age as f32; let gone = if end < 9.0 { 0.55 } else { 1.0 };
    let wide = |r: f32, other: f32| if k.side < 0.0 { (up(r) * gone, other) } else { (other, up(r) * gone) };
    match k.kind { BUTTERFLY => { let r = up(6.2); (r, r) } KICK => wide(8.6, 2.6), GLOVE => wide(8.2, 3.2), BLOCKER => wide(7.8, 3.2), STICK => { let r = up(4.8); (r, r) } STRETCH => wide(12.0, 1.8), STACK => wide(11.0, 2.2), SMOTHER => (7.0, 7.0), POKE => (3.0, 3.0), _ => (4.4, 4.4) }
}
/// A loose puck comes past him (number in `x`): does he have it?
pub fn touch(g: &mut Game) -> bool {
    let i = g.x as usize; let n = i & 1; let mut k = g.keepers[n]; if g.ram[0x49f + i] != 0 || g.ram[0x301 + i] == 0 || g.ram[0x6c] != 0 { return false }
    let right = g.ram[0x444 + i] & 1 != 0; let s = if right { -1.0 } else { 1.0 }; let (px, py, vx, vy) = puck(g); let (ox, oy) = (px - vx, py - vy);
    let v = sqrtf(vx * vx + vy * vy); let (d0, d1, kd) = (depth(right, ox, oy), depth(right, px, py), depth(right, k.x, k.y) + 1.5); let coming = d0 - d1;
    let near = if k.kind == SMOTHER { 12.0 } else if v < 1.5 { 6.0 } else { 2.5 };
    let t = if coming > 0.01 { ((d0 - kd) / coming).clamp(0.0, 1.0) } else { 1.0 }; let (d, y) = (d0 + (d1 - d0) * t, oy + (py - oy) * t);
    if abs(d - kd) > near || coming < -0.4 && v > 2.0 || k.hit > 0 { return false }
    let back = (1.0 - t).max(0.0); let z = crate::puck::later(g, -back); if z > 23.0 { return false } let (l, r) = reach(&k, z); let off = (y - k.y) * s; if off < -l || off > r { return false }
    // his. Does he keep it, or does it come back into play?
    let c = k.chance(); let most = match k.kind { GLOVE => if c < 0.88 { 9.0 } else { 2.0 }, SMOTHER => 9.0, READY | HOLD => 2.4 + 1.6 * c, BUTTERFLY => 2.2 + 2.6 * c, STICK => 2.2 + 1.8 * c, _ => 1.5 + 1.6 * c };
    let side = if k.kind == READY || k.side == 0.0 { if off < 0.0 { -1.0 } else { 1.0 } } else { k.side };
    k.hit = 10; g.ram[0xa1] = i as u8; g.screen.keepers[n].hit = 10;
    if v > most {
        if vx * vx + vy * vy > 3.0 { g.set(0x71, 0) }
        a_b32b(g); let c = k.chance();
        let (turn, keep) = match k.kind { BUTTERFLY | READY => (0.35 + 0.85 * c, 0.30), KICK => (0.8 + 0.5 * c, 0.42), BLOCKER => (1.0 + 0.35 * c, 0.45), STICK => (1.1 + 0.3 * c, 0.40), STRETCH | STACK => (0.7 + 0.6 * c, 0.36), _ => (0.6 + 0.5 * c, 0.28) };
        g.x = i as u8; send(g, right, side * turn, (v * keep).max(1.2)); g.puck.vz = match k.kind { BLOCKER | GLOVE => 0.55, KICK => 0.35 * c, _ => 0.3 * c }; g.puck.z = z.min(14.0); a_af7f(g); g.a = 0x16; sound(g); g.x = i as u8; g.keepers[n] = k; g.carry = true; return true
    }
    g.keepers[n] = k; g.ram[0x0a] = 0; g.x = i as u8; a_b1cc(g); g.carry
}
