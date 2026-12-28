//! A skater with joints, drawn anew for every picture out of flat pieces with one dark line round them: so he can hold
//! any pose and look any way. Shirts and helmets are pieces from the data; arms, legs and stick are drawn here.
#[allow(unused_imports)] use alloc::{vec, vec::Vec};
use crate::art::Reader;
use crate::men::Sheet;
use libm::{atan2, cos, floor, hypot, rint, sin, sqrt};
use core::f64::consts::{FRAC_PI_2, FRAC_PI_4, FRAC_PI_8, TAU};

pub const HIP: usize = 0; pub const SWAY: usize = 1; pub const ADV: usize = 2; pub const LEAN: usize = 3; pub const TILT: usize = 4; pub const TWIST: usize = 5; pub const HYAW: usize = 6;
pub const NOD: usize = 7; pub const YAW: usize = 8; pub const FL: usize = 9; pub const FR: usize = 12; pub const TL: usize = 15; pub const TR: usize = 16; pub const PL: usize = 17; pub const PR: usize = 18;
pub const KL: usize = 19; pub const KR: usize = 20; pub const GRIP: usize = 21; pub const BLADE: usize = 24; pub const HL: usize = 27; pub const HR: usize = 30; pub const LAY: usize = 33;
pub const ROLL: usize = 34; pub const RISE: usize = 35; pub const STICK: usize = 36; pub const TURN: usize = 37; pub const SFRONT: usize = 38; pub const N: usize = 39;
pub type Pose = [f32; N];
/// standing, stick on the ice
pub const BASE: Pose = [13.2, 0.0, 0.0, 0.2, 0.0, 0.0, 0.0, 1.0, 0.0, -0.8, -2.2, 0.0, 1.4, 2.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 3.8, 2.6, 14.0, 14.0, 6.0, 0.8, 3.8, 2.6, 14.0, 6.605, 3.535, 10.37, 0.0, 0.0, 0.0, 1.0, 0.0, 1.2];
/// the same pose with left and right changed over
pub fn turned(p: &Pose) -> Pose {
    let mut q = *p;
    for i in [SWAY, TILT, TWIST, HYAW, YAW, ROLL, TURN, GRIP + 1, BLADE + 1] { q[i] = -p[i] }
    for (a, b, n) in [(FL, FR, 3), (HL, HR, 3), (TL, TR, 1), (PL, PR, 1), (KL, KR, 1)] { for i in 0..n { let s = if i == 1 || a == TL || a == KL { -1.0 } else { 1.0 }; q[a + i] = p[b + i] * s; q[b + i] = p[a + i] * s } }
    q
}
pub fn mix(a: &Pose, b: &Pose, k: f32) -> Pose { core::array::from_fn(|i| a[i] + (b[i] - a[i]) * k) }

