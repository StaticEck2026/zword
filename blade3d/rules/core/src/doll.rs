//! Knocked over, nobody plays a movement any more: the body falls by itself. Eighteen stiff parts with weight, held together at
//! the joints, which bend only as far as joints do; muscles that pull a little towards what he was about to do; ice, boards,
//! glass, bench, goals and other players to fall against. When he has come to rest he gets up out of whatever way he lies.
//! In here the rink is x along, y across (turned over, so that it stays right-handed), z up.
use crate::{body::*, game::*, math::*, rink::*};
// ---- turning, as four numbers
#[derive(Clone, Copy, Debug)]
pub struct Q { pub w: f32, pub v: V3 }
impl Q {
    pub const NONE: Q = Q { w: 1.0, v: v3(0.0, 0.0, 0.0) };
    pub fn about(r: V3) -> Q { let a = r.len(); if a < 1e-7 { return Q { w: 1.0, v: r * 0.5 }.tidy(); } let (s, c) = (a * 0.5).sin_cos(); Q { w: c, v: r * (s / a) } }
    pub fn tidy(self) -> Q { let n = (self.w * self.w + self.v.dot(self.v)).sqrt(); if n < 1e-9 { return Q::NONE; } Q { w: self.w / n, v: self.v * (1.0 / n) } }
    pub fn back(self) -> Q { Q { w: self.w, v: -self.v } }
    pub fn by(self, o: Q) -> Q { Q { w: self.w * o.w - self.v.dot(o.v), v: o.v * self.w + self.v * o.w + self.v.cross(o.v) } }
    pub fn on(self, p: V3) -> V3 { let t = self.v.cross(p) * 2.0; p + t * self.w + self.v.cross(t) }
    /// the turn as an axis times an angle, the short way
    pub fn turn(self) -> V3 { let q = if self.w < 0.0 { Q { w: -self.w, v: -self.v } } else { self }; let s = q.v.len(); if s < 1e-6 { q.v * 2.0 } else { q.v * (2.0 * s.atan2(q.w) / s) } }
    pub fn mix(self, o: Q, k: f32) -> Q { let d = o.by(self.back()).turn(); Q::about(d * k).by(self).tidy() }
    pub fn m(self) -> M3 { M3(self.on(v3(1.0, 0.0, 0.0)), self.on(v3(0.0, 1.0, 0.0)), self.on(v3(0.0, 0.0, 1.0))) }
    pub fn of(m: M3) -> Q {
        let (a, b, c) = (m.0, m.1, m.2); let t = a.x + b.y + c.z;
        if t > 0.0 { let s = (t + 1.0).sqrt() * 2.0; Q { w: 0.25 * s, v: v3((b.z - c.y) / s, (c.x - a.z) / s, (a.y - b.x) / s) } }
        else if a.x > b.y && a.x > c.z { let s = (1.0 + a.x - b.y - c.z).max(1e-9).sqrt() * 2.0; Q { w: (b.z - c.y) / s, v: v3(0.25 * s, (b.x + a.y) / s, (c.x + a.z) / s) } }
        else if b.y > c.z { let s = (1.0 + b.y - a.x - c.z).max(1e-9).sqrt() * 2.0; Q { w: (c.x - a.z) / s, v: v3((b.x + a.y) / s, 0.25 * s, (c.y + b.z) / s) } }
        else { let s = (1.0 + c.z - a.x - b.y).max(1e-9).sqrt() * 2.0; Q { w: (a.y - b.x) / s, v: v3((c.x + a.z) / s, (c.y + b.z) / s, 0.25 * s) } }.tidy()
    }
}
/// what can be set in the debug mode
#[derive(Clone, Copy, Debug)]
pub struct Feel { pub on: bool, /// how much his muscles hold, how hard a blow throws him, how well he slides, how heavy everything is, how much joints brake
    pub tone: f32, pub blow: f32, pub slide: f32, pub pull: f32, pub stiff: f32 }
