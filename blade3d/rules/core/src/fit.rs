//! A recorded move as numbers of a pose: looks for those with which every joint comes as near as it can to where it was.
//! Used once, when moves are brought in (examples/fit.rs); the game plays what comes out, with springs, the puck and everything else on top.
use super::*;
/// where every joint was; how hips, chest and head were turned, then both skates; the blade; how far the other hand was from the shaft, and how far down
pub struct Was { pub at: [V3; 17], pub turned: [f32; 9], pub skates: [f32; 6], pub blade: V3, pub off: f32, pub down: f32 }
/// kind: 0 with a stick, 1 goalkeeper, 2 without
pub fn fit(kind: u32, w: &Was, z: &Size, j: &Joints, last: Option<&Pose>) -> (Pose, [f32; 6]) {
    let mut b = Body::new(); b.guard = kind == 1; b.shaft = if b.guard { 0.80 } else { SHAFT }; b.free = kind == 2; b.bare = b.free; let mut p = last.copied().unwrap_or(READY); let t = &w.at;
    p[HL..=NW].copy_from_slice(&w.turned); (p[HX], p[HY], p[HZ]) = (t[0].x, t[0].y, t[0].z - 0.2);
    for (at, n, k) in [(LF, 13, 0), (RF, 16, 3)] { let r = M3::rot(w.skates[k], w.skates[k + 1], w.skates[k + 2]); let low = [(-0.17f32), 0.10].iter().map(|y| (r * v3(0.0, *y, 0.0)).z).fold(0.0f32, f32::min); let f = t[n] - r * v3(0.0, j.at[13].y, j.at[13].z - 0.004); foot(&mut p, at, [f.x, f.y, (f.z + low - 0.014).max(0.0), w.skates[k], w.skates[k + 1], w.skates[k + 2]]); }
    for (k, n) in [(KL, 12), (KR, 15)] { p[k] = ease((0.30 - t[n].z) / 0.18); }
    (p[TX], p[TY], p[TZ]) = (t[10].x, t[10].y, t[10].z); (p[FX], p[FY], p[FZ]) = (t[7].x, t[7].y, t[7].z);
    if kind == 2 { for i in [BX, BY, BZ] { p[i] = 0.0; } p[GR] = 0.0; } else { (p[BX], p[BY], p[BZ]) = (w.blade.x, w.blade.y, w.blade.z); p[GR] = if kind == 1 { 0.0 } else { 1.0 - ease((w.off - 0.15) / 0.12) } * ease((w.down - 0.06) / 0.08); p[LOW] = w.down.clamp(0.22, 1.05); }
    let held = kind != 2; if let Some(l) = last { p[EL] = l[EL]; p[ER] = l[ER]; } else { p[EL] = 0.0; p[ER] = 0.0; } let mut best = (p, [9.0f32; 6], 9e9f32); let way = { let d = v2(w.blade.x - t[10].x, w.blade.y - t[10].y); if d.len() < 0.05 { v2(0.0, -1.0) } else { d.unit() } };
    for round in 0..60 {
        b.quick = 1.0; b.pose = p; b.grow(j); b.solve(z, j); let o = &b.bones; let d = |k: usize| t[k] - o[k].1; let e = [d(0).len(), (d(7).len() + d(10).len()) * 0.5, (d(6).len() + d(9).len()) * 0.5, (d(13).len() + d(16).len()) * 0.5, (d(12).len() + d(15).len()) * 0.5, d(4).len()]; let sum = e[0] * 2.0 + e[1] * 2.0 + e[2] + e[3] + e[4];
        if round > 1 && sum < best.2 { best = (p, e, sum); }
        let g = 0.5; let h = d(0); p[HX] += h.x * g; p[HY] += h.y * g; p[HZ] += h.z * g; let h = d(10);
        if held { // the end of the stick is where the hand is; how far he reaches with it says where the blade comes
            let top = o[17].1; let along = h.x * way.x + h.y * way.y; p[TX] = top.x + h.x * g; p[TY] = top.y + h.y * g; p[TZ] = (p[TZ] + h.z * g).clamp(0.05, 2.4); let far = { let sn = ((p[TZ] - 0.012 - p[BZ]) / b.shaft).clamp(-0.97, 0.97); 0.19 + (1.0 - sn * sn).sqrt() * b.shaft }; let _ = along; p[BX] = p[TX] + way.x * far; p[BY] = p[TY] + way.y * far;
        } else { p[TX] += h.x * g; p[TY] += h.y * g; p[TZ] += h.z * g; }
        let free = 1.0 - p[GR]; let h = d(7) * free; p[FX] += h.x * g; p[FY] += h.y * g; p[FZ] += h.z * g;
        if p[GR] > 0.9 { let s = -o[17].0.2; let along = d(7).dot(s); p[LOW] = (p[LOW] + along * 0.5).clamp(0.20, 1.05); }
        for (n, k, sg) in [(5usize, EL, LEFT), (8, ER, -LEFT)] { let u = (o[n + 2].1 - o[n].1).unit(); let (a, c) = (o[n + 1].1 - o[n].1, t[n + 1] - t[n]); let (a, c) = (a - u * a.dot(u), c - u * c.dot(u)); let sure = ((a.len().min(c.len()) - 0.03) / 0.08).clamp(0.0, 1.0); if sure > 0.0 { let q = u.dot(a.cross(c)).atan2(a.dot(c)); p[k] = (p[k] + q * 0.4 * sg * sure).clamp(-1.7, 1.7); } }
        for i in [FX, FY, FZ] { p[i] = p[i].clamp(-1.6, 2.6); }
    }
    (best.0, best.1)
}
impl Body { pub fn fitted(&mut self, kind: u32, p: Pose, z: &Size, j: &Joints) { self.guard = kind == 1; self.shaft = if self.guard { 0.80 } else { SHAFT }; self.free = kind == 2; self.bare = self.free; self.quick = 1.0; self.pose = p; self.grow(j); for _ in 0..3 { self.solve(z, j); } } }
