//! How a body moves: from what a skater does to where every bone is. Nothing is recorded; feet, hands and stick are led to
//! their places and the limbs follow. In here x is the skater's left, y behind him, z up; he looks along -y. Metres.
use crate::{extra, doll::{self, Bar, Doll, Feel, Stand}, fight::Blow::{Cross, Hook, Hurt, Jab, Low, Pin, Pound, Proud, Shove, Upper, Floor, Duck}, game::*, keeper::{self, Kind::*}, math::*};
use std::f32::consts::{FRAC_PI_2, PI, TAU};
#[path = "moves.rs"]
pub mod moves;
#[path = "feats.rs"]
pub mod feats;
#[path = "climb.rs"]
pub mod climb;
#[path = "punch.rs"]
pub mod punch;
#[path = "fit.rs"]
pub mod fit;
#[path = "reel.rs"]
pub mod reel;
#[path = "solid.rs"]
pub mod solid;
#[path = "shock.rs"]
pub mod shock;
#[path = "rod.rs"]
pub mod rod;
/// the figure as it is dressed (blade3d/figure.py): hips, spine, chest, neck, head, then shoulder, elbow, wrist, thigh, knee and ankle of the left side
pub struct Size { pub at: [[f32; 3]; 11], pub arm: (f32, f32), pub glove: f32 }
pub const MAN: Size = Size { at: [[0.0000, 0.0000, 1.0299], [0.0000, 0.0214, 1.0923], [0.0000, 0.0317, 1.2852], [0.0000, -0.0191, 1.5625], [0.0000, -0.0530, 1.6492], [0.1997, -0.0254, 1.4585], [0.3896, -0.0254, 1.2427], [0.5191, -0.2080, 1.0955], [0.1096, 0.0000, 0.9999], [0.1450, -0.0832, 0.5839], [0.1603, 0.0043, 0.1462]], arm: (0.2875, 0.2679), glove: 1.06 };
pub const SHAFT: f32 = 1.41;
/// getting up behind the boards: the stick stays on his side of them
fn behind(q: doll::Q, top: V3) -> doll::Q {
    let mut q = q; let line = crate::rink::WIDE + 0.12; let blade = v3(0.0, -0.19, -SHAFT); let end = top + q.on(blade); if end.y > line || end.z > crate::rink::BOARDS + 0.12 { return q; }
    let e = end - top; let y = (line - top.y).clamp(-0.9 * e.len(), 0.9 * e.len()); let flat = v3(e.x, 0.0, e.z); let flat = if flat.len() < 0.1 { v3(0.0, 0.0, -1.0) } else { flat.unit() }; let to = top + flat * (e.dot(e) - y * y).max(0.0).sqrt() + v3(0.0, y, 0.0); let (a, b) = ((end - top).unit(), (to - top).unit()); let n = a.cross(b); let s = n.len(); if s > 1e-4 { q = doll::Q::about(n * (s.atan2(a.dot(b)) / s)).by(q).tidy(); } q
}
pub const BONES: [&str; 18] = ["hips", "spine", "chest", "neck", "head", "arm.L", "fore.L", "hand.L", "arm.R", "fore.R", "hand.R", "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", "stick"];
const LEFT: f32 = 1.0;
pub struct Joints { pub at: [V3; 18] }
impl Joints {
    pub fn new(s: &Size) -> Joints {
        let p = |i: usize| v3(s.at[i][0], s.at[i][1], s.at[i][2]); let m = |i: usize| v3(-s.at[i][0], s.at[i][1], s.at[i][2]);
        Joints { at: [p(0), p(1), p(2), p(3), p(4), p(5), p(6), p(7), m(5), m(6), m(7), p(8), p(9), p(10), m(8), m(9), m(10), v3(0.0, 0.0, 0.0)] }
    }
}
// ---- a pose is a row of numbers, so that any two can be mixed
pub const N: usize = 39;
pub type Pose = [f32; N];
const HX: usize = 0; const HY: usize = 1; const HZ: usize = 2; const HL: usize = 3; const HR: usize = 4; const HW: usize = 5; // hips: place, lean, tilt, turn
const CL: usize = 6; const CR: usize = 7; const CW: usize = 8; const NL: usize = 9; const NR: usize = 10; const NW: usize = 11; // chest, head
const LF: usize = 12; const RF: usize = 18; // feet: x y z pitch tilt turn
const TX: usize = 24; const TY: usize = 25; const TZ: usize = 26; const BX: usize = 27; const BY: usize = 28; const BZ: usize = 29; // upper hand, blade
const GR: usize = 30; const FX: usize = 31; const FY: usize = 32; const FZ: usize = 33; const LOW: usize = 34; const KL: usize = 35; const KR: usize = 36; const EL: usize = 37; const ER: usize = 38; // the elbows, swung about the line from shoulder to hand; // the last two: how far a goalkeeper's leg lies on the ice // lower hand on the stick or free, how far down
const READY: Pose = [0.0, 0.15, 0.65, 0.30, 0.0, 0.03, 0.66, 0.05, 0.10, 0.10, 0.0, 0.03, 0.31, -0.02, 0.0, 0.0, 0.0, 0.16, -0.31, 0.03, 0.0, 0.0, 0.0, -0.16, -0.30, -0.36, 0.92, 0.30, -1.50, 0.0, 1.0, 0.42, -0.45, 0.95, 0.50, 0.0, 0.0, 0.0, 0.0];
fn with(p: &Pose, s: &[(usize, f32)]) -> Pose { let mut q = *p; for (i, v) in s { q[*i] = *v; } q }
fn foot(p: &mut Pose, at: usize, f: [f32; 6]) { p[at..at + 6].copy_from_slice(&f); }
fn between(a: &Pose, b: &Pose, k: f32) -> Pose { let mut q = *a; for i in 0..N { q[i] = mix(a[i], b[i], k); } q }
/// from key to key, resting a little at each
fn keys(t: f32, k: &[(f32, Pose)]) -> Pose { if t <= k[0].0 { return k[0].1; } for w in k.windows(2) { if t <= w[1].0 { return between(&w[0].1, &w[1].1, ease((t - w[0].0) / (w[1].0 - w[0].0))); } } k[k.len() - 1].1 }
/// one skate through a stride: set down below the body, gliding, pushed out to the side and back, lifted home. x is towards its own side
const STEP: [(f32, [f32; 6]); 8] = [(0.0, [0.13, -0.20, 0.0, 0.0, 0.0, 0.04]), (0.22, [0.16, -0.15, 0.0, 0.0, 0.0, 0.06]), (0.40, [0.27, -0.01, 0.0, 0.0, 0.10, 0.30]), (0.56, [0.42, 0.25, 0.0, 0.10, 0.28, 0.62]), (0.66, [0.45, 0.40, 0.04, 0.46, 0.25, 0.70]), (0.78, [0.34, 0.40, 0.12, 0.58, 0.12, 0.48]), (0.90, [0.18, 0.08, 0.07, 0.12, 0.0, 0.14]), (1.0, [0.13, -0.20, 0.0, 0.0, 0.0, 0.04])];
fn stride(p: f32) -> [f32; 6] {
    let p = p.rem_euclid(1.0); let n = STEP.len(); let i = (0..n - 1).find(|i| p < STEP[i + 1].0).unwrap_or(n - 2); let (a, b) = (STEP[i], STEP[i + 1]); let h = b.0 - a.0; let k = (p - a.0) / h;
    let before = if i > 0 { STEP[i - 1] } else { (STEP[n - 2].0 - 1.0, STEP[n - 2].1) }; let after = if i + 2 < n { STEP[i + 2] } else { (STEP[1].0 + 1.0, STEP[1].1) }; let mut o = [0.0; 6];
    for (j, v) in o.iter_mut().enumerate() { let (m0, m1) = ((b.1[j] - before.1[j]) / (b.0 - before.0) * h, (after.1[j] - a.1[j]) / (after.0 - a.0) * h); let (k2, k3) = (k * k, k * k * k); *v = (2.0 * k3 - 3.0 * k2 + 1.0) * a.1[j] + (k3 - 2.0 * k2 + k) * m0 + (3.0 * k2 - 2.0 * k3) * b.1[j] + (k3 - k2) * m1; }
    o[2] = o[2].max(0.0); o
}
#[derive(Clone)]
pub struct Body { pub pose: Pose, speed: Pose, pub bones: [(M3, V3); 18], pub beat: f32, drive: f32, acc: V2, v: V2, hold: f32, side: f32, cross: f32, drift: f32, act: Act, stop: f32, back: f32, time: f32, pub short: f32, bend: f32, miss: f32, quick: f32, stick: (V3, V3, V3, f32), elbow: [V3; 2], knee: [V3; 2], shaft: f32, guard: bool, slide: f32, whole: (f32, f32, f32), bare: bool, free: bool, sat: bool, right: bool, rest: (f32, f32), seat: f32, held: bool, doll: Option<Box<Doll>>, seen: Option<Seen>, fade: Option<(Stand, f32)>, own: (usize, Pose, Pose), /// a recorded move to be looked at: which one, which frame
    pub show: Option<(usize, f32)>, /// which way his stick pointed
    way: V3, /// what recorded move runs; how far round a bend he is
    pub reel: reel::Reels, round: f32, goal: Pose, /// others within reach and the boards (solid.rs); how he gives way to them
    pub near: Vec<solid::Near>, pub wall: Option<(V3, f32)>, give: [f32; 3], sway: [f32; 3], /// how far stick and hands are brought out of what they would lie in: it goes over smoothly
    out: [V3; 4], /// a push that is still running through him
    pub shock: shock::Shock, pub rod: rod::Rod, room: solid::Room }
