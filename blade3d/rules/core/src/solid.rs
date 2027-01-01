//! What is solid about a man: trunk, head, arms, legs and stick as thick bars, and how near anything comes to them.
//! Measured from the figures as they are dressed. In the man's own room, like the bones.
use super::*;
/// a bar whose two ends may differ; `x`: along this it is as wide as `w`, across as deep as `d`
#[derive(Clone, Copy, Debug)]
pub struct Solid { pub a: V3, pub b: V3, pub x: V3, pub w: (f32, f32), pub d: (f32, f32), /// worked out once: from a to b, that squared, the thickest it is
    u: V3, uu: f32, thick: f32 }
impl Solid {
    pub fn new(a: V3, b: V3, x: V3, w: (f32, f32), d: (f32, f32)) -> Solid { let u = b - a; Solid { a, b, x, w, d, u, uu: u.dot(u).max(1e-6), thick: w.0.max(w.1).max(d.0).max(d.1) } }
    pub fn bar(a: V3, b: V3, r: f32, s: f32) -> Solid { Solid::new(a, b, v3(1.0, 0.0, 0.0), (r, s), (r, s)) }
    /// does anything of it come as near as `r` to `q`?
    fn reaches(&self, q: V3, r: f32) -> bool { let g = q - self.a; let e = g - self.u * (g.dot(self.u) / self.uu).clamp(0.0, 1.0); let m = self.thick + r; e.dot(e) < m * m }
    /// how far outside (less than nothing: inside), and the way out
    pub fn off(&self, q: V3) -> (f32, V3) {
        let u = self.u; let t = ((q - self.a).dot(u) / self.uu).clamp(0.0, 1.0); let e = q - (self.a + u * t); let l = e.len(); let (w, d) = (mix(self.w.0, self.w.1, t), mix(self.d.0, self.d.1, t));
        if l < 1e-4 { return (-d, self.x.cross(u).unit()); } if (w - d).abs() < 1e-3 { return (l - d, e * (1.0 / l)); }
        let ex = e.dot(self.x); let r = e - self.x * ex; let k = ((ex / w).powi(2) + r.dot(r) / (d * d)).sqrt(); (l * (1.0 - 1.0 / k), (self.x * (ex / (w * w)) + r * (1.0 / (d * d))).unit())
    }
    /// how deep a ball of `r` lies in it, nothing if it does not: `off` without the way out, and quickly done with what is far
    #[inline(always)]
    fn deep(&self, q: V3, r: f32) -> f32 {
        let u = self.u; let g = q - self.a; let t = (g.dot(u) / self.uu).clamp(0.0, 1.0); let e = g - u * t; let n = e.dot(e); let m = self.thick + r; if n >= m * m { return 0.0; }
        let l = n.sqrt(); let (w, d) = (mix(self.w.0, self.w.1, t), mix(self.d.0, self.d.1, t)); if l < 1e-4 || (w - d).abs() < 1e-3 { return (r + d - l).max(0.0); }
        let ex = e.dot(self.x); let k = ((ex / w).powi(2) + (n - ex * ex).max(0.0) / (d * d)).sqrt(); (r - l * (1.0 - 1.0 / k)).max(0.0)
    }
    /// two bars: how far apart their skins are
    pub fn apart(&self, o: &Solid) -> f32 { (0..=8).map(|i| { let t = i as f32 / 8.0; self.off(o.a.mix(o.b, t)).0 - mix(o.d.0, o.d.1, t) }).chain((0..=8).map(|i| { let t = i as f32 / 8.0; o.off(self.a.mix(self.b, t)).0 - mix(self.d.0, self.d.1, t) })).fold(9.0, f32::min) }
}
/// hips to waist, waist to chest, chest to neck, head, thighs, shins
pub fn trunk(b: &[(M3, V3); 18]) -> [Solid; 4] {
    let p = |k: usize, v: V3| b[k].1 + b[k].0 * v; let low = p(0, v3(0.0, 0.0, -0.04)); let mid = p(1, v3(0.0, -0.01, 0.05)); let top = p(2, v3(0.0, -0.030, 0.02)); let neck = p(2, v3(0.0, -0.030, 0.20));
    [Solid::new(low, mid, b[0].0.0, (0.222, 0.212), (0.180, 0.178)), Solid::new(mid, top, b[1].0.0, (0.212, 0.196), (0.178, 0.175)), Solid::new(top, neck, b[2].0.0, (0.196, 0.150), (0.175, 0.145)), Solid::new(p(4, v3(0.0, -0.007, -0.02)), p(4, v3(0.0, -0.012, 0.06)), b[4].0.0, (0.140, 0.150), (0.130, 0.140))]
}
pub fn legs(b: &[(M3, V3); 18]) -> [Solid; 4] { [Solid::bar(b[11].1, b[12].1, 0.115, 0.085), Solid::bar(b[14].1, b[15].1, 0.115, 0.085), Solid::bar(b[12].1, b[13].1, 0.075, 0.060), Solid::bar(b[15].1, b[16].1, 0.075, 0.060)] }
/// upper arm (from a hand below the shoulder), forearm, glove: left, then right
pub fn arms(b: &[(M3, V3); 18]) -> [[Solid; 3]; 2] { [5usize, 8].map(|n| { let (s, e, w) = (b[n].1, b[n + 1].1, b[n + 2].1); let on = b[n + 2].0 * v3(if n == 5 { 0.66 } else { -0.66 }, -0.05, -0.75).unit(); [Solid::bar(s.mix(e, 0.60), e, 0.070, 0.078), Solid::bar(e, w, 0.078, 0.060), Solid::bar(w, w + on * 0.09, 0.060, 0.060)] }) }
pub fn shaft(b: &[(M3, V3); 18], long: f32) -> Option<Solid> { let s = b[17]; (s.0.2.len() > 0.5).then(|| Solid::bar(s.1, s.1 - s.0.2 * long, 0.014, 0.014)) }
// ---- who is near
/// a man as the others find him: where, how fast, and his trunk, legs and arms in the room of the rink
#[derive(Clone)]
pub struct There { pub p: V2, pub v: V2, pub s: [Solid; 14] }
/// something of another man in his own room; `v`: how it moves; `soft`: an arm, which gives way itself
#[derive(Clone, Copy, Debug)]
pub struct Near { pub s: Solid, pub v: V3, pub soft: bool, /// a ball round all of it, to leave out quickly what is far away
    pub mid: V3, pub far: f32 }
