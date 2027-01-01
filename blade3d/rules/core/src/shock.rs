//! A push does not stop the animation and does not wait for a fall: it runs through the body where it met him. Trunk, head, arms, hips and
//! feet are weights on springs, his muscles, that hang on what he is doing just then. The blow makes them fast; they give way, pull back,
//! swing once, and if it was hard one foot goes out to catch him. Nothing here is drawn, it is all worked out from the push.
use super::*;
/// weight on a spring: where it is off to, how fast
#[derive(Clone, Copy, Default, Debug)]
struct Sway { at: f32, v: f32 }
impl Sway { fn go(&mut self, pull: f32, damp: f32, h: f32) { self.v += (-pull * pull * self.at - 2.0 * damp * pull * self.v) * h; self.at += self.v * h; } fn quiet(&self) -> bool { self.at.abs() < 0.002 && self.v.abs() < 0.01 } }
#[derive(Clone, Default, Debug)]
pub struct Shock { n: u32, seen: bool, trunk: [Sway; 3], head: [Sway; 3], hips: [Sway; 2], sink: Sway, arms: [[Sway; 3]; 2], /// the foot that catches him: which, where to, how long ago
    step: Option<(usize, V2, f32)>, awake: bool, /// from the debug mode: how much he gives way
    pub give: f32 }
