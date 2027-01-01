//! The puck: a disc with a place, a pace, a tilt and a spin of its own. Lying flat it glides as it was measured in the classic; in
//! the air, on its edge or struck by something it is a solid body: every touch pushes it at the point where it is touched, so it
//! tumbles, stands up and rolls in a curve, wobbles and lies down again because of what happened to it, not because of a drawing.
//! It is drawn larger than a real one, to be seen; ice, boards and nets reckon with that size, iron, blades and people with the true one.
use crate::{math::*, rink::*};
pub const SIZE: f32 = 0.088; // from the middle to the edge
pub const HALF: f32 = 0.023; // from the middle to the flat side
const TRUE: f32 = 0.038;
pub const GRAVITY: f32 = 9.8;
const GLIDE: f32 = 0.117; // of its speed lost every second on the ice
pub const AIR: f32 = 0.0024; // the air slows it by so much of the square of its speed
const ALONG: f32 = 0.5 * SIZE * SIZE; // how hard it is to spin it, for one unit of weight
const OVER: f32 = (3.0 * SIZE * SIZE + 4.0 * HALF * HALF) / 12.0; // and to turn it over
const PIPE: f32 = 0.036;
const MOST: f32 = 42.0; // faster it would only flicker in the picture
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Touch { Board, Glass, Post, Net, Ice, Goal(i8), Blade, Skate, Leg, Trunk, /// a goalkeeper's leg pad
    Pad }
/// something that stands in its way: a stick, a skate, a leg, a man
#[derive(Clone, Copy, Debug)]
pub struct Thing { pub kind: Touch, pub a: V3, pub b: V3, pub r: f32, pub v: V3, pub who: usize }
/// what it ran into: how hard, and which way it was sent
#[derive(Clone, Copy, Debug)]
pub struct Struck { pub kind: Touch, pub who: usize, pub hard: f32, pub was: V3 }
/// for the debug mode: how high it bounces, how wildly it comes off things, how far off the goalkeepers; 1 is usual
#[derive(Clone, Copy, Debug)]
pub struct Temper { pub bounce: f32, pub wild: f32, pub rebound: f32 }
impl Default for Temper { fn default() -> Self { Temper { bounce: 1.0, wild: 1.0, rebound: 1.0 } } }
/// `p.y` is how high it is above lying flat; `turn` holds its axes, the second one through its middle
#[derive(Clone)]
pub struct Puck { pub p: V3, pub v: V3, pub turn: M3, pub w: V3, pub netted: i8, pub flat: bool, /// it has caught its edge and comes upright, so many seconds yet
    pub roll: f32, pub luck: Dice, pub temper: Temper, /// where it was in between, in the last sixtieth of a second
    pub path: Vec<V3>, /// how chewed up the ice is where it is now, 0 to 1
    pub ground: f32, /// where the goals stand now
    pub cage: [crate::cage::Cage; 2] }
