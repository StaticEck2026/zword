//! Over the boards on foot: hands on the top, one leg across, for a moment astride, the other leg after it, down on the far side.
//! Everything is told in metres from the boards (u outwards from the ice, w along them, z up), so hands and skates really stand
//! on something while the body turns above them.
use super::*;
use crate::rink::WIDE;
/// up to here he comes from the ice; then he turns to his place and sits down
pub const OVER: u16 = 44;
pub const IN: u16 = 72;
/// getting up from the bench and stepping to the boards; from here on he climbs
pub const UP: u16 = 20;
pub const OUT: u16 = 64;
const M: usize = 25;
//   tick    u    turn   hips  lean  chest | left skate  u  w  z  pitch | right skate           | left hand u w z  | right hand       | blade from it     | look
const INTO: [[f32; M]; 8] = [
    [0.0, -0.60, 0.0, 0.64, 0.30, 0.62, -0.62, 0.22, 0.00, 0.0, -0.60, -0.24, 0.00, 0.0, -0.22, 0.32, 1.05, -0.25, -0.32, 1.05, -0.15, -1.35, -0.45, 0.0, 0.0],
    [8.0, -0.48, 6.0, 0.60, 0.42, 0.74, -0.54, 0.20, 0.00, 0.1, -0.60, -0.22, 0.03, 0.4, 0.05, 0.32, 1.10, 0.05, -0.28, 1.14, 0.00, -1.45, 0.05, 0.0, 0.0],
    [16.0, -0.34, 32.0, 0.94, 0.32, 0.55, -0.46, 0.10, 0.10, 0.8, -0.28, -0.44, 0.66, 0.5, 0.05, 0.34, 1.10, 0.05, -0.12, 1.14, 0.00, -1.45, 0.08, 0.1, 0.0],
    [24.0, -0.04, 78.0, 1.26, 0.14, 0.38, -0.34, -0.02, 0.62, 0.5, 0.30, -0.18, 1.02, 0.3, 0.02, 0.42, 1.10, 0.12, 0.30, 1.16, 0.30, -1.38, 0.10, 0.3, 0.0],
    [30.0, 0.10, 100.0, 1.22, 0.12, 0.34, -0.32, 0.08, 0.62, 0.3, 0.44, 0.02, 0.44, 0.1, 0.02, 0.36, 1.10, 0.20, 0.36, 1.20, 0.60, -1.28, 0.05, 0.5, 0.0],
    [37.0, 0.28, 138.0, 1.12, 0.26, 0.44, 0.04, 0.32, 1.22, 0.3, 0.50, -0.02, 0.24, 0.0, 0.05, -0.24, 1.10, 0.34, 0.50, 1.24, 0.90, 1.05, 0.00, 0.3, 0.0],
    [44.0, 0.48, 170.0, 0.84, 0.34, 0.52, 0.48, -0.16, 0.36, 0.2, 0.56, 0.18, 0.20, 0.0, 0.08, -0.30, 1.10, 0.28, 0.42, 1.12, 0.20, 1.20, -0.55, 0.1, 0.0],
    [54.0, 0.80, 180.0, 0.84, 0.44, 0.66, 0.74, -0.22, 0.20, 0.0, 0.80, 0.20, 0.20, 0.0, 0.40, -0.36, 1.05, 0.50, 0.34, 1.05, -0.10, 0.30, -0.70, 0.0, 0.0]];