impl Near {
    fn new(s: Solid, v: V3, soft: bool) -> Near { Near { s, v, soft, mid: s.a.mix(s.b, 0.5), far: (s.b - s.a).len() * 0.5 + s.thick + 1e-3 } }
    pub fn within(&self, q: V3, r: f32) -> bool { let e = self.mid - q; let r = r + self.far; e.dot(e) < r * r }
}
/// only what comes as near as `r` to `q`
pub(super) fn close(near: &[Near], q: V3, r: f32) -> Vec<Near> { near.iter().filter(|n| n.within(q, r)).copied().collect() }
fn moved(s: &Solid, r: M3, o: V3) -> Solid { Solid::new(r * s.a + o, r * s.b + o, r * s.x, s.w, s.d) }
fn over(s: &Solid) -> Solid { let f = |v: V3| v3(-v.x, v.y, v.z); Solid::new(f(s.a), f(s.b), f(s.x), s.w, s.d) }
/// everybody on the ice as he was last seen
pub fn gather<'a>(men: impl Iterator<Item = (&'a Skater, &'a Body, V2, f32)>) -> Vec<Option<There>> {
    men.map(|(m, b, p, f)| { if m.outside() { return None; } let (r, o) = doll::room(p, f); let (t, l, a) = (trunk(&b.bones), legs(&b.bones), arms(&b.bones)); let s = std::array::from_fn(|k| moved(&match k { 0..=3 => t[k], 4..=7 => l[k - 4], _ => a[(k - 8) / 3][(k - 8) % 3] }, r, o)); Some(There { p, v: m.v, s }) }).collect()
}
impl Body {
    /// before `step`: who and what is within his reach
    pub fn among(&mut self, i: usize, m: &Skater, place: V2, face: f32, all: &[Option<There>]) {
        self.near.clear(); self.wall = None; if m.outside() || matches!(m.act, Act::Over | Act::Vault { .. }) { return; } let (r, o) = doll::room(place, face); let t = r.t(); let back = t * -o;
        for (k, h) in all.iter().enumerate() { let Some(h) = h else { continue; }; if k == i || (h.p - place).len() > 2.6 { continue; } let v = t * v3(h.v.x - m.v.x, m.v.y - h.v.y, 0.0); for (n, s) in h.s.iter().enumerate() { self.near.push(Near::new(moved(s, t, back), v, n >= 8)); } }
        let (d, inw) = crate::rink::wall(place); if d < 2.3 { self.wall = Some((t * v3(inw.x, -inw.y, 0.0), d)); }
    }
    pub(super) fn mirror(&mut self) { self.shock.mirror(); self.rod.mirror(); self.room.mirror(); for n in self.near.iter_mut() { n.s = over(&n.s); n.v.x = -n.v.x; n.mid.x = -n.mid.x; } if let Some((n, _)) = &mut self.wall { n.x = -n.x; } }
    /// Somebody against him: shoulders, head and hips give way, more the faster it comes, and swing back.
    pub(super) fn yields(&mut self, dt: f32) {
        let t = trunk(&self.bones); let (mut f, mut turn) = (v3(0.0, 0.0, 0.0), 0.0f32); let mid = self.bones[1].1;
        let ball = t.map(|s| Near::new(s, v3(0.0, 0.0, 0.0), false)); for n in &self.near { for (k, own) in t.iter().enumerate().skip(1) { if !n.within(ball[k].mid, ball[k].far + 0.08) { continue; } let (mut deep, mut way, mut at) = (0.0f32, f, f); for q in 0..=4 { let u = q as f32 / 4.0; let p = n.s.a.mix(n.s.b, u); let (d, w) = own.off(p); let m = mix(n.s.d.0, n.s.d.1, u) + if n.soft { 0.02 } else { 0.07 } - d; if m > deep { deep = m; way = w; at = p; } }
            if deep > 0.0 { let w = v3(way.x, way.y, 0.0); let close = -n.v.dot(way).min(0.0); let h = -w * (deep.min(0.25) * (1.0 + 0.10 * close.min(8.0)) * if n.soft { 0.4 } else { 1.0 } * if k == 3 { 0.7 } else { 1.0 }); f += h; let r = at - mid; turn += r.x * h.y - r.y * h.x; } } }
        let l = f.len(); if l > 0.30 { f = f * (0.30 / l); } let to = [f.x * 1.1, f.y * 1.1, turn.clamp(-0.10, 0.10) * 5.0]; let n = (dt * 240.0).ceil().max(1.0) as usize; let h = dt / n as f32; // hit he goes quickly, he comes back slowly and once a little beyond
        for _ in 0..n { for i in 0..3 { let w = if to[i].abs() > self.give[i].abs() { 20.0 } else { 9.0 }; self.sway[i] += (w * w * (to[i] - self.give[i]) - 1.3 * w * self.sway[i]) * h; self.give[i] += self.sway[i] * h; } }
    }
    /// what he must not reach through: himself and the others; how thick a hand is counted against each
    pub(super) fn round_him(&self) -> ([Solid; 8], usize) { let (t, l) = (trunk(&self.bones), legs(&self.bones)); ([t[0], t[1], t[2], t[3], l[0], l[1], l[2], l[3]], 8) }
}
/// how deep a ball lies in all that, and the way out: the deepest of his own, and the others', added up
pub(super) fn press(own: &[Solid], near: &[Near], wall: Option<(V3, f32)>, q: V3, r: f32, other: f32) -> (f32, V3) {
    let (mut deep, mut way) = (0.0f32, v3(0.0, 0.0, 0.0)); let mut add = |m: f32, n: V3| if m > 0.0 { way += n * m; deep += m; };
    for s in own { if s.deep(q, r) > 0.0 { let (d, n) = s.off(q); add(r - d, n); } } for s in near { if !s.within(q, r.max(other)) || { let e = s.s.a - q; e.dot(e) > 0.81 } { continue; } let (d, n) = s.s.off(q); add(if s.soft { (other - 0.02 - d) * 0.5 } else { other - d }, n); } if let Some((n, d)) = wall && q.z < 2.5 { add(r - d - n.dot(q), n); }
    (deep, way)
}
/// the same without the way out
fn lies(own: &[Solid], near: &[Near], wall: Option<(V3, f32)>, q: V3, r: f32, other: f32) -> f32 {
    let mut deep = 0.0f32; for s in own { deep += s.deep(q, r); } for s in near { if !s.within(q, r.max(other)) || { let e = s.s.a - q; e.dot(e) > 0.81 } { continue; } deep += if s.soft { s.s.deep(q, other - 0.02) * 0.5 } else { s.s.deep(q, other) }; } if let Some((n, d)) = wall && q.z < 2.5 { deep += (r - d - n.dot(q)).max(0.0); }
    deep
}
/// The elbow goes round the line from shoulder to hand to where the arm lies in nothing: as little as needed, and from where it
/// was (`was`) without going back and forth. Also how much hurry there is.
pub(super) fn round(own: &[Solid], near: &[Near], wall: Option<(V3, f32)>, a: V3, wr: V3, l: (f32, f32), pole: V3, was: V3) -> (V3, f32) {
    let u = (wr - a).unit(); let p = pole - u * pole.dot(u); if p.len() < 1e-3 { return (pole, 0.0); } let p = p.unit(); let c = u.cross(p); let o = was - u * was.dot(u); let from = if o.len() < 0.004 { 0.0 } else { o.dot(c).atan2(o.dot(p)) };
    // elbow and forearm go round on circles: whatever lies beyond the ball that holds them all is of no matter
    let (e, w, _) = limb(a, wr, l.0, l.1, p); let axis = (w - a).unit(); let foot = a + axis * (e - a).dot(axis); let all = [a.mix(e, 0.62), e, e.mix(w, 0.35), e.mix(w, 0.7)].iter().map(|q| (*q - foot).len()).fold(0.0, f32::max) + 0.085;
    let near: Vec<Near> = near.iter().filter(|n| n.within(foot, all) && n.s.reaches(foot, all)).copied().collect(); let own: Vec<Solid> = own.iter().filter(|s| s.reaches(foot, all)).copied().collect(); let (own, near) = (&own[..], &near[..]); let (knee, high, axis_) = { let d = wr - a; let n = d.len().clamp((l.0 - l.1).abs() + 0.02, (l.0 + l.1) * 0.998); let u = d.unit(); let x = (l.0 * l.0 - l.1 * l.1 + n * n) / (2.0 * n); (a + u * x, (l.0 * l.0 - x * x).max(0.0).sqrt(), u) }; // as in `limb`, once for the whole search
    let bad = |t: f32, most: f32| { let way = p * t.cos() + c * t.sin(); let e = knee + (way - axis_ * way.dot(axis_)).unit() * high; let mut s = 0.0; for (q, r) in [(a.mix(e, 0.62), 0.072), (e, 0.084), (e.mix(w, 0.35), 0.076), (e.mix(w, 0.7), 0.068)] { s += lies(own, near, wall, q, r, r * 0.8).powi(2) + 2.0 * (0.065 - q.z).max(0.0).powi(2); if s > most { break; } } s };
    let here = bad(from, 9e9); if here < 1e-6 && bad(0.0, 9e9) < 1e-6 { return (p, 0.0); } let cost = |t: f32, most: f32| { let turn = t * t * 0.03 + wrap(t - from).powi(2) * 0.03; if turn >= most { turn } else { bad(t, (most - turn) * (1.001 / 300.0) + 1e-7) * 300.0 + turn } }; let mut best = (cost(0.0, 9e9), 0.0f32); for k in 1..=14 { for s in [-1.0, 1.0] { let t = s * k as f32 * 0.22; let v = cost(t, best.0); if v < best.0 { best = (v, t); } } } let mut h = 0.11; for _ in 0..4 { for s in [-1.0, 1.0] { let t = best.1 + s * h; let v = cost(t, best.0); if v < best.0 { best = (v, t); } } h *= 0.5; }
    (p * best.1.cos() + c * best.1.sin(), (here.sqrt() / 0.04).min(1.0))
}
/// a free hand is pushed out of what it lies in, with its glove
pub(super) fn hand_out(own: &[Solid], near: &[Near], wall: Option<(V3, f32)>, a: V3, wr: V3) -> V3 { let near = &close(near, a, 1.0 + (wr - a).len())[..]; let mut w = wr; for _ in 0..6 { let on = (w - a).unit() * 0.085; let (d, n) = press(own, near, wall, w, 0.064, 0.05); let (e, m) = press(own, near, wall, w + on, 0.062, 0.03); if d + e < 0.002 { break; } let g = n + m * 0.9; w += g * (0.10f32.min(g.len()) / g.len().max(1e-5)); w.z = w.z.max(0.055f32.min(wr.z)); } w }
/// An arm that is nearly straight cannot go round him: then the hand has to come further out in front. How far, for a hand at `w`.
pub(super) fn across(own: &[Solid], front: V3, a: V3, w: V3, l: (f32, f32)) -> (f32, V3) {
    let d = w - a; let n = d.len().clamp(0.05, l.0 + l.1); let x = (l.0 * l.0 - l.1 * l.1 + n * n) / (2.0 * n); let bulge = (l.0 * l.0 - x * x).max(0.0).sqrt(); let (mut deep, mut way) = (0.0f32, v3(0.0, 0.0, 0.0));
    for u in [0.45, 0.62, 0.80] { let h = 0.75 * bulge * (1.0f32).min((1.0 - u) * 2.2); for s in own { let q = a + d * u; let (o, _) = s.off(q); let m = 0.066 - o - h; if m > 0.0 { let (_, n) = s.off(q + front * 0.07); let m = m * (1.0f32).min(0.4 + (n.dot(front) + 0.6).max(0.0)); if m / u > deep { deep = m / u; way = (n + front * 0.35).unit() * deep; } } } }
    (deep, way)
}

