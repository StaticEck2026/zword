//! What of the rink itself moves: netting, goals, panes, and how worn the ice is.
use crate::*;
use rink_core::{cage::Cage, cloth::*, wear};
/// the netting of one goal: the corners of the picture, and which point of the cloth each of them is
pub struct Net { cloth: Cloth, of: Vec<u32>, tris: Vec<[u32; 3]>, was: (V2, f32) }
impl Net {
    fn corners(&self) -> PackedVector3Array { self.of.iter().map(|k| vec(self.cloth.p[*k as usize])).collect() }
    /// how the threads lie, for the light
    pub fn bulge(&self) -> f32 { self.cloth.bulge() }
}
fn list(a: &[Variant]) -> VarArray { a.iter().cloned().collect() }
fn plan(v: Vector3) -> V2 { v2(v.x, v.z) }
#[godot_api(secondary)]
impl Rules {
    /// the netting of a goal (0 the left one) from the triangles of the model: [places, pattern, triangles], four times as fine
    #[func] fn net_make(&mut self, k: i64, p: PackedVector3Array, uv: PackedVector2Array, t: PackedInt32Array) -> VarArray {
        let mut q: Vec<V3> = p.as_slice().iter().map(|v| v3(v.x, v.y, v.z)).collect(); let mut u: Vec<V2> = uv.as_slice().iter().map(|v| v2(v.x, v.y)).collect(); let tris: Vec<[u32; 3]> = t.as_slice().chunks(3).map(|t| [t[0] as u32, t[1] as u32, t[2] as u32]).collect();
        let tris = finer(&mut q, &mut u, &tris); let (w, of) = joined(&q); let inner: Vec<[u32; 3]> = tris.iter().map(|t| t.map(|k| of[k as usize])).filter(|t| t[0] != t[1] && t[1] != t[2] && t[0] != t[2]).collect();
        let n = Net { cloth: Cloth::new(w, &inner), of, tris, was: (v2(0.0, 0.0), 0.0) }; let o = list(&[n.corners().to_variant(), u.iter().map(|v| Vector2::new(v.x, v.y)).collect::<PackedVector2Array>().to_variant(), n.tris.iter().flatten().map(|k| *k as i32).collect::<PackedInt32Array>().to_variant()]);
        let k = k as usize; while self.nets.len() <= k { self.nets.push(None); } self.nets[k] = Some(n); o
    }
    /// it hangs on for `dt`; its places when it has moved, nothing otherwise
    #[func] fn net_step(&mut self, k: i64, dt: f64) -> PackedVector3Array {
        let k = k as usize; let s = if k == 1 { 1.0 } else { -1.0 }; let Some(Some(n)) = self.nets.get_mut(k) else { return PackedVector3Array::new() }; let c: &Cage = &self.g.cage[k];
        // the iron was jerked: the threads stay behind
        let (dv, dw) = (c.v - n.was.0, c.w - n.was.1); if dv.len() > 0.05 || dw.abs() > 0.05 { let (sn, cs) = c.a.sin_cos(); let q = v2(dv.x * cs + dv.y * sn, dv.y * cs - dv.x * sn); n.cloth.knock(v3(q.x, 0.0, q.y + dw * 0.4 * s) * 0.6); } n.was = (c.v, c.w);
        let p = self.g.puck.p; let own = c.own(s, v2(p.x, p.z)); let near = (own.x * s > rink::GOAL - 0.6 && own.x * s < rink::GOAL + 2.0 && own.y.abs() < 1.6 && p.y < 1.7).then(|| (v3(own.x, p.y + rink_core::puck::HALF, own.y), self.g.puck.netted != 0));
        if n.cloth.step(dt as f32, near) { n.corners() } else { PackedVector3Array::new() }
    }
    /// a shot against the iron, or somebody leans on it
    #[func] fn net_knock(&mut self, k: i64, v: Vector3) { if let Some(Some(n)) = self.nets.get_mut(k as usize) { n.cloth.knock(v3(v.x, v.y, v.z)); } }
    #[func] fn net_bulge(&self, k: i64) -> f64 { self.nets.get(k as usize).and_then(|n| n.as_ref()).map_or(0.0, |n| n.bulge() as f64) }
    /// where a goal is now, from where it belongs
    #[func] fn goal_at(&self, k: i64) -> Transform3D { let s = if k == 1 { 1.0 } else { -1.0 }; let c = &self.g.cage[k as usize]; let b = Basis::from_axis_angle(Vector3::UP, -c.a); let m = Cage::mid(s); let at = Vector3::new(m.x + c.p.x, 0.0, m.y + c.p.y); Transform3D::new(b, at - b * Vector3::new(m.x, 0.0, m.y)) }
    #[func] fn goal_off(&self, k: i64) -> bool { self.g.cage[k as usize].off }
    /// for pictures and tests
    #[func] fn push_goal(&mut self, k: i64, v: Vector2, w: f64) { let c = &mut self.g.cage[k as usize]; c.off = true; c.t = 0; c.v = v2(v.x, v.y); c.w = w as f32; }
    #[func] fn hands_on(&self) -> bool { self.g.hands_on }
    /// how worn the ice is, a byte for every half metre, and how wide and long that picture is
    #[func] fn wear_map(&self) -> PackedByteArray { let b = self.g.wear.base; self.g.wear.w.iter().map(|w| ((w + b).clamp(0.0, 1.0) * 255.0) as u8).collect() }
    #[func] fn wear_size(&self) -> Vector2i { Vector2i::new(wear::ACROSS as i32, wear::DOWN as i32) }
    #[func] fn worn(&self) -> f64 { (self.g.wear.mean() + self.g.wear.base).min(1.0) as f64 }
    #[func] fn wear_all(&mut self, w: f64) { self.g.wear.w.fill(w as f32); }
    /// how hard he leans on his edges in a bend, 0 straight on to 1; which way, more than nought to his right
    #[func] fn carve(&self, i: i64) -> f64 { let m = self.g.man(i as usize); if !m.standing() || m.role == 0 || m.outside() { return 0.0; } ((m.turning * m.v.len()).abs() / 22.0).min(1.0) as f64 }
    #[func] fn bent(&self, i: i64) -> f64 { self.g.man(i as usize).turning as f64 }
    /// from the debug mode, 1 is usual: how fast the ice wears, how worn it is to begin with, how soon a goal comes off, how hard checks are, how easily an edge is lost, a stick breaks, how soft the sticks are, how far bodies give way
    #[func] fn nature(&mut self, rate: f64, base: f64, pegs: f64, weight: f64, slips: f64, brittle: f64, soft: f64, give: f64) { let g = &mut self.g; g.wear.rate = rate as f32; g.wear.base = base as f32; g.pegs = pegs as f32; g.weight = weight as f32; g.slips = slips as f32; g.brittle = brittle as f32; self.supple = (soft as f32, give as f32); }
    /// the panes of the glass, each divided so finely that it can bend: for both surfaces [places, normals, where in its pane, triangles]
    #[func] fn panes(&self, gp: PackedVector3Array, gn: PackedVector3Array, gt: PackedInt32Array, ep: PackedVector3Array, en: PackedVector3Array, et: PackedInt32Array) -> VarArray {
        let (gp, gt) = (gp.as_slice(), gt.as_slice()); // what hangs together is one pane
        let of = islands(gp, gt); let mut panes: std::collections::BTreeMap<u32, (Vector3, Vector3, f32, f32)> = Default::default(); let mut pts: std::collections::BTreeMap<u32, Vec<Vector3>> = Default::default(); for (k, v) in gp.iter().enumerate() { pts.entry(of[k]).or_default().push(*v); }
        for (k, v) in &pts { let (mut a, mut b, mut far) = (v[0], v[0], -1.0); for p in v { for q in v { let d = (plan(*p) - plan(*q)).len(); if d > far { far = d; a = *p; b = *q; } } } let low = v.iter().map(|p| p.y).fold(99.0, f32::min); let top = v.iter().map(|p| p.y).fold(-99.0, f32::max); // from its left end to its right one, seen from the ice
            let m = plan(a).mix(plan(b), 0.5); let inw = rink::wall(m).1; let d = plan(b) - plan(a); if d.dot(v2(inw.y, -inw.x)) < 0.0 { std::mem::swap(&mut a, &mut b); } panes.insert(*k, (a, b, low, top)); }
        let all: Vec<_> = panes.values().copied().collect(); let pane_of = |c: V2, h: f32| { let d = |q: &(Vector3, Vector3, f32, f32)| (plan(q.0).mix(plan(q.1), 0.5) - c).len() + (h - h.clamp(q.2, q.3)).abs(); *all.iter().min_by(|a, b| d(a).total_cmp(&d(b))).unwrap() };
        let make = |p: &[Vector3], n: &[Vector3], t: &[i32], fine: usize| { let of = islands(p, t); let mut mid: std::collections::BTreeMap<u32, (Vector3, f32)> = Default::default(); for (k, v) in p.iter().enumerate() { let e = mid.entry(of[k]).or_insert((Vector3::ZERO, 0.0)); e.0 += *v; e.1 += 1.0; }
            let (mut op, mut on, mut ou, mut ot) = (PackedVector3Array::new(), PackedVector3Array::new(), PackedVector2Array::new(), PackedInt32Array::new()); let mut k = 0;
            while k < t.len() { let q = &t[k..]; let quad = q.len() >= 6 && q[0] == q[3] && q[1] == q[5]; let c = mid[&of[q[0] as usize]]; let c = c.0 / c.1; let pane = pane_of(plan(c), c.y); let d = plan(pane.1) - plan(pane.0); let l2 = d.dot(d).max(1e-6);
                let mut put = |v: Vector3, m: Vector3| { op.push(v); on.push(m); ou.push(Vector2::new(((plan(v) - plan(pane.0)).dot(d) / l2).clamp(0.0, 1.0), ((v.y - pane.2) / (pane.3 - pane.2)).clamp(0.0, 1.0))); op.len() as i32 - 1 };
                if quad { let g = |i: usize| (p[q[i] as usize], n[q[i] as usize]); let (a, c, d, b) = (g(0), g(1), g(2), g(4)); // round it: a b c d
                    let cells = |p: Vector3, q: Vector3| { let w = q - p; let flat = plan(w).len(); if flat > 0.5 { 4 } else if w.y.abs() > 0.5 { fine } else { 1 } }; let (nx, ny) = (cells(a.0, b.0), cells(a.0, d.0)); let first = { let mut first = -1; for j in 0..=ny { for i in 0..=nx { let (x, y) = (i as f32 / nx as f32, j as f32 / ny as f32); let m = |a: Vector3, b: Vector3, c: Vector3, d: Vector3| a.lerp(b, x).lerp(d.lerp(c, x), y); let id = put(m(a.0, b.0, c.0, d.0), m(a.1, b.1, c.1, d.1).normalized()); if first < 0 { first = id; } } } first };
                    let w = nx as i32 + 1; for j in 0..ny as i32 { for i in 0..nx as i32 { let o = first + j * w + i; for v in [o, o + w + 1, o + w, o, o + 1, o + w + 1] { ot.push(v); } } } k += 6; }
                else { for i in 0..3 { let id = put(p[q[i] as usize], n[q[i] as usize]); ot.push(id); } k += 3; } }
            list(&[op.to_variant(), on.to_variant(), ou.to_variant(), ot.to_variant()]) };
        list(&[make(gp, gn.as_slice(), gt, 4).to_variant(), make(ep.as_slice(), en.as_slice(), et.as_slice(), 4).to_variant(), (all.len() as i64).to_variant()])
    }
}
/// for every corner the number of the piece it belongs to
fn islands(p: &[Vector3], t: &[i32]) -> Vec<u32> {
    let pts: Vec<V3> = p.iter().map(|v| v3(v.x, v.y, v.z)).collect(); let (w, of) = joined(&pts); let mut up: Vec<u32> = (0..w.len() as u32).collect(); fn root(up: &mut [u32], mut k: u32) -> u32 { while up[k as usize] != k { up[k as usize] = up[up[k as usize] as usize]; k = up[k as usize]; } k }
    for q in t.chunks(3) { let a = root(&mut up, of[q[0] as usize]); for k in 1..3 { let b = root(&mut up, of[q[k] as usize]); up[b as usize] = a; } } of.iter().map(|k| root(&mut up, *k)).collect()
}