impl Default for Feel { fn default() -> Feel { Feel { on: true, tone: 1.0, blow: 1.0, slide: 1.0, pull: 1.0, stiff: 1.0 } } }
/// something in the way: from, to, how thick, how it moves
pub type Bar = (V3, V3, f32, V3);
/// all bones of a figure as they stand in the rink
pub type Stand = [(Q, V3); 18];
const UPON: [usize; 18] = [99, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15, 10];
//                 weight, thick, muscle
const PART: [(f32, f32, f32); 18] = [(13.0, 0.135, 0.0), (9.0, 0.125, 260.0), (17.0, 0.150, 260.0), (3.0, 0.060, 50.0), (6.0, 0.125, 50.0), (3.2, 0.066, 60.0), (2.2, 0.056, 34.0), (1.4, 0.056, 10.0), (3.2, 0.066, 60.0), (2.2, 0.056, 34.0), (1.4, 0.056, 10.0), (9.0, 0.092, 170.0), (5.0, 0.070, 95.0), (3.0, 0.052, 30.0), (9.0, 0.092, 170.0), (5.0, 0.070, 95.0), (3.0, 0.052, 30.0), (1.3, 0.018, 6.0)];
#[derive(Clone, Copy)]
enum Bend { /// anywhere within a cone about a way, and so far round
    Ball { way: V3, own: V3, wide: f32, round: f32 }, /// like a door
    Door { n: V3, m: V3, a: V3, b: V3, from: f32, to: f32 } }
#[derive(Clone, Copy)]
struct Bit { p: V3, q: Q, v: V3, w: V3, p0: V3, q0: Q, im: f32, ia: f32, ip: f32, u: V3, a: V3, b: V3, r: f32, c: V3 }
impl Bit {
    /// how easily it turns about something
    fn ease(&self, n: V3) -> V3 { let u = self.q.on(self.u); n * self.ip + u * (u.dot(n) * (self.ia - self.ip)) }
    fn give(&self, r: V3, n: V3) -> f32 { let c = r.cross(n); self.im + c.dot(self.ease(c)) }
    fn push(&mut self, r: V3, d: V3) { self.p += d * self.im; let t = self.ease(r.cross(d)); self.q = Q::about(t).by(self.q).tidy(); }
    fn twist(&mut self, t: V3) { let e = self.ease(t); self.q = Q::about(e).by(self.q).tidy(); }
    fn kick(&mut self, r: V3, d: V3) { self.v += d * self.im; let t = self.ease(r.cross(d)); self.w += t; }
    fn at(&self, r: V3) -> V3 { self.v + self.w.cross(r) }
    fn end(&self, k: f32) -> V3 { self.p + self.q.on(self.a.mix(self.b, k)) }
}
#[derive(Clone)]
pub struct Doll { bits: [Bit; 18], bend: [Option<Bend>; 18], hold: [(V3, V3); 18], pub stick: bool, hand: usize, pub t: f32, pub over: bool, across: bool, pub hits: Vec<(f32, V3)>, /// how far he was bent beyond his joints when it began: that goes away slowly
    extra: [(f32, f32); 18] }