type V = [f64; 3];
const GROUND: f64 = 0.42;
const LINE: u8 = 1; const A: u8 = 2; const AD: u8 = 3; const B: u8 = 5; const BD: u8 = 6; const WHITE: u8 = 8; const WOOD: u8 = 12; const WOODD: u8 = 13; const BOOT: u8 = 14; const BOOTL: u8 = 15; const STEEL: u8 = 16;
pub const W: usize = 112; pub const H: usize = 92; const OX: i32 = 56; const OY: i32 = 64;
pub(crate) fn darker(c: u8) -> u8 { match c { 2 | 4 => AD, 5 | 7 => BD, 8 => 9, 14 => LINE, c => c } }
fn sub(a: V, b: V) -> V { [a[0] - b[0], a[1] - b[1], a[2] - b[2]] }
fn add(a: V, b: V) -> V { [a[0] + b[0], a[1] + b[1], a[2] + b[2]] }
fn mul(a: V, k: f64) -> V { [a[0] * k, a[1] * k, a[2] * k] }
fn long(a: V) -> f64 { sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) }
/// round an axis of the body: 0 leans to the right, 1 forward, 2 turns to the right
fn rot(v: V, ax: u8, t: f64) -> V {
    let (c, s) = (cos(t), sin(t)); let [f, r, u] = v;
    match ax { 1 => [f * c + u * s, r, u * c - f * s], 0 => [f, r * c + u * s, u * c - r * s], _ => [f * c - r * s, r * c + f * s, u] }
}
/// knee or elbow between two ends
fn bend(a: V, mut b: V, l1: f64, l2: f64, out: V) -> (V, V) {
    let mut d = sub(b, a); let mut l = long(d);
    if l < 1e-6 { d = [0.0, 0.0, -1.0]; l = 1e-6 }
    if l > l1 + l2 - 0.02 { b = add(a, mul(d, (l1 + l2 - 0.02) / l)); d = sub(b, a); l = l1 + l2 - 0.02 }
    let x = (l1 * l1 - l2 * l2 + l * l) / (2.0 * l); let h = sqrt((l1 * l1 - x * x).max(0.0)); let e = mul(d, 1.0 / l);
    let k = out[0] * e[0] + out[1] * e[1] + out[2] * e[2]; let o = sub(out, mul(e, k)); let n = long(o); let o = if n > 1e-6 { mul(o, 1.0 / n) } else { [1.0, 0.0, 0.0] };
    (add(a, add(mul(e, x), mul(o, h))), b)
}
#[derive(Clone, Copy, PartialEq)]
enum Kind { Sock, Short, Boot, Arm, Fore, Glove, Steel, Stick, Body, Head }
#[derive(Clone, Copy)]
struct Part { kind: Kind, p: [[f64; 2]; 3], n: usize, z: f64, r: f64, at: [f64; 2] }
pub(crate) struct Piece { pub w: i32, pub h: i32, pub x: i32, pub y: i32, pub d: Vec<u8>, /** the line where nothing lies beyond */ pub edge: Vec<bool>, big: Vec<u8> }
fn twice(d: &[u8], w: usize, h: usize) -> Vec<u8> {
    let at = |x: i32, y: i32| d[y.clamp(0, h as i32 - 1) as usize * w + x.clamp(0, w as i32 - 1) as usize];
    let mut o = vec![0; w * h * 4];
    for y in 0..h as i32 { for x in 0..w as i32 {
        let (a, u, l, r, n) = (at(x, y), at(x, y - 1), at(x - 1, y), at(x + 1, y), at(x, y + 1)); let i = (y as usize * 2) * w * 2 + x as usize * 2;
        o[i] = if l == u && l != n && u != r { u } else { a }; o[i + 1] = if u == r && u != l && r != n { r } else { a };
        o[i + w * 2] = if n == l && n != r && l != u { l } else { a }; o[i + w * 2 + 1] = if r == n && r != u && n != l { n } else { a };
    } }
    o
}
impl Piece {
    pub fn drawn(t: &str) -> Piece { let l: Vec<&[u8]> = t.split(' ').map(|q| q.as_bytes()).collect(); let (w, h) = (l[0].len(), l.len());
        let d = l.iter().flat_map(|q| q.iter().map(|c| match c { b'K' => 1, b'a' => 2, b'd' => 3, b'w' => 8, b'W' => 9, _ => 0 })).collect(); let mut p = Piece { w: w as i32, h: h as i32, x: w as i32 / 2, y: h as i32 / 2, d, edge: vec![], big: vec![] }; p.ready(); p }
    fn read(r: &mut Reader, held: bool) -> Piece {
        let (w, h) = (r.u8() as i32, r.u8() as i32); let (x, y) = if held { (r.u8() as i32, r.u8() as i32) } else { (3, 3) }; let d = r.take((w * h) as usize);
        let mut p = Piece { w, h, x, y, d, edge: vec![], big: vec![] }; p.ready(); p
    }
    pub fn ready(&mut self) {
        let (w, h) = (self.w as usize, self.h as usize); let (pw, ph) = (w + 2, h + 2); let mut b = vec![0u8; pw * ph];
        for y in 0..h { b[(y + 1) * pw + 1..][..w].copy_from_slice(&self.d[y * w..][..w]) }
        self.edge = edges(&b, pw, ph); self.big = twice(&twice(&b, pw, ph), pw * 2, ph * 2);
        self.d = b; // with one empty dot round it
    }
    pub fn mirrored(&self) -> Piece {
        let (w, h) = (self.w as usize, self.h as usize); let mut d = vec![0; w * h];
        for y in 0..h { for x in 0..w { d[y * w + x] = self.d[(y + 1) * (w + 2) + w - x] } }
        let mut p = Piece { w: self.w, h: self.h, x: self.w - 1 - self.x, y: self.y, d, edge: vec![], big: vec![] }; p.ready(); p
    }
}
/// line dots with empty space outside beside them
pub(crate) fn edges(z: &[u8], w: usize, h: usize) -> Vec<bool> {
    let mut out = vec![false; w * h]; let mut todo: Vec<usize> = Vec::new();
    for y in 0..h { for x in 0..w { if (x == 0 || y == 0 || x == w - 1 || y == h - 1) && z[y * w + x] == 0 { out[y * w + x] = true; todo.push(y * w + x) } } }
    while let Some(i) = todo.pop() { let (x, y) = (i % w, i / w);
        for (a, b) in [(x > 0, i.wrapping_sub(1)), (x + 1 < w, i + 1), (y > 0, i.wrapping_sub(w)), (y + 1 < h, i + w)] { if a && !out[b] && z[b] == 0 { out[b] = true; todo.push(b) } } }
    (0..w * h).map(|i| { let (x, y) = (i % w, i / w); z[i] == 1 && (x > 0 && out[i - 1] || x + 1 < w && out[i + 1] || y > 0 && out[i - w] || y + 1 < h && out[i + w]) }).collect()
}
/// what lies about: a piece of the stick from here to there, with the blade or without; a breath
pub enum Thing { Stick([f32; 7]), Breath([f32; 4]) }
pub struct Dolls { pub(crate) body: Vec<Piece>, head: Vec<Piece>, o: Vec<u8>, own: Vec<bool>, m: Vec<bool>, parts: Vec<Part>, /** where the blade of the stick is, from the place he stands on */ pub blade: (f32, f32) }
/// E SE S SW W NW N NE as which piece, turned or not
pub(crate) const LOOK: [(usize, bool); 8] = [(0, false), (1, false), (2, false), (1, true), (0, true), (3, true), (4, false), (3, false)];
pub(crate) fn eighth(a: f64) -> usize { let a = a + FRAC_PI_8; (floor((a - floor(a / TAU) * TAU) / FRAC_PI_4) as usize).min(7) }
struct Box4 { x0: i32, y0: i32, x1: i32, y1: i32 }
impl Dolls {
    pub fn load() -> Dolls {
        let mut r = crate::art::chapter(12).unwrap(); let (mut body, mut head) = (Vec::new(), Vec::new());
        for _ in 0..5 { body.push(Piece::read(&mut r, true)); head.push(Piece::read(&mut r, false)) }
        for i in 0..5 { let (a, b) = (body[i].mirrored(), head[i].mirrored()); body.push(a); head.push(b) }
        Dolls { body, head, o: vec![0; W * H], own: vec![false; W * H], m: vec![false; W * H], parts: Vec::new(), blade: (0.0, 0.0) }
    }
    pub fn draw(&mut self, pose: &Pose, heading: f64, things: &[Thing]) -> Sheet {
        let p: [f64; N] = core::array::from_fn(|i| pose[i] as f64); let v3 = |i: usize| [p[i], p[i + 1], p[i + 2]];
        let yaw = heading + p[YAW]; let (c, k) = (cos(yaw), sin(yaw));
        let world = |v: V| { let mut v = v;
            if p[LAY] != 0.0 { v = add(rot(sub(v, [0.0, 0.0, 2.0]), 1, p[LAY]), [0.0, 0.0, 2.0]) }
            if p[ROLL] != 0.0 { v = add(rot(sub(v, [0.0, 0.0, 2.0]), 0, p[ROLL]), [0.0, 0.0, 2.0]) }
            v = add(v, [p[ADV], p[SWAY], p[RISE]]); [v[0] * c - v[1] * k, v[0] * k + v[1] * c, v[2]] };
        let scr = |v: V, g: f64| { let w = world(v); [w[0], w[1] * g - w[2], w[1] * 0.87 + w[2] * 0.3] };
        self.parts.clear();
        let parts = &mut self.parts;
        let mut put = |kind: Kind, pts: &[V], r: f64, front: f64, g: f64, at: Option<V>| {
            let mut q = [[0.0; 2]; 3]; let mut z = 0.0; for (i, v) in pts.iter().enumerate() { let s = scr(*v, g); q[i] = [s[0], s[1]]; z += s[2] }
            let at = at.map_or([0.0; 2], |v| { let s = scr(v, GROUND); [s[0], s[1]] });
            parts.push(Part { kind, p: q, n: pts.len(), z: z / pts.len() as f64 + front, r, at }) };
        let hip = [0.0, 0.0, p[HIP]]; let trunk = |v: V| add(rot(rot(rot(v, 2, p[TWIST]), 0, p[TILT]), 1, p[LEAN]), hip);
        for (side, foot, turn, pitch, knee) in [(-1.0, v3(FL), p[TL], p[PL], p[KL]), (1.0, v3(FR), p[TR], p[PR], p[KR])] {
            let h = add(hip, [0.0, side * 1.9, -1.5]); let ank = add(foot, [0.0, 0.0, 2.9]); let (kn, ank) = bend(h, ank, 4.75, 4.75, [1.0, side * 0.2 + knee, 0.15]);
            let (th, sh) = (sub(kn, h), sub(ank, kn));
            put(Kind::Sock, &[add(h, mul(th, 0.4)), kn, add(kn, mul(sh, 0.72))], 1.3, 0.0, GROUND, Some(add(kn, mul(sh, 0.55))));
            let far = (hypot(th[0], th[1]) / 4.5).min(1.0); put(Kind::Short, &[h, add(h, mul(th, 0.12 + 0.42 * far))], 1.75, 0.3, GROUND, None);
            let t = rot(rot([1.0, 0.0, 0.0], 1, pitch), 2, turn); let dn = rot(rot([0.0, 0.0, -1.0], 1, pitch), 2, turn);
            put(Kind::Boot, &[add(kn, mul(sh, 0.8)), add(add(ank, dn), mul(t, -0.5)), add(add(ank, mul(t, 1.7)), mul(dn, 1.2))], 1.15, 0.1, GROUND, None);
            put(Kind::Steel, &[add(add(ank, mul(t, -1.4)), mul(dn, 2.7)), add(add(ank, mul(t, 2.4)), mul(dn, 2.7))], 0.0, 0.0, GROUND, None);
        }
        let (g, b) = (v3(GRIP), v3(BLADE)); let d = sub(b, g); let e = mul(d, 1.0 / long(d).max(0.1));
        let s = scr(hip, GROUND); let at = [s[0], s[1]]; let body_z = scr(trunk([0.0, 0.0, 4.0]), GROUND)[2];
        put(Kind::Body, &[hip], 0.0, 0.0, GROUND, None);
        let nk = scr(trunk([0.3, 0.0, 10.2]), GROUND); let spine = [nk[0] - at[0], nk[1] - at[1]];
        for (side, hand) in [(-1.0, v3(HL)), (1.0, v3(HR))] {
            let sho = trunk([0.0, side * 3.9, 8.2]); let (el, h) = bend(sho, hand, 4.3, 4.5, [-0.8, side, -0.6]); let f = sub(h, el);
            put(Kind::Arm, &[sho, el], 1.35, 0.8, GROUND, Some(sho)); put(Kind::Fore, &[el, add(el, mul(f, 0.75))], 1.15, 1.0, GROUND, Some(el)); put(Kind::Glove, &[h, add(h, mul(f, 0.1))], 1.15, 1.5, GROUND, None);
        }
        if p[STICK] >= 0.5 { put(Kind::Stick, &[sub(g, e), b], 0.0, p[SFRONT], 0.2, None) }
        put(Kind::Head, &[trunk([0.6 + p[NOD], 0.0, 10.7 - p[NOD].abs() * 0.6])], 0.0, 0.0, GROUND, None);
        let n = parts.len(); parts[n - 1].z = body_z + 3.0; for q in parts.iter_mut() { if q.kind == Kind::Body { q.z = body_z } }
        parts.sort_by(|a, b| a.z.partial_cmp(&b.z).unwrap_or(core::cmp::Ordering::Equal));
        // ---- the picture
        self.o.fill(0); self.own.fill(false);
        let (o, own) = (&mut self.o, &mut self.own);
        let l = hypot(spine[0], spine[1]); let ang = atan2(spine[0], -spine[1]); let flat = (p[LAY] + p[LEAN] * 0.6).abs() > 1.05 || p[ROLL].abs() > 1.05;
        let (mut key, mir) = LOOK[eighth(yaw + p[TWIST])]; let (mut hk, hm) = LOOK[eighth(yaw + p[TWIST] * 0.5 + p[HYAW])];
        if flat { // lying: does one see the chest or the back?
            let back = p[LAY] > 0.0; let f = |k: usize| match k { 2 | 4 => if back { 4 } else { 2 }, 1 | 3 => if back { 3 } else { 1 }, k => k }; key = f(key); hk = f(hk) }
        let wt = [cos(p[TURN]), sin(p[TURN])]; let (bx, by) = (wt[0] * c - wt[1] * k, (wt[0] * k + wt[1] * c) * 0.5); let bl = bx.abs().max(by.abs()).max(0.01); let bdir = [bx / bl * 0.98, by / bl * 0.98];
        let q = scr(b, 0.2); self.blade = ((q[0] + bdir[0] * 2.0) as f32, (q[1] + bdir[1] * 2.0) as f32);
        let ok = |x: i32, y: i32| x >= 0 && x < W as i32 && y >= 0 && y < H as i32; let ix = |x: i32, y: i32| (y * W as i32 + x) as usize; let near = |v: f64| rint(v) as i32;
        for q in self.parts.iter() {
            match q.kind {
                Kind::Steel | Kind::Stick => {
                    let ([a, b], [c, d]) = (q.p[0], q.p[1]); let n = ((c - a).abs().max((d - b).abs()) + 0.5) as i32 + 1;
                    let at = |i: i32| { let t = i as f64 / (n - 1).max(1) as f64; (near(a + (c - a) * t) + OX, near(b + (d - b) * t) + OY) };
                    if q.kind == Kind::Steel { for i in 0..n { let (x, y) = at(i); if ok(x, y) && (o[ix(x, y)] == 0 || own[ix(x, y)]) { o[ix(x, y)] = STEEL; own[ix(x, y)] = true } } continue }
                    // one piece from the grip to the tip of the blade: the wood runs on round the heel, one dark line follows it underneath
                    let mut way: Vec<(i32, i32)> = (0..n).map(at).collect(); let (hx, hy) = at(n - 1); let long = near(5.0 * hypot(bx, by)).max(2);
                    for i in 1..=long { way.push((hx + near(i as f64 * bdir[0]), hy + near(i as f64 * bdir[1]))) }
                    let heel = n as usize; let u = if c >= a { 1 } else { -1 }; let steep = [(c - a).abs() < (d - b).abs(), bx.abs() < by.abs()];
                    let mut dot = |x: i32, y: i32, v: u8| if ok(x, y) { o[ix(x, y)] = v; own[ix(x, y)] = true };
                    for (i, &(x, y)) in way.iter().enumerate() { let blade = i + 1 >= heel; let z = if steep[blade as usize] { (x - u, y) } else { (x, y + 1) }; if !way.contains(&z) { dot(z.0, z.1, LINE) } }
                    for (i, &(x, y)) in way.iter().enumerate() { dot(x, y, if i > heel && i + 1 < way.len() { WOODD } else { WOOD }) }
                    // round the tip
                    let (x, y) = way[way.len() - 1]; if !steep[1] { let k = if bx >= 0.0 { 1 } else { -1 }; dot(x + k, y, LINE) } else { dot(x, y + if by >= 0.0 { 1 } else { -1 }, LINE) }
                }
                Kind::Body => {
                    let g = &self.body[key + if mir { 5 } else { 0 }]; let (x0, y0) = (near(q.p[0][0]) + OX, near(q.p[0][1]) + OY); let sc = (l / 10.4).clamp(0.45, 1.08);
                    if ang.abs() > 0.75 { swung(g, x0, y0, ang, sc, |z, w, h, x, y| stamp(o, own, z, &edges(z, w, h), w, h, x, y, false)) }
                    else {
                        // whole rows move sideways
                        let k = spine[0] / (-spine[1]).max(3.0); let (up, dn) = (near(g.y as f64 * sc), g.h - g.y);
                        let (w, h) = (g.w + 26, up + dn + 2); let mut z = vec![0u8; (w * h) as usize];
                        for y in -up..dn { let r = (g.y + if y < 0 { near(y as f64 / sc) } else { y }).clamp(0, g.h - 1); let x = if y < 0 { near(-y as f64 * k) } else { 0 };
                            for c in 0..g.w { let v = g.d[((r + 1) * (g.w + 2) + c + 1) as usize]; let xx = 13 + x + c; if v != 0 && xx >= 0 && xx < w { z[((y + up + 1) * w + xx) as usize] = v } } }
                        let e = edges(&z, w as usize, h as usize); stamp(o, own, &z, &e, w as usize, h as usize, x0 - g.x - 13, y0 - up - 1, false);
                    }
                }
                Kind::Head => {
                    let g = &self.head[hk + if hm { 5 } else { 0 }]; let (x0, y0) = (near(q.p[0][0]) + OX, near(q.p[0][1]) + OY);
                    let a = if ang.abs() > 0.75 { rint(ang / FRAC_PI_2) * FRAC_PI_2 } else { 0.0 };
                    if a != 0.0 { swung(g, x0, y0, a, 1.0, |z, w, h, x, y| stamp(o, own, z, &edges(z, w, h), w, h, x, y, true)) }
                    else { stamp(o, own, &g.d, &g.edge, g.w as usize + 2, g.h as usize + 2, x0 - g.x - 1, y0 - g.y - 1, true) }
                }
                kind => {
                    let mut b = Box4 { x0: W as i32, y0: H as i32, x1: 0, y1: 0 };
                    for a in &q.p[..q.n] { b.x0 = b.x0.min(floor(a[0] - q.r) as i32 + OX - 1); b.x1 = b.x1.max(floor(a[0] + q.r) as i32 + OX + 3); b.y0 = b.y0.min(floor(a[1] - q.r) as i32 + OY - 1); b.y1 = b.y1.max(floor(a[1] + q.r) as i32 + OY + 3) }
                    b.x0 = b.x0.max(2); b.y0 = b.y0.max(2); b.x1 = b.x1.min(W as i32 - 2); b.y1 = b.y1.min(H as i32 - 2);
                    let m = &mut self.m; let lim = q.r + 0.1;
                    for y in b.y0 - 2..=b.y1 + 1 { for x in b.x0 - 2..=b.x1 + 1 { m[ix(x, y)] = false } }
                    for y in b.y0..b.y1 { for x in b.x0..b.x1 {
                        let (px, py) = ((x - OX) as f64, (y - OY) as f64);
                        for i in 0..q.n - 1 { let (a, c) = (q.p[i], q.p[i + 1]); let (u, v) = (c[0] - a[0], c[1] - a[1]); let t = (((px - a[0]) * u + (py - a[1]) * v) / (u * u + v * v).max(1e-6)).clamp(0.0, 1.0);
                            if hypot(px - a[0] - t * u, py - a[1] - t * v) <= lim { m[ix(x, y)] = true; break } } } }
                    let main = match kind { Kind::Sock | Kind::Arm | Kind::Fore => B, Kind::Boot => BOOT, _ => A };
                    if kind != Kind::Fore { for y in b.y0 - 1..=b.y1 { for x in b.x0 - 1..=b.x1 { let i = ix(x, y); if !m[i] && !own[i] && (m[i - 1] || m[i + 1] || y > 0 && m[i - W] || y + 1 < H as i32 && m[i + W]) { o[i] = darker(o[i]) } } } }
                    for y in b.y0..b.y1 { for x in b.x0..b.x1 { let i = ix(x, y); if !m[i] { continue }
                        let (right, below, above, left) = (m[i + 1], m[i + W], m[i - W], m[i - 1]); let far = |k: f64| hypot((x - OX) as f64 - q.at[0], ((y - OY) as f64 - q.at[1]) * k);
                        own[i] = false;
                        o[i] = match kind {
                            Kind::Sock => if far(1.6) <= 1.3 { A } else if !right { BD } else { main },
                            Kind::Short => if !right || !below { AD } else { main },
                            Kind::Boot => if !above && !right { BOOTL } else { main },
                            Kind::Arm => if far(1.0) < 1.35 { A } else if !below { BD } else { main },
                            Kind::Fore => if far(1.0) < 1.05 { WHITE } else { main },
                            _ => if !below && !right { AD } else { main },
                        } } }
                }
            }
        }
        // one dark line round everything but stick and steel
        for i in W + 1..W * (H - 1) - 1 { if o[i] == 0 { let f = |j: usize| o[j] > 0 && !own[j] && o[j] != 200; if f(i - 1) || f(i + 1) || f(i - W) || f(i + W) { o[i] = 200 } } }
        for v in o.iter_mut() { if *v == 200 { *v = LINE } }
        let mut foot = 0; for y in (0..H).rev() { if o[y * W..(y + 1) * W].iter().any(|v| *v != 0) { foot = y as i32 + 1; break } }
        // what lies about counts from the way he skates, not from how he turns
        let (c, k) = (cos(heading), sin(heading)); let at = |f: f32, r: f32, u: f32| { let (f, r) = (f as f64, r as f64); (near(f * c - r * k) + OX, near((f * k + r * c) * GROUND - u as f64) + OY) };
        for t in things { match t {
            Thing::Stick(q) => { let (a, b) = (at(q[0], q[1], q[2]), at(q[3], q[4], q[5])); let n = (a.0 - b.0).abs().max((a.1 - b.1).abs()) + 1; let m = (n - 1).max(1) as f64;
                let mut dot = |x: i32, y: i32, v: u8, back: bool| if ok(x, y) && !(back && o[ix(x, y)] != 0) { o[ix(x, y)] = v };
                for i in 0..n { let (x, y) = (a.0 + near((b.0 - a.0) as f64 * i as f64 / m), a.1 + near((b.1 - a.1) as f64 * i as f64 / m)); dot(x, y + 1, LINE, true); dot(x, y, WOOD, false) }
                if q[6] > 0.5 { let u = if b.0 >= a.0 { 1 } else { -1 }; for i in 1..5 { dot(b.0 + i * u, b.1 + 1, LINE, true); dot(b.0 + i * u, b.1, if i < 4 { WOODD } else { WOOD }, false) } dot(b.0 + 5 * u, b.1, LINE, true) } }
            Thing::Breath(q) => { let (x, y) = at(q[0], q[1], q[2]); let s = if c >= -0.01 { 1 } else { -1 };
                let d: &[(i32, i32)] = match q[3] as i32 { 0 => &[(0, 0)], 1 => &[(0, 0), (1, 0), (0, -1)], 2 => &[(0, 0), (1, 0), (1, -1), (2, -1), (0, -2)], _ => &[(0, 0), (2, -1), (3, -2), (1, -3)] };
                for (i, j) in d { let (a, b) = (x + i * s, y + j); if ok(a, b) { o[ix(a, b)] = if (i + j) % 2 == 0 { 30 } else { 29 } } } }
        } }
        let (mut x0, mut x1, mut y0, mut y1) = (W, 0, H, 0);
        for y in 0..H { for x in 0..W { if o[y * W + x] != 0 { x0 = x0.min(x); x1 = x1.max(x + 1); y0 = y0.min(y); y1 = y1.max(y + 1) } } }
        if x1 == 0 { return Sheet::default() }
        let mut dots = Vec::with_capacity((x1 - x0) * (y1 - y0)); for y in y0..y1 { dots.extend_from_slice(&o[y * W + x0..y * W + x1]) }
        crate::pix::hard(Sheet { w: (x1 - x0) as i32, h: (y1 - y0) as i32, ox: x0 as i32 - OX, oy: y0 as i32 - OY, foot: foot - y0 as i32, dots })
    }
}
/// a piece turned by an angle and shortened along itself
pub(crate) fn swung(g: &Piece, x0: i32, y0: i32, ang: f64, sy: f64, mut f: impl FnMut(&[u8], usize, usize, i32, i32)) {
    const R: i32 = 22; let n = (2 * R + 1) as usize; let mut z = vec![0u8; n * n]; let (c, k) = (cos(ang), sin(ang)); let (bw, bh) = ((g.w + 2) * 4, (g.h + 2) * 4);
    for y in 0..n as i32 { for x in 0..n as i32 { let (dx, dy) = ((x - R) as f64, (y - R) as f64); let (u, v) = (dx * c + dy * k + g.x as f64, (-dx * k + dy * c) / sy + g.y as f64);
        let (i, j) = (floor((u + 1.5) * 4.0) as i32, floor((v + 1.5) * 4.0) as i32); if i >= 0 && j >= 0 && i < bw && j < bh { z[(y * n as i32 + x) as usize] = g.big[(j * bw + i) as usize] } } }
    f(&z, n, n, x0 - R, y0 - R)
}
#[allow(clippy::too_many_arguments)]
pub(crate) fn stamp(o: &mut [u8], own: &mut [bool], z: &[u8], edge: &[bool], w: usize, h: usize, x0: i32, y0: i32, head: bool) {
    for y in 0..h as i32 { for x in 0..w as i32 {
        let i = (y as usize) * w + x as usize; let v = z[i]; let (a, b) = (x0 + x, y0 + y);
        if v == 0 || a < 0 || b < 0 || a >= W as i32 || b >= H as i32 { continue }
        let j = b as usize * W + a as usize;
        if head { if edge[i] { o[j] = LINE; own[j] = true } else { o[j] = v; own[j] = false } }
        else if edge[i] { if !own[j] { o[j] = darker(o[j]) } } else { o[j] = v; own[j] = false }
    } }
}
