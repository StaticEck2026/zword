//! Over the boards on foot, and on the bench behind them. How it looks is recorded (reel.rs); where he is at every tick, the game says: `walk`.
//! The recording is laid against the real boards (u outwards from the ice, w along them), so that hands and skates come over them where they stand.
use super::*;
use crate::rink::{BOARDS, WIDE};
/// up to here he comes from the ice; then he turns to his place and sits down
pub const OVER: u16 = 44;
pub const IN: u16 = 72;
/// getting up from the bench and stepping to the boards; from here on he climbs
pub const UP: u16 = 20;
pub const OUT: u16 = 64;
const M: usize = 3;
// tick, how far out from the boards, how he is turned
const INTO: [[f32; M]; 8] = [[0.0, -0.60, 0.0], [8.0, -0.48, 6.0], [16.0, -0.34, 32.0], [24.0, -0.04, 78.0], [30.0, 0.10, 100.0], [37.0, 0.28, 138.0], [44.0, 0.48, 170.0], [54.0, 0.80, 180.0]];
const ONTO: [[f32; M]; 8] = [[0.0, 1.34, 180.0], [12.0, 0.98, 180.0], [20.0, 0.58, 178.0], [28.0, 0.38, 156.0], [35.0, 0.08, 108.0], [42.0, -0.08, 128.0], [49.0, -0.36, 166.0], [56.0, -0.62, 178.0]];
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
/// On the bench or in the penalty box: each sits in his own way; up with both arms when they score (`breath`), at the boards with a fist for
/// whoever comes past (`push`)
pub fn seated(m: &Skater, time: f32) -> Pose {
    let w = (time * (0.35 + 0.06 * m.kind as f32) + m.kind as f32 * 1.7).sin() * 0.5 + 0.5; let mut sit = match m.kind % 3 { 0 => between(&reel::frame("SIT_POSE", 0.0), &reel::frame("BN_TALKL", 0.0), 0.5 * w), 1 => reel::frame("BN_TALKL", 42.0 * w), _ => reel::frame("BN_LKSCB", 128.0 * w) };
    // his stick stands on the floor before him, it does not lie across the others
    for (i, v) in [(HX, 0.0), (HW, sit[HW] * 0.4), (NW, m.turning), (NR, 0.0), (BX, 0.52), (BY, -0.84), (BZ, 0.02)] { sit[i] = v; } if !reel::on() { sit[HZ] = 0.57; }
    let hop = (time * (6.0 + 0.4 * m.kind as f32) + m.kind as f32).sin(); let mut up = reel::frame("CELEBR13", 30.0 + 14.0 * (0.5 + 0.5 * hop)); for i in [HY, LF + 1, RF + 1, TY, BY, FY] { up[i] -= 0.20; } up[NW] = m.turning; let both = between(&sit, &up, m.breath); if m.push < 0.01 { return both; }
    let mut out = reel::frame("BENC_ICE", 15.0); for i in [HY, LF + 1, RF + 1, TY, BY] { out[i] -= 0.58; } for (i, v) in [(NW, m.turning), (GR, 0.0), (FX, 0.22), (FY, -1.32), (FZ, 1.34), (BX, -0.52), (BY, -0.60), (BZ, 2.4)] { out[i] = v; } between(&both, &out, m.push.min(1.0))
}
/// over the boards; q: skating, sit: on the bench
pub fn vault(m: &Skater, q: &Pose, sit: &Pose, out: bool, t: f32) -> Pose {
    let o = v2(0.0, if m.p.y < 0.0 { -1.0 } else { 1.0 }); let base = m.p.y.abs() - WIDE; let f = V2::turned(m.face); let l = f.left(); let (n, map): (&str, &[(f32, f32)]) = if out { ("BENC_ICE", &[(0.0, 4.0), (20.0, 22.0), (44.0, 36.0), (58.0, 42.0), (64.0, 46.0)]) } else { ("ICE_BENC", &[(0.0, 2.0), (11.0, 7.0), (27.0, 26.0), (46.0, 36.0), (72.0, 66.0)]) };
    let fr = reel::when(map, t); let mut p = reel::frame(n, fr); let w = reel::way(n, fr); let ahead = if out { o * -1.0 } else { o }; let u = if out { w[1] + 0.78 } else { -(w[1] + 0.70) };
    // behind the boards the floor is higher
    if out { lift(&mut p, 0.20 * (1.0 - ease((fr - 33.0) / 6.0))); } else { lift(&mut p, 0.07 * ease((fr - 30.0) / 10.0) + 0.16 * ease((fr - 18.0) / 8.0) * (1.0 - ease((fr - 31.0) / 7.0))); }
    // as he is turned and where he stands in the recording, seen from where the game has him
    let g = ease(t / 14.0) * (1.0 - ease((t - if out { 48.0 } else { 52.0 }) / if out { 15.0 } else { 18.0 })); let look = ahead * w[2].cos() + ahead.left() * w[2].sin(); reel::turn(&mut p, look.dot(l).atan2(look.dot(f)) * g); let d = (o * (u - base) + ahead.left() * w[0]) * g; for i in [HX, LF, RF, TX, BX, FX] { p[i] += d.dot(l); p[i + 1] -= d.dot(f); }
    let mut s = *sit; lift(&mut s, 0.20); let mut p = if out { between(&between(&s, &p, ease(t / 13.0)), q, ease((t - 53.0) / 11.0)) } else { between(&between(q, &p, ease(t / 10.0)), &s, ease((t - 54.0) / 17.0)) };
    for i in [LF, RF] {
        // no skate goes through the boards: it is lifted over them, and behind them the toes stay behind them
        let u = base + (l * p[i] - f * p[i + 1]).dot(o); let near = 1.0 - ease((u.abs() - 0.14) / 0.18); let over = (BOARDS + 0.10) * near; let high = p[i + 2].max(over); p[i + 2] = mix(p[i + 2], high, ease((p[i + 2] - 0.30) / 0.40));
        let toe = u + 0.30 * f.dot(o).min(0.0); if u < 0.05 || toe > 0.10 { continue; } let push = (0.10 - toe) * ease((1.10 - p[i + 2]) / 0.25) * ease((u - 0.05) / 0.10); p[i] += push * o.dot(l); p[i + 1] -= push * o.dot(f);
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
