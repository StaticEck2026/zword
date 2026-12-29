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
pub enum Touch { Board, Glass, Post, Net, Ice, Goal(i8), Blade, Skate, Leg, Trunk }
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
    pub roll: f32, pub luck: Dice, pub temper: Temper }
impl Default for Puck { fn default() -> Self { Puck { p: v3(0.0, 0.0, 0.0), v: v3(0.0, 0.0, 0.0), turn: M3::default(), w: v3(0.0, 0.0, 0.0), netted: 0, flat: true, roll: 0.0, luck: Dice(0x1d872b41), temper: Temper::default() } } }
fn about(w: V3, m: M3) -> M3 { // turned by w, a small turn
    let a = w.len(); if a < 1e-7 { return m; } let u = w * (1.0 / a); let (s, c) = a.sin_cos(); let r = |q: V3| q * c + u.cross(q) * s + u * (u.dot(q) * (1.0 - c)); M3(r(m.0), r(m.1), r(m.2)).tidy()
}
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
        let mut n = 1 + (self.v.len() * dt / 0.045) as usize; if !self.flat { n = n.max(5).max((self.w.len() * dt / 0.07) as usize); } let h = dt / n as f32; let mut hit = None;
        for _ in 0..n { self.bit(h, told); if hit.is_none() && self.netted == 0 { hit = self.people(things); } }
        hit
    }
    fn bit(&mut self, h: f32, told: &mut Vec<(Touch, f32)>) {
        let was = self.p;
        if self.flat { let k = 1.0 - GLIDE * h; self.v = v3(self.v.x * k, 0.0, self.v.z * k); self.p = v3(self.p.x + self.v.x * h, 0.0, self.p.z + self.v.z * h); self.w.y *= 1.0 - 0.6 * h; self.turn = about(self.w * h, self.turn); }
        else {
            self.v.y -= GRAVITY * h; self.v = self.v * (1.0 - AIR * self.v.len() * h); self.p += self.v * h;
            // free in the air the swing stays the same, not the spin: that is why it wobbles
            let a = self.turn.1; let l = self.w * OVER + a * (a.dot(self.w) * (ALONG - OVER)); let e = self.w.dot(l); self.turn = about(self.w * h, self.turn); self.w = self.yields(l); let e1 = self.w.dot(l); if e1 > e { self.w = self.w * (e / e1).sqrt(); }
            self.ice(h, told);
        }
        if self.netted != 0 { self.netting(h); return; }
        for s in [-1.0f32, 1.0] { self.goal(s, was, told); }
        self.boards(told);
    }
    /// up to four places of its two edges on the ice at once
    fn ice(&mut self, h: f32, told: &mut Vec<(Touch, f32)>) {
        let a = self.turn.1; let low = if a.y > 0.0 { -1.0 } else { 1.0 }; let down = v3(0.0, -1.0, 0.0) - a * -a.y; let d = if down.len() > 0.02 { down.unit() } else { self.turn.0 }; let e = a.cross(d); let half = HALF * (a.y.abs() / 0.5).min(1.0); // its edge is worn round: it does not stand by itself, it has to roll
        let arms = [d * SIZE + a * (half * low), (d * -0.5 + e * 0.866) * SIZE + a * (half * low), (d * -0.5 - e * 0.866) * SIZE + a * (half * low), d * SIZE - a * (half * low)];
        let y = self.p.y + HALF; let deep = arms.iter().map(|q| -(y + q.y)).fold(-9.0, f32::max); if deep < -0.0004 { return; }
        // the edge bites, the flat side slides
        let up = v3(0.0, 1.0, 0.0); let bite = 0.10 + 0.12 * ((self.tilt() - 0.6) / 0.3).clamp(0.0, 1.0); let mut hard = 0.0f32; let mut want = [0.0f32; 4]; let mut got = [0.0f32; 4]; let mut drag = [v3(0.0, 0.0, 0.0); 4]; let on = arms.map(|q| -(y + q.y) > -0.0012);
        for i in 0..4 { if on[i] { let v = (self.v + self.w.cross(arms[i])).y; hard = hard.max(-v); want[i] = if v < -0.45 { -v * along(&[(0.45, 0.30), (2.0, 0.44), (9.0, 0.36)], -v) * self.temper.bounce } else { 0.0 }; } }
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
        let lean = self.tilt(); let k = 1.0 - (0.35 + 2.6 * (1.0 - lean)) * h; self.w = self.w * k; let g = 1.0 - (GLIDE + 0.55 * lean) * h; self.v.x *= g; self.v.z *= g; if lean > 0.8 { self.w += level(self.v).unit() * (self.luck.both() * 9.0 * h * self.temper.wild) + level(a.cross(up)) * (1.5 * h * if a.y < 0.0 { -1.0 } else { 1.0 }); }
        if lean < 0.075 && self.w.x.hypot(self.w.z) < 2.2 && self.v.y.abs() < 0.30 { self.p.y = 0.0; self.v.y = 0.0; self.lie(); self.flat = true; }
    }
    fn boards(&mut self, told: &mut Vec<(Touch, f32)>) {
        let (d, inw) = wall(self.flat()); if d > SIZE + 0.05 { return; } let mut n = v3(inw.x, 0.0, inw.y); let (arm, far) = self.side(n); if far - d <= 0.0 { return; }
        self.p += n * (far - d); let into = -self.v.dot(n); if into <= 0.0 { return; } let glass = self.p.y > BOARDS; let wild = self.temper.wild; let mut arm = arm;
        // no board is quite even: a hard one hops off it, now and then on to its edge; at the glass it may find the iron between two panes
        if into > 4.0 { let q = ((into - 4.0) / 14.0).min(1.0) * wild; let (a, b, c) = (self.luck.next(), self.luck.both(), self.luck.both()); if glass { if a < 0.10 { let (s, k) = (b * 0.5 * wild).sin_cos(); n = v3(n.x * k - n.z * s, 0.12 * c * wild, n.x * s + n.z * k).unit(); } } else if a < 0.10 + 0.30 * q { n = (n + v3(0.0, 0.03 + 0.15 * q * b.abs(), 0.0)).unit(); arm.y += HALF * 0.30 * q * c; } }
        let hard = self.strike(arm, n, v3(0.0, 0.0, 0.0), if glass { 0.24 } else { along(&[(1.0, 0.30), (6.0, 0.42), (25.0, 0.36)], into) } * self.temper.bounce.min(1.6), if glass { 0.10 } else { 0.14 });
        self.v.y = self.v.y.min(if glass { 2.5 } else { 5.5 }); if hard > 0.8 { told.push((if glass { Touch::Glass } else { Touch::Board }, hard)); }
    }
    // ---------------------------------------------------------------- the goals
    fn goal(&mut self, s: f32, was: V3, told: &mut Vec<(Touch, f32)>) {
        let (x, x0) = (self.p.x * s - GOAL, was.x * s - GOAL); if !(-0.3..1.4).contains(&x) || self.p.z.abs() > 1.3 || self.p.y > BAR + 0.2 { return; }
        // posts and bar: iron, it rings off them
        for q in [-POST - 0.02, POST + 0.02] { if self.p.y < BAR { self.ring(v3(x * s, 0.0, self.p.z - q), told); } }
        if self.p.z.abs() < POST { self.ring(v3(x * s, self.p.y + HALF - BAR - 0.02, 0.0), told); }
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
    /// `d`: from the middle of the pipe to the puck, square to the pipe
    fn ring(&mut self, d: V3, told: &mut Vec<(Touch, f32)>) {
        let r = PIPE + TRUE; let l = d.len(); if l >= r || l < 1e-5 { return; } let n = d * (1.0 / l); let a = self.turn.1; let q = -n - a * -n.dot(a); let arm = q.unit() * TRUE + a * (HALF * 0.25 * self.luck.both() * self.temper.wild);
        let hard = self.strike(arm, n, v3(0.0, 0.0, 0.0), 0.60, 0.20); if hard > 0.0 { self.p += n * (r - l); self.p.y = self.p.y.max(0.0); self.v.y = self.v.y.min(7.0); if self.p.y <= 0.0 && self.v.y < 0.0 { self.v.y = 0.0; } } if hard > 1.0 { told.push((Touch::Post, hard)); }
    }
    /// in the goal: the net stretches, takes its speed and lets it fall
    fn netting(&mut self, h: f32) {
        let s = self.netted as f32; let y = (self.p.y / BAR).clamp(0.0, 1.0); let (x, z) = (self.p.x * s - GOAL, self.p.z); let deep = mix(0.90, 0.50, y) * (1.0 - 0.22 * (z / POST).abs()); let mut soft = 0.0f32;
        let mut pull = |over: f32, v: &mut f32, way: f32| if over > 0.0 { *v += way * (-over * 900.0 - *v * way * 34.0) * h; soft = soft.max(over); }; { let mut vx = self.v.x * s; pull(x - deep, &mut vx, 1.0); self.v.x = vx * s; } let z_ = z.signum(); pull(z.abs() - 0.87, &mut self.v.z, z_); pull(self.p.y - 1.08, &mut self.v.y, 1.0);
        if soft > 0.0 { let k = 1.0 - 9.0 * h; self.w = self.w * k; self.v = self.v * k; } if self.p.y < 0.05 { let k = 1.0 - 2.6 * h; self.v.x *= k; self.v.z *= k; }
        let x = self.p.x * s; let far = GOAL + deep + 0.28; if x > far { self.p.x = s * far; self.v.x *= -0.10; } if x < GOAL + 0.10 && self.v.x * s < 0.0 { self.v.x *= -0.15; self.p.x = s * x.max(GOAL + 0.03); } self.p.z = self.p.z.clamp(-0.94, 0.94); self.p.y = self.p.y.min(1.16);
    }
    // ---------------------------------------------------------------- people
    fn people(&mut self, things: &[Thing]) -> Option<Struck> {
        let c = self.p + v3(0.0, HALF, 0.0);
        for t in things {
            let d = t.b - t.a; let (n, over) = match t.kind {
                // a blade, a skate: an upright plate on the ice, seen from above
                Touch::Blade | Touch::Skate => { let e = v2(d.x, d.z); let k = (v2(c.x - t.a.x, c.z - t.a.z).dot(e) / e.dot(e).max(1e-6)).clamp(0.0, 1.0); let q = t.a + d * k; let w = v2(c.x - q.x, c.z - q.z); let l = w.len(); if l >= t.r + TRUE || l < 1e-5 || c.y > q.y + if t.kind == Touch::Blade { 0.075 } else { 0.11 } || c.y < q.y - 0.16 { continue; } (v3(w.x / l, 0.0, w.y / l), t.r + TRUE - l) }
                _ => { let k = ((c - t.a).dot(d) / d.dot(d).max(1e-6)).clamp(0.0, 1.0); let w = c - (t.a + d * k); let l = w.len(); if l >= t.r + TRUE || l < 1e-5 { continue; } (w * (1.0 / l), t.r + TRUE - l) }
            };
            if (self.v - t.v).dot(n) >= 0.0 { continue; } let was = self.v; let wild = self.temper.wild; let (a, b, c) = (self.luck.next(), self.luck.both(), self.luck.both());
            let (e, mu, up, off) = match t.kind { Touch::Blade => (0.22, 0.35, 0.02 + 0.24 * a * a, 0.35), Touch::Skate => (0.32, 0.25, 0.14 * a * a, 0.30), Touch::Leg => (0.20, 0.35, 0.10 * c, 0.25), _ => (0.08, 0.45, 0.0, 0.2) };
            let n = (n + v3(0.0, up * wild, 0.0)).unit(); let axis = self.turn.1; let q = -n - axis * -n.dot(axis); let arm = q.unit() * TRUE + axis * (HALF * off * b * wild); let hard = self.strike(arm, n, t.v, e, mu); if hard <= 0.0 { continue; } self.v.y = self.v.y.min(5.5); self.p += level(n) * over; self.p.y = self.p.y.max(0.0); if self.p.y <= 0.0 && self.v.y < 0.0 { self.v.y = 0.0; }
            return Some(Struck { kind: t.kind, who: t.who, hard, was });
        }
        None
    }
}