/// how he was last seen: every bone, how fast each moved, what he did
#[derive(Clone)]
struct Seen { s: Stand, v: [V3; 18], act: Act, p: V2 }
impl Default for Body { fn default() -> Self { Self::new() } }
impl Body {
    pub fn new() -> Body { reel::told(); let mut b = Body { pose: READY, speed: [0.0; N], bones: [(M3::default(), v3(0.0, 0.0, 0.0)); 18], beat: 0.0, drive: 0.0, acc: v2(0.0, 0.0), v: v2(0.0, 0.0), hold: 0.0, side: 1.0, cross: 0.0, drift: 0.0, act: Act::Free, stop: 1.0, back: 0.0, time: 0.0, short: 0.0, bend: 0.0, miss: 0.0, quick: 1.0, stick: (v3(0.0, 0.0, 0.0), v3(0.0, 0.0, -1.0), v3(0.0, -1.0, 0.0), 0.5), way: v3(0.0, 0.0, 0.0), elbow: [v3(0.0, 0.0, 0.0); 2], knee: [v3(0.0, 0.0, 0.0); 2], shaft: SHAFT, guard: false, slide: 0.0, whole: (0.0, 0.0, 0.0), bare: false, free: false, sat: false, right: false, rest: (0.0, 0.0), seat: 0.0, held: false, doll: None, seen: None, fade: None, own: (0, [0.0; N], [0.0; N]), show: None, reel: Default::default(), round: 0.0, goal: [-9.0; N], near: vec![], wall: None, give: [0.0; 3], sway: [0.0; 3], out: [v3(0.0, 0.0, 0.0); 4], shock: shock::Shock::new(), rod: rod::Rod::new(), room: Default::default() }; b.solve(&MAN, &Joints::new(&MAN)); b }
    /// `k`: part of a tick already gone; puck: where it is, if he has it
    /// Whoever has his blade on the right is worked out as seen in a mirror, and what comes out is turned over again
    /// what the puck can run into, seen from him: to his left, up, ahead; `was`: a moment ago, for how fast the blade moves
    pub fn limbs(&self, was: Option<(&Limbs, f32)>) -> Limbs {
        let b = &self.bones; let o = |k: usize, q: V3| { let v = b[k].1 + b[k].0 * q; v3(v.x, v.z, -v.y) }; let z = v3(0.0, 0.0, 0.0); let s = self.shaft; use crate::puck::Touch::*;
        let gone = b[17].0.2.len() < 0.5; let mut l: Limbs = [(Blade, o(17, v3(0.0, 0.0, -s)), o(17, v3(0.0, -0.20, -s - 0.19)), 0.018, z), (Skate, o(13, v3(0.0, 0.07, -0.04)), o(13, v3(0.0, -0.17, -0.04)), 0.045, z), (Skate, o(16, v3(0.0, 0.07, -0.04)), o(16, v3(0.0, -0.17, -0.04)), 0.045, z), (Leg, o(13, z), o(12, z), 0.070, z), (Leg, o(16, z), o(15, z), 0.070, z), (Leg, o(12, z), o(11, z), 0.095, z), (Leg, o(15, z), o(14, z), 0.095, z), (Trunk, o(0, z), o(3, z), 0.19, z), (Leg, o(6, z), o(7, z), 0.050, z), (Leg, o(9, z), o(10, z), 0.050, z)];
        if gone { l[0].1.y = 9.0; l[0].2.y = 9.0; } if let Some((w, dt)) = was && dt > 1e-4 { for k in 0..10 { let d = ((l[k].1 - w[k].1) + (l[k].2 - w[k].2)) * (0.5 / dt); let n = d.len(); l[k].4 = if n > 14.0 { d * (14.0 / n) } else { d }; } } l
    }
    pub fn step(&mut self, m: &Skater, place: V2, face: f32, puck: Option<V3>, k: f32, dt: f32, z: &Size, j: &Joints) {
        let right = m.card.right && m.role != 0; if right != self.right { *self = Body { right, ..Body::new() }; for _ in 0..8 { self.half(m, place, face, None, 0.0, 0.1, z, j); } }
        self.half(m, place, face, puck, k, dt, z, j);
    }
    /// The body falls by itself (doll.rs) and takes the player along: before the game goes on. At the end he gets up from how he lies.
    pub fn lead(&mut self, m: &mut Skater) {
        let Some(d) = &self.doll else { m.limp = false; return; }; if !falls(m.act) { return; } m.limp = true; let (p, v) = d.hips(); let (p, v) = (v2(p.x, -p.y), v2(v.x, -v.y));
        let (end, to) = match m.act { Act::Boards => (52, 82), Act::Hurt { .. } => (70, 0), Act::Over => (92, 0), _ => (74, 74) }; let done = m.t >= end && v.len() < 1.6 || m.t >= end + 16;
        let was = m.p; m.p = p; m.v = v; m.was.0 += p - was; if !done { return; }
        let (back, a) = d.lies(); m.limp = false; m.v = if v.len() < 0.8 { v2(0.0, 0.0) } else { v };
        match m.act {
            Act::Over => { let mid = extra::bench(if m.p.x > 0.0 { 0 } else { 1 }); let u = crate::rink::WIDE; m.p = v2(m.p.x.clamp(mid.0 + 0.5, mid.1 - 0.5), -m.p.y.abs().clamp(u + 0.72, u + 1.05)); m.from = m.p; m.spot = m.p; m.v = v2(0.0, 0.0); m.kind = if back { 8 } else { 12 }; }
            Act::Hurt { .. } => {} _ => { m.go(Act::Down { back }); m.t = to; }
        }
        // hurt, he rolls on to his back
        m.face = if matches!(m.act, Act::Hurt { .. }) && !back { wrap(a + PI) } else { a }; m.drive = m.face; m.was = (m.p, m.face); self.fade = Some((d.pose(), 0.0)); self.doll = None; self.seen = None;
    }
    /// after `step`: starts the fall, lets him fall, or brings him out of it
    pub fn limp(&mut self, m: &Skater, place: V2, face: f32, dt: f32, j: &Joints, feel: &Feel, bars: &[Bar]) {
        if matches!(self.fade, Some((_, k)) if k == 0.0) { for _ in 0..8 { self.half(m, place, face, None, 0.0, 0.1, &MAN, j); } }
        let mut now = doll::stand(&self.bones, place, face); if self.bones[17].0.2.len() < 0.5 { now[17].0 = now[10].0; now[17].1 = now[10].1; } let hand = if self.right { 7 } else { 10 }; let mut shown = false;
        if self.doll.is_none() && feel.on && falls(m.act) && m.t < 6 && m.team < 2 && let Some(o) = &self.seen && o.act != m.act && (o.p - place).len() < 1.2 {
            let mut d = Doll::new(j, &o.s, &o.v, self.bones[17].0.2.len() > 0.5, self.right); let n = m.blow * (feel.blow * (16.0 / m.blow.len().max(16.0))); let b = v3(n.x, -n.y, 0.0); let up = v3(0.0, 0.0, 1.0); let f = V2::turned(m.face); let side = v3(f.x, -f.y, 0.0); let hard = b.len();
            if m.slid { let v = v3(n.x, -n.y, 0.0); d.blow(v * -0.16 + up * 0.10, v * 0.10 + up * 0.10, v * 0.52 + up * 0.25, up.cross(v.unit()) * -2.4); }
            else if m.low { let v = v3(m.v.x, -m.v.y, 0.0) * feel.blow.min(1.5); d.blow(v * 0.10 + up * 0.35, up * 0.45, v * -0.75 + up * 0.3, up.cross(side) * 1.6); }
            else { match m.act {
                // the hips go over the top, the rest of him turns round them
                Act::Over => { d.over = true; let w = crate::rink::wall(place).0; let t = 0.34 + 0.05 * w; let go = v3(((m.spot.x - place.x) * 1.5).clamp(-1.8, 1.8), ((w + 0.12) / t).clamp(2.2, 6.0), 0.5 * 9.81 * feel.pull * t + 0.24 / t); let was = d.hips().1; d.slow(0.25); let spin = up.cross(v3(0.0, 1.0, 0.0)) * (3.2 * feel.blow); d.blow(go + v3(was.x * 0.2, 0.0, 0.0), go, go, spin); }
                Act::Heels => { let k = if b.dot(side) > 0.0 { 1.0 } else { -1.0 }; d.blow(b * 0.16 + up * 2.3, b * 0.16 + up * 2.9, b * 0.16 + up * 3.0, up.cross(side) * (6.6 * k * feel.blow.min(1.4))); }
                Act::Boards => d.blow(b * 0.42 + up * (0.05 * hard), b * 0.36, b * 0.22, v3(0.0, 0.0, 0.0)),
                _ => d.blow(b * 0.40 + up * (0.06 * hard), b * 0.24 + up * (0.05 * hard), b * -0.04, v3(0.0, 0.0, 0.0)),
            } }
            self.doll = Some(Box::new(d)); self.fade = None;
        }
        if !falls(m.act) && let Some(d) = self.doll.take() { self.fade = Some((d.pose(), 0.0)); }
        if let Some(d) = &mut self.doll {
            let t = d.t; let tone = mix(0.75, 0.16, ease((t - 0.10) / 0.55)); d.step(dt, &now, tone, feel, bars); let s = d.pose(); let gone = self.bones[17].0; self.bones = doll::unstand(&s, place, face); if !d.stick { self.bones[17].0 = gone; } now = s; shown = true;
        } else if let Some((s, k)) = &mut self.fade {
            let was = ease(*k); *k += dt / 0.45; if *k >= 1.0 || (s[0].1 - now[0].1).len() > 2.2 { self.fade = None; } else { let mut o = doll::between(j, s, &now, (ease(*k) - was) / (1.0 - was).max(1e-4), hand); let low = [13usize, 16, 12, 15, 7, 10, 4].iter().map(|i| (o[*i].1 + o[*i].0.on(if *i == 13 || *i == 16 { v3(0.0, -0.05, -0.14) } else { v3(0.0, 0.0, 0.0) })).z - if *i == 13 || *i == 16 { 0.0 } else { 0.05 }).fold(0.0f32, f32::min); for q in o.iter_mut() { q.1.z -= low; }
                let gone = self.bones[17].0; let bare = gone.2.len() < 0.5; self.bones = doll::unstand(&o, place, face); if bare { self.bones[17].0 = gone; } *s = o; now = o; shown = true; }
        }
        if m.act == Act::Over && m.kind & 8 != 0 && self.doll.is_none() && self.bones[17].0.2.len() > 0.5 { let q = behind(now[17].0, now[17].1); now[17].0 = q; self.bones[17] = doll::unstand(&now, place, face)[17]; }
        let _ = shown; let v = match &self.seen { Some(o) if dt > 1e-4 => std::array::from_fn(|k| { let v = (now[k].1 - o.s[k].1) * (1.0 / dt); if v.len() > 14.0 { v * (14.0 / v.len()) } else { v } }), _ => [v3(m.v.x, -m.v.y, 0.0); 18] }; self.seen = Some(Seen { s: now, v, act: m.act, p: place });
    }
    /// the bones if the pose were changed by this, without doing it
    pub fn probe(&self, more: &Pose, z: &Size, j: &Joints) -> [(M3, V3); 18] { let mut b = self.clone(); for i in 0..N { b.pose[i] += more[i]; } b.quick = 1.0; b.grow(j); b.solve(z, j); b.bones }
    pub fn doll(&self) -> Option<&Doll> { self.doll.as_deref() }
    fn half(&mut self, m: &Skater, place: V2, face: f32, puck: Option<V3>, k: f32, dt: f32, z: &Size, j: &Joints) {
        if !self.right { self.work(m, place, face, puck, k, dt, z, j); return; }
        let over = |v: V2| v2(v.x, -v.y); let mut q = m.clone(); q.p = over(m.p); q.v = over(m.v); q.from = over(m.from); q.spot = over(m.spot); q.face = -m.face; q.drive = -m.drive; q.turning = -m.turning; q.side = -m.side; q.screen = -m.screen; q.jolt.v = over(m.jolt.v); q.jolt.side = -m.jolt.side;
        self.mirror(); for i in [5, 6, 7, 11, 12, 13] { self.bones.swap(i, i + 3); } for b in self.bones.iter_mut() { b.1.x = -b.1.x; b.0 = turned_over(b.0); }
        self.work(&q, over(place), -face, puck.map(|v| v3(v.x, v.y, -v.z)), k, dt, z, j); self.mirror();
        for i in [5, 6, 7, 11, 12, 13] { self.bones.swap(i, i + 3); }
        for (a, o) in self.bones.iter_mut() { *a = turned_over(*a); o.x = -o.x; }
    }
    fn work(&mut self, m: &Skater, place: V2, face: f32, puck: Option<V3>, k: f32, dt: f32, z: &Size, j: &Joints) {
        let dt = dt.clamp(0.0, 0.1); self.time += dt; let slow = |x: f32, to: f32, t: f32| to + (x - to) * (-dt / t).exp(); let (f, l) = (V2::turned(face), V2::turned(face).left());
        if dt > 0.0 { let a = (m.v - self.v) * (1.0 / dt.max(1.0 / 60.0)); let a = if a.len() > 26.0 { a.unit() * 26.0 } else { a }; let n = (-dt / 0.13).exp(); self.acc = a.mix(self.acc, n); self.v = m.v; }
        let pace = m.v.len(); self.drive = slow(self.drive, if m.act == Act::Burst { 1.0 } else { m.push }, 0.11); self.back = slow(self.back, if m.back { 1.0 } else { 0.0 }, 0.10); self.side = slow(self.side, m.side, 0.05);
        let d = if pace > 1.5 { wrap(m.v.angle() - face) } else { 0.0 }; let d = if d.abs() > 2.0 { 0.0 } else { -d.clamp(-1.0, 1.0) * (pace / 4.0).min(1.0) }; self.drift = slow(self.drift, d, 0.10); self.cross = slow(self.cross, (-m.turning / 2.5).clamp(-1.0, 1.0) * self.drive * (pace / 5.0).min(1.0), 0.12);
        self.round = slow(self.round, (-m.turning / 2.3).clamp(-1.0, 1.0) * (pace / 5.0).min(1.0), 0.13);
        // the beat of the game, seen between its ticks
        let gap = m.beat - self.beat; self.beat = if gap.abs() > 0.4 { m.beat } else { slow(self.beat, m.beat, 0.03) };
        if m.act != self.act { if m.act == Act::Stop { self.stop = if m.turning.abs() > 0.4 { -m.turning.signum() } else if self.side < 0.0 { -1.0 } else { 1.0 }; } self.act = m.act; }
        let t = m.t as f32 + k; self.slide = slow(self.slide, m.v.dot(l), 0.06); if (m.role == 0) != self.guard { self.guard = m.role == 0; self.shaft = if self.guard { 0.80 } else { SHAFT }; } { let w = moves::whole(m, 17.0).1; let mut r = std::mem::take(&mut self.reel); r.step(m, t, dt, puck.is_some(), self.stop > 0.0, w); self.reel = r; } let aim = if self.guard { self.tend(m, t, m.v.dot(f)) } else { self.aim(m, t, self.acc.dot(l), self.acc.dot(f), pace) }; let aim = if m.team < 2 && m.role != 0 && puck.is_none() && (matches!(m.act, Act::Bench | Act::Vault { out: false }) || m.act == Act::Over && m.kind & 8 != 0) { climb::beside(aim, &self.pose, place, f, l) } else { aim }; let aim = if let Some(c) = self.show.and_then(|q| reel::clips().get(q.0)) { let q = c.at(self.show.unwrap().1); reel::nearest(&mut self.pose, &mut self.speed, &q); q } else { aim }; let lift = self.whole.2; let (was, mut now) = (self.whole, moves::whole(m, t));
        // a turn that was cut short is brought to its end quickly, not all at once
        let fade = (-dt / 0.09).exp(); self.rest = (self.rest.0 * fade, self.rest.1 * fade); if wrap(now.0 + self.rest.0 - was.0).abs() > 0.7 { self.rest.0 = wrap(was.0 - now.0) * fade; } if wrap(now.1 + self.rest.1 - was.1).abs() > 0.7 { self.rest.1 = wrap(was.1 - now.1) * fade; } now.0 += self.rest.0; now.1 += self.rest.1; self.whole = now; if matches!(m.act, Act::Boxed | Act::Bench | Act::Vault { .. } | Act::Over) && self.sat != matches!(m.act, Act::Boxed | Act::Bench | Act::Over) { climb::lift(&mut self.pose, lift - self.whole.2); } self.sat = matches!(m.act, Act::Boxed | Act::Bench | Act::Over); let off = m.kit & 1 != 0; self.bare = m.act == Act::Cup || m.team > 1 || off; if (m.team > 1 || off) != self.free { self.free = !self.free; if off || !self.free { for i in [BX, BY, BZ] { self.pose[i] = if self.free { 0.0 } else { READY[i] }; self.speed[i] = 0.0; } } }
        // one move runs over into the next: the stick swings round to where it has to be
        let mut aim = aim; if reel::on() && m.role != 0 && !self.bare { let quick = match m.act { Act::Shot | Act::Pass | Act::Poke | Act::Saucer | Act::Flip | Act::Tip | Act::Tuck | Act::Swat | Act::Draw | Act::Hit(_) => 60.0, Act::Lift => 60.0, Act::Wind => 40.0, Act::Hook | Act::Grab | Act::Hip | Act::Block | Act::Drag | Act::Reverse => 26.0, Act::Vault { .. } | Act::Over | Act::Heels | Act::Dive | Act::Fight(_) | Act::Down { .. } | Act::Rise { .. } | Act::Hurt { .. } => 999.0, _ => 15.0 }; if self.goal[30] > -5.0 { let k = 1.0 - (-dt * quick).exp(); aim = reel::over(&self.goal, &aim, k); } self.goal = aim; } else { self.goal[30] = -9.0; }
        let w = match m.act { Act::Scrum | Act::Lean => 15.0, Act::Lift => if t < 14.0 { 48.0 } else { 30.0 }, Act::Shot | Act::Pass => 42.0, Act::Wind | Act::Burst | Act::Poke | Act::Flip => 30.0, Act::Down { .. } | Act::Hurt { .. } => 26.0, Act::Reel | Act::Boards | Act::Heels | Act::Over | Act::Hit(_) | Act::Recoil => 32.0, Act::Vault { out } => 22.0 + 36.0 * if out && t >= climb::UP as f32 { 1.0 } else { ease(t / 14.0) }, Act::Swat | Act::Draw => 40.0, Act::Saucer | Act::Tip | Act::Tuck | Act::Hip | Act::Block => 34.0, Act::Dive | Act::Drag | Act::Reverse | Act::Wrap | Act::Leave => 30.0, Act::Sign(_) | Act::Give => 17.0, Act::Fight(b) => match b { Jab | Hook | Cross | Upper | Low | Pound | Hurt(_) => 44.0, crate::fight::Blow::Block | Duck | Shove => 38.0, Floor | Pin => 26.0, Proud => 16.0, _ => 26.0 }, Act::Save(Dive | Stack(_)) => 26.0, Act::Save(_) => 36.0, _ => 24.0 };
        // a stick that has a long way to go is not whipped there
        let far = { let g = |k: usize| ((aim[k] - self.pose[k]).powi(2) + (aim[k + 1] - self.pose[k + 1]).powi(2) + (aim[k + 2] - self.pose[k + 2]).powi(2)).sqrt(); g(BX).max(1.6 * g(TX)) }; let easy = if matches!(m.act, Act::Free | Act::Joy | Act::Stop | Act::Rise { .. } | Act::Leave | Act::Burst | Act::Spin | Act::Boards) { (if reel::on() { 21.0 } else { 27.0 }) / far.max(0.01) } else { 999.0 };
        let played = self.reel.one.is_some() || reel::on() && matches!(m.act, Act::Free | Act::Wind | Act::Stop); let w = if played { w.max(if m.act == Act::Free && self.reel.one.as_ref().is_none_or(|p| p.over) { 28.0 } else { 32.0 }) } else { w };
        let calm_hands = reel::on() && m.role != 0 && !matches!(m.act, Act::Fight(_) | Act::Vault { .. } | Act::Over | Act::Heels);
        let n = (dt * 240.0).ceil().max(1.0) as usize; let h = dt / n as f32;
        for _ in 0..n { for i in 0..N { let w = if (LF..TX).contains(&i) && matches!(m.act, Act::Free | Act::Burst) { 46.0 } else if i == BZ && matches!(m.act, Act::Vault { out: false }) && t < 10.0 { 40.0 } else if (TX..=BZ).contains(&i) { w.min(easy.max(8.0)) } else { w }; let w = if played { match i { CL..=CW => w * 0.86, NL..=NW => w * 0.70, _ => w } } else { w }; let a = w * w * (aim[i] - self.pose[i]) - 2.0 * w * self.speed[i]; self.speed[i] += a * h; }
            // no hand flies faster than an arm can throw it, and letting go of the stick takes a moment
            if calm_hands { for g in [TX, FX] { let v = v3(self.speed[g], self.speed[g + 1], self.speed[g + 2]); let n = v.len(); if n > 10.5 { for i in g..g + 3 { self.speed[i] *= 10.5 / n; } } } self.speed[GR] = self.speed[GR].clamp(-7.0, 7.0); }
            for i in 0..N { self.pose[i] += self.speed[i] * h; } }
        // right over in the air: the turns are as recorded, a spring cannot follow their numbers
        if matches!(m.act, Act::Down { .. }) && t > 2.0 && self.reel.flips() { for i in (HL..=HW).chain(CL..=NW).chain(LF + 3..LF + 6).chain(RF + 3..RF + 6) { self.pose[i] = aim[i]; self.speed[i] = 0.0; } }
        // with the puck the blade is where the puck is
        let on = puck.is_some() && m.role != 0 && !matches!(m.act, Act::Wind | Act::Joy) && !(m.act == Act::Spin && t < 9.0); self.hold = slow(self.hold, if on { 1.0 } else { 0.0 }, if on { 0.05 } else { 0.03 });
        if let Some(p) = puck && on {
            let q = v2(p.x, p.z) - place; let (x, y) = (q.dot(l), -q.dot(f)); let h = v2(x - self.pose[TX], y - self.pose[TY]).unit(); let s = self.side.clamp(-1.0, 1.0); let off = 0.075 * if s.abs() < 0.35 { s / 0.35 } else { s.signum() };
            for (i, v) in [(BX, x - h.y * off), (BY, y + h.x * off), (BZ, 0.0)] { let n = mix(self.pose[i], v, self.hold); self.pose[i] = n; self.speed[i] *= 1.0 - self.hold; }
        }
        self.swing(m, t, puck.map(|p| { let q = v2(p.x, p.z) - place; v3(q.dot(l), -q.dot(f), 0.0) }), dt);
        // nobody can whirl a stick round faster than this: where it would have to go straight through his hand it swings round
        if m.role != 0 && !self.bare && !falls(m.act) && !matches!(m.act, Act::Rise { .. }) { let to = v3(self.pose[BX] - self.pose[TX], self.pose[BY] - self.pose[TY], self.pose[BZ] - self.pose[TZ]); let l = to.len(); if l > 1e-3 { let u = to * (1.0 / l); let w = self.way; let most = dt * 60.0 * if self.struck() > 0.0 { 0.9 } else if matches!(m.act, Act::Shot | Act::Pass | Act::Saucer | Act::Tuck) || m.act == Act::Lift && t < 12.0 { 0.42 } else if reel::on() { 0.16 } else { 0.24 }; let c = u.dot(w).clamp(-1.0, 1.0); let a = c.acos();
            let near = l < 0.8; self.way = if w.len() < 0.5 || a <= most && !near { u } else { let most = most.min(a); let mut side = u - w * c; if side.len() < 0.05 { side = v3(-1.0, 0.0, 0.0) - w * -w.x; } let n = if a < 1e-3 { u } else { w * most.cos() + side.unit() * most.sin() }; let long = l.max(0.8); let b = [self.pose[TX] + n.x * long, self.pose[TY] + n.y * long, (self.pose[TZ] + n.z * long).max(0.0)]; for (i, v) in [BX, BY, BZ].into_iter().zip(b) { self.pose[i] = v; } n }; } } else { self.way = v3(0.0, 0.0, 0.0); }
        // when the arms are too short for it, the shoulders turn and bend towards the puck
        self.bend = if on { (self.bend + (self.miss * 14.0 - self.bend * 0.9) * dt).clamp(0.0, 1.0) } else { slow(self.bend, 0.0, 0.12) };
        self.seat = slow(self.seat, if matches!(m.act, Act::Bench | Act::Boxed | Act::Drive) { 1.0 } else { 0.0 }, 0.10); self.held = matches!(m.act, Act::Vault { .. });
        self.quick = 1.0 - (-dt / 0.026).exp(); // what was changed by hand comes on top; one move's changes go over into the next one's
        let (n, mut own) = crate::edit::of(m, t, self.beat, self.drive, self.back); if n != self.own.0 { for i in 0..N { self.own.2[i] = self.own.1[i] - own[i]; } self.own.0 = n; }
        let out = (-dt / 0.07).exp(); for i in 0..N { self.own.2[i] *= out; own[i] += self.own.2[i]; } self.own.1 = own; if self.hold > 0.0 { for i in [BX, BY, BZ] { own[i] *= 1.0 - self.hold; } }
        self.yields(dt);
        let told = self.pose; if own != [0.0; N] { for i in 0..N { self.pose[i] += own[i]; } } self.shock.take(m, face); self.shock.run(dt); { let (one, calm) = (self.pose[GR].clamp(0.0, 1.0), self.hold); let feet = m.standing() && !matches!(m.act, Act::Save(_) | Act::Vault { .. } | Act::Bench | Act::Boxed | Act::Drive); self.shock.lay(&mut self.pose, one, calm, feet); } self.along_boards(dt); self.settle(z, j); self.ring(m, face, dt); self.pose = told;
    }
    /// what he is after just now
    fn aim(&self, m: &Skater, t: f32, side: f32, ahead: f32, pace: f32) -> Pose {
        let mut q = READY; let s = self.side; let amp = self.drive * (1.0 - self.back); let fast = (pace / 11.0).min(1.0); let calm = (self.time * 1.7).sin();
        // standing or gliding: one skate a little in front
        foot(&mut q, LF, [0.24, -0.16 * fast, 0.0, 0.0, 0.0, mix(0.16, 0.03, fast)]); foot(&mut q, RF, [-0.24, 0.14 * fast, 0.0, 0.0, 0.0, -mix(0.16, 0.03, fast)]);
        q[HZ] = mix(0.66, 0.69, fast) + 0.004 * calm; q[HY] = mix(0.15, 0.10, fast); q[CL] = mix(0.60, 0.56, fast) + 0.01 * calm;
        if amp > 0.01 { // striding
            for (at, o, sign) in [(LF, 0.0, 1.0), (RF, 0.5, -1.0)] {
                let p = (self.beat + o).rem_euclid(1.0); let mut g = stride(p); let outer = (-self.cross * sign).max(0.0); let inner = (self.cross * sign).max(0.0);
                // over in a bend: the outer skate steps across, the inner one pushes below the body
                let near = |c: f32, w: f32| { let d = (p - c + 0.5).rem_euclid(1.0) - 0.5; (1.0 - (d / w).powi(2)).max(0.0) }; g[0] -= outer * 0.40 * near(0.10, 0.36); g[1] -= outer * 0.14 * near(0.05, 0.30); g[2] += outer * 0.06 * near(0.92, 0.12); g[0] -= inner * 0.62 * near(0.58, 0.30); g[5] -= inner * 0.45 * near(0.58, 0.30);
                let g = [g[0] * sign, g[1], g[2], g[3], g[4] * sign, g[5] * sign]; let was: [f32; 6] = q[at..at + 6].try_into().unwrap(); let mut o = [0.0; 6]; for i in 0..6 { o[i] = mix(was[i], g[i], amp); } foot(&mut q, at, o);
            }
            let c = ((self.beat - 0.20) * TAU).cos(); q[HX] += 0.075 * c * amp; q[HR] -= 0.07 * c * amp; q[CR] += 0.05 * c * amp; q[HW] += 0.10 * c * amp; q[CW] -= 0.13 * c * amp; q[NW] += 0.03 * c * amp; q[HZ] += (-0.045 - 0.015 * (2.0 * (self.beat - 0.08) * TAU).cos()) * amp; q[HY] -= 0.05 * amp; q[CL] += 0.14 * amp; q[HL] += 0.10 * amp; q[NL] -= 0.04 * amp;
            q[BX] += 0.16 * c * amp; q[TX] += 0.05 * c * amp; q[TY] += 0.03 * c * amp;
        }
        if self.back > 0.01 { // backwards: low, both skates on the ice, cutting out in turn
            let mut b = q; let a = self.beat * TAU; for (at, o, sign) in [(LF, 0.0, 1.0f32), (RF, PI, -1.0)] { let (w, y) = ((a + o).sin(), (a + o).cos()); let k = self.drive; foot(&mut b, at, [sign * (0.27 + 0.13 * w * k), 0.02 - 0.15 * y * k, 0.0, 0.0, sign * 0.10 * w * k, sign * (0.05 - 0.38 * y * k)]); }
            b[HX] = -0.05 * a.sin() * self.drive; b[HZ] = 0.60; b[HY] = 0.20; b[HL] = 0.26; b[CL] = 0.52; b[HW] = 0.10 * a.cos() * self.drive; b[NL] = 0.02; b[TY] = -0.44; b[BY] = -1.62; b[BX] = 0.05 + 0.18 * (self.time * 1.9).sin(); q = between(&q, &b, self.back);
        }
        let mut leans = 0.0; if (m.kit == 0 || m.team > 1) && m.act != Act::Drive && let Some((p, l)) = reel::skate(&reel::Way { amp: self.drive, over: self.round, back: self.back, pace, puck: self.hold, time: self.time, beat: self.beat, kind: if m.team > 1 { 2 } else { 0 } }) { q = p; q[HZ] += 0.004 * calm; q[CL] += 0.012 * calm; leans = l; }
        // hands to the side where the puck is
        // (the recorded strides carry the stick at the hip when there is no puck: there it stays)
        let s = if reel::on() && m.act != Act::Drive { 1.0 + (s - 1.0) * self.hold } else { s };
        q[TX] += 0.13 * (1.0 - s) * 0.5 + 0.02; q[CW] += 0.05 * s - 0.05; q[BX] = mix(-0.42, q[BX], (s + 1.0) * 0.5);
        // skates and hips follow the way he travels, the chest looks where he turns
        let d = self.drift; for i in [LF, RF] { q[i + 5] += d * 0.62; let (x, y) = (q[i], q[i + 1]); let (sn, c) = (d * 0.5).sin_cos(); q[i] = x * c - y * sn; q[i + 1] = x * sn + y * c; } q[HW] += d * 0.38; q[CW] -= d * 0.10; q[NW] -= d * 0.22 + self.cross * -0.20;
        match m.act {
            Act::Stop => {
                let e = self.stop; q = READY; let bite = (pace / 6.0).clamp(0.35, 1.0); let turn = 1.35 * bite; let (lead, rear) = if e > 0.0 { (RF, LF) } else { (LF, RF) };
                foot(&mut q, lead, [-0.10 * e, -0.40 * bite, 0.0, 0.0, 0.42 * e * bite, turn * e]); foot(&mut q, rear, [0.12 * e, 0.10, 0.0, 0.0, 0.42 * e * bite, (turn - 0.12) * e]);
                for (i, v) in [(HX, 0.02 * e), (HY, 0.36), (HZ, 0.58), (HL, 0.16), (HW, 0.85 * e * bite), (CL, 0.56), (CW, 0.30 * e), (NL, 0.05), (NW, 0.0), (BX, 0.30 * s), (BY, -1.44), (TY, -0.30)] { q[i] = v; }
            }
            Act::Wind => {
                let w = m.wind as f32; let left = m.release() as f32 - t; let loaded = with(&q, &[(HX, 0.07), (HY, 0.12), (HZ, 0.63), (HL, 0.26), (HW, 0.32), (CL, 0.56), (CW, 0.72), (NL, 0.10), (NW, 0.10), (TX, -0.26), (TY, -0.62), (TZ, 0.86), (LOW, 0.60)]);
                let high = ((w - 8.0) / 9.0).clamp(0.0, 1.0); let mut a = with(&loaded, &[(BX, mix(0.60, 1.05, high)), (BY, mix(-0.80, 0.30, high)), (BZ, mix(0.02, 1.50, high)), (TX, mix(-0.24, -0.16, high)), (TY, mix(-0.52, -0.72, high)), (TZ, mix(0.86, 1.00, high)), (CW, mix(0.45, 0.85, high))]);
                if m.letgo && high > 0.0 && left < 8.0 { let k = ease(1.0 - left / 8.0); let hit = with(&loaded, &[(BX, 0.46), (BY, -1.02), (BZ, 0.0), (CW, 0.30), (HX, -0.04), (HY, 0.04)]); a = between(&a, &hit, k); }
                foot(&mut a, LF, [0.27, 0.20, 0.0, 0.0, 0.0, 0.40]); foot(&mut a, RF, [-0.24, -0.26, 0.0, 0.0, 0.0, -0.10]); q = a;
            }
            Act::Shot => {
                let hard = ((m.wind as f32 - 4.0) / 14.0).clamp(0.25, 1.0); let mut p = with(&q, &[(HX, -0.08), (HY, 0.02), (HZ, 0.62), (HL, 0.34), (HW, -0.20), (CL, 0.66), (CW, 0.10), (TX, -0.20), (TY, -0.46), (TZ, 0.98), (LOW, 0.56), (NW, 0.05), (NL, 0.05)]); foot(&mut p, RF, [-0.17, -0.30, 0.0, 0.0, 0.0, 0.0]); foot(&mut p, LF, [0.30, 0.34, 0.03 * hard, 0.35 * hard, 0.1, 0.45]);
                let hit = with(&p, &[(BX, 0.32), (BY, -1.25), (BZ, 0.0)]); let through = with(&p, &[(BX, -0.10), (BY, -1.75), (BZ, 0.25 + 0.35 * hard), (CW, -0.28), (HW, -0.34), (TZ, 0.96)]); let end = with(&p, &[(BX, -0.95), (BY, -1.45), (BZ, 0.45 + 0.85 * hard), (CW, -0.62), (HW, -0.46), (TX, -0.16), (TZ, 1.02), (LF + 2, 0.12 * hard), (LF + 3, 0.6 * hard), (HZ, 0.66)]);
                q = keys(t, &[(0.0, hit), (4.0, through), (9.0, end), (15.0, end), (23.0, q)]);
            }
            Act::Pass => { let p = with(&q, &[(CW, 0.05), (HW, -0.08), (TY, -0.44)]); q = keys(t, &[(0.0, with(&p, &[(BX, 0.36), (BY, -1.25), (CW, 0.28)])), (5.0, with(&p, &[(BX, 0.02), (BY, -1.68), (BZ, 0.06), (CW, -0.14)])), (10.0, with(&p, &[(BX, -0.30), (BY, -1.66), (BZ, 0.22), (CW, -0.26)])), (15.0, with(&p, &[(BX, -0.28), (BY, -1.64), (BZ, 0.18), (CW, -0.22)])), (24.0, q)]); }
            Act::Flip => { q = keys(t, &[(0.0, with(&q, &[(BX, 0.26), (BY, -1.30), (HZ, 0.60)])), (5.0, with(&q, &[(BX, 0.12), (BY, -1.62), (BZ, 0.10), (HZ, 0.64)])), (10.0, with(&q, &[(BX, 0.05), (BY, -1.70), (BZ, 0.85), (TZ, 0.86), (CL, 0.42), (HZ, 0.70)])), (16.0, with(&q, &[(BX, 0.05), (BY, -1.68), (BZ, 0.75), (CL, 0.44)])), (26.0, q)]); }
            Act::Burst => { let p = with(&q, &[(HZ, 0.58), (HL, 0.62), (CL, 1.02), (CW, -0.50), (HW, -0.20), (CR, 0.10), (NL, -0.10), (NW, -0.02), (TX, -0.34), (TY, -0.42), (TZ, 0.86), (BX, -0.75), (BY, -1.42), (BZ, 0.10), (HY, 0.02)]); q = keys(t, &[(0.0, q), (5.0, p), (17.0, p), (26.0, q)]); }
            Act::Poke => { let p = with(&q, &[(CL, 0.92), (CW, 0.50), (HL, 0.44), (HZ, 0.58), (TX, -0.10), (TY, -0.86), (TZ, 0.80), (BX, 0.02), (BY, -2.05), (GR, 0.0), (FX, 0.52), (FY, 0.02), (FZ, 0.92), (LF + 1, 0.30), (RF + 1, -0.36), (LF + 5, 0.4)]); q = keys(t, &[(0.0, q), (5.0, p), (10.0, p), (22.0, q)]); }
            Act::Hook => { let tug = (t * 0.55).sin(); let p = with(&q, &[(CL, 0.62), (CW, 0.20 + 0.12 * tug), (TX, -0.22), (TY, -0.46 + 0.06 * tug), (TZ, 0.98), (BX, 0.10 - 0.15 * tug), (BY, -1.60 + 0.10 * tug), (BZ, 0.72)]); q = keys(t, &[(0.0, q), (7.0, p), (22.0, p), (30.0, q)]); }
            // low and wide, his back or his hip to the other one, the puck on the far side of him; on the backhand with one hand, the other arm keeps the man off
            Act::Shield => { let c = -m.screen; let e = if c < 0.0 { -1.0f32 } else { 1.0 }; let k = (c.abs() / 1.2).min(1.0); let r = ease(t / 9.0); let mut p = with(&q, &[(HZ, 0.56), (HY, 0.17), (HX, -0.05 * e * k), (HL, 0.36), (HW, q[HW] + 0.22 * c), (CL, 0.70 - 0.10 * k), (CW, q[CW] + 0.30 * c), (CR, 0.12 * e * k), (NL, 0.05), (NW, q[NW] - 0.55 * e * k), (TZ, 0.80)]);
                if c < 0.0 { for (i, v) in [(TX, -0.30 - 0.34 * k), (TY, -0.44 + 0.30 * k), (GR, 1.0 - k), (FX, 0.42 + 0.26 * k), (FY, -0.30 + 0.26 * k), (FZ, 1.00)] { p[i] = v; } } else { for (i, v) in [(TX, -0.16 + 0.26 * k), (TY, -0.46 + 0.10 * k), (LOW, 0.44)] { p[i] = v; } }
                p[LF] += 0.09; p[RF] -= 0.09; q = between(&q, &p, r); }
            // headlong into the boards: he takes it on forearms and stick, the chest comes after, then he pushes himself off
            Act::Reel if m.kind == 32 => { let p = with(&q, &[(HX, 0.0), (HY, 0.10), (HZ, 0.60), (HL, 0.10), (HW, 0.0), (HR, 0.0), (CL, 0.34), (CR, 0.05), (CW, 0.10), (NL, 0.10), (NW, -0.25), (GR, 1.0), (TX, -0.30), (TY, -0.34), (TZ, 1.12), (BX, 1.06), (BY, -0.36), (BZ, 0.42), (LF, 0.24), (LF + 1, -0.24), (LF + 5, 0.3), (RF, -0.22), (RF + 1, 0.30), (RF + 5, -0.35)]); let flat = with(&p, &[(HY, -0.04), (CL, 0.10), (HZ, 0.64), (TY, -0.30), (TZ, 1.20), (NL, -0.05)]); let off = with(&p, &[(CL, 0.26), (HY, 0.14), (TY, -0.52), (TZ, 1.08), (BY, -0.50)]); q = keys(t, &[(0.0, p), (4.0, flat), (9.0, flat), (16.0, off), (25.0, q)]); }
            Act::Reel => { let w = (t * 0.5).sin() * (1.0 - t / 26.0).max(0.0); let p = with(&q, &[(CL, 0.15), (CR, 0.45 * w), (HR, -0.2 * w), (HX, 0.08 * w), (GR, 0.0), (FX, 0.62), (FY, -0.12), (FZ, 1.25), (TX, -0.70), (TY, -0.48), (TZ, 0.95), (BX, -0.9), (BY, -1.1), (BZ, 0.35), (NL, -0.15)]); q = keys(t, &[(0.0, q), (6.0, p), (15.0, p), (25.0, q)]); }
            Act::Down { back } => { q = keys(t, &if back { [(0.0, q), (7.0, tumble()), (15.0, lying(true)), (74.0, lying(true)), (92.0, sitting()), (112.0, kneeling())] } else { [(0.0, q), (7.0, trip()), (15.0, lying(false)), (74.0, lying(false)), (92.0, propped()), (112.0, kneeling())] }); }
            Act::Rise { .. } => { q = keys(t, &[(0.0, kneeling()), (12.0, half_up()), (28.0, q)]); }
            Act::Joy if m.kind < 3 => { let hop = (t * 0.20).sin(); let mut p = with(&q, &[(HZ, 0.72 + 0.03 * hop), (HL, 0.05), (HY, 0.0), (CL, -0.10), (CR, 0.10 * hop), (NL, -0.28), (TX, -0.46), (TY, -0.22), (TZ, 1.72 + 0.05 * hop), (BX, -0.75), (BY, -0.70), (BZ, 2.95), (GR, 0.0), (FX, 0.50), (FY, -0.22), (FZ, 1.82 + 0.07 * hop)]); if amp < 0.5 { foot(&mut p, LF, [0.20, -0.12, 0.0, 0.0, 0.0, 0.05]); foot(&mut p, RF, [-0.20, 0.12, 0.0, 0.0, 0.0, -0.05]); } q = keys(t, &[(0.0, q), (14.0, p), (150.0, p), (170.0, q)]); }
            // bent over the dot, the stick across
            Act::Draw => { q = with(&READY, &[(HY, 0.24), (HZ, 0.55), (HL, 0.66), (CL, 1.10), (CW, 0.08), (NL, -0.22), (TX, -0.26), (TY, -0.62), (TZ, 0.72), (BX, 0.16 + 0.02 * calm), (BY, -1.30), (LOW, 0.62)]); foot(&mut q, LF, [0.36, -0.02, 0.0, 0.0, 0.0, 0.25]); foot(&mut q, RF, [-0.36, 0.08, 0.0, 0.0, 0.0, -0.25]); }
            _ => {}
        }
        // without a stick both arms hang and swing against the legs; BX, BY: how the hands are turned, BZ: how high the elbows
        if (m.team > 1 && !reel::on()) || m.kit & 1 != 0 && m.role != 0 { let c = ((self.beat - 0.20) * TAU).cos() * amp; for (i, v) in [(FX, 0.46), (FY, -0.16 - 0.20 * c), (FZ, 0.86 + 0.07 * amp + 0.05 * c.abs()), (TX, -0.46), (TY, -0.16 + 0.20 * c), (TZ, 0.86 + 0.07 * amp + 0.05 * c.abs()), (BX, 0.0), (BY, 0.0), (BZ, 0.0), (GR, 0.0)] { q[i] = v; } q[CL] = 0.34 + 0.30 * amp; q[CW] *= 0.6; q[NL] = 0.0; }
        // the referee with the goal in his hands: both on the bar, his weight against it; where there is no room behind it he leans back and pulls
        if m.team > 1 && m.act == Act::Free && m.kind > 64 { let back = m.kind == 66; let c = (self.time * 5.2).sin(); for (i, v) in [(FX, 0.36), (TX, -0.36), (FY, if back { -0.70 } else { -0.60 }), (TY, if back { -0.70 } else { -0.60 }), (FZ, 1.16), (TZ, 1.16), (BX, 0.0), (BY, 0.0), (BZ, 0.25), (GR, 0.0), (HX, 0.0), (HY, if back { 0.26 } else { 0.16 }), (HZ, 0.72), (HL, if back { 0.05 } else { 0.34 }), (CL, if back { 0.20 } else { 0.46 }), (CW, 0.03 * c), (CR, 0.0), (NL, -0.10), (NW, 0.0)] { q[i] = v; } foot(&mut q, LF, [0.17, if back { -0.22 } else { 0.10 } + 0.16 * c, 0.0, 0.0, 0.0, 0.22]); foot(&mut q, RF, [-0.17, if back { -0.22 } else { 0.10 } - 0.16 * c, 0.0, 0.0, 0.0, -0.22]); return q; }
        let hands = [q[BX], q[BY], q[BZ]]; if let Act::Fight(b) = m.act { q = punch::pose(b, m, &q, t, self.time); return self.reel.put(&q, t, false); } if let Some(p) = moves::pose(m, &q, t, self.time) { q = p; }
        if m.act == Act::Wind && let Some(p) = reel::wind(m, t, &q) { q = p; } q = self.reel.put(&q, t, self.hold > 0.5);
        if m.kit & 1 != 0 && m.team < 2 { for (i, v) in [BX, BY, BZ].into_iter().zip(hands) { q[i] = if matches!(m.act, Act::Free | Act::Stop) { v } else { 0.0 }; } q[GR] = 0.0; }
        if m.standing() && !matches!(m.act, Act::Stop | Act::Draw | Act::Cup | Act::Give) {
            // into the bend, and against what pushes: the body leans the way it is being speeded
            let b = (side / 9.8 * 0.72).clamp(-0.46, 0.46); let b = if leans * b > 0.0 { b - leans.clamp(-b.abs(), b.abs()) } else { b }; let (sn, c) = b.sin_cos(); q[HX] += q[HZ] * sn * 0.85; q[HZ] *= c.max(0.9); q[HR] += b * 0.85; q[CR] += b * 0.75; q[NR] += b * 0.25; for i in [LF, RF] { q[i + 4] += b * 0.8; } q[TX] += 0.10 * sn; q[BX] += 0.10 * sn * 0.0;
            let a = (ahead * 0.013).clamp(-0.20, 0.17); q[CL] += a; q[HY] -= a * 0.45;
            // recorded strides: the hands go along with the chest, and a stick held at the hip passes in front of the belly
            if reel::on() && m.role != 0 && m.kit & 1 == 0 && m.team < 2 && self.reel.one.as_ref().is_none_or(|p| p.over) { let k = 1.0 - self.hold; let go = a.max(0.0) * 0.7; for i in [TY, FY] { q[i] -= go * k; } q[BY] -= go * 0.5 * k; let hip = ((q[TY] + 0.30) / 0.30).clamp(0.0, 1.0) * k; q[TY] -= 0.17 * hip; q[BY] -= 0.17 * hip; q[TX] -= 0.06 * hip; }
        }
        q
    }
    /// a goalkeeper: his hands are where the game says, the rest of him goes with them
    fn tend(&self, m: &Skater, t: f32, ahead: f32) -> Pose {
        let g = &m.guard; let calm = (self.time * 2.1).sin(); let (gx, gz, bx, bz) = (g.glove.x, g.glove.y, g.block.x, g.block.y);
        let mut q = with(&READY, &[(HY, 0.17), (HZ, 0.575 + 0.006 * calm), (HL, 0.42), (HW, 0.0), (CL, 0.62 + 0.012 * calm), (CR, 0.0), (CW, 0.0), (NL, 0.02), (NW, 0.0), (TX, bx + 0.04), (TY, -0.40), (TZ, bz.max(0.30)), (BX, -0.04 + 0.03 * calm), (BY, -1.06), (GR, 0.0), (FX, gx - 0.02), (FY, -0.46), (FZ, gz)]);
        // shuffling: one skate opens, the other follows; long ways are pushed
        let v = self.slide; let k = (v.abs() / 2.0).min(1.0); let e: f32 = if v >= 0.0 { 1.0 } else { -1.0 }; let w = (self.beat * TAU).sin(); let (wide, lift) = (0.31 + 0.07 * w * k, 0.05 * k * (self.beat * TAU).cos().max(0.0)); let on = (ahead / 5.0).clamp(-1.0, 1.0);
        foot(&mut q, LF, [wide + 0.05 * e.max(0.0) * k, -0.02 - 0.22 * w * on, if e > 0.0 { lift } else { 0.0 }, 0.0, 0.0, 0.20 + 0.45 * k * e.max(0.0)]); foot(&mut q, RF, [-wide - 0.05 * (-e).max(0.0) * k, -0.02 + 0.22 * w * on, if e < 0.0 { lift } else { 0.0 }, 0.0, 0.0, -0.20 - 0.45 * k * (-e).max(0.0)]); q[HX] += 0.05 * v.clamp(-1.0, 1.0); q[HR] -= 0.05 * e * k;
        let easy = reel::goalie(g.far, self.time); if let Some(p) = &easy { let feet = (1.0 - k) * (1.0 - on.abs()).max(0.0); for i in 0..TX { q[i] = if i < LF { mix(q[i], p[i], 0.9) } else { mix(q[i], p[i], feet) }; } }
        { let r = if easy.is_some() { 0.0 } else { g.far }; for (i, v) in [(HZ, 0.655), (HL, 0.24), (CL, 0.40), (HY, 0.12)] { q[i] = mix(q[i], v, r); } let on = ((ahead - 1.6) / 1.8).clamp(0.0, 1.0); if on > 0.0 { for (at, o, sign) in [(LF, 0.0, 1.0f32), (RF, 0.5, -1.0)] { let s = stride(self.beat + o); let s = [s[0] * sign + 0.06 * sign, s[1], s[2], s[3], s[4] * sign, s[5] * sign]; for i in 0..6 { q[at + i] = mix(q[at + i], s[i], on); } } let c = ((self.beat - 0.20) * TAU).cos(); q[HX] += 0.06 * c * on; q[CW] -= 0.12 * c * on; q[HW] += 0.08 * c * on; q[HZ] = mix(q[HZ], 0.62, on); q[CL] = mix(q[CL], 0.66, on); q[BX] += 0.14 * c * on; } }
        if let Act::Limber(k) = m.act { return moves::limber(k, &q, t); }
        if let Act::Save(kind) = m.act {
            let r = keeper::grown(kind, t); let r = if matches!(kind, Dive | Stack(_) | Lunge(_) | Split(_)) || m.guard.held == 0 { r } else { 1.0 }; let mut p = q;
            match kind {
                Fly => { for (i, v) in [(HZ, 0.40), (HY, 0.14), (HL, 0.22), (CL, 0.44), (TZ, bz.max(0.42)), (BY, -0.92), (KL, 1.0), (KR, 1.0)] { p[i] = v; } foot(&mut p, LF, [0.60, 0.10, 0.13, 0.0, -1.05, 1.25]); foot(&mut p, RF, [-0.60, 0.10, 0.13, 0.0, 1.05, -1.25]); }
                Kick(s) => { let e = s as f32; let (a, b, ka, kb) = if s > 0 { (LF, RF, KL, KR) } else { (RF, LF, KR, KL) }; for (i, v) in [(HX, 0.12 * e), (HZ, 0.36), (HY, 0.16), (HL, 0.30), (HR, 0.16 * e), (CL, 0.58), (CR, 0.16 * e), (BX, 0.30 * e), (BY, -0.95), (kb, 1.0), (ka, 0.25)] { p[i] = v; } foot(&mut p, a, [1.06 * e, -0.16, 0.10, -0.1, -0.85 * e, 0.55 * e]); foot(&mut p, b, [-0.42 * e, 0.16, 0.12, 0.2, 0.9 * e, -1.1 * e]); }
                Stack(s) => { let e = s as f32; let (a, b) = if s > 0 { (LF, RF) } else { (RF, LF) }; for (i, v) in [(HX, 0.36 * e), (HZ, 0.235), (HY, 0.02), (HL, 0.06), (HR, -1.30 * e), (CL, 0.10), (CR, -1.12 * e), (NR, -0.50 * e), (KL, 0.0), (KR, 0.0), (TY, -0.35), (BX, -0.10), (BY, -0.95)] { p[i] = v; } foot(&mut p, a, [1.20 * e, -0.12, 0.10, -0.2, -1.40 * e, 0.10 * e]); foot(&mut p, b, [1.16 * e, -0.10, 0.38, -0.2, -1.40 * e, 0.10 * e]); }
                Glove => { let far = (gx - 0.45).clamp(-0.4, 0.6); for (i, v) in [(HZ, 0.60 + 0.06 * (gz - 0.8).clamp(0.0, 0.6)), (HX, 0.16 * far), (CL, 0.50), (CR, 0.42 * far + 0.12), (CW, 0.22), (HR, 0.10 * far), (NW, 0.22), (NR, 0.10), (BX, -0.12)] { p[i] = v; } p[LF] += 0.10 * far.max(0.0); p[FY] = -0.46; }
                Block => { let far = (-bx - 0.45).clamp(-0.4, 0.6); for (i, v) in [(HZ, 0.61), (HX, -0.16 * far), (CL, 0.48), (CR, -0.42 * far - 0.10), (CW, -0.20), (NW, -0.20), (TY, -0.46), (TZ, bz), (BX, bx + 0.35), (BY, -0.86), (BZ, (bz - 0.52).max(0.0))] { p[i] = v; } p[RF] -= 0.10 * far.max(0.0); }
                Body => { for (i, v) in [(HZ, 0.66), (HY, 0.10), (HL, 0.20), (CL, 0.30), (NL, 0.16), (FY, -0.36), (TX, -0.34), (TY, -0.38)] { p[i] = v; } }
                Stick(s) => { let e = s as f32; for (i, v) in [(HZ, 0.52), (CL, 0.78), (CW, 0.22 * e), (HX, 0.10 * e), (NL, 0.16), (TX, bx + 0.10 + 0.16 * e), (TY, -0.55), (TZ, 0.52), (BX, 0.62 * e), (BY, -1.12)] { p[i] = v; } p[if s > 0 { LF } else { RF }] += 0.12 * e; }
                // on both knees, legs flat out to the sides, arms wide
                Spread => { for (i, v) in [(HZ, 0.265), (HY, 0.10), (HL, 0.12), (CL, 0.26), (NL, 0.10), (TX, bx), (TY, -0.26), (TZ, bz), (BX, bx - 0.34), (BY, -1.44), (FY, -0.26), (KL, 1.0), (KR, 1.0)] { p[i] = v; } foot(&mut p, LF, [0.92, 0.02, 0.12, 0.0, -1.20, 1.10]); foot(&mut p, RF, [-0.92, 0.02, 0.12, 0.0, 1.20, -1.10]); }
                // one leg shot out along the ice, the other folded under him, the hand on that side over it
                Split(s) => { let e = s as f32; let (a, b, ka, kb) = if s > 0 { (LF, RF, KL, KR) } else { (RF, LF, KR, KL) }; for (i, v) in [(HX, 0.24 * e), (HZ, 0.235), (HY, 0.10), (HL, 0.26), (HR, 0.10 * e), (HW, -0.16 * e), (CL, 0.52), (CR, 0.30 * e), (NR, -0.12 * e), (NL, 0.12), (NW, 0.25 * e), (TY, -0.42), (BX, 0.25 * e), (BY, -0.95), (ka, 0.10), (kb, 1.0)] { p[i] = v; } foot(&mut p, a, [1.24 * e, -0.16, 0.09, -0.15, -1.15 * e, 0.35 * e]); foot(&mut p, b, [-0.58 * e, 0.22, 0.12, 0.2, 1.0 * e, -1.25 * e]); }
                // across on his knees, the far skate pushing
                Slide(s) => { let e = s as f32; let (a, b, ka, kb) = if s > 0 { (LF, RF, KL, KR) } else { (RF, LF, KR, KL) }; for (i, v) in [(HX, 0.08 * e), (HZ, 0.40), (HY, 0.14), (HL, 0.24), (HR, 0.08 * e), (CL, 0.48), (CR, 0.12 * e), (NW, 0.15 * e), (TZ, bz.max(0.42)), (BX, 0.10 * e), (BY, -0.94), (ka, 1.0), (kb, 0.55)] { p[i] = v; } foot(&mut p, a, [0.72 * e, 0.06, 0.13, 0.0, -1.10 * e, 1.15 * e]); foot(&mut p, b, [-0.64 * e, 0.30, 0.08, 0.35, 0.55 * e, -0.75 * e]); }
                // flat through the air to the side, the arm reaching
                Lunge(s) => { let e = s as f32; let (a, b) = if s > 0 { (LF, RF) } else { (RF, LF) }; let air = ((t - 3.0) / 14.0).clamp(0.0, 1.0); let hop = 0.14 * (air * PI).sin(); for (i, v) in [(HX, 0.10 * e), (HZ, 0.25 + hop), (HY, 0.06), (HL, 0.10), (HR, 1.18 * e), (CL, 0.16), (CR, 1.10 * e), (NR, 0.55 * e), (KL, 0.0), (KR, 0.0), (TY, -0.34), (BX, if s > 0 { -0.20 } else { -1.5 }), (BY, -0.90)] { p[i] = v; } foot(&mut p, a, [-0.62 * e, 0.20, 0.12, 0.9, 1.20 * e, 0.2 * e]); foot(&mut p, b, [-0.78 * e, -0.02, 0.34 + hop, 0.7, 1.20 * e, 0.0]); }
                // the stick flat along the ice before both knees
                Paddle => { for (i, v) in [(HZ, 0.36), (HY, 0.16), (HL, 0.40), (CL, 0.86), (CR, -0.10), (NL, 0.10), (TX, -0.42), (TY, -0.52), (TZ, 0.20), (BX, 0.62), (BY, -0.86), (KL, 1.0), (KR, 1.0)] { p[i] = v; } foot(&mut p, LF, [0.66, 0.10, 0.13, 0.0, -1.10, 1.25]); foot(&mut p, RF, [-0.66, 0.10, 0.13, 0.0, 1.10, -1.25]); }
                // against the post: the knee on that side down, the other skate ready to push off
                Post(s) => { let e = s as f32; let (a, b, ka, kb) = if s > 0 { (LF, RF, KL, KR) } else { (RF, LF, KR, KL) }; for (i, v) in [(HX, 0.14 * e), (HZ, 0.44), (HY, 0.10), (HL, 0.14), (HR, 0.10 * e), (CL, 0.30), (CR, 0.12 * e), (NW, 0.55 * e), (TY, -0.36), (TZ, bz), (BX, -0.10), (BY, -0.90), (ka, 0.35), (kb, 0.9)] { p[i] = v; } foot(&mut p, a, [0.30 * e, -0.10, 0.02, 0.0, -0.15 * e, 0.15 * e]); foot(&mut p, b, [-0.66 * e, 0.10, 0.13, 0.0, 1.10 * e, -1.20 * e]); }
                Dive => { for (i, v) in [(HX, 0.0), (HY, 0.06), (HZ, 0.26), (HL, 1.05), (CL, 1.22), (NL, 0.40), (TX, -0.36), (TY, -0.92), (TZ, 0.18), (BX, 0.15), (BY, -1.55), (FX, 0.14), (FY, -0.86), (FZ, 0.16), (KL, 0.0), (KR, 0.0)] { p[i] = v; } foot(&mut p, LF, [0.42, 0.52, 0.15, 1.1, 0.0, 0.5]); foot(&mut p, RF, [-0.42, 0.52, 0.15, 1.1, 0.0, -0.5]); }
            }
            q = between(&q, &p, r);
        } else if m.act == Act::Hold { for (i, v) in [(HZ, 0.67), (HY, 0.10), (HL, 0.16), (CL, 0.28), (CW, 0.06), (NL, 0.05), (NW, 0.35 * (self.time * 1.3).sin()), (FY, -0.40)] { q[i] = v; } }
        else if m.act == Act::Pass { q = keys(t, &[(0.0, with(&q, &[(BX, 0.30), (BY, -1.00), (CW, 0.35), (TX, -0.22), (TY, -0.48)])), (6.0, with(&q, &[(BX, -0.20), (BY, -1.15), (CW, -0.20), (TX, -0.34), (TY, -0.52)])), (12.0, with(&q, &[(BX, -0.55), (BY, -1.05), (BZ, 0.15), (CW, -0.38)])), (24.0, q)]); }
        // his stick lies flat on the ice across his skates, its broad side to the puck, unless he pokes, passes or throws himself with it
        if !matches!(m.act, Act::Save(Stick(_) | Dive | Lunge(_) | Stack(_)) | Act::Pass | Act::Draw) { q[BX] = q[TX] + 0.63; q[BY] = q[TY] - 0.23; }
        self.reel.put(&q, t, false)
    }
    /// The poses are told for a short man with long shoulders (hips at 0.80, shoulders 0.535 above them and 0.305 to the side). Here the hips go up as
    /// far as the legs are stretched, and the hands go with the shoulders, so that every pose stays what it was
    fn grow(&mut self, j: &Joints) {
        let p = &mut self.pose; let at = &j.at; let low = p[LF + 2].min(p[RF + 2]).max(0.0); let up = (at[0].z - 0.80) * ((p[HZ] - low - 0.20) / 0.60).clamp(0.0, 1.05) * (1.0 - self.seat);
        let (hr, cr) = (M3::rot(p[HL], p[HR], p[HW]), M3::rot(p[CL], p[CR], p[CW])); let sr = waist(&p, hr, cr);
        let new = |k: f32, s: V3| hr * (at[1] - at[0]) + sr * (at[2] - at[1]) + cr * (v3(at[5].x * k, at[5].y, at[5].z) - at[2]) - (hr * v3(0.0, 0.0, 0.13) + sr * v3(0.0, 0.01, 0.21) + cr * s) + v3(0.0, 0.0, up);
        let (l, r) = (new(1.0, v3(0.305, 0.002, 0.195)), new(-1.0, v3(-0.305, 0.002, 0.195))); p[HZ] += up; if self.held { return; }
        for (i, d) in [(FX, l), (TX, r)] { let w = ease((p[i + 2] - 0.15) / 0.65); p[i] += d.x * w; p[i + 1] += d.y * w; p[i + 2] += d.z * w; }
    }
    fn solve(&mut self, z: &Size, j: &Joints) {
        let mut p = self.pose; let e = self.bend; p[CW] -= 0.75 * e; p[HW] -= 0.25 * e; p[CL] += 0.22 * e; p[HL] += 0.08 * e; { let [x, y, t] = self.give; p[CL] -= 1.5 * y; p[HL] -= 0.4 * y; p[CR] += 1.5 * x; p[HR] += 0.4 * x; p[CW] += t; p[HW] += 0.3 * t; p[HX] += 0.25 * x; p[HY] += 0.25 * y; } let at = &j.at; let hr = M3::rot(p[HL], p[HR], p[HW]); let cr = M3::rot(p[CL], p[CR], p[CW]); let sr = waist(&p, hr, cr); let nr = M3::rot(p[NL], p[NR], p[NW]);
        let mut hips = v3(p[HX], p[HY], p[HZ]); let mut feet = [(v3(p[LF], p[LF + 1], p[LF + 2].max(0.0)), M3::rot(p[LF + 3], p[LF + 4], p[LF + 5])), (v3(p[RF], p[RF + 1], p[RF + 2].max(0.0)), M3::rot(p[RF + 3], p[RF + 4], p[RF + 5]))];
        // a tilted skate still stands on the ice with its lowest corner
        for (f, r) in feet.iter_mut() { let low = [(-0.17f32), 0.10].iter().map(|y| (*r * v3(0.0, *y, 0.0)).z).fold(0.0f32, f32::min); f.z -= low; }
        let ankle = |k: usize, f: &(V3, M3)| f.0 + f.1 * (v3(0.0, at[13 + 3 * k].y, at[13 + 3 * k].z) - v3(0.0, 0.0, 0.004));
        // legs have an end: the hips sink a little, then the foot stays nearer
        let full = |k: usize| ((at[12 + 3 * k] - at[11 + 3 * k]).len() + (at[13 + 3 * k] - at[12 + 3 * k]).len()) * 0.990; let over = |k: usize, f: &(V3, M3), hips: V3| { let a = hips + hr * (at[11 + 3 * k] - at[0]); let an = ankle(k, f); let d = v2(an.x - a.x, an.y - a.y); (a.z - an.z - (full(k).powi(2) - d.dot(d)).max(0.0).sqrt(), d) };
        if p[HZ] > 0.4 { let mut sink = 0.0f32; for (k, f) in feet.iter().enumerate() { let o = over(k, f, hips).0; if o > 0.0 { sink = sink.max(0.055 * (1.0 - (-o / 0.055).exp())); } } hips.z -= sink; }
        for _ in 0..3 { for (k, f) in feet.iter_mut().enumerate() { let (o, d) = over(k, f, hips); if o > 0.0 { let a = hips + hr * (at[11 + 3 * k] - at[0]); let h = a.z - ankle(k, f).z; let may = (full(k).powi(2) - h * h).max(0.0).sqrt(); let l = d.len(); if l > may && l > 1e-3 { let q = d * ((l - may) / l); f.0.x -= q.x; f.0.y -= q.y; } if h > full(k) { f.0.z += h - full(k); } } } }
        self.short = 0.0; let b = &mut self.bones; b[0] = (hr, hips); let go = |b: &[(M3, V3); 18], i: usize, q: V3| b[i].0 * (q - at[i]) + b[i].1;
        b[1] = (sr, go(b, 0, at[1])); b[2] = (cr, go(b, 1, at[2])); b[3] = (cr.mean(nr), go(b, 2, at[3])); b[4] = (nr, go(b, 3, at[4]));
        for (k, f) in feet.iter().enumerate() {
            let n = 11 + 3 * k; let a = go(b, 0, at[n]); let an = ankle(k, f); let (l1, l2) = ((at[n + 1] - at[n]).len(), (at[n + 2] - at[n + 1]).len()); let (kn, e, pole) = { let kneel = p[KL + k]; let e = if k == 0 { 1.0 } else { -1.0 }; let mut pole = (f.1 * v3(0.0, -1.0, 0.0) + hr * v3(0.0, -0.6, 0.2)) * (1.0 - kneel) + v3(-e * 0.55, -0.55, -0.75) * kneel;
                // it comes round to the other side of the leg, it does not leap there
                { let u = (an - a).unit(); let was = self.knee[k]; let (o, w) = (was - u * was.dot(u), (pole - u * pole.dot(u)).unit()); if o.len() > 0.02 { let o = o.unit(); let t = u.dot(o.cross(w)).atan2(o.dot(w)); let most = 0.62 * self.quick; if t.abs() > most { let t = most * t.signum(); pole = o * t.cos() + u.cross(o) * t.sin(); } } }
                let mut q = limb(a, an, l1, l2, pole);
                // the knee lies on the ice, not in it
                let (first, mut kept) = (q.2, pole); for _ in 0..12 { let deep = 0.070 - q.0.z; if deep <= 0.001 { break; } let next = kept + v3(0.0, 0.0, deep * 5.0); let r = limb(a, an, l1, l2, next); if r.2.dot(first) < 0.15 { break; } /* it would turn over */ kept = next; q = r; } pole = kept; self.knee[k] = q.0 - a; q }; let front = if p[KL + k] > 0.0 { pole.mix(v3(0.0, -1.0, 0.12), (p[KL + k] * 1.6).min(1.0)) } else { pole };
            b[n] = (M3::aim(kn - a, pole) * M3::aim(at[n + 1] - at[n], v3(0.0, -1.0, 0.0)).t(), a); b[n + 1] = (M3::aim(e - kn, front) * M3::aim(at[n + 2] - at[n + 1], v3(0.0, -1.0, 0.0)).t(), kn); b[n + 2] = (f.1, e); self.short = self.short.max((e - an).len());
        }
        self.arms(z, j); if self.bare { self.bones[17].0 = M3(v3(0.0, 0.0, 0.0), v3(0.0, 0.0, 0.0), v3(0.0, 0.0, 0.0)); }
        let (pitch, yaw, lift) = self.whole; if pitch != 0.0 || yaw != 0.0 || lift != 0.0 { let o = self.bones[0].1; let r = M3::rot(0.0, 0.0, yaw) * M3::rot(pitch, 0.0, 0.0); for b in self.bones.iter_mut() { b.0 = r * b.0; b.1 = r * (b.1 - o) + o + v3(0.0, 0.0, lift); } }
    }
    /// both hands free: each goes to its place, the elbow hangs or is lifted, the hand turns about the forearm
    fn both(&mut self, z: &Size, j: &Joints) {
        let p = self.pose; let at = &j.at; let cr = self.bones[2].0; let drop = v3(0.0, 0.0, (self.bones[0].1.z - p[HZ]).min(0.0)); let quick = self.quick; let l = (z.arm.0, z.arm.1);
        for k in 0..2 {
            let n = 5 + 3 * k; let sg = if k == 0 { LEFT } else { -LEFT }; let a = cr * (at[n] - at[2]) + self.bones[2].1; let (own, _) = self.round_him(); let own = &own[..6]; let mut wr = if k == 0 { v3(p[FX], p[FY], p[FZ]) } else { v3(p[TX], p[TY], p[TZ]) } + drop; let d = wr - a; let r = d.len(); if r < 0.20 && r > 1e-3 { wr += d * ((0.20 - r) / r); } { let was = self.out[2 + k]; let to = solid::hand_out(own, &self.near, self.wall, a, wr + was * 0.9) - wr - was; self.out[2 + k] = was + to * ((0.10 * self.quick / to.len().max(1e-5)).min(1.0) * 0.75); wr += self.out[2 + k]; } wr.z = wr.z.max(0.045);
            let up = p[BZ]; let raw = cr * v3(sg * mix(0.75, 1.0, up), mix(0.85, 0.10, up), mix(-0.55, 0.50, up)); let u = (wr - a).unit(); let was = self.elbow[k]; let want = about(u, (raw - u * raw.dot(u)).unit(), p[EL + k] * sg); let (want, hurry) = solid::round(own, &self.near, self.wall, a, wr, l, want, was); let q = was - u * was.dot(u); let pole = if q.len() < 0.004 { want } else { let q = q.unit(); let t = u.dot(q.cross(want)).atan2(q.dot(want)); let t = (t * quick * mix(0.6, 1.2, hurry)).clamp(-mix(0.45, if reel::on() { 1.1 } else { 0.6 }, hurry) * quick, mix(0.45, if reel::on() { 1.1 } else { 0.6 }, hurry) * quick); q * t.cos() + u.cross(q) * t.sin() };
            let pole = lifted(a, wr, l.0, l.1, pole); let (el, e, pl) = limb(a, wr, l.0, l.1, pole); self.elbow[k] = el - a; let w = (e - el).unit(); let fore = M3::aim(e - el, pl) * M3::aim(at[n + 2] - at[n + 1], v3(0.0, 1.0, 0.0)).t();
            let t = if k == 0 { p[BX] } else { -p[BY] }; let about = |v: V3, t: f32| v * t.cos() + w.cross(v) * t.sin() + w * (w.dot(v) * (1.0 - t.cos())); let half = M3(about(fore.0, t * 0.4), about(fore.1, t * 0.4), about(fore.2, t * 0.4)); let hand = M3(about(fore.0, t), about(fore.1, t), about(fore.2, t));
            self.bones[n] = (M3::aim(el - a, pl) * M3::aim(at[n + 1] - at[n], v3(0.0, 1.0, 0.0)).t(), a); self.bones[n + 1] = (half, el); self.bones[n + 2] = (hand, e);
        }
    }
    fn arms(&mut self, z: &Size, j: &Joints) {
        if self.free { self.both(z, j); return; }
        let p = self.pose; let shaft = self.shaft; let guard = self.guard; let at = &j.at; let b = &mut self.bones; let cr = b[2].0; let g = z.glove; let grip = 0.085 * g.powf(0.4); let blade = v3(p[BX], p[BY], p[BZ]); let mut guide = v3(p[TX], mix(p[TY], p[TY].max(p[BY] + 0.85), self.hold), p[TZ]); let sh = [cr * (at[5] - at[2]) + b[2].1, cr * (at[8] - at[2]) + b[2].1]; let reach = (z.arm.0 + z.arm.1) * 0.985 + 0.040 * g;
        guide.z += (b[0].1.z - p[HZ]).min(0.0); if guard { guide.z -= (guide.z - 0.012 - blade.z - 0.80 * shaft).clamp(0.0, 0.10); }
        // not into his own ribs: the upper hand keeps clear of the shoulder it hangs from
        { let d = guide - sh[1]; let (n, near) = (d.len(), 0.40); if n < near { guide += (d.unit() * 0.4 + cr * v3(-0.25, -0.75, -0.55)).unit() * (near - n); } }
        let place = |guide: V3| -> (V3, V3, V3) {
            let to = v2(blade.x - guide.x, blade.y - guide.y); let to = if guard && to.len() > 0.3 { to } else { to + v2(0.0, -1.5) * (0.7 - to.len()).max(0.0) }; let h = if to.len() < 0.02 { v2(0.0, -1.0) } else { to.unit() }; let sn = ((guide.z - 0.012 - blade.z) / shaft).clamp(-0.97, 0.97); let c = (1.0 - sn * sn).sqrt(); let h = v3(h.x, h.y, 0.0); let s = h * c - v3(0.0, 0.0, sn);
            let out = toe(c, sn) + c * shaft; (v3(blade.x - h.x * out, blade.y - h.y * out, guide.z), s, h)
        };
        let (mut top, mut s, mut h) = place(guide); let mut kept = blade; let mut low = p[LOW];
        // the shaft goes past the body, not through it, and the hands stay outside: they go round the blade, or up, first
        let (own, _) = self.round_him(); let close = solid::close(&self.near, guide, 0.86 * shaft + 0.75); let (near, wall) = (&close, self.wall); let calm = !reel::on(); // the moves made by hand keep their stick where it was put
        let front = cr * v3(0.0, -1.0, 0.0); let front = v3(front.x, front.y, front.z.max(-0.3)).unit(); let long = (z.arm.0, z.arm.1 + 0.03);
        let felt = |top: V3, s: V3, low: f32| -> (V3, f32) { let (mut go, mut deep) = (v3(0.0, 0.0, 0.0), 0.0f32); for i in 0..=10 { let (u, r, o) = match i { 0 => (grip, 0.076, 0.04), 1 => (low, 0.076, 0.04), _ => ((i - 2) as f32 / 8.0 * 0.86 * shaft, 0.020, 0.014) }; let q = top + s * u; let (d, n) = solid::press(if u > 0.9 * shaft { &own[4..] } else { &own }, if u > 0.8 * shaft { &[] } else { near }, wall, q, r, o); let lever = 1.0 / (1.0 - u / shaft).max(0.4); if d > 0.0 { go += (n + front * (0.25 * d)) * lever; deep = deep.max(d); } if i < 2 && (i == 0 || p[GR] > 0.5) { let (d, n) = solid::across(&own[..3], front, sh[1 - i], q, long); if d > 0.0 { go += n * lever; deep = deep.max(d); } } } (go, deep) };
        let most = 0.085 * self.quick; let over = |was: V3, to: V3| { let d = to - was; let l = d.len(); was + d * (1.0f32.min(most / l.max(1e-5)) * 0.75) };
        let [mut out, mut slip, _, _] = self.out; if !guard && !calm { let first = guide; guide += out * 0.9; for _ in 0..12 { let (t, s, _) = place(guide); let (go, deep) = felt(t, s, low); if deep < 0.004 { break; } let l = go.len(); guide += go * (0.6 * (0.10f32).min(l) / l.max(1e-5)); let d = guide - first; if d.len() > 0.55 { guide = first + d * (0.55 / d.len()); } } out = over(out, guide - first); let mut to = first + out; to.z = to.z.max(0.04f32.min(first.z)); (top, s, h) = place(to); } else { out = v3(0.0, 0.0, 0.0); }
        // then the whole stick gives way a little
        let lie = |top: V3, h: &mut V3, kept: V3| { let to = v2(kept.x - top.x, kept.y - top.y); if to.len() > 0.05 { let g = to.unit(); *h = v3(g.x, g.y, 0.0); } let sn = ((top.z - 0.012 - kept.z) / shaft).clamp(-0.97, 0.97); *h * (1.0 - sn * sn).sqrt() - v3(0.0, 0.0, sn) };
        for round in 0..2 {
        for turn in 0..10 {
            // the upper hand has to reach the end of the stick
            for _ in 0..8 { let d = sh[1] - (top + s * grip); let n = d.len(); if n > reach { let m = d * ((n - reach) / n); guide += m; top += m; let sn = ((top.z - 0.012 - kept.z) / shaft).clamp(-0.97, 0.97); let c = (1.0 - sn * sn).sqrt(); s = h * c - v3(0.0, 0.0, sn); } else { break; } }
            // and the lower one some place on it
            let least = grip + 0.115 * g; let slack = (1.0 - p[GR]).clamp(0.0, 1.0) * 3.0; let far = |low: f32| (sh[0] - (top + s * low)).len() - reach - slack; if far(low) <= 0.0 { break; }
            if far(least) <= 0.0 { let (mut a, mut c) = (least, low); for _ in 0..14 { let m = (a + c) * 0.5; if far(m) > 0.0 { c = m; } else { a = m; } } low = a; break; }
            low = least; let d = sh[0] - (top + s * low); let n = d.len(); let m = d * ((n - reach - slack) / n + 0.002); top += m; kept += v3(m.x, m.y, 0.0); { let sn = ((top.z - 0.012 - kept.z) / shaft).clamp(-0.97, 0.97); s = h * (1.0 - sn * sn).sqrt() - v3(0.0, 0.0, sn); } if turn == 9 { break; }
        }
        if round == 1 || guard || calm { break; }
        let first = top; let held = self.hold; let stay = |top: &mut V3, h: V3, s: V3| { let c = v2(s.x, s.y).len(); let c = c * shaft + toe(c, -s.z); top.x = mix(top.x, kept.x - h.x * c, held); top.y = mix(top.y, kept.y - h.y * c, held); }; top += slip * 0.9; s = lie(top, &mut h, kept); stay(&mut top, h, s); for _ in 0..8 { let (go, deep) = felt(top, s, low); if deep < 0.004 { break; } let l = go.len(); top += go * (0.7 * (0.08f32).min(l) / l.max(1e-5)); s = lie(top, &mut h, kept); stay(&mut top, h, s); } slip = over(slip, top - first); top = first + slip; top.z = top.z.max(0.04f32.min(first.z)); s = lie(top, &mut h, kept); stay(&mut top, h, s);
        } (self.out[0], self.out[1]) = (out, slip);
        { let c = v2(s.x, s.y).len(); let c = c * shaft + toe(c, -s.z); self.miss = v2(top.x + h.x * c - blade.x, top.y + h.y * c - blade.y).len(); }
        // the stick never leaps, whatever happens to the puck
        let k = mix(self.quick, 1.0, self.struck()); let o = self.stick; top = o.0.mix(top, k); s = o.1.mix(s, k).unit(); h = o.2.mix(h, k); h = if h.len() < 0.05 { o.2 } else { h.unit() }; low = mix(o.3, low, k); self.stick = (top, s, h, low);
        let y = -(h - s * h.dot(s)).unit(); let y = self.roll(s, y); let b = &mut self.bones; let zz = -s; h = y; b[17] = (M3(y.cross(zz), y, zz), top);
        for k in 0..2 {
            let n = 5 + 3 * k; let sg = if k == 0 { LEFT } else { -LEFT }; let a = sh[k]; let (l1, l2) = ((at[n + 1] - at[n]).len(), (at[n + 2] - at[n + 1]).len()); let ur = (at[n + 2] - at[n + 1]).unit(); let sr = (v3(0.0, -1.0, 0.0) - ur * -ur.y).unit(); let nr = ur.cross(sr) * sg; let pole = cr * v3(sg * 0.9, 0.8, -0.45);
            let gp = top + s * if k == 1 { grip } else { low }; let (was, quick, raw) = (self.elbow[k], self.quick, pole); let steady = |to: V3| { let u = to.unit(); let want = about(u, raw - u * raw.dot(u), p[EL + k] * sg); let sure = (want.len() / 0.7).min(1.0); let (want, hurry) = solid::round(&own[..6], &self.near, self.wall, a, a + to, (l1, l2), want, was); let (q, w) = (was - u * was.dot(u), want.unit()); if q.len() < 0.004 { w } else { let q = q.unit(); let a = u.dot(q.cross(w)).atan2(q.dot(w)); let a = (a * quick * mix(0.6 * sure, 1.2, hurry)).clamp(-mix(0.45, if reel::on() { 1.1 } else { 0.6 }, hurry) * quick, mix(0.45, if reel::on() { 1.1 } else { 0.6 }, hurry) * quick); q * a.cos() + u.cross(q) * a.sin() } }; let pole = steady(gp - a); let mut uu = gp - a; uu = (uu - s * uu.dot(s)).unit(); let mut sl = 0.0f32; let mut wr = gp;
            for _ in 0..36 { let q = uu.cross(s) * sg; let hu = uu * sl.cos() + s * sl.sin(); wr = gp - (hu * 0.078 + q * 0.029) * g; let (el, e, _) = limb(a, wr, l1, l2, pole); let w = (e - el).unit(); sl = sl * 0.8 + 0.2 * w.dot(s).atan2(w.dot(uu).max(0.05)).clamp(-0.85, 0.85); let w = w - s * w.dot(s); uu = (uu * 0.8 + (w + uu * 0.03).unit() * 0.2).unit(); uu = (uu - s * uu.dot(s)).unit(); }
            let q = uu.cross(s) * sg; let mut hand = M3(uu * sl.cos() + s * sl.sin(), s * sl.cos() - uu * sl.sin(), q) * M3(ur, sr, nr).t();
            if guard && k == 1 { // the board on the back of the hand looks at the puck, the shaft runs behind it
                for _ in 0..5 { let (el, e, _) = limb(a, wr, l1, l2, pole); let u = (e - el).unit(); let u = v3(u.x, u.y.max(-0.12), u.z).unit(); let w = v3(0.0, 1.0, 0.10); let n = (w - u * w.dot(u)).unit(); hand = M3(u, u.cross(n), n) * M3(ur, sr, nr).t(); wr = wr.mix(gp - (u * 0.078 + n * 0.029) * g, 0.7); } }
            let free = if k == 0 { ease(1.0 - p[GR]) } else { 0.0 }; if free > 0.0 { wr = wr.mix(v3(p[FX], p[FY], p[FZ]), free); } if free > 0.3 && !calm || guard { let to = solid::hand_out(&own[..6], &self.near, self.wall, a, wr + self.out[2 + k] * 0.9); self.out[2 + k] = over(self.out[2 + k], to - wr); wr += self.out[2 + k]; } else { self.out[2 + k] = self.out[2 + k] * 0.8; wr += self.out[2 + k] * free; } wr.z = wr.z.max(0.045);
            { let d = wr - a; let n = d.len(); if n < 0.20 && n > 1e-3 { wr += d * ((0.20 - n) / n); } } let pole = steady(wr - a); let pole = lifted(a, wr, l1, l2, pole); let (el, e, pl) = limb(a, wr, l1, l2, pole); let fore = M3::aim(e - el, pl) * M3::aim(at[n + 2] - at[n + 1], v3(0.0, 1.0, 0.0)).t();
            if free > 0.0 { hand = M3(hand.0.mix(fore.0, free), hand.1.mix(fore.1, free), hand.2.mix(fore.2, free)).tidy(); }
            if guard && k == 0 { // the glove shows its inside to the puck
                let u = (e - el).unit(); let w = v3(0.0, -1.0, 0.05); let n = (w - u * w.dot(u)).unit(); let s = n.cross(u); hand = M3(u, s, n) * M3(ur, sr, nr).t(); }
            self.elbow[k] = el - a; b[n] = (M3::aim(el - a, pl) * M3::aim(at[n + 1] - at[n], v3(0.0, 1.0, 0.0)).t(), a); b[n + 1] = (fore, el); b[n + 2] = (hand, e); if free < 0.01 { self.short = self.short.max((e - wr).len()); }
        }
        let _ = h;
    }
}
fn turned_over(a: M3) -> M3 { M3(v3(a.0.x, -a.0.y, -a.0.z), v3(-a.1.x, a.1.y, a.1.z), v3(-a.2.x, a.2.y, a.2.z)) }
/// between hips and chest; lying across or head down the numbers of a turn cannot be mixed any more
fn waist(p: &Pose, hr: M3, cr: M3) -> M3 { if p[HR].abs() > 1.15 || p[CR].abs() > 1.15 || (0..3).any(|i| (p[HL + i] - p[CL + i]).abs() > 2.0) { M3(hr.0.mix(cr.0, 0.6), hr.1.mix(cr.1, 0.6), hr.2.mix(cr.2, 0.6)).tidy() } else { M3::rot(mix(p[HL], p[CL], 0.62), mix(p[HR], p[CR], 0.6), mix(p[HW], p[CW], 0.6)) } }
/// no elbow goes into the ice
fn lifted(a: V3, t: V3, l1: f32, l2: f32, pole: V3) -> V3 { let mut p = pole; if a.z < 0.75 && reel::on() { for k in 1..9 { if limb(a, t, l1, l2, p).0.z > 0.06 { break; } p = pole + v3(0.0, 0.0, 0.35 * k as f32); } } p }
/// turned about a way
fn about(w: V3, v: V3, t: f32) -> V3 { if t == 0.0 { v } else { v * t.cos() + w.cross(v) * t.sin() + w * (w.dot(v) * (1.0 - t.cos())) } }
fn limb(a: V3, t: V3, l1: f32, l2: f32, pole: V3) -> (V3, V3, V3) { let d = t - a; let n = d.len().clamp((l1 - l2).abs() + 0.02, (l1 + l2) * 0.998); let u = d.unit(); let x = (l1 * l1 - l2 * l2 + n * n) / (2.0 * n); let h = (l1 * l1 - x * x).max(0.0).sqrt(); let p = (pole - u * pole.dot(u)).unit(); (a + u * x + p * h, a + u * n, p) }
// ---- on the ice and up again
fn lying(back: bool) -> Pose {
    let mut p = READY; if back { for (i, v) in [(HX, 0.0), (HY, 0.05), (HZ, 0.19), (HL, -1.45), (HR, 0.0), (HW, 0.1), (CL, -1.42), (CR, 0.0), (CW, 0.1), (NL, -0.95), (NR, 0.0), (NW, 0.3), (TX, -0.62), (TY, 0.45), (TZ, 0.12), (BX, -1.55), (BY, -0.45), (BZ, 0.0), (GR, 0.0), (FX, 0.74), (FY, 0.38), (FZ, 0.12)] { p[i] = v; } foot(&mut p, LF, [0.30, -0.62, 0.15, -1.15, 0.0, 0.45]); foot(&mut p, RF, [-0.22, -0.50, 0.02, -0.30, 0.0, -0.20]); }
    else { for (i, v) in [(HX, 0.0), (HY, -0.05), (HZ, 0.20), (HL, 1.50), (HR, 0.0), (HW, 0.0), (CL, 1.46), (CR, 0.0), (CW, 0.08), (NL, 0.75), (NR, 0.0), (NW, 0.25), (TX, -0.46), (TY, -1.02), (TZ, 0.12), (BX, -0.75), (BY, -2.5), (BZ, 0.0), (GR, 0.0), (FX, 0.52), (FY, -0.95), (FZ, 0.11)] { p[i] = v; } foot(&mut p, LF, [0.26, 0.62, 0.17, 1.35, 0.0, 0.25]); foot(&mut p, RF, [-0.24, 0.66, 0.17, 1.40, 0.0, -0.25]); } p
}
fn tumble() -> Pose { let mut p = with(&READY, &[(HY, 0.28), (HZ, 0.52), (HL, -0.55), (CL, -0.45), (NL, -0.30), (GR, 0.0), (FX, 0.78), (FY, 0.05), (FZ, 1.15), (TX, -0.72), (TY, 0.0), (TZ, 1.20), (BX, -1.5), (BY, -0.6), (BZ, 0.9)]); foot(&mut p, LF, [0.28, -0.40, 0.22, -0.7, 0.0, 0.2]); foot(&mut p, RF, [-0.24, -0.30, 0.05, -0.3, 0.0, -0.2]); p }
fn trip() -> Pose { let mut p = with(&READY, &[(HY, -0.10), (HZ, 0.50), (HL, 0.95), (CL, 1.15), (NL, 0.35), (GR, 0.0), (FX, 0.50), (FY, -0.85), (FZ, 0.55), (TX, -0.45), (TY, -0.85), (TZ, 0.55), (BX, -0.8), (BY, -2.0), (BZ, 0.1)]); foot(&mut p, LF, [0.25, 0.42, 0.15, 0.9, 0.0, 0.2]); foot(&mut p, RF, [-0.24, 0.30, 0.05, 0.6, 0.0, -0.2]); p }
fn sitting() -> Pose { let mut p = with(&lying(true), &[(HZ, 0.21), (HL, -0.35), (CL, 0.18), (NL, 0.10), (TX, -0.40), (TY, -0.30), (TZ, 0.55), (BX, -0.6), (BY, -1.6), (FX, 0.50), (FY, 0.35), (FZ, 0.13)]); foot(&mut p, LF, [0.28, -0.52, 0.0, -0.3, 0.0, 0.2]); foot(&mut p, RF, [-0.24, -0.45, 0.0, -0.2, 0.0, -0.2]); p }
fn propped() -> Pose { let mut p = with(&lying(false), &[(HZ, 0.34), (HY, 0.10), (HL, 1.1), (CL, 1.05), (NL, 0.30), (TX, -0.36), (TY, -0.62), (TZ, 0.30), (BX, -0.4), (BY, -1.95), (FX, 0.36), (FY, -0.55), (FZ, 0.13)]); foot(&mut p, LF, [0.24, 0.55, 0.10, 1.2, 0.0, 0.1]); foot(&mut p, RF, [-0.24, 0.55, 0.10, 1.2, 0.0, -0.1]); p }
fn kneeling() -> Pose { let mut p = with(&READY, &[(HY, 0.10), (HZ, 0.42), (HL, 0.42), (CL, 0.70), (NL, 0.12), (TX, -0.26), (TY, -0.42), (TZ, 0.72), (BX, 0.2), (BY, -1.35), (GR, 0.0), (FX, 0.34), (FY, -0.42), (FZ, 0.50)]); foot(&mut p, LF, [0.23, -0.22, 0.0, 0.0, 0.0, 0.1]); foot(&mut p, RF, [-0.20, 0.40, 0.08, 1.1, 0.0, -0.1]); p }
/// how far the blade reaches out level; held straight up it does not matter any more which way it points
fn toe(c: f32, down: f32) -> f32 { if down > 0.0 { 0.19 } else { 0.19 * (c / 0.55).min(1.0) } }
fn half_up() -> Pose { let mut p = with(&kneeling(), &[(HZ, 0.52), (CL, 0.86), (GR, 1.0)]); foot(&mut p, RF, [-0.24, 0.20, 0.02, 0.4, 0.0, -0.1]); p }
fn falls(a: Act) -> bool { matches!(a, Act::Down { .. } | Act::Boards | Act::Heels | Act::Over | Act::Hurt { .. }) }
pub fn turned(face: f32) -> f32 { FRAC_PI_2 - face }