const ONTO: [[f32; M]; 8] = [
    [0.0, 1.34, 180.0, 0.78, 0.30, 0.50, 0.88, -0.24, 0.20, 0.0, 0.92, 0.24, 0.20, 0.0, 0.90, -0.26, 0.90, 0.78, 0.12, 1.20, -0.10, 0.06, -0.98, 0.0, 0.0],
    [12.0, 0.98, 180.0, 0.88, 0.60, 0.90, 0.74, -0.22, 0.20, 0.0, 0.84, 0.20, 0.20, 0.0, 0.48, -0.32, 1.02, 0.52, 0.32, 1.10, 0.10, 0.90, -0.60, 0.0, 0.0],
    [20.0, 0.58, 178.0, 0.80, 0.44, 0.76, 0.52, -0.20, 0.20, 0.1, 0.64, 0.20, 0.22, 0.5, 0.06, -0.30, 1.10, 0.06, 0.28, 1.14, 0.00, 1.45, 0.05, 0.0, 0.0],
    [28.0, 0.38, 156.0, 1.06, 0.30, 0.55, 0.26, -0.44, 0.86, 0.5, 0.46, 0.08, 0.30, 0.8, 0.06, -0.28, 1.10, 0.06, 0.24, 1.14, 0.00, 1.45, 0.08, -0.1, 0.0],
    [35.0, 0.08, 108.0, 1.28, 0.14, 0.36, -0.28, -0.20, 1.00, 0.3, 0.42, 0.06, 0.66, 0.5, 0.02, 0.24, 1.10, 0.10, 0.34, 1.16, 0.00, 1.40, 0.10, -0.3, 0.0],
    [42.0, -0.08, 128.0, 1.20, 0.20, 0.40, -0.42, -0.04, 0.48, 0.1, 0.08, 0.34, 1.22, 0.3, 0.04, -0.22, 1.10, -0.12, 0.56, 1.28, -0.60, 1.25, 0.00, 0.0, 0.0],
    [49.0, -0.36, 166.0, 0.86, 0.36, 0.55, -0.50, -0.16, 0.10, 0.0, -0.34, 0.22, 0.42, 0.3, 0.04, -0.26, 1.10, -0.42, 0.42, 1.14, -1.00, 0.80, -0.45, 0.0, 0.0],
    [56.0, -0.62, 178.0, 0.56, 0.48, 0.84, -0.70, -0.22, 0.00, 0.0, -0.60, 0.22, 0.00, 0.0, -0.42, -0.42, 1.02, -0.92, 0.30, 0.94, -1.10, -0.30, -0.90, 0.0, 0.0]];
