//! The two goals, built like those of ice hockey: red pipes, a roof of two round bows with a bar between them, a net that
//! hangs from the bows down to a round red foot. One sees through the netting. What hangs behind the puck, over it and before it are
//! separate pictures, so that the puck lies in the net; the netting gives way where the puck flies in.
use crate::layers::Layers;
use crate::men::{Paint, Sheet};
#[allow(unused_imports)] use crate::prelude::*;

/// how far down in the rink each of the parts counts: far side, roof and back, near side
pub const DEEP: [f32; 3] = [133.0, 133.9, 161.5];
const WHITE: u8 = 1; const SHADE: u8 = 2; const FAR: u8 = 3; const RED: u8 = 4; const DARK: u8 = 5; const LIGHT: u8 = 6; const BASE: u8 = 7; const FOOT: u8 = 8; const EDGE: u8 = 9;
type P = (f32, f32);
// the left one; the right one is the same turned round
const F1: P = (98.0, 113.0); const F0: P = (98.0, 133.0); const N1: P = (87.0, 138.0); const N0: P = (87.0, 162.0); const MID: P = (92.5, 125.0); const KNOT: P = (84.0, 125.0);
/// the two bows of the roof, far and near
const FAR_BOW: [P; 8] = [F1, (93.0, 113.0), (89.0, 114.0), (86.0, 116.0), (85.0, 118.0), (85.0, 122.0), KNOT, MID];
const NEAR_BOW: [P; 9] = [MID, KNOT, (81.0, 126.0), (79.0, 128.0), (78.0, 130.0), (78.0, 133.0), (80.0, 136.0), (83.0, 138.0), N1];
/// the foot of the near bow on the ice
const FOOT_BOW: [P; 8] = [(74.0, 148.0), (72.0, 151.0), (72.0, 155.0), (73.0, 157.0), (75.0, 160.0), (78.0, 162.0), (81.0, 163.0), (87.0, 163.0)];
const SIDE: [P; 13] = [N1, (83.0, 138.0), (80.0, 136.0), (78.0, 133.0), (77.0, 141.0), (74.0, 148.0), (72.0, 151.0), (72.0, 155.0), (73.0, 157.0), (75.0, 160.0), (78.0, 162.0), (81.0, 163.0), N0];
const BEHIND: [P; 3] = [F1, (89.0, 133.0), F0];
/// something flew in: where, how long ago, how hard
#[derive(Clone, Copy, Default)]
struct Hit { x: f32, y: f32, t: i32, force: f32, right: bool }
#[derive(Default)]
pub struct Nets { hit: Option<Hit>, parts: Vec<[Sheet; 3]>, was: i32 }
fn inside(p: &[P], x: f32, y: f32) -> bool {
    let mut c = false; let mut j = p.len() - 1;
    for i in 0..p.len() { let (a, b) = (p[i], p[j]); if (a.1 > y) != (b.1 > y) && x < (b.0 - a.0) * (y - a.1) / (b.1 - a.1) + a.0 { c = !c } j = i } c
}
const X0: i32 = 60; const Y0: i32 = 108; const W: i32 = 44; const H: i32 = 58;
impl Nets {
    /// is this place in one of the goals?
    pub fn holds(x: f32, y: f32) -> bool { let a = if x > 415.5 { 831.0 - x } else { x }; y > 128.0 && y < 164.0 && a > 66.0 && a < 97.0 - (y - 133.0) * 0.36 }
    pub fn hit(&mut self, x: f32, y: f32, force: f32) { let right = x > 415.5; self.hit = Some(Hit { x: if right { 831.0 - x } else { x }, y, t: 0, force, right }) }
    fn weave(&self, right: bool) -> [Sheet; 3] {
        let mut out = [(); 3].map(|_| vec![0u8; (W * H) as usize]);
        // how far the netting is pushed out at a place
        let push = |x: f32, y: f32| -> P { match self.hit { Some(h) if h.right == right => { let t = h.t as f32; let (a, b) = ((x - 78.0) / 11.0, (y - h.y + 3.0) / 13.0); let w = 1.0 - (a * a + b * b) * 0.5; if w <= 0.0 { return (0.0, 0.0) }
            let v = h.force * w * (0.22 + (1.0 - t / 70.0).max(0.0) * (0.3 + 0.7 * (t * 0.42 + 0.5).cos())) * (1.0 - (t - 110.0) / 40.0).clamp(0.0, 1.0); (v, -v * 0.25) } _ => (0.0, 0.0) } };
        let mut mesh = |k: usize, p: &[P], n: i32, light: u8, dark: u8| for y in 0..H { for x in 0..W {
            let (fx, fy) = ((x + X0) as f32, (y + Y0) as f32); let d = push(fx, fy); let (a, b) = (fx + d.0, fy + d.1); if !inside(p, a + 0.01, b + 0.01) { continue }
            let (i, j) = (a.round() as i32, b.round() as i32); let (u, v) = ((i + j).rem_euclid(n) == 0, (i - j).rem_euclid(n) == 0);
            if u || v { out[k][(y * W + x) as usize] = if u && v { light } else { dark } } } };
        mesh(0, &BEHIND, 2, FOOT, FOOT); mesh(1, &FAR_BOW, 4, WHITE, FAR); mesh(1, &NEAR_BOW, 4, WHITE, FAR); mesh(2, &SIDE, 4, WHITE, FAR);
        let mut line = |k: usize, a: P, b: P, c: u8, dx: i32| { let n = (a.0 - b.0).abs().max((a.1 - b.1).abs()).round() as i32; for i in 0..=n { let t = i as f32 / n.max(1) as f32;
            let (x, y) = ((a.0 + (b.0 - a.0) * t).round() as i32 - X0 + dx, (a.1 + (b.1 - a.1) * t).round() as i32 - Y0); if x >= 0 && y >= 0 && x < W && y < H { out[k][(y * W + x) as usize] = c } } };
        // the bar on the ice at the back, the round foot, then the pipes: light above, dark away from the light
        line(0, (88.0, 133.0), F0, DARK, 0);
        line(2, (78.0, 133.0), (77.0, 141.0), SHADE, 0); line(2, (77.0, 141.0), (74.0, 148.0), SHADE, 0);
        for w in FOOT_BOW.windows(2) { line(2, (w[0].0, w[0].1 - 2.0), (w[1].0, w[1].1 - 2.0), BASE, 2); line(2, w[0], w[1], DARK, 1); line(2, w[0], w[1], RED, 0) }
        line(2, (81.0, 162.0), (86.0, 162.0), DARK, 0); line(2, (78.0, 163.0), (81.0, 164.0), EDGE, 0); line(2, (81.0, 164.0), (87.0, 164.0), EDGE, 0);
        // inside each bow runs its dark side
        for b in [&FAR_BOW[..], &NEAR_BOW[..]] { for w in b.windows(2) { line(1, w[0], w[1], EDGE, 1); } for w in b.windows(2) { line(1, (w[0].0, w[0].1 + 1.0), (w[1].0, w[1].1 + 1.0), EDGE, 0) } }
        for b in [&FAR_BOW[..], &NEAR_BOW[..]] { for w in b.windows(2) { line(1, w[0], w[1], RED, 0) } }
        for w in NEAR_BOW[5..].windows(2) { line(2, (w[0].0, w[0].1 + 1.0), (w[1].0, w[1].1 + 1.0), EDGE, 0); line(2, w[0], w[1], RED, 0) }
        line(1, (89.0, 113.0), (97.0, 112.0), LIGHT, 0); line(1, (81.0, 125.0), (84.0, 124.0), LIGHT, 0);
        line(0, F1, F0, RED, 0); line(0, F1, F0, EDGE, -1); line(0, F1, F0, RED, 1); line(1, F1, N1, EDGE, -1); line(1, F1, N1, RED, 0); line(1, F1, N1, RED, 1); line(1, F1, N1, LIGHT, 0);
        line(2, N1, N0, EDGE, -1); line(2, N1, N0, RED, 0); line(2, N1, N0, DARK, 1);
        out.map(|v| { let mut d = v; if right { for r in d.chunks_mut(W as usize) { r.reverse() } } Sheet { w: W, h: H, ox: if right { 831 - X0 - W + 1 } else { X0 }, oy: Y0, foot: H, dots: d } })
    }
    pub fn step(&mut self) {
        let moves = self.hit.is_some(); if let Some(h) = &mut self.hit { h.t += 1; if h.t > 150 { self.hit = None } }
        if self.parts.is_empty() || moves { self.parts = [false, true].map(|r| self.weave(r)).into() }
    }
    fn paint() -> Paint { let mut p = [0; 32]; for (i, c) in [0, 0xffffff, 0xd2dcec, 0xa4b4d0, 0xd8283c, 0x94142c, 0xf27a84, 0xf4f6fa, 0x7f8fac, 0x1c2440].iter().enumerate() { p[i] = *c } p }
    /// one part of both, as far as they are in view
    pub fn put(&self, k: usize, o: &mut Layers) { for (i, q) in self.parts.iter().enumerate() { let x = if i == 0 { X0 } else { 831 - X0 - W }; if x + W + 2 > o.x && x < o.x + o.w { o.put(&q[k], false, &Self::paint(), None, (0.0, 0.0), (0.0, 0.0), None) } } }
    /// all of it at once, where nobody is on the ice
    pub fn flat(&mut self, out: &mut [u32], size: (i32, i32), at: (i32, i32)) { if self.parts.is_empty() { self.step() } let p = Self::paint(); for q in &self.parts { for s in q { crate::view::put(out, size, s, -at.0, -at.1, false, &p, None) } } }
}
