//! The netting of a goal as cloth: threads that only hold when they are pulled, tied to the iron, a little slack. A puck in it pushes
//! it out and it swings back; a knock on the iron shakes it. It sleeps when nothing moves, and then costs nothing.
use crate::{game::TICK, math::*};
const SLACK: f32 = 1.022;
const ROUND: f32 = 0.165; // the threads lie round a puck like this
#[derive(Clone)]
pub struct Cloth { pub p: Vec<V3>, was: Vec<V3>, /// where the iron holds it
    pub tied: Vec<bool>, out: Vec<V3>, rest: Vec<V3>, threads: Vec<(u32, u32, f32)>, pub awake: f32, shake: V3, lay: V3 }
impl Cloth {
    /// from triangles: points on the edges, and along the bow where the roof meets the wall, are tied
    pub fn new(p: Vec<V3>, tris: &[[u32; 3]]) -> Cloth {
        use std::collections::BTreeMap; let n = p.len(); let roof = |t: &[u32; 3]| t.iter().all(|k| p[*k as usize].y > 1.20); let mut edge: BTreeMap<(u32, u32), (u32, u32)> = BTreeMap::new();
        for t in tris { for k in 0..3 { let (a, b) = (t[k], t[(k + 1) % 3]); let e = edge.entry((a.min(b), a.max(b))).or_default(); if roof(t) { e.0 += 1; } else { e.1 += 1; } } }
        let mut tied = vec![false; n]; for ((a, b), (r, w)) in &edge { if r + w < 2 || *r > 0 && *w > 0 { tied[*a as usize] = true; tied[*b as usize] = true; } }
        // the skirt at the bottom lies over it
        for (k, q) in p.iter().enumerate() { if q.y < 0.20 { tied[k] = true; } }
        let front = if p.iter().map(|q| q.x).sum::<f32>() > 0.0 { p.iter().map(|q| q.x).fold(99.0, f32::min) + 0.12 } else { p.iter().map(|q| q.x).fold(-99.0, f32::max) - 0.12 };
        let mut out = vec![v3(0.0, 0.0, 0.0); n]; for t in tris { let (a, b, c) = (p[t[0] as usize], p[t[1] as usize], p[t[2] as usize]); let m = (b - a).cross(c - a); let o = (a + b + c) * (1.0 / 3.0); let m = if m.dot(o - v3(front, 0.5, o.z * 0.6)) < 0.0 { -m } else { m }; for k in t { out[*k as usize] += m; } } for q in out.iter_mut() { *q = q.unit(); }
        let threads = edge.keys().filter(|(a, b)| !tied[*a as usize] || !tied[*b as usize]).map(|(a, b)| (*a, *b, (p[*a as usize] - p[*b as usize]).len() * SLACK)).collect();
        let mut c = Cloth { was: p.clone(), rest: p.clone(), p, tied, out, threads, awake: 1.0, shake: v3(0.0, 0.0, 0.0), lay: v3(0.0, 0.0, 0.0) }; for _ in 0..240 { c.awake = 1.0; c.step(TICK, None); } c.was = c.p.clone(); c.rest = c.p.clone(); c.awake = 0.0; c
    }
    /// the iron was knocked: so fast it moved off
    pub fn knock(&mut self, v: V3) { self.shake += v; self.awake = self.awake.max(1.2); }
    /// `puck`: its middle as the goal sees it, and whether it is inside. True: it has moved
    pub fn step(&mut self, dt: f32, puck: Option<(V3, bool)>) -> bool {
        let near = puck.filter(|q| self.touches(q.0, q.1)); if let Some(q) = near && (q.0 - self.lay).len() > 0.0008 { self.lay = q.0; self.awake = self.awake.max(0.9); } if self.awake <= 0.0 { return false; } self.awake -= dt;
        let n = ((dt * 240.0).ceil() as usize).clamp(1, 12); let h = dt / n as f32; let keep = (-3.2 * h).exp(); let push = self.shake * -1.0; self.shake = v3(0.0, 0.0, 0.0); let mut first = true;
        for _ in 0..n {
            for k in 0..self.p.len() { if self.tied[k] { continue; } let v = (self.p[k] - self.was[k]) * keep + if first { push * h } else { v3(0.0, 0.0, 0.0) }; let l = v.len(); let v = if l > 0.10 { v * (0.10 / l) } else { v }; self.was[k] = self.p[k]; self.p[k] += v + v3(0.0, -9.8 * h * h, 0.0); } first = false;
            for turn in 0..5 { let mut pull = |t: &(u32, u32, f32)| { let (a, b) = (t.0 as usize, t.1 as usize); let d = self.p[b] - self.p[a]; let l = d.len(); if l <= t.2 { return; } let d = d * ((l - t.2) / l * 0.9); match (self.tied[a], self.tied[b]) { (true, false) => self.p[b] += -d, (false, true) => self.p[a] += d, _ => { self.p[a] += d * 0.5; self.p[b] += d * -0.5; } } }; if turn % 2 == 0 { self.threads.iter().for_each(&mut pull); } else { self.threads.iter().rev().for_each(&mut pull); } }
            if let Some((c, inside)) = near { let s = if inside { 1.0 } else { -1.0 }; for k in 0..self.p.len() { if self.tied[k] { continue; } let o = self.out[k] * s; let d = self.p[k] - c; let far = d.dot(o); if !(-0.9..ROUND).contains(&far) { continue; } let side = d - o * far; let l = side.len(); if l >= ROUND { continue; } let must = (ROUND * ROUND - l * l).sqrt(); if far < must { self.p[k] += o * (must - far); self.was[k] = self.p[k].mix(self.was[k], 0.55); } } }
            for q in self.p.iter_mut() { if q.y < 0.012 { q.y = 0.012; } }
        }
        if self.awake <= 0.0 { let most = self.p.iter().zip(&self.was).map(|(a, b)| (*a - *b).len()).fold(0.0, f32::max); if most > 0.0006 { self.awake = 0.15; } else { self.was.copy_from_slice(&self.p); } } true
    }
    fn touches(&self, c: V3, inside: bool) -> bool { let s = if inside { 1.0 } else { -1.0 }; self.p.iter().zip(&self.out).any(|(p, o)| { let d = *p - c; let f = d.dot(*o) * s; f < ROUND && f > if inside { -0.9 } else { -0.3 } && (d - *o * (f * s)).len() < ROUND }) }
    /// how far the furthest point is from where it hangs at rest
    pub fn bulge(&self) -> f32 { self.p.iter().zip(&self.rest).map(|(a, b)| (*a - *b).len()).fold(0.0, f32::max) }
    /// how much the threads are drawn out
    pub fn tight(&self) -> f32 { self.threads.iter().filter(|t| t.2 > 0.06).map(|t| (self.p[t.0 as usize] - self.p[t.1 as usize]).len() / t.2).fold(0.0, f32::max) }
}
/// every triangle into four
pub fn finer(p: &mut Vec<V3>, uv: &mut Vec<V2>, tris: &[[u32; 3]]) -> Vec<[u32; 3]> {
    let mut mid = std::collections::BTreeMap::new(); let mut o = vec![]; for t in tris { let mut m = [0; 3]; for k in 0..3 { let (a, b) = (t[k], t[(k + 1) % 3]); m[k] = *mid.entry((a.min(b), a.max(b))).or_insert_with(|| { p.push(p[a as usize].mix(p[b as usize], 0.5)); uv.push(uv[a as usize].mix(uv[b as usize], 0.5)); p.len() as u32 - 1 }); } o.extend([[t[0], m[0], m[2]], [m[0], t[1], m[1]], [m[2], m[1], t[2]], [m[0], m[1], m[2]]]); } o
}
/// points at the same place are one point: for each, which
pub fn joined(p: &[V3]) -> (Vec<V3>, Vec<u32>) { let mut seen = std::collections::BTreeMap::new(); let mut o = vec![]; let of = p.iter().map(|q| { let k = |v: f32| (v * 2000.0).round() as i32; *seen.entry((k(q.x), k(q.y), k(q.z))).or_insert_with(|| { o.push(*q); o.len() as u32 - 1 }) }).collect(); (o, of) }
