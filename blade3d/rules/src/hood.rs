//! The jersey when it is pulled over somebody's head: a sleeve of cloth from under his arms along back and neck, over the head
//! and beyond, gathered in folds, its hem in the hands of the one who pulls.
use godot::prelude::*;
use rink_core::math::*;
pub const ROWS: usize = 15;
pub const ROUND: usize = 24;
pub fn cloth(b: &[(M3, V3); 18], much: f32, hand: Option<Vector3>) -> PackedVector3Array {
    let at = |k: usize, q: V3| { let v = b[k].0 * q + b[k].1; Vector3::new(v.x, v.z, -v.y) }; let to = |k: usize, q: V3| { let v = b[k].0 * q; Vector3::new(v.x, v.z, -v.y) };
    let head = at(4, v3(0.0, -0.02, 0.11)); let up = to(4, v3(0.0, -0.45, 0.9)).normalized(); let mut end = head + up * 0.40 + Vector3::new(0.0, -0.10, 0.0); let mut mid = up * 0.03;
    // when he stands up straight and nobody has hold of it, it falls forward over his face
    let flop = ease((up.y - 0.15) / 0.45) * if hand.is_some() { 1.0 - ease((much - 0.35) / 0.4) } else { 1.0 }; let face = to(4, v3(0.0, -1.0, 0.0)); let face = Vector3::new(face.x, 0.0, face.z).normalized(); end = end.lerp(head + face * 0.24 - Vector3::UP * 0.24, flop); mid = mid.lerp(Vector3::UP * 0.155 + face * 0.01, flop);
    if let Some(h) = hand { end = end.lerp(h, 0.8 * ease((much - 0.35) / 0.4)); }
    // the way it goes, how wide and how deep there
    let way = [(at(2, v3(0.0, 0.0, -0.10)), 0.285, 0.215), (at(2, v3(0.0, 0.0, 0.06)), 0.290, 0.215), (at(2, v3(0.0, -0.01, 0.22)), 0.245 - 0.065 * flop, 0.195 - 0.035 * flop), (head - Vector3::UP * 0.05 * flop, 0.200 - 0.035 * flop, 0.215 - 0.035 * flop), (head.lerp(end, 0.5) + mid, 0.180 - 0.02 * flop, 0.165 - 0.045 * flop), (end, 0.185, 0.105)];
    let spot = |s: f32| { let x = s.clamp(0.0, 1.0) * (way.len() - 1) as f32; let i = (x as usize).min(way.len() - 2); let k = x - i as f32; let p = |j: isize| way[j.clamp(0, way.len() as isize - 1) as usize]; let i = i as isize; let (a, b, c, d) = (p(i - 1), p(i), p(i + 1), p(i + 2)); let f = |a: f32, b: f32, c: f32, d: f32| b + 0.5 * k * (c - a + k * (2.0 * a - 5.0 * b + 4.0 * c - d + k * (3.0 * (b - c) + d - a))); (Vector3::new(f(a.0.x, b.0.x, c.0.x, d.0.x), f(a.0.y, b.0.y, c.0.y, d.0.y), f(a.0.z, b.0.z, c.0.z, d.0.z)), f(a.1, b.1, c.1, d.1), f(a.2, b.2, c.2, d.2)) };
    let left = to(2, v3(1.0, 0.0, 0.0)); let mut o = Vec::with_capacity(ROWS * ROUND * 2);
    for j in 0..ROWS {
        let q = j as f32 / (ROWS - 1) as f32; let s = q * much.clamp(0.0, 1.0); let (c, w, d) = spot(s); let (a, z) = (spot((s - 0.04).max(0.0)).0, spot((s + 0.04).min(1.0)).0); let t = (z - a).normalized(); let x = (left - t * left.dot(t)).normalized(); let y = t.cross(x);
        for i in 0..ROUND {
            let a = i as f32 / ROUND as f32 * std::f32::consts::TAU; let bunch = 0.018 * (1.0 - much) + 0.010; let fold = 0.012 * (a * 5.0 + q * 3.0).sin() + 0.009 * (a * 9.0 - q * 7.0 + 1.0).sin() + bunch * (q * 26.0 + (a * 2.0).sin()).sin(); let rag = if j == ROWS - 1 { 0.045 * (a * 3.0 + 0.6).sin() } else { 0.0 };
            o.push(c + x * (a.cos() * (w + fold)) + y * (a.sin() * (d + fold)) + t * rag);
        }
    }
    let n: Vec<Vector3> = (0..ROWS * ROUND).map(|k| { let (j, i) = (k / ROUND, k % ROUND); let p = |j: usize, i: usize| o[j * ROUND + i % ROUND]; let v = p(j, i + 1) - p(j, i + ROUND - 1); let u = p((j + 1).min(ROWS - 1), i) - p(j.saturating_sub(1), i); let n = v.cross(u); if n.length() > 1e-6 { n.normalized() } else { Vector3::UP } }).collect(); o.extend(n); o.into_iter().collect()
}
