//! The goalkeepers' figures: joints like the skaters', but with pads, blocker, catching glove, mask and the broad stick.
//! Every save is a few poses with soft ways between them; the dots follow the game's own goalkeeper: flat tones, one dark line.
#[allow(unused_imports)] use crate::prelude::*;
use crate::doll::{darker, edges, eighth, stamp, swung, Dolls, Piece, LOOK};
use crate::men::Sheet;
use core::f64::consts::{FRAC_PI_2, PI};
use libm::{atan2, cos, floor, hypot, rint, sin};

pub const READY: u8 = 0; pub const BUTTERFLY: u8 = 1; pub const KICK: u8 = 2; pub const GLOVE: u8 = 3; pub const BLOCKER: u8 = 4; pub const STICK: u8 = 5;
pub const STRETCH: u8 = 6; pub const STACK: u8 = 7; pub const SMOTHER: u8 = 8; pub const POKE: u8 = 9; pub const HOLD: u8 = 10; pub const PASS: u8 = 11; pub const CHEER: u8 = 12; pub const SLUMP: u8 = 13; pub const LOOSEN: u8 = 14;
const LONG: [u8; 12] = [0, 40, 34, 30, 28, 26, 60, 56, 66, 30, 0, 26];
/// hip, lean forward, lean to his right, turn, head down, head turned, knee and foot left, knee and foot right, glove, blocker, blade; each as forward, to his right, up
type P = [f32; 29];
const HIP: usize = 0; const LEAN: usize = 3; const TILT: usize = 4; const TWIST: usize = 5; const NOD: usize = 6; const HYAW: usize = 7; const KL: usize = 8; const FL: usize = 11; const KR: usize = 14; const FR: usize = 17; const GL: usize = 20; const BL: usize = 23; const ST: usize = 26;
const fn p(hip: [f32; 3], b: [f32; 5], kl: [f32; 3], fl: [f32; 3], kr: [f32; 3], fr: [f32; 3], gl: [f32; 3], bl: [f32; 3], st: [f32; 3]) -> P {
    [hip[0], hip[1], hip[2], b[0], b[1], b[2], b[3], b[4], kl[0], kl[1], kl[2], fl[0], fl[1], fl[2], kr[0], kr[1], kr[2], fr[0], fr[1], fr[2], gl[0], gl[1], gl[2], bl[0], bl[1], bl[2], st[0], st[1], st[2]]
}
const STAND: P = p([-1.2, 0.0, 10.8], [0.62, 0.0, 0.0, 0.6, 0.0], [1.8, -3.4, 8.2], [0.4, -5.0, 1.6], [1.8, 3.4, 8.2], [0.4, 5.0, 1.6], [4.0, -7.4, 12.4], [2.8, 8.2, 12.6], [8.0, 1.6, 0.8]);
const DROP: P = p([-1.2, 0.0, 6.8], [0.42, 0.0, 0.0, 0.6, 0.0], [2.2, -2.6, 2.6], [0.4, -10.0, 2.2], [2.2, 2.6, 2.6], [0.4, 10.0, 2.2], [3.4, -7.6, 10.4], [3.4, 7.2, 8.6], [7.4, 0.4, 0.8]);
const LEG: P = p([-1.2, -1.4, 7.8], [0.5, -0.24, 0.0, 0.6, 0.2], [2.4, -3.8, 5.0], [-0.4, -5.2, 1.6], [1.2, 4.0, 4.6], [1.8, 12.4, 3.0], [3.0, -7.4, 11.6], [3.8, 5.0, 11.4], [9.0, 0.4, 0.8]);
const SNATCH: P = p([-1.2, -1.4, 10.4], [0.3, -0.3, 0.0, 0.0, -0.4], [1.8, -4.8, 7.8], [0.4, -6.4, 1.6], [1.8, 2.4, 7.4], [0.0, 5.0, 1.6], [2.4, -11.6, 18.4], [3.4, 6.4, 10.6], [7.8, 2.6, 0.8]);
const TUCK: P = p([-1.2, -0.6, 10.8], [0.45, -0.1, 0.0, 0.8, 0.0], [1.8, -3.8, 8.2], [0.4, -5.4, 1.6], [1.8, 3.0, 8.0], [0.4, 5.0, 1.6], [5.0, -2.6, 13.4], [3.6, 6.4, 11.0], [7.8, 2.2, 0.8]);
const PUNCH: P = p([-1.2, 1.4, 10.4], [0.3, 0.3, 0.0, 0.0, 0.4], [1.8, -2.4, 7.4], [0.0, -5.0, 1.6], [1.8, 4.8, 7.8], [0.4, 6.4, 1.6], [3.8, -6.0, 11.0], [2.6, 11.4, 16.4], [6.0, 14.0, 7.4]);
const PADDLE: P = p([-0.6, 0.4, 8.2], [0.85, 0.1, 0.0, 0.6, 0.2], [2.4, -3.4, 5.0], [-0.4, -5.8, 1.6], [2.6, 3.4, 6.6], [0.4, 6.0, 1.6], [4.2, -6.8, 8.4], [5.2, 6.2, 6.0], [9.4, 7.0, 0.8]);
/// along the ice, arms first
const DIVE: P = p([0.0, 1.0, 2.8], [0.1, 1.35, 0.0, 0.0, 0.3], [1.2, -2.6, 4.2], [0.6, -8.0, 4.0], [0.6, -3.0, 1.8], [0.0, -8.8, 1.6], [3.2, 12.6, 5.6], [2.0, 15.0, 2.4], [6.0, 17.0, 0.6]);
/// feet first, one pad on the other
const PILE: P = p([0.0, 0.0, 3.0], [0.1, -1.0, 0.0, 0.4, 0.4], [1.0, 4.4, 1.9], [1.4, 11.4, 1.7], [0.8, 4.0, 5.4], [1.2, 11.0, 5.2], [3.4, -5.0, 5.0], [3.6, 2.0, 8.6], [7.0, 4.0, 1.0]);
const COVER: P = p([-1.0, 0.0, 3.4], [1.38, 0.0, 0.0, -0.4, 0.0], [-1.6, -3.0, 1.8], [-7.4, -4.6, 1.6], [-1.6, 3.0, 1.8], [-7.4, 4.6, 1.6], [11.6, -1.4, 1.4], [10.4, 4.4, 1.8], [13.6, 9.0, 0.6]);
const CURL: P = p([-0.4, 0.0, 4.0], [1.2, 0.0, 0.0, 0.8, 0.0], [2.8, -3.2, 1.9], [-3.6, -4.6, 1.6], [2.8, 3.2, 1.9], [-3.6, 4.6, 1.6], [8.4, -0.6, 1.6], [7.6, 4.0, 2.0], [10.6, 8.4, 0.6]);
const KNEEL: P = p([-1.2, 0.0, 7.6], [0.5, 0.0, 0.0, 0.8, 0.0], [2.2, -3.2, 2.6], [-4.0, -4.0, 2.0], [3.4, 3.4, 7.4], [1.8, 4.8, 1.6], [4.4, -6.4, 9.0], [4.2, 6.6, 9.4], [8.4, 3.4, 0.8]);
const JAB: P = p([2.0, 0.4, 7.2], [0.95, 0.1, 0.25, 0.3, 0.0], [3.2, -3.0, 2.8], [-3.4, -4.2, 2.0], [6.0, 3.6, 6.6], [5.0, 5.0, 1.6], [5.4, -6.8, 9.4], [11.6, 5.4, 7.4], [21.0, 3.0, 0.8]);
const KEEP: P = p([-0.8, 0.0, 11.4], [0.3, 0.0, 0.0, 0.8, 0.0], [1.6, -3.0, 8.4], [0.3, -4.2, 1.6], [1.6, 3.0, 8.4], [0.3, 4.2, 1.6], [5.0, -1.8, 13.4], [3.6, 6.2, 12.0], [7.4, 4.4, 0.8]);
const WIND: P = p([-1.2, 0.8, 10.4], [0.55, 0.1, 0.5, 0.6, -0.3], [2.2, -3.4, 8.0], [0.6, -5.0, 1.6], [1.6, 3.6, 7.8], [-0.4, 5.4, 1.6], [5.0, 0.0, 12.0], [2.2, 7.4, 11.4], [1.6, 12.6, 1.6]);
const SWEEP: P = p([-0.6, -0.6, 10.4], [0.55, -0.1, -0.5, 0.6, 0.3], [2.2, -3.6, 8.0], [0.6, -5.2, 1.6], [2.0, 3.2, 8.0], [-0.4, 5.0, 1.6], [6.0, -4.0, 12.0], [6.4, 3.0, 11.4], [13.0, -3.4, 2.8]);
const ARMS: P = p([0.0, 0.0, 11.8], [0.0, 0.0, 0.0, -0.6, 0.0], [1.0, -3.0, 8.4], [0.2, -4.6, 1.6], [1.0, 3.0, 8.4], [0.2, 4.6, 1.6], [1.4, -8.0, 25.0], [1.4, 7.6, 25.0], [2.0, 13.0, 35.0]);
const SAD: P = p([-1.6, 0.0, 10.2], [0.98, 0.0, 0.0, 1.8, 0.0], [1.6, -3.2, 8.0], [0.2, -4.8, 1.6], [1.6, 3.2, 8.0], [0.2, 4.8, 1.6], [3.4, -4.4, 9.4], [3.4, 4.6, 10.0], [6.8, 7.4, 0.8]);
/// the same to the other side: legs and body change over, glove and blocker keep their hands
fn other(q: &P) -> P {
    let mut o = *q; for i in [HIP + 1, TILT, TWIST, HYAW] { o[i] = -q[i] }
    for i in 0..3 { let s = if i == 1 { -1.0 } else { 1.0 }; o[KL + i] = q[KR + i] * s; o[KR + i] = q[KL + i] * s; o[FL + i] = q[FR + i] * s; o[FR + i] = q[FL + i] * s; o[GL + i] = q[BL + i] * s; o[BL + i] = q[GL + i] * s; o[ST + i] = q[ST + i] * s }
    o
}
/// the pose he is on his way to, and how fast he goes there
fn goal(kind: u8, age: u8, side: f32, held: bool) -> (P, f32) {
    let left = if (kind as usize) < 12 { LONG[kind as usize] as i32 - age as i32 } else { 99 }; let quick = if age < 9 { 0.40 } else { 0.18 };
    let (q, turns) = match kind {
        BUTTERFLY => (if left > 13 { DROP } else { STAND }, false), KICK => (if left > 16 { LEG } else if left > 8 { KNEEL } else { STAND }, true),
        GLOVE => (if left > 17 && !(held && age > 13) { SNATCH } else if left > 8 { TUCK } else { STAND }, false), BLOCKER => (if left > 14 { PUNCH } else { STAND }, false),
        STICK => (if left > 11 { PADDLE } else { STAND }, true), STRETCH => (if left > 27 { DIVE } else if left > 11 { KNEEL } else { STAND }, true), STACK => (if left > 25 { PILE } else if left > 11 { KNEEL } else { STAND }, true),
        SMOTHER => (if age < 22 { COVER } else if left > 20 { CURL } else if left > 9 { KNEEL } else { KEEP }, false), POKE => (if age < 11 { JAB } else if left > 9 { KNEEL } else { STAND }, false),
        HOLD => (KEEP, false), PASS => (if age < 9 { WIND } else if age < 18 { SWEEP } else { STAND }, false), CHEER => (ARMS, false), SLUMP => (if age < 40 { ARMS } else { SAD }, false), _ => (STAND, false) };
    let q = if turns && side < 0.0 { let mut o = other(&q); if kind != STRETCH { for i in GL..ST + 3 { o[i] = q[i] } if kind == STICK { o[ST + 1] = -q[ST + 1] * 0.8; o[BL + 1] = 1.6 } if kind == KICK { o[GL + 1] = -5.0; o[BL + 1] = 5.6; o[ST + 1] = -2.0 } if kind == STACK { o[GL + 1] = -2.0; o[GL + 2] = 8.6; o[BL + 1] = 5.0; o[BL + 2] = 5.0; o[ST + 1] = 6.0 } } o } else { q };
    (q, if matches!(kind, CHEER | SLUMP | READY | HOLD) { 0.14 } else { quick })
}
const GROUND: f64 = 0.55; const W: usize = 112; const H: usize = 92; const OX: i32 = 56; const OY: i32 = 62;
const LINE: u8 = 1; const A: u8 = 2; const AD: u8 = 3; const B: u8 = 5; const BD: u8 = 6; const WHITE: u8 = 8; const WOOD: u8 = 12; const WOODD: u8 = 13; const BOOT: u8 = 14; const STEEL: u8 = 16; const PAD: u8 = 17; const PADD: u8 = 18; const PADL: u8 = 19;
#[derive(Clone, Copy, PartialEq)]
enum Kind { Pad, Thigh, Boot, Arm, Fore, Glove, Board, Stick, Body, Head }
#[derive(Clone, Copy)]
struct Part { kind: Kind, a: [f64; 2], b: [f64; 2], z: f64, r: f64 }
/// One of the two, from picture to picture
#[derive(Clone, Copy)]
pub struct Body { now: P, yaw: f32, view: f32, step: f32, push: f32, puff: f32, known: bool }
impl Default for Body { fn default() -> Body { Body { now: STAND, yaw: 0.0, view: 1.0, step: 0.0, push: 0.0, puff: 0.0, known: false } } }
/// what he does: kind, pictures since, side, where the puck is (clockwise from the right), his speed to his right, whether he guards the right goal
#[derive(Clone, Copy)]
pub struct Told { pub kind: u8, pub age: u8, pub side: f32, pub look: f32, pub v: f32, pub right: bool, pub held: bool, pub hit: u8 }
impl Body {
    pub fn forget(&mut self) { self.known = false }
    pub fn step(&mut self, t: &Told, now: i32) {
        let base = if t.right { core::f32::consts::PI } else { 0.0 }; let pi = core::f32::consts::PI;
        let wrap = |a: f32| (a + pi).rem_euclid(2.0 * pi) - pi;
        let (mut to, rate) = goal(t.kind, t.age, t.side, t.held);
        let look = wrap(t.look - base).clamp(-1.1, 1.1);
        // we see him from the front a little or from behind a little, never quite from the side
        let down = if t.right { -look } else { look }; if down > 0.16 { self.view = 1.0 } if down < -0.16 { self.view = -1.0 }
        let calm = matches!(t.kind, READY | HOLD | LOOSEN | BUTTERFLY | CHEER | SLUMP | PASS);
        let turn = if self.view > 0.0 { if calm { 0.92 } else { 0.62 } } else { -0.5 };
        let yaw = if calm { look * 0.3 } else { look * 0.12 } + if t.right { -turn } else { turn };
        if !self.known { *self = Body { now: to, yaw, view: self.view, known: true, ..Body::default() } }
        self.yaw += (yaw - self.yaw) * 0.14;
        if t.kind == READY || t.kind == LOOSEN {
            // from post to post: one skate pushes, the other glides
            let v = t.v; self.push += (v.clamp(-1.2, 1.2) - self.push) * 0.2; self.step += v.abs() * 0.13 + 0.012; let c = (self.step * 2.0 * pi).sin(); let k = self.push;
            let (a, b) = (k.abs(), if k > 0.0 { 1.0 } else { -1.0 }); let open = a * (1.6 + 1.6 * c);
            let (kn, ft) = if b > 0.0 { (KL, FL) } else { (KR, FR) }; to[ft + 1] -= b * open; to[kn + 1] -= b * open * 0.4; to[kn + 2] -= a * 0.7; to[ft] -= a * (0.5 + 0.7 * c); to[HIP + 1] += b * a * 0.8; to[HIP + 2] -= a * 0.7; to[TILT] += k * 0.09;
            let br = (now as f32 * 0.075).sin(); to[HIP + 2] += br * 0.22; to[GL + 2] += br * 0.35; to[BL + 2] += br * 0.3;
        }
        if t.kind == LOOSEN { let c = (now as f32 * 0.09).sin(); to[HIP + 1] += c * 1.6; to[TILT] += c * 0.12; to[HIP + 2] -= c.abs() * 0.9; to[ST + 1] += c * 3.0; to[HYAW] += c * 0.3 }
        if t.kind == CHEER { let c = (now as f32 * 0.32).sin(); to[HIP + 2] += c.max(0.0) * 1.3; to[FL + 2] += c.max(0.0) * 1.2; to[FR + 2] += c.max(0.0) * 1.2; to[GL + 2] += c * 1.6; to[BL + 2] -= c * 1.6; to[ST + 1] += c * 3.0 }
        if t.kind == SLUMP { let c = (now as f32 * 0.05).sin(); to[HYAW] += c * 0.5; to[HIP + 2] += c * 0.15 }
        for i in 0..29 { self.now[i] += (to[i] - self.now[i]) * rate }
        if t.hit > 7 { self.now[HIP] -= 0.35; self.now[LEAN] -= 0.05 }
    }
}
pub struct Painter { head: Vec<Piece>, o: Vec<u8>, own: Vec<bool>, m: Vec<bool>, parts: Vec<Part>, /** where the blade of his stick and his glove are, from the place he stands on */ pub blade: (f32, f32), pub glove: (f32, f32) }
impl Painter {
    pub fn new() -> Painter {
        let mut head: Vec<Piece> = [
            "..KKKK. .KaawwK KaaawwK KaawKKK KdawwwK .KdwwK. ..KKK..", ".KKKKK. KaawwwK KaawwwK KawKKKK KdwwwwK .KwwWK. ..KKK..", ".KKKKK. KawwwaK KwwwwwK KwKKKwK KwwwwwK .KwwWK. ..KKK..",
            ".KKKKK. KawaawK KaaaawK KaaaawK KdaaawK .KddWK. ..KKK..", ".KKKKK. KaaaaaK KawaaaK KaaaaaK KdaaadK .KdddK. ..KKK.."].iter().map(|t| Piece::drawn(t)).collect();
        for i in 0..5 { let q = head[i].mirrored(); head.push(q) }
        Painter { head, o: vec![0; W * H], own: vec![false; W * H], m: vec![false; W * H], parts: Vec::new(), blade: (0.0, 0.0), glove: (0.0, 0.0) }
    }
    pub fn draw(&mut self, dolls: &Dolls, b: &Body, right: bool) -> Sheet {
        let q = &b.now; let v3 = |i: usize| [q[i] as f64, q[i + 1] as f64, q[i + 2] as f64]; let yaw = b.yaw as f64 + if right { PI } else { 0.0 }; let (c, k) = (cos(yaw), sin(yaw));
        let scr = |v: [f64; 3]| { let (x, y) = (v[0] * c - v[1] * k, v[0] * k + v[1] * c); ([x, y * GROUND - v[2]], y * 0.87 + v[2] * 0.3) };
        let mid = |a: [f64; 3], b: [f64; 3], t: f64| [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
        self.parts.clear(); let parts = &mut self.parts;
        let mut put = |kind: Kind, a: [f64; 3], b: [f64; 3], r: f64, front: f64| { let (p, z) = scr(a); let (s, y) = scr(b); parts.push(Part { kind, a: p, b: s, z: (z + y) / 2.0 + front, r }) };
        let (e, h) = (scr(v3(ST)).0, scr(v3(GL)).0); self.blade = (e[0] as f32 + if c >= 0.0 { 5.0 } else { -5.0 }, e[1] as f32 + 1.0); self.glove = (h[0] as f32, h[1] as f32);
        let hip = v3(HIP); let (lean, tilt, twist) = (q[LEAN] as f64, q[TILT] as f64, q[TWIST] as f64);
        // from the hips: turned, leaned to the side, leaned forward
        let trunk = |v: [f64; 3]| { let [f, r, u] = v; let (c, s) = (cos(twist), sin(twist)); let (f, r) = (f * c - r * s, r * c + f * s); let (c, s) = (cos(tilt), sin(tilt)); let (r, u) = (r * c + u * s, u * c - r * s); let (c, s) = (cos(lean), sin(lean)); [f * c + u * s + hip[0], r + hip[1], u * c - f * s + hip[2]] };
        for (side, kn, ft) in [(-1.0, v3(KL), v3(FL)), (1.0, v3(KR), v3(FR))] {
            let h = [hip[0], hip[1] + side * 1.8, hip[2] - 0.8]; put(Kind::Thigh, h, kn, 1.9, 0.0);
            let top = [kn[0] + (kn[0] - ft[0]) * 0.3 + 0.7, kn[1] + (kn[1] - ft[1]) * 0.3, kn[2] + (kn[2] - ft[2]) * 0.3]; put(Kind::Pad, top, ft, 2.15, 0.8);
            let l = hypot(hypot(kn[0] - ft[0], kn[1] - ft[1]), kn[2] - ft[2]).max(0.1); let d = [(ft[0] - kn[0]) / l, (ft[1] - kn[1]) / l, (ft[2] - kn[2]) / l];
            let sole = [ft[0] + d[0] * 1.5, ft[1] + d[1] * 1.5, (ft[2] + d[2] * 1.5).max(0.2)]; put(Kind::Boot, sole, [sole[0] + 1.6, sole[1] + side * 0.4, sole[2]], 0.9, 0.4);
        }
        let s = scr(hip).0; let nk = scr(trunk([0.3, 0.0, 9.6])).0; let spine = [nk[0] - s[0], nk[1] - s[1]]; let bz = scr(trunk([0.0, 0.0, 4.5])).1;
        put(Kind::Body, hip, hip, 0.0, 0.0);
        for (side, hand, kind) in [(-1.0, v3(GL), Kind::Glove), (1.0, v3(BL), Kind::Board)] {
            let sho = trunk([0.2, side * 4.0, 7.8]); let m = mid(sho, hand, 0.5); let l = hypot(hypot(hand[0] - sho[0], hand[1] - sho[1]), hand[2] - sho[2]); let out = (8.6 - l).max(0.0) * 0.5; let el = [m[0] - out * 0.5, m[1] + side * out * 0.8, m[2] - out * 0.6];
            put(Kind::Arm, sho, el, 1.7, 0.6); put(Kind::Fore, el, mid(el, hand, 0.8), 1.5, 0.9);
            let e = mid(el, hand, 1.35); put(kind, hand, e, if kind == Kind::Glove { 2.1 } else { 1.7 }, 1.8);
        }
        put(Kind::Stick, v3(BL), v3(ST), 0.0, 1.2);
        let hd = trunk([1.6 + q[NOD] as f64 * 0.9, 0.0, 11.0 - q[NOD] as f64 * 0.9]); put(Kind::Head, hd, hd, 0.0, 0.0);
        let n = parts.len(); let up = hypot(spine[0], spine[1]); parts[n - 1].z = bz + 2.6; for a in parts.iter_mut() { if a.kind == Kind::Body { a.z = bz } }
        parts.sort_by(|a, b| a.z.partial_cmp(&b.z).unwrap_or(core::cmp::Ordering::Equal));
        // ---- the picture
        let (o, own, m) = (&mut self.o, &mut self.own, &mut self.m); o.fill(0); own.fill(false);
        let near = |v: f64| rint(v) as i32; let ok = |x: i32, y: i32| x > 1 && x < W as i32 - 2 && y > 1 && y < H as i32 - 2; let ix = |x: i32, y: i32| (y * W as i32 + x) as usize;
        let ang = atan2(spine[0], -spine[1]);
        let (mut key, mir) = LOOK[eighth(yaw + twist)]; let (hk, hm) = LOOK[eighth(yaw + twist * 0.5 + q[HYAW] as f64)];
        if lean > 1.15 { key = match key { 0 => 3, 1 | 2 => 4, k => k } }
        for a in self.parts.iter() {
            match a.kind {
                Kind::Body => { let g = &dolls.body[key + if mir { 5 } else { 0 }]; let (x0, y0) = (near(a.a[0]) + OX, near(a.a[1]) + OY); swung(g, x0, y0, ang, (up / 9.6).clamp(0.6, 1.05), |z, w, h, x, y| stamp(o, own, z, &edges(z, w, h), w, h, x, y, false)) }
                Kind::Head => { let g = &self.head[hk + if hm { 5 } else { 0 }]; let (x0, y0) = (near(a.a[0]) + OX, near(a.a[1]) + OY); let t = if ang.abs() > 0.95 { rint(ang / FRAC_PI_2) * FRAC_PI_2 } else { 0.0 };
                    if t != 0.0 { swung(g, x0, y0, t, 1.0, |z, w, h, x, y| stamp(o, own, z, &edges(z, w, h), w, h, x, y, true)) } else { stamp(o, own, &g.d, &g.edge, g.w as usize + 2, g.h as usize + 2, x0 - g.x - 1, y0 - g.y - 1, true) } }
                Kind::Stick => {
                    // a thin shaft, then the broad part, then the blade
                    let (dx, dy) = (a.b[0] - a.a[0], a.b[1] - a.a[1]); let n = (dx.abs().max(dy.abs()) + 0.5) as i32 + 1; let flat = dx.abs() >= dy.abs(); let u = if dx >= 0.0 { 1 } else { -1 };
                    let e = hypot(dx, dy).max(0.1); let from = -(3.6 / e * n as f64) as i32;
                    let at = |i: i32| { let t = i as f64 / (n - 1).max(1) as f64; (near(a.a[0] + dx * t) + OX, near(a.a[1] + dy * t) + OY) };
                    let mut dot = |x: i32, y: i32, v: u8| if ok(x, y) { o[ix(x, y)] = v; own[ix(x, y)] = v == LINE };
                    for i in from..n { let (x, y) = at(i); if i * 5 > n * 2 { for (p, q) in if flat { [(0, -1), (0, 1), (0, 2)] } else { [(-1, 0), (1, 0), (2, 0)] } { dot(x + p, y + q, LINE) } } else { let z = if flat { (x, y + 1) } else { (x - u, y) }; dot(z.0, z.1, LINE) } }
                    let (x, y) = at(n - 1); let w = if up > 99.0 { 0 } else { u };
                    for i in -1..5 { dot(x + i * w, y - 1, LINE); dot(x + i * w, y + 2, LINE) } dot(x + 5 * w, y, LINE); dot(x + 5 * w, y + 1, LINE);
                    for i in -1..5 { dot(x + i * w, y, PADL); dot(x + i * w, y + 1, WOODD) }
                    for i in from..n { let (x, y) = at(i); let broad = i * 5 > n * 2; dot(x, y, if broad { PADL } else { WOOD }); if broad { if flat { dot(x, y + 1, WOODD) } else { dot(x + 1, y, WOODD) } } }
                }
                kind => {
                    let (r, lim) = (a.r, a.r + 0.1); let (x0, x1) = (floor(a.a[0].min(a.b[0]) - r) as i32 + OX - 2, floor(a.a[0].max(a.b[0]) + r) as i32 + OX + 3); let (y0, y1) = (floor(a.a[1].min(a.b[1]) - r) as i32 + OY - 2, floor(a.a[1].max(a.b[1]) + r) as i32 + OY + 3);
                    if !ok(x0 - 1, y0 - 1) || !ok(x1 + 1, y1 + 1) { continue }
                    let (u, v) = (a.b[0] - a.a[0], a.b[1] - a.a[1]); let ll = (u * u + v * v).max(1e-6); let l = libm::sqrt(ll);
                    let part = |x: i32, y: i32| { let (px, py) = ((x - OX) as f64 - a.a[0], (y - OY) as f64 - a.a[1]); ((px * u + py * v) / ll, (px * v - py * u) / l) };
                    for y in y0 - 1..=y1 { for x in x0 - 1..=x1 { let (t, s) = part(x, y); let c = t.clamp(0.0, 1.0);
                        // pads and blocker are boards with straight ends, everything else is round
                        m[ix(x, y)] = if matches!(kind, Kind::Pad | Kind::Board) { t * l > -1.2 && t * l < l + 1.2 && s.abs() <= lim } else { hypot((t - c) * l, s) <= lim } } }
                    let main = match kind { Kind::Pad => PAD, Kind::Thigh => A, Kind::Boot => BOOT, Kind::Glove => PAD, Kind::Board => PADL, _ => B };
                    // a dark line where it lies on something else
                    if kind != Kind::Fore { for y in y0..y1 { for x in x0..x1 { let i = ix(x, y); if !m[i] && (m[i - 1] || m[i + 1] || m[i - W] || m[i + W]) && o[i] != 0 && !own[i] { o[i] = if matches!(kind, Kind::Pad | Kind::Glove | Kind::Board) { LINE } else { darker(o[i]) }; } } } }
                    for y in y0..y1 { for x in x0..x1 { let i = ix(x, y); if !m[i] { continue } let (e, w, n, s) = (m[i + 1], m[i - 1], m[i - W], m[i + W]); let (t, _) = part(x, y); own[i] = false;
                        o[i] = match kind {
                            Kind::Pad => { let d = t * l; if (d - l * 0.38).abs() < 0.5 || (d - l * 0.72).abs() < 0.5 { PADD } else if !e || !s { PADD } else if !w || !n { PADL } else { main } }
                            Kind::Board => if !e || !s { PAD } else { main }, Kind::Glove => if !e || !s { PADD } else if !w && !n { PADL } else if e && w && n && s && t > 0.1 { PADD } else { main },
                            Kind::Thigh => if !e || !s { AD } else { main }, Kind::Arm => if t < 0.25 { A } else if !s { BD } else { main }, Kind::Fore => if t < -0.12 { WHITE } else if !s && !e { BD } else { main }, _ => main } } }
                    if kind == Kind::Boot { for x in x0 + 2..x1 - 2 { if let Some(y) = (y0..y1).rev().find(|y| m[ix(x, *y)]) { let i = ix(x, y + 1); if o[i] == 0 { o[i] = STEEL; own[i] = true } } } }
                }
            }
        }
        // no lone dots sticking out
        for _ in 0..2 { for i in W + 1..W * (H - 1) - 1 { if o[i] != 0 && !own[i] && o[i] != STEEL && [i - 1, i + 1, i - W, i + W].iter().filter(|j| o[**j] != 0).count() < 2 { o[i] = 0 } } }
        for i in W + 1..W * (H - 1) - 1 { if o[i] == 0 { let f = |j: usize| o[j] > 0 && !own[j] && o[j] != 200; if f(i - 1) || f(i + 1) || f(i - W) || f(i + W) { o[i] = 200 } } }
        for v in o.iter_mut() { if *v == 200 { *v = LINE } }
        // no holes: a dot of ice with the figure on all four sides belongs to him
        for i in W + 1..W * (H - 1) - 1 { if o[i] == 0 && o[i - 1] != 0 && o[i + 1] != 0 && o[i - W] != 0 && o[i + W] != 0 { o[i] = LINE } }
        let (mut x0, mut x1, mut y0, mut y1) = (W, 0, H, 0);
        for y in 0..H { for x in 0..W { if o[y * W + x] != 0 { x0 = x0.min(x); x1 = x1.max(x + 1); y0 = y0.min(y); y1 = y1.max(y + 1) } } }
        if x1 == 0 { return Sheet::default() }
        let mut dots = Vec::with_capacity((x1 - x0) * (y1 - y0)); for y in y0..y1 { dots.extend_from_slice(&o[y * W + x0..y * W + x1]) }
        crate::pix::hard(Sheet { w: (x1 - x0) as i32, h: (y1 - y0) as i32, ox: x0 as i32 - OX, oy: y0 as i32 - OY, foot: (OY + 2 - y0 as i32).clamp(1, (y1 - y0) as i32), dots })
    }
}