impl Shock {
    pub fn new() -> Shock { Shock { give: 1.0, ..Default::default() } }
    /// a push `v` as he sees it (to his left, backwards), so high up, so far to his left
    pub fn hit(&mut self, v: V2, high: f32, side: f32, standing: bool) {
        let l = v.len(); if l < 0.25 { return; } let v = v * (9.0 / l).min(1.0) * self.give; let l = v.len(); self.awake = true;
        // the further above the hips it meets him, the more it bends him; off his middle it turns him
        let arm = ((high - 0.80) / 0.35).clamp(-0.6, 1.3); self.trunk[0].v += v.x * 0.84 * arm; self.trunk[1].v += v.y * 0.84 * arm; self.trunk[2].v += (side * v.y * 4.6).clamp(-6.0, 6.0);
        // the head stays behind for a moment, hips go with it a little, the knees take some of it
        for k in 0..2 { let q = [v.x, v.y][k]; self.head[k].v -= q * 0.70; self.hips[k].v += q * 0.11; } self.head[2].v -= self.trunk[2].v * 0.25; self.sink.v -= 0.085 * l;
        // the arms are left behind, and fly up
        for k in 0..2 { let near = if (k == 0) == (side > 0.0) { 1.15 } else { 0.85 }; self.arms[k][0].v -= v.x * 0.30 * near; self.arms[k][1].v -= v.y * 0.30 * near; self.arms[k][2].v += 0.085 * l * near; }
        if standing && l > 2.6 && self.step.is_none_or(|q| q.2 > 0.3) { let u = v * (1.0 / l); let k = if u.x > 0.25 { 0 } else if u.x < -0.25 { 1 } else if side > 0.0 { 1 } else { 0 }; self.step = Some((k, u * (0.050 * l).min(0.27), 0.0)); }
    }
    /// his stick was hit: it goes into the hands, hardly further
    pub fn rap(&mut self, v: V3) { let l = v.len(); if l < 0.3 { return; } self.awake = true; let v = v * ((5.0 / l).min(1.0) * 0.34 * self.give); for a in self.arms.iter_mut() { a[0].v += v.x; a[1].v += v.y; a[2].v += v.z.max(-0.3) + 0.10 * v.len(); } self.trunk[2].v += v.x * 0.5; }
    pub fn run(&mut self, dt: f32) {
        if !self.awake { return; } let n = (dt * 240.0).ceil().max(1.0) as usize; let h = dt / n as f32;
        for _ in 0..n { for s in self.trunk.iter_mut() { s.go(8.6, 0.52, h); } for s in self.head.iter_mut() { s.go(13.0, 0.50, h); } for s in self.hips.iter_mut() { s.go(9.5, 0.75, h); } self.sink.go(9.0, 0.80, h); for a in self.arms.iter_mut() { for s in a.iter_mut() { s.go(9.5, 0.62, h); } } }
        let hold = |s: &mut Sway, most: f32| if s.at.abs() > most { s.at = s.at.clamp(-most, most); s.v = 0.0; }; for k in 0..3 { hold(&mut self.trunk[k], [0.55, 0.50, 0.60][k]); hold(&mut self.head[k], 0.45); } for k in 0..2 { hold(&mut self.hips[k], 0.12); for i in 0..3 { hold(&mut self.arms[k][i], 0.26); } } hold(&mut self.sink, 0.09);
        if let Some(q) = &mut self.step { q.2 += dt; if q.2 > 0.95 { self.step = None; } }
        let all = self.trunk.iter().chain(&self.head).chain(&self.hips).chain(&self.arms[0]).chain(&self.arms[1]); if self.step.is_none() && self.sink.quiet() && all.clone().all(|s| s.quiet()) { let (n, give) = (self.n, self.give); *self = Shock { n, give, seen: true, ..Default::default() }; }
    }
    /// on top of what he does. `one`: how firmly both hands hold the same stick, `calm`: how much of it his blade keeps to the puck
    pub fn lay(&self, p: &mut Pose, one: f32, calm: f32, feet: bool) {
        if !self.awake { return; } let [x, y, t] = [0, 1, 2].map(|k| self.trunk[k].at);
        p[CR] += x; p[HR] += 0.30 * x; p[CL] -= y; p[HL] -= 0.28 * y; p[CW] += t; p[HW] += 0.30 * t; p[NR] += x * 0.4 + self.head[0].at; p[NL] -= y * 0.4 + self.head[1].at; p[NW] += self.head[2].at;
        p[HX] += self.hips[0].at; p[HY] += self.hips[1].at; p[HZ] += self.sink.at.min(0.0);
        // with both hands on one stick they stay as far apart as they are
        let mean = [0, 1, 2].map(|i| 0.5 * (self.arms[0][i].at + self.arms[1][i].at)); let a = |k: usize, i: usize| mix(self.arms[k][i].at, mean[i], one); for i in 0..3 { p[FX + i] += a(0, i); p[TX + i] += a(1, i); } let b = 1.0 - calm; p[BX] += a(1, 0) * 0.8 * b; p[BY] += a(1, 1) * 0.8 * b; p[BZ] += a(1, 2).max(0.0) * 0.9 * b;
        if feet && let Some((k, d, t)) = self.step { let on = ease((t / 0.24).min(1.0)) * (1.0 - ease(((t - 0.45) / 0.50).clamp(0.0, 1.0))); let up = if t < 0.24 { (t / 0.24 * PI).sin() } else if t > 0.45 { ((t - 0.45) / 0.50 * PI).sin() * 0.6 } else { 0.0 }; let n = if k == 0 { LF } else { RF }; p[n] += d.x * on; p[n + 1] += d.y * on; p[n + 2] += 0.055 * up; p[HX] += 0.35 * d.x * on; p[HY] += 0.35 * d.y * on; p[HZ] -= 0.10 * d.len() * on; }
    }
    /// is there a new push?
    pub fn take(&mut self, m: &Skater, face: f32) { let j = m.jolt; if !self.seen { self.seen = true; self.n = j.n; return; } if j.n == self.n { return; } self.n = j.n; let f = V2::turned(face); self.hit(v2(j.v.dot(f.left()), -j.v.dot(f)), j.high, j.side, m.standing()); }
    pub(super) fn mirror(&mut self) { let over = |s: &mut Sway| { s.at = -s.at; s.v = -s.v; }; for k in [0, 2] { over(&mut self.trunk[k]); over(&mut self.head[k]); } over(&mut self.hips[0]); for a in self.arms.iter_mut() { over(&mut a[0]); } self.arms.swap(0, 1); if let Some(q) = &mut self.step { q.0 = 1 - q.0; q.1.x = -q.1.x; } }
    /// how far he is out of his pose, in radians and metres together; for the tests
    pub fn off(&self) -> f32 { self.trunk.iter().chain(&self.head).chain(&self.hips).map(|s| s.at.abs()).sum::<f32>() + self.arms.iter().flatten().map(|s| s.at.abs()).sum::<f32>() }
}