impl Default for Puck { fn default() -> Self { Puck { p: v3(0.0, 0.0, 0.0), v: v3(0.0, 0.0, 0.0), turn: M3::default(), w: v3(0.0, 0.0, 0.0), netted: 0, flat: true, roll: 0.0, luck: Dice(0x1d872b41), temper: Temper::default(), path: vec![], ground: 0.0, cage: Default::default() } } }
fn about(w: V3, m: M3) -> M3 { // turned by w, a small turn
    let a = w.len(); if a < 1e-7 { return m; } let u = w * (1.0 / a); let (s, c) = a.sin_cos(); let r = |q: V3| q * c + u.cross(q) * s + u * (u.dot(q) * (1.0 - c)); M3(r(m.0), r(m.1), r(m.2)).tidy()
}
/// When on its way by `d` something at `o` first comes as near as `r` to the piece from `a` to `b`: 0 to 1, or never. Nothing is
/// too fast for it: it goes on by what is surely free, until it touches
pub fn meets(o: V3, d: V3, a: V3, b: V3, r: f32) -> Option<f32> {
    let l = d.len(); let u = b - a; let uu = u.dot(u).max(1e-9); let gap = |t: f32| { let p = o + d * t; let k = ((p - a).dot(u) / uu).clamp(0.0, 1.0); (p - a - u * k).len() - r };
    let mut g = gap(0.0); if g <= 0.0 { return Some(0.0); } if g > l { return None; } let mut t = 0.0;
    for _ in 0..24 { t += g.max(2e-4) / l; if t > 1.0 { return None; } g = gap(t); if g < 2e-4 { return Some(t); } } None
}
fn smooth(a: f32, b: f32, x: f32) -> f32 { let t = ((x - a) / (b - a)).clamp(0.0, 1.0); t * t * (3.0 - 2.0 * t) }
/// how far behind the line the net hangs, so far from the middle and so high
pub fn behind(z: f32, y: f32) -> f32 { let c = (2.0 * z / POST - 1.0).clamp(-1.0, 1.0); let bow = |deep: f32, mid: f32| { let b = deep * (1.0 - c * c).max(0.0).powf(0.275); if c < 0.0 { b.max(deep * mid) } else { b } }; let u = ((BAR - y) / (BAR - 0.03)).clamp(0.0, 1.0).powf(1.35); mix(bow(0.56, 0.72), bow(1.1, 0.80), u) }
fn level(v: V3) -> V3 { v3(v.x, 0.0, v.z) }
impl Puck {
    pub fn flat(&self) -> V2 { v2(self.p.x, self.p.z) }
    pub fn pace(&self) -> V2 { v2(self.v.x, self.v.z) }
    /// 0 lying, 1 standing on its edge
    pub fn tilt(&self) -> f32 { (1.0 - self.turn.1.y * self.turn.1.y).max(0.0).sqrt() }
    /// how hard it is to take: in the air, on its edge, hopping
    pub fn rough(&self) -> f32 { if self.flat { 0.0 } else { (self.tilt() * 0.9 + self.p.y * 1.4 + self.v.y.abs() * 0.22).min(1.0) } }
    /// sent off lying flat, turning about its middle
    pub fn send(&mut self, v: V3, spin: f32) { self.settle(1.0); self.v = v; self.w = self.turn.1 * (spin * self.turn.1.y.signum()); self.flat = v.y <= 0.0 && self.p.y <= 0.0; }
    /// knocked up off the ice so that it tumbles: `up` metres a second, `over` how fast it turns over
    pub fn hop(&mut self, up: f32, over: f32) { let a = self.luck.next() * std::f32::consts::TAU; self.v.y = self.v.y.max(up); self.w += v3(a.cos() * over, 0.0, a.sin() * over); self.flat = false; }
    /// something quiets it: a stick on top of it, a hand
    pub fn settle(&mut self, k: f32) {
        let a = self.turn.1; let up = if a.y < 0.0 { -1.0 } else { 1.0 }; let to = v3(0.0, up, 0.0); let ax = a.cross(to); let s = ax.len(); if s > 1e-5 { self.turn = about(ax * (s.min(1.0).asin() * k / s), self.turn); }
        self.w = v3(self.w.x * (1.0 - k), self.w.y, self.w.z * (1.0 - k)); if self.tilt() < 0.05 { self.lie(); }
    }
    fn lie(&mut self) { self.roll = 0.0; let up = if self.turn.1.y < 0.0 { -1.0 } else { 1.0 }; let y = v3(0.0, up, 0.0); let x = level(self.turn.0).unit(); let x = if x.len() < 0.5 { v3(1.0, 0.0, 0.0) } else { x }; self.turn = M3(x, y, x.cross(y)); self.w = v3(0.0, self.w.y, 0.0); self.flat = self.p.y <= 0.002; }
    /// carried on a stick: it only turns
    pub fn carried(&mut self, by: f32) { self.settle(0.25); self.turn = about(v3(0.0, by, 0.0), self.turn); if self.flat { self.w = v3(0.0, 0.0, 0.0); } }
    // ---------------------------------------------------------------- pushes
    fn yields(&self, j: V3) -> V3 { let a = self.turn.1; j * (1.0 / OVER) + a * (a.dot(j) * (1.0 / ALONG - 1.0 / OVER)) }
    fn push(&mut self, arm: V3, j: V3) { self.v += j; self.w += self.yields(arm.cross(j)); }
    /// what is in its turning, for one unit of weight
    fn whirl(&self) -> f32 { let s = self.w.dot(self.turn.1); 0.5 * (OVER * (self.w.dot(self.w) - s * s) + ALONG * s * s) }
    /// how much it gives way at that point in that direction
    fn give(&self, arm: V3, n: V3) -> f32 { let q = arm.cross(n); 1.0 + q.dot(self.yields(q)) }
    /// the point furthest towards -n, and how far that is
    fn side(&self, n: V3) -> (V3, f32) {
        let a = self.turn.1; let k = -n.dot(a); let flat = -n - a * k; let l = flat.len(); let rim = if l > 1e-5 { flat * (1.0 / l) } else { v3(0.0, 0.0, 0.0) };
        (rim * (SIZE * (l / 0.12).min(1.0)) + a * (HALF * (k / 0.10).clamp(-1.0, 1.0)), SIZE * l + HALF * k.abs())
    }
    /// touched at `arm` from its middle by something with the face `n` that moves with `u`: `e` how lively, `mu` how rough. How hard it was
    pub fn strike(&mut self, arm: V3, n: V3, u: V3, e: f32, mu: f32) -> f32 {
        let at = self.v + self.w.cross(arm) - u; let into = -at.dot(n); if into <= 0.0 { return 0.0; }
        let j = (1.0 + e) * into / self.give(arm, n); let slip = at + n * into; let l = slip.len(); let mut q = n * j; if l > 1e-4 { let t = slip * (1.0 / l); q += t * -(mu * j).min(l / self.give(arm, t)); }
        let flat = self.flat; self.push(arm, q); if flat { if self.v.y > 0.12 || self.w.x.hypot(self.w.z) > 6.0 { self.flat = false; } else { self.v.y = 0.0; self.w = v3(0.0, self.w.y, 0.0); } }
        let w = self.w.len(); if w > MOST { self.w = self.w * (MOST / w); } into
    }
    // ---------------------------------------------------------------- time
    /// one sixtieth of a second for a loose puck with nobody near
    pub fn step(&mut self, dt: f32, told: &mut Vec<(Touch, f32)>) { self.fly(dt, &[], told); }
    /// and among people: what of them it struck
    pub fn fly(&mut self, dt: f32, things: &[Thing], told: &mut Vec<(Touch, f32)>) -> Option<Struck> {
        let mut n = 1 + (self.v.len() * dt / 0.045) as usize; if !self.flat { n = n.max(5).max((self.w.len() * dt / 0.07) as usize); } let h = dt / n as f32; let mut hit = None; self.path.clear(); self.path.push(self.p);
        for k in 0..n { let was = self.p; self.bit(h, told); self.path.push(self.p); if hit.is_none() && self.netted == 0 { hit = self.people(things, was, h, dt - (k + 1) as f32 * h); if hit.is_some() { self.path.push(self.p); } } }
        hit
    }
    fn bit(&mut self, h: f32, told: &mut Vec<(Touch, f32)>) {
        let was = self.p;
        if self.flat {
            let g = self.ground; let k = 1.0 - GLIDE * (1.0 + 0.9 * g) * h; self.v = v3(self.v.x * k, 0.0, self.v.z * k); self.p = v3(self.p.x + self.v.x * h, 0.0, self.p.z + self.v.z * h); self.w.y *= 1.0 - 0.6 * h; self.turn = about(self.w * h, self.turn);
            // grooves and crumbs: the faster it goes over them, the sooner it hops, tilts, and leaves its line a little
            let pace = self.v.len(); if g > 0.2 && pace > 5.0 { let rough = (g - 0.2) / 0.8; if self.luck.next() < 0.055 * rough * rough * self.temper.wild * pace * h { let (a, b) = (self.luck.next(), self.luck.both()); let (s, c) = (b * 0.05 * self.temper.wild).sin_cos(); self.v = v3(self.v.x * c - self.v.z * s, 0.0, self.v.x * s + self.v.z * c); self.hop((0.25 + 0.75 * a * a + 0.010 * pace) * self.temper.bounce.min(1.6), (2.0 + 9.0 * a) * self.temper.wild.min(1.6)); told.push((Touch::Ice, 0.7 + 1.2 * a)); } }
        }
        else {
            self.v.y -= GRAVITY * h;
            // the air: edge on it cuts through; tilted it is held up and braked, and without spin it flutters
            { let l = self.v.len(); let a = self.turn.1; let into = self.v.dot(a); self.v = self.v * (1.0 - AIR * l * h) + a * (-into * l * 2.2 * AIR * h); if l > 6.0 { let w = self.v * (1.0 / l); self.w += a.cross(w) * (into * l * 0.030 * self.temper.wild * h); } }
            self.p += self.v * h;
            // free in the air the swing stays the same, not the spin: that is why it wobbles
            let a = self.turn.1; let l = self.w * OVER + a * (a.dot(self.w) * (ALONG - OVER)); let e = self.w.dot(l); self.turn = about(self.w * h, self.turn); self.w = self.yields(l); let e1 = self.w.dot(l); if e1 > e { self.w = self.w * (e / e1).sqrt(); }
            self.ice(h, told);
        }
        if self.netted != 0 { let s = self.netted as f32; let c = self.cage[(s > 0.0) as usize]; if c.home() { self.netting(h); } else { self.with(s, 1.0); self.netting(h); self.with(s, -1.0); } return; }
        for s in [-1.0f32, 1.0] { let c = self.cage[(s > 0.0) as usize]; if (self.p.x * s) < GOAL - 4.0 && !c.off { continue; } if c.home() { self.goal(s, was, h, told); } else { let w = c.own(s, v2(was.x, was.z)); self.with(s, 1.0); self.goal(s, v3(w.x, was.y, w.y), h, told); self.with(s, -1.0); } }
        self.boards(h, told);
    }
    /// up to four places of its two edges on the ice at once
    fn ice(&mut self, h: f32, told: &mut Vec<(Touch, f32)>) {
        let a = self.turn.1; let low = if a.y > 0.0 { -1.0 } else { 1.0 }; let down = v3(0.0, -1.0, 0.0) - a * -a.y; let d = if down.len() > 0.02 { down.unit() } else { self.turn.0 }; let e = a.cross(d); let half = HALF * (a.y.abs() / 0.5).min(1.0); // its edge is worn round: it does not stand by itself, it has to roll
        let arms = [d * SIZE + a * (half * low), (d * -0.5 + e * 0.866) * SIZE + a * (half * low), (d * -0.5 - e * 0.866) * SIZE + a * (half * low), d * SIZE - a * (half * low)];
        let y = self.p.y + HALF; let deep = arms.iter().map(|q| -(y + q.y)).fold(-9.0, f32::max); if deep < -0.0004 { return; }
        // the edge bites, the flat side slides
        let up = v3(0.0, 1.0, 0.0); let bite = 0.10 + 0.12 * ((self.tilt() - 0.6) / 0.3).clamp(0.0, 1.0); let mut hard = 0.0f32; let mut want = [0.0f32; 4]; let mut got = [0.0f32; 4]; let mut drag = [v3(0.0, 0.0, 0.0); 4]; let on = arms.map(|q| -(y + q.y) > -0.0012);
        for i in 0..4 { if on[i] { let v = (self.v + self.w.cross(arms[i])).y; hard = hard.max(-v); want[i] = if v < -0.45 { -v * along(&[(0.45, 0.30), (2.0, 0.44), (9.0, 0.36)], -v) * self.temper.bounce * (1.0 + 0.20 * self.ground) } else { 0.0 }; } }
        for _ in 0..6 { for i in 0..4 { if !on[i] { continue; } let r = arms[i];
            let v = (self.v + self.w.cross(r)).y; let j = (got[i] + (want[i] - v) / self.give(r, up)).max(0.0); self.push(r, up * (j - got[i])); got[i] = j;
            let s = level(self.v + self.w.cross(r)); let l = s.len(); if l > 1e-5 { let t = s * (1.0 / l); let q = drag[i] - t * (l / self.give(r, t)); let m = q.len(); let most = bite * got[i]; let q = if m > most { q * (most / m.max(1e-9)) } else { q }; self.push(r, q - drag[i]); drag[i] = q; }
        } }
        self.p.y = (self.p.y + deep.max(0.0)).max(0.0); if hard > 0.8 { told.push((Touch::Ice, hard)); }
        // coming down on its edge along its way, it sometimes catches it, comes upright and rolls: what it turns with then it loses in speed
        let on_way = level(self.v); let pace = on_way.len(); let flat = level(self.turn.1).unit(); let mut to = up.cross(on_way).unit(); if to.dot(flat) < 0.0 { to = -to; }
        if self.roll <= 0.0 && hard > 0.5 && pace > 2.0 && self.tilt() > 0.62 && self.luck.next() < 0.70 * self.temper.wild * to.dot(flat) { self.roll = 0.35; self.v.y = self.v.y.min(0.5); }
        if self.roll > 0.0 { self.roll -= h; if pace > 1.0 { let a = self.turn.1; let ax = a.cross(to); let s = ax.len(); if s > 1e-4 { self.turn = about(ax * (s.min(1.0).asin() * (14.0 * h).min(1.0) / s), self.turn); } let w = up.cross(on_way) * (1.0 / SIZE).min(55.0 / pace); let e = self.whirl(); self.w += (w - self.w) * (12.0 * h).min(1.0); let more = self.whirl() - e; if more > 0.0 { let k = (1.0 - 2.0 * more / (pace * pace)).max(0.3).sqrt(); self.v.x *= k; self.v.z *= k; } } }
        // rubber on ice: the wobble dies, rolling costs a little
        let lean = self.tilt(); let k = 1.0 - (0.35 + 2.6 * (1.0 - lean)) * h; self.w = self.w * k; let g = 1.0 - (GLIDE + 0.55 * lean) * (1.0 + 0.5 * self.ground) * h; self.v.x *= g; self.v.z *= g; if lean > 0.8 { self.w += level(self.v).unit() * (self.luck.both() * 9.0 * h * self.temper.wild) + level(a.cross(up)) * (1.5 * h * if a.y < 0.0 { -1.0 } else { 1.0 }); }
        if lean < 0.075 && self.w.x.hypot(self.w.z) < 2.2 && self.v.y.abs() < 0.30 { self.p.y = 0.0; self.v.y = 0.0; self.lie(); self.flat = true; }
    }
    fn boards(&mut self, h: f32, told: &mut Vec<(Touch, f32)>) {
        let (d, inw) = wall(self.flat()); if d > SIZE + 0.05 { return; } let mut n = v3(inw.x, 0.0, inw.y); let (arm, far) = self.side(n); if far - d <= 0.0 { return; }
        let into = -self.v.dot(n); if into <= 0.0 { self.p += n * (far - d); return; } let late = ((far - d) / into).min(h); self.p += self.v * -late; { let (d, _) = wall(self.flat()); if d < far { self.p += n * (far - d); } } let glass = self.p.y > BOARDS; let wild = self.temper.wild; let mut arm = arm; let (u, wide) = pane(self.flat()); let edge = u.min(1.0 - u) * wide; let iron = edge < 0.05; // a pane swallows it in the middle, where it gives; by the post it is stiff
        // no board is quite even: a hard one hops off it, now and then on to its edge; at the glass it may find the iron between two panes
        if into > 4.0 { let q = ((into - 4.0) / 14.0).min(1.0) * wild; let (a, b, c) = (self.luck.next(), self.luck.both(), self.luck.both()); if glass { if iron { let (s, k) = (b * 0.5 * wild).sin_cos(); n = v3(n.x * k - n.z * s, 0.12 * c * wild, n.x * s + n.z * k).unit(); } } else if a < 0.10 + 0.30 * q { n = (n + v3(0.0, 0.03 + 0.15 * q * b.abs(), 0.0)).unit(); arm.y += HALF * 0.30 * q * c; } }
        let hard = self.strike(arm, n, v3(0.0, 0.0, 0.0), if glass { if iron { 0.38 } else { along(&[(0.05, 0.30), (0.45, 0.20)], edge) } } else { along(&[(1.0, 0.30), (6.0, 0.42), (25.0, 0.36)], into) } * self.temper.bounce.min(1.6), if glass { 0.10 } else { 0.14 });
        self.v.y = self.v.y.min(if glass { 2.5 } else { 5.5 }); self.p += self.v * late; self.p.y = self.p.y.max(0.0); if hard > 0.8 { told.push((if glass { Touch::Glass } else { Touch::Board }, hard)); }
    }
    // ---------------------------------------------------------------- the goals
    /// seen from a goal that has been moved (1), and from the rink again (-1)
    fn with(&mut self, s: f32, way: f32) {
        let c = self.cage[(s > 0.0) as usize]; let q = self.flat(); let r = if way > 0.0 { c.own(s, q) } else { c.rink(s, q) }; let u = c.at(s, if way > 0.0 { q } else { r }); let m = about(v3(0.0, c.a * way, 0.0), M3::default()); let t = |v: V3| m.0 * v.x + m.1 * v.y + m.2 * v.z;
        let u = v3(u.x, 0.0, u.y); if way > 0.0 { self.v = t(self.v - u); } else { self.v = t(self.v) + u; } self.w = t(self.w); self.turn = M3(t(self.turn.0), t(self.turn.1), t(self.turn.2)); self.p = v3(r.x, self.p.y, r.y);
    }
    fn goal(&mut self, s: f32, was: V3, h: f32, told: &mut Vec<(Touch, f32)>) {
        let (x, x0) = (self.p.x * s - GOAL, was.x * s - GOAL); if !(-0.3..1.4).contains(&x) && !(-0.3..1.4).contains(&x0) || self.p.z.abs() > 1.3 || self.p.y > BAR + 0.2 { return; }
        // posts and bar: iron, it rings off them
        let y = HALF; let way = self.p - was; for q in [-POST - 0.02, POST + 0.02] { let (a, b) = (v3(s * GOAL, 0.0, q), v3(s * GOAL, BAR + 0.02, q)); if let Some(t) = meets(was + v3(0.0, y, 0.0), way, a, b, PIPE + TRUE) { self.ring(was, t, a, b, h, told); } }
        { let (a, b) = (v3(s * GOAL, BAR + 0.02, -POST), v3(s * GOAL, BAR + 0.02, POST)); let way = self.p - was; if was.y > BAR - 0.5 && let Some(t) = meets(was + v3(0.0, y, 0.0), way, a, b, PIPE + TRUE) { self.ring(was, t, a, b, h, told); } }
        let (x, z) = (self.p.x * s - GOAL, self.p.z);
        if x0 <= 0.0 && x > 0.0 && z.abs() < POST && self.p.y < BAR { self.netted = s as i8; told.push((Touch::Goal(s as i8), self.v.len())); return; }
        // the net from outside: roof, sides and back give, and it drops off them
        let deep = if self.p.y > 0.6 { 0.75 } else { 1.05 };
        if x > 0.0 && x < deep && z.abs() < 0.96 && self.p.y < BAR {
            let was_in = x0 > 0.0 && x0 < deep && was.z.abs() < 0.96 && was.y < BAR; let hard = self.v.len();
            if !was_in {
                let n = if was.y >= BAR { self.p.y = BAR; self.v.x += s * 0.6; v3(s * 0.12, 1.0, 0.0) } else if x0 < deep { self.p.z = 0.97 * z.signum(); v3(0.0, 0.0, z.signum()) } else { self.p.x = s * (GOAL + deep); v3(s, 0.0, 0.0) }; let arm = self.side(n).0; self.strike(arm, n.unit(), v3(0.0, 0.0, 0.0), 0.10, 0.45);
            } else if z.abs() > 0.7 { self.p.z = 0.97 * z.signum(); } else { self.p.x = s * (GOAL + deep + 0.02); }
            if hard > 1.0 { told.push((Touch::Net, hard)); }
        }
    }
    /// iron from `a` to `b`, met after the part `t` of the way from `was`
    fn ring(&mut self, was: V3, t: f32, a: V3, b: V3, h: f32, told: &mut Vec<(Touch, f32)>) {
        let p = was.mix(self.p, t); let c = p + v3(0.0, HALF, 0.0); let u = b - a; let k = ((c - a).dot(u) / u.dot(u)).clamp(0.0, 1.0); let d = c - a - u * k; let d = d - u * (d.dot(u) / u.dot(u)); let l = d.len(); if l < 1e-5 { return; } let n = d * (1.0 / l); let x = self.turn.1; let q = -n - x * -n.dot(x); let arm = q.unit() * TRUE + x * (HALF * 0.25 * self.luck.both() * self.temper.wild);
        let hard = self.strike(arm, n, v3(0.0, 0.0, 0.0), 0.60, 0.20); if hard > 0.0 { self.v.y = self.v.y.min(7.0); self.p = p + n * ((PIPE + TRUE - l).max(0.0) + 5e-4) + self.v * (h * (1.0 - t)); self.p.y = self.p.y.max(0.0); if self.p.y <= 0.0 && self.v.y < 0.0 { self.v.y = 0.0; } } if hard > 1.0 { told.push((Touch::Post, hard)); }
    }
    /// in the goal: the net stretches, takes its speed and lets it fall
    fn netting(&mut self, h: f32) {
        let s = self.netted as f32; let (x, z) = (self.p.x * s - GOAL, self.p.z); let up = self.p.y + HALF; let z_ = z.signum();
        // the net hangs from the bow above to the pipe on the ice; near the iron it hardly gives, in the middle a hand or two
        let wall = behind(z.abs() + 0.5 * SIZE, up).min(behind(z.abs(), up)) - SIZE; let loose = smooth(0.06, 0.40, up) * (1.0 - smooth(0.85, 1.18, up)); let mut soft = 0.0f32;
        let mut pull = |over: f32, v: &mut f32, way: f32| if over > 0.0 { *v += way * (-over * 900.0 - *v * way * 34.0) * h; soft = soft.max(over); };
        { let mut vx = self.v.x * s; pull(x - wall, &mut vx, 1.0); self.v.x = vx * s; } let aside = POST - 0.03 - SIZE; if x > 0.10 { pull(z.abs() - aside, &mut self.v.z, z_); } pull(up + 0.03 - BAR + HALF, &mut self.v.y, 1.0);
        if soft > 0.0 { let k = 1.0 - 9.0 * h; self.w = self.w * k; self.v = self.v * k; } if self.p.y < 0.05 { let k = 1.0 - 2.6 * h; self.v.x *= k; self.v.z *= k; }
        let far = wall + 0.27 * loose; if x > far { let to = x.min(far.max(x - 0.6 * h - self.v.x.abs() * h)); self.p.x = s * (GOAL + to.max(0.03)); if self.v.x * s > 0.0 { self.v.x *= -0.10; } } let x = self.p.x * s; if x < GOAL + 0.10 && self.v.x * s < 0.0 { self.v.x *= -0.15; self.p.x = s * x.max(GOAL + 0.03); } let most = aside + 0.16 * loose * smooth(0.1, 0.4, x - GOAL); if self.p.z.abs() > most { self.p.z = most * z_; if self.v.z * z_ > 0.0 { self.v.z *= -0.10; } } if self.p.y > BAR - 2.0 * HALF { self.p.y = BAR - 2.0 * HALF; self.v.y = self.v.y.min(0.0); }
    }
    // ---------------------------------------------------------------- people
    /// `was`: where it was before this bit, `h` how long the bit, `left` what then remains of the sixtieth (the things are where they will be at its end): whatever it met first on the way, there it is struck, and it goes on from there
    fn people(&mut self, things: &[Thing], was: V3, h: f32, left: f32) -> Option<Struck> {
        let up = v3(0.0, HALF, 0.0); let (o, c) = (was + up, self.p + up); let mut first: Option<(f32, usize)> = None;
        for (k, t) in things.iter().enumerate() {
            // seen from the thing, which moves as well: at the end of the bit it is where it is now
            let way = c - o - t.v * h; let o = o + t.v * (h + left); let r = t.r + TRUE;
            let at = match t.kind {
                // a blade, a skate: an upright plate on the ice, seen from above
                Touch::Blade | Touch::Skate => { let f = |v: V3| v3(v.x, 0.0, v.z); let Some(q) = meets(f(o), f(way), f(t.a), f(t.b), r) else { continue; }; let y = o.y + way.y * q; let low = t.a.y.min(t.b.y); if y > t.a.y.max(t.b.y) + if t.kind == Touch::Blade { 0.075 } else { 0.11 } || y < low - 0.16 { continue; } q }
                _ => { let Some(q) = meets(o, way, t.a, t.b, r) else { continue; }; q } };
            if first.is_none_or(|q| at < q.0) { let n = { let p = o + way * at; let d = t.b - t.a; let k = ((p - t.a).dot(d) / d.dot(d).max(1e-6)).clamp(0.0, 1.0); p - (t.a + d * k) }; if (self.v - t.v).dot(n) < 0.0 { first = Some((at, k)); } }
        }
        let (at, k) = first?; let t = things[k]; let flat = matches!(t.kind, Touch::Blade | Touch::Skate);
        let p = o + t.v * (h + left) + (c - o - t.v * h) * at; let d = t.b - t.a; let n = if flat { let e = v2(d.x, d.z); let k = (v2(p.x - t.a.x, p.z - t.a.z).dot(e) / e.dot(e).max(1e-6)).clamp(0.0, 1.0); let q = t.a + d * k; v3(p.x - q.x, 0.0, p.z - q.z) } else { let k = ((p - t.a).dot(d) / d.dot(d).max(1e-6)).clamp(0.0, 1.0); p - (t.a + d * k) };
        let l = n.len(); if l < 1e-5 { return None; } let n = n * (1.0 / l); let over = (t.r + TRUE - l).max(0.0);
        let was = self.v; let wild = self.temper.wild; let (a, b, c) = (self.luck.next(), self.luck.both(), self.luck.both());
        let (e, mu, up_, off) = match t.kind { Touch::Blade => (0.22, 0.35, 0.02 + 0.24 * a * a, 0.35), Touch::Skate => (0.32, 0.25, 0.14 * a * a, 0.30), Touch::Leg => (0.20, 0.35, 0.10 * c, 0.25), Touch::Pad => (0.26, 0.35, 0.06 * c, 0.25), _ => (0.08, 0.45, 0.0, 0.2) };
        let m = (n + v3(0.0, up_ * wild, 0.0)).unit(); let axis = self.turn.1; let q = -m - axis * -m.dot(axis); let arm = q.unit() * TRUE + axis * (HALF * off * b * wild); let hard = self.strike(arm, m, t.v, e, mu); if hard <= 0.0 { return None; } self.v.y = self.v.y.min(5.5);
        // from where it touched, the rest of the bit with its new pace
        self.p = p - t.v * (h * (1.0 - at) + left) - up + level(n) * (over + 5e-4) + self.v * (h * (1.0 - at)); self.p.y = self.p.y.max(0.0); if self.p.y <= 0.0 && self.v.y < 0.0 { self.v.y = 0.0; }
        let mut none = vec![]; self.boards(h, &mut none); Some(Struck { kind: t.kind, who: t.who, hard, was })
    }
}