// ---- what is still left
/// the numbers of a pose he can give way with: how much at a time, how far at most, what it costs him
const WAYS: [(usize, f32, f32, f32); 10] = [(CW, 0.050, 0.55, 0.0040), (CR, 0.045, 0.40, 0.0050), (CL, 0.045, 0.35, 0.0050), (TX, 0.030, 0.30, 0.0060), (TY, 0.030, 0.30, 0.0060), (TZ, 0.030, 0.25, 0.0060), (GR, 0.080, 1.0, 0.0008), (FX, 0.030, 0.30, 0.0060), (FY, 0.030, 0.30, 0.0060), (FZ, 0.030, 0.30, 0.0060)];
/// what he gives way by just now, which ways are tried next, whether there is need
#[derive(Clone, Default)]
pub struct Room { by: [f32; 10], turn: usize, last: Option<(usize, f32)>, need: bool }
impl Room { pub(super) fn mirror(&mut self) { for k in [0, 1, 3, 7] { self.by[k] = -self.by[k]; } if let Some((k, s)) = &mut self.last && matches!(*k, 0 | 1 | 3 | 7) { *s = -*s; } } }
impl Body {
    /// how deep arms, gloves and stick lie in himself and in others, squared and added up
    pub fn tangled(&self) -> f32 {
        let (t, l, a) = (trunk(&self.bones), legs(&self.bones), arms(&self.bones)); let mut s = 0.0f32; let mut add = |d: f32, free: f32| { let d = (d - free).max(0.0); s += d * d; };
        for (k, arm) in a.iter().enumerate() { for (n, p) in arm.iter().enumerate() { for u in [0.15, 0.5, 0.9] { let (q, r) = (p.a.mix(p.b, u), mix(p.d.0, p.d.1, u)); for o in &t { add(o.deep(q, r), 0.020); } for o in &l { add(o.deep(q, r), 0.045); } for o in &self.near { if o.within(q, r) { add(o.s.deep(q, r), 0.030); } } if k == 0 { for (m, o) in a[1].iter().enumerate() { if !(n > 0 && m > 0 && (n == 2 || m == 2)) { add(o.deep(q, r), 0.02); } } } } } }
        if let Some(p) = shaft(&self.bones, self.shaft - 0.03) { for k in 0..9 { let q = p.a.mix(p.b, k as f32 / 8.0); for o in t.iter().chain(&l) { add(o.deep(q, 0.014), 0.008); } for o in &self.near { if !o.soft && o.within(q, 0.014) { add(o.s.deep(q, 0.014), 0.010); } } } } s
    }
    /// The bones for this pose. Where an arm or the stick would still lie in something the shoulders turn, the hands move, or the lower
    /// hand lets go of the stick, a little in every moment, until it is free; afterwards all of it goes back by itself.
    pub(super) fn settle(&mut self, z: &Size, j: &Joints) {
        let mut room = std::mem::take(&mut self.room); if !room.need { self.grow(j); self.solve(z, j); room.need = reel::on() && !self.guard && !matches!(self.act, Act::Over | Act::Vault { .. } | Act::Shot | Act::Pass | Act::Wind) && self.seat < 0.01 && !self.free && self.tangled() > 9e-4; self.room = room; return; }
        let told = self.pose; let first = (self.bones, self.knee, self.elbow, self.out, self.stick, self.short, self.miss); let cost = |by: &[f32; 10]| (0..10).map(|k| by[k] * by[k] * WAYS[k].3).sum::<f32>();
        let run = |b: &mut Body, by: &[f32; 10]| { (b.bones, b.knee, b.elbow, b.out, b.stick, b.short, b.miss) = first; b.pose = told; for k in 0..10 { b.pose[WAYS[k].0] += by[k]; } b.pose[GR] = b.pose[GR].clamp(0.0, 1.0); b.grow(j); b.solve(z, j); let far = [6usize, 7, 9, 10].iter().map(|k| (b.bones[*k].1 - first.0[*k].1).len()).fold(0.0, f32::max) - 0.21; let tip = |q: &[(M3, V3); 18]| q[17].1 - q[17].0.2 * 1.2; let swung = (tip(&b.bones) - tip(&first.0)).len() - 0.25; b.tangled() + 0.5 * far.max(0.0).powi(2) + 0.2 * swung.max(0.0).powi(2) };
        for v in room.by.iter_mut() { *v *= 0.985; } let mut best = (run(self, &room.by), room.by); let deep = best.0; best.0 += cost(&best.1); let mut now = true;
        if deep > 2.5e-4 && !matches!(self.act, Act::Over | Act::Vault { .. } | Act::Shot | Act::Pass | Act::Wind) { let big = if deep > 0.004 { 1.5 } else { 1.0 }; let mut tries = vec![]; tries.extend(room.last.take()); for _ in 0..3 { room.turn = (room.turn + 3) % 10; tries.push((room.turn, 1.0)); tries.push((room.turn, -1.0)); }
            for (k, e) in tries { let mut by = room.by; let old = by[k]; let (_, d, most, _) = WAYS[k]; by[k] = if WAYS[k].0 == GR { (old - e * d * big).clamp(-1.0, 0.0) } else { (old + e * d * big).clamp(-most, most) }; if by[k] == old { continue; } let v = run(self, &by) + cost(&by); now = false; if v < best.0 - 1e-6 { best = (v, by); room.last = Some((k, e)); } } }
        else { for v in room.by.iter_mut() { *v *= 0.93; } if room.by.iter().all(|v| v.abs() < 0.004) { room.by = [0.0; 10]; room.need = false; } best.1 = room.by; now = false; }
        if !now { run(self, &best.1); } room.by = best.1; self.room = room;
    }
}