/// smoothly through all the points
fn at(k: &[[f32; M]], t: f32) -> [f32; M] {
    let n = k.len(); if t <= k[0][0] { return k[0]; } if t >= k[n - 1][0] { return k[n - 1]; } let i = (0..n - 1).find(|i| t <= k[i + 1][0]).unwrap(); let (a, b) = (k[i], k[i + 1]); let h = b[0] - a[0]; let x = (t - a[0]) / h; let mut o = [0.0; M];
    let slope = |j: usize, c: usize| { let (p, q) = (j.saturating_sub(1), (j + 1).min(n - 1)); if j == 0 || j == n - 1 { 0.0 } else { let (d0, d1) = ((k[j][c] - k[p][c]) / (k[j][0] - k[p][0]), (k[q][c] - k[j][c]) / (k[q][0] - k[j][0])); if d0 * d1 <= 0.0 { 0.0 } else { let m = (d0 + d1) * 0.5; m.signum() * m.abs().min(3.0 * d0.abs().min(d1.abs())) } } };
    for c in 1..M { let (s, e) = (slope(i, c) * h, slope(i + 1, c) * h); let (x2, x3) = (x * x, x * x * x); o[c] = (2.0 * x3 - 3.0 * x2 + 1.0) * a[c] + (x3 - 2.0 * x2 + x) * s + (3.0 * x2 - 2.0 * x3) * b[c] + (x3 - x2) * e; } o
}
/// where he stands at this tick and how he is turned; `from` and `spot` are his places before and after
pub fn walk(m: &mut Skater, out: bool, t: f32) {
    let o = v2(0.0, if m.from.y < 0.0 { -1.0 } else { 1.0 }); let k = at(if out { &ONTO } else { &INTO }, t); let (a, z) = (m.from.y.abs() - WIDE, m.spot.y.abs() - WIDE); let first = if out { 1.34 } else { -0.60 };
    let u = if out { k[1] + (a - first) * (1.0 - ease(t / 18.0)) + (z - k[1]) * ease((t - 54.0) / 10.0) } else { k[1] + (a - first) * (1.0 - ease(t / 12.0)) + (z - k[1]) * ease((t - 50.0) / 20.0) };
    m.p = v2(m.from.x + (m.spot.x - m.from.x) * ease(if out { t / 20.0 } else { (t - 44.0) / 26.0 }), o.y * (WIDE + u)); let g = k[2].to_radians(); let f = o * g.cos() + o.left() * (g.sin() * m.card.hand()); let turn = wrap(f.angle() - m.face); m.face = wrap(m.face + turn * if t < 12.0 { 0.28 } else { 0.8 }); m.drive = m.face;
}
/// the pose that goes with it; q: skating, sit: on the bench
pub fn pose(m: &Skater, q: &Pose, sit: &Pose, out: bool, t: f32) -> Pose {
    let o = v2(0.0, if m.p.y < 0.0 { -1.0 } else { 1.0 }); let k = at(if out { &ONTO } else { &INTO }, t); let base = m.p.y.abs() - WIDE; let f = V2::turned(m.face); let l = f.left();
    let to = |u: f32, w: f32| { let d = o * (u - base) + o.left() * w; (d.dot(l), -d.dot(f)) }; let mut p = READY; let turn = |x: &mut Pose, i: usize, c: usize| { let (a, b) = to(k[c], k[c + 1]); x[i] = a; x[i + 1] = b; x[i + 2] = k[c + 2]; };
    turn(&mut p, LF, 6); turn(&mut p, RF, 10); p[LF + 3] = k[9]; p[RF + 3] = k[13]; for i in [LF, RF] { p[i + 4] = 0.0; } p[LF + 5] = 0.12; p[RF + 5] = -0.12; turn(&mut p, FX, 14); turn(&mut p, TX, 17); let (a, b) = to(k[17] + k[20], k[18] + k[21]); p[BX] = a; p[BY] = b; p[BZ] = k[19] + k[22];
    for (i, v) in [(HX, 0.0), (HY, 0.05), (HZ, k[3]), (HL, k[4]), (HR, 0.0), (HW, 0.0), (CL, k[5]), (CR, 0.0), (CW, 0.0), (NL, 0.0), (NR, 0.0), (NW, k[23]), (GR, 0.0)] { p[i] = v; }
    let mut s = *sit; lift(&mut s, 0.20); let mut p = if out { let p = between(&s, &p, ease(t / 13.0)); between(&p, q, ease((t - 53.0) / 11.0)) } else { let p = between(q, &p, ease(t / 11.0)); between(&p, &s, ease((t - 52.0) / 19.0)) };
    // behind the boards the toes stay behind them, too
    for i in [LF, RF] {
        let u = base + (l * p[i] - f * p[i + 1]).dot(o); let toe = u + 0.30 * f.dot(o).min(0.0); if u < 0.05 || toe > 0.10 { continue; }
        let push = (0.10 - toe) * ease((1.10 - p[i + 2]) / 0.25) * ease((u - 0.05) / 0.10); p[i] += push * o.dot(l); p[i + 1] -= push * o.dot(f);
    }
    p
}
/// Behind the boards the blade stays behind them, too, unless it is above them (now = as he holds it at the moment): it is turned aside along the boards.
pub fn beside(mut p: Pose, now: &Pose, place: V2, f: V2, l: V2) -> Pose {
    let (own, _) = crate::rink::wall(place); if own > -0.25 { return p; }
    // the stick is longer than the way from hand to blade in the pose may be: it goes on in the same direction
    let (x, y, z) = (p[BX] - p[TX], p[BY] - p[TY], p[BZ] - p[TZ]); let long = (x * x + y * y + z * z).sqrt().max(0.1); let grow = (crate::body::SHAFT + 0.05) / long;
    let hand = place + l * p[TX] - f * p[TY]; let flat = (l * x - f * y) * grow; let (d, inw) = crate::rink::wall(hand + flat); let miss = 0.50 + d; if miss <= 0.0 { return p; }
    let along = inw.left(); let (n, w, h) = (flat.dot(inw), flat.dot(along), flat.len()); let k = ease((1.30 - (p[TZ] + z * grow).min(now[TZ] + (now[BZ] - now[TZ]) * grow)) / 0.30); if k <= 0.0 { return p; }
    let n = (n - miss).clamp(-h, h); let side = if w - 0.25 * l.dot(along) * h < 0.0 { -1.0 } else { 1.0 }; let to = hand + (inw * n + along * ((h * h - n * n).max(0.0).sqrt() * side)) * (1.0 / grow) - place;
    p[BX] = mix(p[BX], to.dot(l), k); p[BY] = mix(p[BY], -to.dot(f), k); p
}
/// the whole pose so much higher
pub fn lift(p: &mut Pose, h: f32) { for i in [HZ, LF + 2, RF + 2, TZ, BZ, FZ] { p[i] += h; } }