fn flat(v: V3) -> V2 { v2(v.x, -v.y) }
fn turned(r: M3, v: V3) -> V3 { r * v }
/// from a figure's own room to the rink
pub fn room(place: V2, face: f32) -> (M3, V3) { let (f, l) = (V2::turned(face), V2::turned(face).left()); (M3(v3(l.x, -l.y, 0.0), v3(-f.x, f.y, 0.0), v3(0.0, 0.0, 1.0)), v3(place.x, -place.y, 0.0)) }
pub fn stand(b: &[(M3, V3); 18], place: V2, face: f32) -> Stand { let (r, o) = room(place, face); std::array::from_fn(|k| (Q::of(r * b[k].0), r * b[k].1 + o)) }
pub fn unstand(s: &Stand, place: V2, face: f32) -> [(M3, V3); 18] { let (r, o) = room(place, face); let i = r.t(); std::array::from_fn(|k| (i * s[k].0.m(), i * (s[k].1 - o))) }
/// no glass there: the benches and the penalty boxes
pub fn open(x: f32, y: f32) -> bool { let a = x.abs(); if y < 0.0 { (1.9..10.3).contains(&a) && y < -WIDE + 1.0 } else { (2.7..7.3).contains(&a) && y > WIDE - 1.0 } }
const THICK: f32 = 0.12;
/// what a ball of this size touches: which way out, how deep, how rough. `out`: he may lie behind the boards
fn touch(x: V3, r: f32, out: bool, foot: bool, slide: f32, mut f: impl FnMut(V3, f32, f32)) {
    let p = flat(x); let (d, inw) = wall(p); let u = -d; let up = v3(0.0, 0.0, 1.0); let n = v3(inw.x, -inw.y, 0.0); let behind = out && u > 0.06 && p.y < 0.0; let gap = behind || open(p.x, p.y);
    // the bench has two ends
    if behind { let s = p.x.signum(); let a = p.x.abs(); if a > 10.2 - r { f(v3(-s, 0.0, 0.0), a - 10.2 + r, 0.3); } else if a < 2.0 + r { f(v3(s, 0.0, 0.0), 2.0 + r - a, 0.3); } }
    if u < 0.06 { let deep = r - x.z; if deep > 0.0 { f(up, deep, if foot { 0.06 } else { 0.36 / slide.max(0.05) }); } }
    else if x.z < 0.20 + r { f(up, 0.20 + r - x.z, 0.85); }
    if u > -r {
        if !gap || !out && x.z > BOARDS { f(n, u + r, if x.z > BOARDS { 0.12 } else { 0.25 }); }
        else if u < THICK + r && x.z < BOARDS + r { // the boards as they stand, with a top one can hang over
            let inside = u > 0.0 && u < THICK && x.z < BOARDS;
            if inside { let (a, b, c) = (u, THICK - u, BOARDS - x.z); if c < a && c < b { f(up, c + r, 0.35); } else if a <= b || !out { f(n, a + r, 0.25); } else { f(-n, b + r, 0.25); } }
            else { let q = v2(u.clamp(0.0, THICK), x.z.min(BOARDS)); let e = v2(u - q.x, x.z - q.y); let l = e.len(); if l < r && l > 1e-5 { f(n * (-e.x / l) + up * (e.y / l), r - l, 0.35); } }
        }
    }
    if out && u > 0.3 && p.y < 0.0 { // the seat of the bench and what is behind it
        let (a, b, top) = (1.04, 1.40, 0.65); if (0.45..top + r).contains(&x.z) && u > a - r && u < b + r { let q = v2(u.clamp(a, b), x.z.min(top)); let e = v2(u - q.x, x.z - q.y); let l = e.len(); if l < 1e-4 { f(up, top - x.z + r, 0.5); } else if l < r { f(n * (-e.x / l) + up * (e.y / l), r - l, 0.5); } }
        if u > 1.84 - r { f(n, u - 1.84 + r, 0.4); }
    }
}
/// nearest places of two bars
fn near(a: V3, b: V3, c: V3, d: V3) -> (f32, f32) {
    let (u, v, w) = (b - a, d - c, a - c); let (uu, uv, vv, uw, vw) = (u.dot(u), u.dot(v), v.dot(v), u.dot(w), v.dot(w)); let det = uu * vv - uv * uv;
    let mut s = if det > 1e-7 { ((uv * vw - vv * uw) / det).clamp(0.0, 1.0) } else { 0.5 }; let mut t = if vv > 1e-7 { (uv * s + vw) / vv } else { 0.0 };
    if !(0.0..=1.0).contains(&t) { t = t.clamp(0.0, 1.0); s = if uu > 1e-7 { ((uv * t - uw) / uu).clamp(0.0, 1.0) } else { 0.0 }; } (s, t)
}
const SELF: [(usize, usize); 25] = [(6, 0), (6, 1), (6, 2), (7, 0), (7, 1), (7, 2), (7, 4), (9, 0), (9, 1), (9, 2), (10, 0), (10, 1), (10, 2), (10, 4), (11, 14), (12, 15), (12, 14), (15, 11), (13, 16), (13, 15), (16, 12), (6, 11), (9, 14), (7, 11), (10, 14)];
impl Doll {
    /// `s`: how he stands, `v`: how each part moves; `right`: he holds the end of the stick in the left hand
    pub fn new(j: &Joints, s: &Stand, v: &[V3; 18], stick: bool, right: bool) -> Doll {
        let at = &j.at; let z = v3(0.0, 0.0, 0.0); let hand = if right { 7 } else { 10 };
        let bar = |k: usize| -> (V3, V3) { match k { 0 => (v3(0.085, 0.01, 0.0), v3(-0.085, 0.01, 0.0)), 1 => (z, at[2] - at[1]), 2 => (v3(0.10, 0.0, 0.13), v3(-0.10, 0.0, 0.13)), 3 => (z, at[4] - at[3]), 4 => (v3(0.0, 0.01, 0.03), v3(0.0, -0.02, 0.11)), 7 | 10 => (z, (at[k] - at[k - 1]).unit() * 0.12), 13 | 16 => (v3(0.0, 0.07, -0.09), v3(0.0, -0.17, -0.09)), 17 => (v3(0.0, 0.0, 0.02), v3(0.0, -0.06, -SHAFT - 0.04)), _ => (z, at[k + 1] - at[k]) } };
        let bits = std::array::from_fn(|k| { let (a, b) = bar(k); let (m, r, _) = PART[k]; let c = a.mix(b, 0.5); let l = (b - a).len(); let ia = (m * r * r * 0.5).max(0.012); let ip = (m * (l * l / 12.0 + r * r * 0.35)).max(0.014); let q = s[k].0; let p = s[k].1 + q.on(c);
            Bit { p, q, v: v[k], w: z, p0: p, q0: q, im: 1.0 / m, ia: 1.0 / ia, ip: 1.0 / ip, u: (b - a).unit(), a: a - c, b: b - c, r, c } });
        let mut d = Doll { bits, bend: [None; 18], hold: [(z, z); 18], stick, hand, t: 0.0, over: false, across: false, hits: vec![], extra: [(0.0, 0.0); 18] };
        for k in 1..18 {
            let p = d.on(k); let (b, a) = (&d.bits[k], &d.bits[p]); let here = if k == 17 { s[17].1 + s[17].0.on(v3(0.0, 0.0, -0.09)) } else { s[k].1 }; let a_ = a.q.back().on(here - a.p); let b_ = b.q.back().on(here - b.p); d.hold[k] = (a_, b_);
            let ball = |way: V3, own: V3, wide: f32, round: f32| Some(Bend::Ball { way: way.unit(), own: own.unit(), wide, round }); let up = v3(0.0, 0.0, 1.0); let sg = if (5..8).contains(&k) || (11..14).contains(&k) { 1.0 } else { -1.0 };
            let door = |pole: V3, to: f32| { let (x, y) = ((at[k] - at[k - 1]).unit(), (at[k + 1] - at[k]).unit()); let (m, n) = (M3::aim(x, pole), M3::aim(y, pole)); Some(Bend::Door { n: m.2, m: n.2, a: x, b: y, from: -to, to: -0.05 }) };
            d.bend[k] = match k { 1 | 2 => ball(up, up, 0.42, 0.35), 3 | 4 => ball(up, up, 0.42, 0.50), 5 | 8 => ball(v3(sg * 0.72, -0.62, -0.30), at[k + 1] - at[k], 1.70, 1.35), 6 | 9 => door(v3(0.0, 1.0, 0.0), 2.45), 7 | 10 => { let q = at[k] - at[k - 1]; ball(q, q, 0.95, 1.2) }
                11 | 14 => ball(v3(sg * 0.26, -0.72, -0.72), at[k + 1] - at[k], 1.22, 0.85), 12 | 15 => door(v3(0.0, -1.0, 0.0), 2.40), 13 | 16 => { let q = v3(0.0, -1.0, 0.0); ball(q, q, 0.62, 0.45) } _ => None };
            let (a, b) = (&d.bits[p], &d.bits[k]); d.extra[k] = match d.bend[k] { Some(Bend::Ball { way, own, wide, round }) => { let (x, y) = (a.q.on(way), b.q.on(own)); let q = a.q.back().by(b.q); (y.cross(x).len().atan2(x.dot(y)) - wide, wrap(2.0 * q.v.dot(own).atan2(q.w)).abs() - round) } Some(Bend::Door { n, m, .. }) => (b.q.on(m).cross(a.q.on(n)).len().atan2(a.q.on(n).dot(b.q.on(m))) - 0.22, 0.0), None => (0.0, 0.0) }; d.extra[k] = (d.extra[k].0.max(0.0), d.extra[k].1.max(0.0));
        } d
    }
    fn on(&self, k: usize) -> usize { if k == 17 { self.hand } else { UPON[k] } }
    fn count(&self) -> usize { if self.stick { 18 } else { 17 } }
    pub fn hips(&self) -> (V3, V3) { (self.bits[0].p, self.bits[0].v) }
    /// a blow: how fast it makes the upper body, the hips and the legs, and turning about an axis
    pub fn blow(&mut self, top: V3, mid: V3, low: V3, spin: V3) { let o = self.bits[0].p; for (k, b) in self.bits.iter_mut().enumerate() { b.v += match k { 0 | 1 => mid, 11..=16 => low, _ => top } + spin.cross(b.p - o); b.w += spin; } }
    pub fn slow(&mut self, k: f32) { for b in self.bits.iter_mut() { b.v = b.v * k; b.w = b.w * k; } }
    pub fn pose(&self) -> Stand { std::array::from_fn(|k| { let b = &self.bits[k]; (b.q, b.p - b.q.on(b.c)) }) }
    /// all that moves and all that hangs high, for the tests
    pub fn energy(&self, g: f32) -> f32 { self.bits[..self.count()].iter().map(|b| { let u = b.q.on(b.u); let a = u.dot(b.w); let o = (b.w - u * a).len(); 0.5 / b.im * b.v.dot(b.v) + 0.5 * a * a / b.ia + 0.5 * o * o / b.ip + g * b.p.z / b.im }).sum() }
    /// the widest gap at a joint
    pub fn gap(&self) -> f32 { (1..self.count()).map(|k| { let (a, b) = (&self.bits[self.on(k)], &self.bits[k]); (a.p + a.q.on(self.hold[k].0) - b.p - b.q.on(self.hold[k].1)).len() }).fold(0.0, f32::max) }
    pub fn widest(&self) -> usize { (1..self.count()).max_by(|x, y| { let g = |k: usize| { let (a, b) = (&self.bits[self.on(k)], &self.bits[k]); (a.p + a.q.on(self.hold[k].0) - b.p - b.q.on(self.hold[k].1)).len() }; g(*x).total_cmp(&g(*y)) }).unwrap() }
    pub fn low(&self) -> f32 { self.bits[..17].iter().map(|b| b.end(0.0).z.min(b.end(1.0).z) - b.r).fold(9.0, f32::min) }
    /// how he lies: on his back, and which way he will look when he sits up
    pub fn lies(&self) -> (bool, f32) {
        let front = self.bits[2].q.on(v3(0.0, -1.0, 0.0)); let long = self.bits[2].p - self.bits[0].p; let back = front.z > 0.0; let l = flat(long); let f = flat(front);
        let d = if l.len() < 0.16 { f } else if back { -l } else { l }; (back, d.angle())
    }
    /// `to`: what he was about to do, which his muscles still want
    pub fn step(&mut self, dt: f32, to: &Stand, tone: f32, feel: &Feel, bars: &[Bar]) {
        let dt = dt.clamp(0.0, 0.05); if dt < 1e-5 { return; } self.hits.clear(); let n = (dt * 720.0).ceil().max(1.0) as usize; let h = dt / n as f32; let g = 9.81 * feel.pull; let c = self.count();
        let want: Vec<Q> = (0..18).map(|k| if k == 0 { Q::NONE } else { to[self.on(k)].0.back().by(to[k].0) }).collect(); let mut met: Vec<(usize, V3, V3, f32)> = Vec::with_capacity(64);
        for _ in 0..n {
            self.t += h; met.clear(); let had = self.energy(g); let mut helped = self.over && !self.across; let old = self.bits;
            for b in self.bits[..c].iter_mut() { b.v.z -= g * h; if b.v.len() > 16.0 { b.v = b.v * (16.0 / b.v.len()); } if b.w.len() > 32.0 { b.w = b.w * (32.0 / b.w.len()); } b.p0 = b.p; b.q0 = b.q; b.p += b.v * h; b.q = Q::about(b.w * h).by(b.q).tidy(); }
            // the legs that still hang on this side are tipped over after him
            if self.over && self.t > 0.22 && self.t < 1.7 && self.bits[0].p.z > BOARDS - 0.30 { for k in 11..=16 { let b = &mut self.bits[k]; let (d, _) = wall(flat(b.p)); if d > -0.14 { helped = true; b.p += v3(0.0, if b.p.z > BOARDS { 26.0 } else { 0.0 }, if b.p.z < BOARDS + 0.30 && b.v.z < 2.5 { 36.0 } else { 0.0 }) * (h * h); } } }
            // lifted over the boards until the hips are across
            if self.over && !self.across { let b = &self.bits[0]; let (d, _) = wall(flat(b.p)); if d < -0.16 { self.across = true; } else { let up = (BOARDS + 0.20 - b.p.z).clamp(0.0, 0.3) * if d < 0.45 { 18.0 } else { 0.0 }; let out = if b.v.y < 1.9 { 9.0 } else { 0.0 }; for b in self.bits[..c].iter_mut() { b.p += v3(0.0, out, up) * (h * h); } } }
            for k in 1..c {
                let p = self.on(k); let (mut a, mut b) = (self.bits[p], self.bits[k]);
                // the muscles
                let hold = PART[k].2 * tone * feel.tone; if hold > 0.01 { let e = a.q.by(want[k]).by(b.q.back()).turn(); let l = e.len(); if l > 1e-4 { let u = e * (1.0 / l); let w = u.dot(a.ease(u)) + u.dot(b.ease(u)); let j = (l.min(0.9) / (w + 1.0 / (hold * h * h))).min(hold * 1.4 * h * h); b.twist(u * j); a.twist(u * -j); } }
                // how far it bends
                let turn = |a: &mut Bit, b: &mut Bit, r: V3| { let l = r.len(); if l < 1e-5 { return; } let u = r * (1.0 / l); let w = u.dot(a.ease(u)) + u.dot(b.ease(u)); let j = l.min(30.0 * h) * 0.5 / w; b.twist(u * j); a.twist(u * -j); };
                let more = (1.0 - self.t / 0.6).max(0.0); let more = (self.extra[k].0 * more, self.extra[k].1 * more);
                match self.bend[k] {
                    Some(Bend::Ball { way, own, wide, round }) => { let (wide, round) = (wide + more.0, round + more.1);
                        let (x, y) = (a.q.on(way), b.q.on(own)); let s = y.cross(x); let l = s.len(); let g = l.atan2(x.dot(y)); if g > wide && l > 1e-4 { turn(&mut a, &mut b, s * ((g - wide) / l)); }
                        let q = a.q.back().by(b.q); let g = wrap(2.0 * q.v.dot(own).atan2(q.w)); let over = g - g.clamp(-round, round); if over != 0.0 && g.abs() < 2.9 { let y = b.q.on(own); turn(&mut a, &mut b, y * -over); }
                    }
                    Some(Bend::Door { n, m, a: d, b: e, from, to }) => {
                        let (x, y) = (a.q.on(n), b.q.on(m)); let s = y.cross(x); let l = s.len(); let g = l.atan2(x.dot(y)); let may = 0.22 + more.0; if g > may && l > 1e-4 { turn(&mut a, &mut b, s * ((g - may) / l)); }
                        let x = a.q.on(n); let (d, e) = (a.q.on(d), b.q.on(e)); let e = (e - x * e.dot(x)).unit(); let g = x.dot(d.cross(e)).atan2(d.dot(e)); let g = if g > 1.6 { g - std::f32::consts::TAU } else { g }; let over = g - g.clamp(from, to); if over != 0.0 { turn(&mut a, &mut b, x * -over); }
                    }
                    None => {}
                }
                // and it stays together
                let (r, s) = (a.q.on(self.hold[k].0), b.q.on(self.hold[k].1)); let e = a.p + r - b.p - s; let l = e.len(); if l > 1e-6 { let u = e * (1.0 / l); let j = u * (l / (a.give(r, u) + b.give(s, u))); b.push(s, j); a.push(r, -j); }
                self.bits[p] = a; self.bits[k] = b;
            }
            for k in 0..c {
                let b0 = self.bits[k]; let l = (b0.b - b0.a).len(); let many = if k == 17 { 6 } else { 1 + (l / 0.13).ceil() as usize }; if b0.p.z > 2.6 { continue; } let foot = k == 13 || k == 16;
                for i in 0..many { let at = b0.a.mix(b0.b, if many > 1 { i as f32 / (many - 1) as f32 } else { 0.5 }); let x = self.bits[k].p + self.bits[k].q.on(at); let out = self.over; let bits = &mut self.bits; let o = &old[k];
                    touch(x, b0.r, out, foot, feel.slide, |n, deep, rough| { let b = &mut bits[k]; let r = b.q.on(at) - n * b.r; let was = o.at(r).dot(n); let j = deep.min(16.0 * h) / b.give(r, n); b.push(r, n * j); let here = b.p + b.q.on(at) - n * b.r; let before = b.p0 + b.q0.on(at) - n * b.r; let s = here - before; let s = s - n * s.dot(n); let l = s.len(); if l > 1e-7 { let u = s * (1.0 / l); let r = b.q.on(at) - n * b.r; let j2 = (l / b.give(r, u)).min(j * rough); b.push(r, u * -j2); } met.push((k, at, n, was)); });
                }
                // others in the way
                for (p, q, thick, v) in bars { let b = &self.bits[k]; let (x, y) = (b.end(0.0), b.end(1.0)); let m = p.mix(*q, 0.5); if (m - b.p).len() > (*q - *p).len() * 0.5 + l * 0.5 + thick + b.r { continue; } let (s, t) = near(x, y, *p, *q); let at = b.a.mix(b.b, s); let e = b.p + b.q.on(at) - p.mix(*q, t); let l = e.len(); let deep = b.r + thick - l; if deep <= 0.0 || l < 1e-5 { continue; }
                    let n = e * (1.0 / l); let b = &mut self.bits[k]; let r = b.q.on(at) - n * b.r; let j = deep.min(5.0 * h) * 0.6 / b.give(r, n); let was = (old[k].at(r) - *v).dot(n); b.push(r, n * j); met.push((k, at, n, was)); helped = true; }
            }
            for (i, k) in SELF { let (mut a, mut b) = (self.bits[i], self.bits[k]); let (p, q, x, y) = (a.end(0.0), a.end(1.0), b.end(0.0), b.end(1.0)); let (s, t) = near(p, q, x, y); let e = p.mix(q, s) - x.mix(y, t); let l = e.len(); let deep = (a.r + b.r) * 0.86 - l; if deep > 0.0 && l > 1e-5 { let n = e * (1.0 / l); let (r, o) = (a.q.on(a.a.mix(a.b, s)), b.q.on(b.a.mix(b.b, t))); let j = deep.min(4.0 * h) * 0.5 / (a.give(r, n) + b.give(o, n)); a.push(r, n * j); b.push(o, n * -j); self.bits[i] = a; self.bits[k] = b; } }
            for k in 1..c { let p = self.on(k); let (mut a, mut b) = (self.bits[p], self.bits[k]); let (r, s) = (a.q.on(self.hold[k].0), b.q.on(self.hold[k].1)); let e = a.p + r - b.p - s; let l = e.len(); if l > 1e-6 { let u = e * (1.0 / l); let j = u * (l / (a.give(r, u) + b.give(s, u))); b.push(s, j); a.push(r, -j); self.bits[p] = a; self.bits[k] = b; } }
            for b in self.bits[..c].iter_mut() { b.v = (b.p - b.p0) * (1.0 / h); b.w = b.q.by(b.q0.back()).turn() * (1.0 / h); }
            // nothing leaps off what it hit, and joints brake
            for (k, at, n, was) in &met { let b = &mut self.bits[*k]; let r = b.q.on(*at) - *n * b.r; let v = b.at(r).dot(*n); let most = (-was).max(0.0) * 0.16 + 0.05; if v > most { let j = (most - v) / b.give(r, *n); b.kick(r, *n * j); } if *was < -2.2 { self.hits.push((-was * PART[*k].0, b.p + r)); } }
            let brake = 1.0 - (-(5.0 + 5.0 * feel.stiff) * h).exp(); for k in 1..c { let p = self.on(k); let d = self.bits[k].w - self.bits[p].w; let l = d.len(); if l < 1e-4 { continue; } let u = d * (1.0 / l); let w = u.dot(self.bits[p].ease(u)) + u.dot(self.bits[k].ease(u)); let j = u * (l * brake / w); let (x, y) = (self.bits[p].ease(j), self.bits[k].ease(j)); self.bits[p].w += x; self.bits[k].w += -y; }
            // nothing comes from nowhere, but for what his muscles do
            if !helped { let e = self.energy(g) - had - 350.0 * tone * feel.tone * h; if e > 0.0 { let hangs: f32 = self.bits[..c].iter().map(|b| g * b.p.z / b.im).sum(); let ke = self.energy(g) - hangs; let k = ((ke - e).max(0.0) / ke.max(1e-3)).sqrt(); for b in self.bits[..c].iter_mut() { b.v = b.v * k; b.w = b.w * k; } } }
            for b in self.bits[..c].iter_mut() { let k = 1.0 - 0.25 * h; b.v = b.v * k; b.w = b.w * k; }
        }
    }
}
/// between two ways to stand, with every limb as long as it is
pub fn between(j: &Joints, a: &Stand, b: &Stand, k: f32, hand: usize) -> Stand {
    let mut o = *b; o[0] = (a[0].0.mix(b[0].0, k), a[0].1.mix(b[0].1, k)); for i in 1..17 { let p = UPON[i]; o[i] = (a[i].0.mix(b[i].0, k), o[p].1 + o[p].0.on(j.at[i] - j.at[p])); }
    let grip = |s: &Stand| s[hand].0.back().on(s[17].1 - s[hand].1); let g = grip(a).mix(grip(b), k); o[17] = (a[17].0.mix(b[17].0, k), o[hand].1 + o[hand].0.on(g)); o
}
/// the frame of a goal, both ends
pub fn goals(near: V3, cage: &[crate::cage::Cage; 2], bars: &mut Vec<Bar>) { if near.x.abs() < GOAL - 3.0 { return; } let s = near.x.signum(); let c = cage[(s > 0.0) as usize]; let z = v3(c.v.x, -c.v.y, 0.0); let p = |x: f32, y: f32, h: f32| { let q = c.rink(s, v2(s * (GOAL + x), -y)); v3(q.x, -q.y, h) }; for y in [-POST, POST] { bars.push((p(0.0, y, 0.0), p(0.0, y, BAR), 0.035, z)); bars.push((p(0.0, y, 0.03), p(1.0, y * 0.9, 0.03), 0.035, z)); bars.push((p(0.0, y, BAR), p(0.95, y * 0.9, 0.1), 0.05, z)); } bars.push((p(0.0, -POST, BAR), p(0.0, POST, BAR), 0.035, z)); for h in [0.05, 0.35, 0.65] { bars.push((p(1.0 - h * 0.6, -0.8, h), p(1.0 - h * 0.6, 0.8, h), 0.05, z)); } }
/// what of a man others fall against
pub fn bars(l: &Limbs, place: V2, face: f32, v: V2, to: &mut Vec<Bar>) { let (r, o) = room(place, face); let w = |q: V3| turned(r, v3(q.x, -q.z, q.y)) + o; for q in &l[3..8] { to.push((w(q.1), w(q.2), q.3, v3(v.x, -v.y, 0.0))); } }
