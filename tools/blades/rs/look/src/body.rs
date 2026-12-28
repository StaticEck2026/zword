//! What each skater's body does from picture to picture: skating strokes in time with his speed, leaning into turns,
//! and soft ways from one movement to the next.
#[allow(unused_imports)] use crate::prelude::*;
use crate::doll::*;
use crate::moves::{Moves, ONCE, SLAP, WRIST, BACKHAND, PASS, DEKE, TURN as CORNER};

const TURNS: f32 = core::f32::consts::TAU;
#[derive(Clone, Copy)]
pub struct Body { plain: bool,  /** where he looks, clockwise from the right */ pub heading: f32, spin: f32, v: f32, stroke: f32, push: f32, dribble: f32, hop: f32, sprint: f32, /** where he looks ahead of his skates */ look: f32, /** how hard he goes round, to the right or left */ curve: f32, wide: f32, mid: f32, /** the puck: beside the blade, and how high the blade is over it */ pub puck: (f32, f32), shown: Pose, off: Pose, mode: usize, at: (f32, f32), known: bool }
impl Default for Body { fn default() -> Body { Body { plain: false, heading: 0.0, spin: 0.0, v: 0.0, stroke: 0.0, push: 0.0, dribble: 0.0, hop: 0.0, sprint: 0.0, look: 0.0, curve: 0.0, wide: 0.0, mid: 4.0, puck: (0.0, 0.0), shown: BASE, off: [0.0; N], mode: 0, at: (0.0, 0.0), known: false } } }
/// the shorter way round
fn wrap(a: f32) -> f32 { (a + TURNS / 2.0).rem_euclid(TURNS) - TURNS / 2.0 }
fn soft(x: f32) -> f32 { let x = x.clamp(0.0, 1.0); x * x * (3.0 - 2.0 * x) }
/// What the game says about him in this picture
pub struct Told { pub at: (f32, f32), pub dir: i32, /** finer than the direction, or below 0 */ pub way: f32, /** where he wants to go, or below 0 */ pub want: f32, pub keys: bool, pub brake: bool, pub sprint: bool, pub puck: bool, pub hops: bool, /** none of the special movements */ pub plain: bool }
impl Body {
    pub fn forget(&mut self) { self.known = false }
    /// led by the view, not by the game
    pub fn plain(&self) -> bool { self.plain }
    /// how fast he is, dots per picture
    pub fn speed(&self) -> f32 { self.v }
    pub fn step(&mut self, i: usize, t: &Told, moves: &Moves, now: i32) {
        // the wide deke and the tight corner are done by the same body that skates
        self.plain = t.plain;
        let own = if t.plain { None } else { moves.now(i) }; let wide = own.as_ref().map_or(false, |g| g.n == DEKE); let go = own.filter(|g| g.n != DEKE && g.n != CORNER);
        let mut to = if t.way >= 0.0 { t.way } else { t.dir as f32 } * TURNS / 8.0;
        if let Some(y) = go.as_ref().and_then(|g| g.away) { to = y as f32 * TURNS / 8.0 }
        let (dx, dy) = (t.at.0 - self.at.0, t.at.1 - self.at.1); self.at = t.at;
        let first = !self.known || dx.abs() + dy.abs() > 20.0;
        if first { *self = Body { heading: to, at: t.at, known: true, stroke: i as f32 * 0.17, ..Body::default() } }
        else {
            let turn = wrap(to - self.heading); let turn = (turn * if t.way >= 0.0 { 0.6 } else { 0.24 }).clamp(-0.42, 0.42);
            self.heading = wrap(self.heading + turn); self.spin += (turn - self.spin) * 0.22;
            self.v += ((dx * dx + dy * dy).sqrt() - self.v) * 0.3;
        }
        // eyes first, then shoulders, then hips and skates
        let look = if t.want >= 0.0 && !t.brake { wrap(t.want * TURNS / 8.0 - self.heading).clamp(-1.25, 1.25) } else { 0.0 };
        self.look += (look - self.look) * 0.24;
        self.curve += ((self.spin * self.v * 3.4).clamp(-1.0, 1.0) - self.curve) * 0.2;
        self.wide += (if wide { 1.0 } else { 0.0 } - self.wide) * 0.16;
        self.mid += ((3.4 * (1.0 - self.wide) + self.look * 4.5 + self.curve * 4.5).clamp(-6.0, 7.5) - self.mid) * 0.12;
        let push = if (t.keys || t.way < 0.0 && self.v > 0.4) && !t.brake { (self.v / 0.8 + 0.4).min(1.0) } else { 0.0 };
        self.push += (push - self.push) * 0.1;
        self.sprint += (if t.sprint { 1.0 } else { 0.0 } - self.sprint) * 0.15;
        // he finishes the stroke he has begun
        if self.push > 0.03 { self.stroke = (self.stroke + (0.013 + 0.0082 * self.v) * (1.0 + 0.45 * self.sprint + 0.3 * self.curve.abs()) + 0.16 * (self.spin.abs() - 0.06).max(0.0)).rem_euclid(1.0) }
        self.dribble = (self.dribble + 0.023 + 0.0035 * self.v + 0.004 * self.wide).rem_euclid(1.0);
        self.play();
        self.hop += (if t.hops { 1.0 } else { 0.0 } - self.hop) * 0.3;
        let (mode, target) = match &go { Some(g) => (g.n + 1, g.pose), None => (0, self.skating(t.puck, now, i)) };
        if first { self.mode = mode; self.off = [0.0; N] }
        if mode != self.mode {
            // the way over: what is still different fades
            self.mode = mode; self.off = core::array::from_fn(|k| self.shown[k] - target[k]);
            for k in [YAW, TURN, ROLL] { self.off[k] = wrap(self.off[k]) }
            self.off[STICK] = 0.0; if self.off[LAY].abs() > 0.8 { self.off[LAY] *= 0.6 }
        }
        let quick = matches!(mode.wrapping_sub(1), ONCE | SLAP | WRIST | BACKHAND | PASS);
        for v in &mut self.off { *v *= if quick { 0.66 } else { 0.8 } }
        self.shown = core::array::from_fn(|k| target[k] + self.off[k]);
    }
    /// where the blade is across him: the puck's place and which side of it he plays
    fn reach(&self, v: f32) -> f32 { let wide = self.wide; let far = (4.6 - 1.2 * v.min(1.0)) * (1.0 - 0.45 * self.curve.abs()) * (1.0 - wide) + 9.0 * wide; self.mid + far * (self.dribble * TURNS).sin() - self.puck.0 }
    fn play(&mut self) {
        // the puck runs to the right for half the time, then to the left; shortly before it turns back the blade is on the other side
        let d = (self.dribble + 0.25).rem_euclid(1.0); let half = (d * 2.0).fract(); let side = if d < 0.5 { 1.0 } else { -1.0 };
        let over = ((half - 0.74) / 0.24).clamp(0.0, 1.0);
        self.puck = (side * 2.9 * (1.0 - 2.0 * soft(over)), 2.6 * (over * TURNS / 2.0).sin());
    }
    fn skating(&self, puck: bool, now: i32, i: usize) -> Pose {
        let (a, v) = (self.push, (self.v / 2.6).min(1.2)); let mut p = BASE;
        // one leg after the other: out and back over the ice, up, and forward again close to it
        let leg = |s: f32| { let u = s.rem_euclid(1.0) / 0.62; if u >= 1.0 { return (0.0, 0.0, 0.0) } let e = (u * TURNS / 2.0).sin(); (e * e * (1.35 - 0.35 * e), e * (1.0 - u), soft((u - 0.42) / 0.24) * (1.0 - soft((u - 0.8) / 0.2))) };
        let (l, r) = (leg(self.stroke), leg(self.stroke + 0.5));
        let long = 6.2 + 2.6 * v;
        let (bow, hard) = (self.curve, self.curve.abs()); let pivot = (self.spin * 6.0).clamp(-1.0, 1.0) * (1.0 - v).max(0.0);
        for (s, me, other, f, pitch, turn, x) in [(-1.0f32, l, r, FL, PL, TL, -0.8f32), (1.0, r, l, FR, PR, TR, 1.4)] {
            // gliding: one skate a little before the other, knees soft
            let still = x + v * (1.0 - a) * 1.2 * s;
            p[f] = still + a * (-long * me.0 + 2.2 * other.0 - x * 0.4);
            p[f + 1] = s * (2.2 + a * (2.6 * me.1 - 0.5 * other.0));
            p[f + 2] = a * 2.3 * me.2;
            // round a corner: the outer skate steps over the inner one, which pushes away under the body
            let outer = if bow * s < 0.0 { 1.0 } else { 0.0 }; let inner = 1.0 - outer;
            p[f] += hard * (outer * (2.6 * a * other.0 - 1.3) + inner * 1.5);
            p[f + 1] += bow * a * outer * 4.6 * other.0 - s * hard * a * inner * (2.6 * me.1 + 3.4 * me.0) - s * hard * inner * 0.5;
            p[f + 2] += hard * a * outer * 1.1 * other.1 * (1.0 - other.0).max(0.0);
            p[pitch] = a * 0.62 * me.2; p[turn] = s * a * 0.5 * me.1 * (1.0 - hard * inner) + self.look * if self.look * s > 0.0 { 0.55 } else { 0.2 } + pivot * if pivot * s > 0.0 { 0.5 } else { 0.0 };
        }
        let side = l.0 - r.0;
        p[HIP] = 13.2 - 0.75 * v - a * 0.55 * (l.0 + r.0) + if v < 0.05 { 0.22 * ((now + i as i32 * 23) as f32 / 26.0).sin() } else { 0.0 } + self.hop * 0.3 - 1.0 * hard - 0.7 * self.look.abs() * v - 0.8 * self.wide;
        p[SWAY] = a * 0.55 * side; p[TILT] = a * 0.05 * side; p[TWIST] = a * 0.13 * side; p[HYAW] = -a * 0.08 * side + self.look * 0.62; p[TWIST] += self.look * 0.4 + self.curve * 0.12; p[TILT] -= self.curve * 0.07;
        p[LEAN] = 0.2 + 0.16 * v + 0.08 * a + 0.1 * self.sprint; p[NOD] = 1.0 + 0.4 * v;
        p[ROLL] = (self.curve * 0.4 + self.look * 0.07 * v).clamp(-0.45, 0.45);
        p[RISE] = self.hop * 2.6;
        // the stick: with the puck it plays from side to side, without it swings along
        let w = (self.dribble * TURNS).sin();
        if puck {
            // stickhandling: the blade pushes the puck across, hops over it and brings it back from the other side
            let q = self.reach(v); let side = self.puck.0;
            p[BLADE] = 14.2 - 0.12 * (q - 2.0).abs(); p[BLADE + 1] = q; p[BLADE + 2] = 0.8 + self.puck.1; p[TURN] = -side * 0.1;
            p[GRIP] = 4.6; p[GRIP + 1] = 2.7 - 0.16 * (q - 3.0); p[GRIP + 2] = 13.6;
            // a wide one is sold with hips, shoulders and head
            p[TILT] += self.wide * 0.24 * w; p[TWIST] += self.wide * 0.34 * w + 0.05 * w; p[HYAW] -= self.wide * 0.6 * w; p[SWAY] -= self.wide * 1.1 * w; p[NOD] += self.wide * 0.4;
            p[FL + 1] -= self.wide * (1.2 - 0.6 * w); p[FR + 1] += self.wide * (1.2 + 0.6 * w);
        }
        else { p[BLADE] = 14.0 + a * 0.8 * side; p[BLADE + 1] = 6.0 - a * 1.6 * side; p[BLADE + 2] = 0.8 + a * 0.5 * side.abs() * v; p[GRIP + 1] = 2.6 - a * 0.7 * side; p[GRIP + 2] = 13.9 - 0.7 * v }
        // from the side a way across must be seen: farther from us is higher, nearer is lower
        if puck { p[BLADE + 2] -= (p[BLADE + 1] - 3.0) * 0.24 * self.heading.cos() }
        let q: [f32; 3] = core::array::from_fn(|k| p[BLADE + k] - p[GRIP + k]);
        for k in 0..3 { p[HL + k] = p[GRIP + k]; p[HR + k] = p[GRIP + k] + q[k] * 0.275 }
        p
    }
    pub fn pose(&self) -> &Pose { &self.shown }
    /// is the blade where the puck could lie against it?
    pub fn low(&self) -> bool { self.shown[BLADE + 2] < 6.5 && self.shown[STICK] > 0.5 && self.shown[LAY].abs() < 0.3 }
}
