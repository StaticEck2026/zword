//! What the game itself says about a move: where the blade meets the puck, where a hand takes hold, where a fist lands. How the rest of
//! him goes with it is recorded (reel.rs). `whole` turns and lifts the body as one piece.
use super::*;
use crate::{fight::Blow, party::*};
type Spot = [f32; 3];
/// from place to place, resting a little at each
fn path(t: f32, k: &[(f32, Spot)]) -> Spot { if t <= k[0].0 { return k[0].1; } for w in k.windows(2) { if t <= w[1].0 { let u = ease((t - w[0].0) / (w[1].0 - w[0].0)); return std::array::from_fn(|i| mix(w[0].1[i], w[1].1[i], u)); } } k[k.len() - 1].1 }
/// q with hands and blade where this needs them; the left hand away from the stick when it has something else to do
pub fn hold(m: &Skater, q: &Pose, t: f32) -> Pose {
    let mut p = *q; let blade = |p: &mut Pose, s: Spot| p[BX..BX + 3].copy_from_slice(&s); let left = |p: &mut Pose, s: Spot| { p[FX..FX + 3].copy_from_slice(&s); p[GR] = 0.0; }; let right = |p: &mut Pose, s: Spot| p[TX..TX + 3].copy_from_slice(&s);
    let seen = |v: V2| { let f = V2::turned(m.face); (v.dot(f.left()), -v.dot(f)) };
    match m.act {
        Act::Wind => blade(&mut p, [0.46, -1.02, 0.0]),
        Act::Shot => blade(&mut p, if m.hand { [-0.36, -1.20, 0.0] } else { [0.32, -1.25, 0.0] }),
        Act::Pass => { let e = if m.hand { -1.0 } else { 1.0 }; blade(&mut p, path(t, &[(0.0, [0.36 * e, -1.25, 0.0]), (5.0, [0.02, -1.68, 0.06]), (10.0, [-0.30 * e, -1.66, 0.22])])) }
        Act::Flip => blade(&mut p, path(t, &[(0.0, [0.26, -1.30, 0.0]), (5.0, [0.12, -1.62, 0.10])])),
        Act::Saucer => blade(&mut p, path(t, &[(0.0, [0.40, -1.18, 0.0]), (5.0, [0.10, -1.64, 0.10]), (11.0, [-0.22, -1.62, 0.52])])),
        Act::Poke => blade(&mut p, [0.02, -2.05, 0.0]),
        Act::Hook => { let w = (t * 0.55).sin(); blade(&mut p, [0.10 - 0.15 * w, -1.60 + 0.10 * w, 0.72]) }
        Act::Grab => left(&mut p, [0.24, -0.94, 1.16]),
        Act::Tug { stick } => { let w = (t * 0.35).sin(); if stick { blade(&mut p, [0.16, -1.46 + 0.10 * w, 0.95]) } else { left(&mut p, [0.20, -0.76 + 0.10 * w, 1.20]) } }
        Act::Scrum if m.kind & 2 == 0 => blade(&mut p, [0.30 + 0.10 * (t * 0.31).sin(), -0.95, 0.0]),
        Act::Scrum => left(&mut p, [0.20, -0.50, 1.20]), Act::Lean => left(&mut p, [0.14, -0.54, 1.16]),
        // under the other's stick, and up with it
        Act::Lift => { let (x, y) = if m.spot.len() > 0.5 { seen(m.spot) } else { (0.06, -1.68) }; blade(&mut p, path(t, &[(4.0, [x, y, 0.04]), (6.0, [x, y, 0.04]), (10.0, [x, y, 0.78]), (15.0, [x, y, 0.62])])) }
        Act::Tip => { let (x, y) = seen(m.spot - m.p); blade(&mut p, [x.clamp(-1.7, 1.7), y.clamp(-1.8, -0.2), m.lift]); }
        Act::Tuck => { let g = if m.hand { -1.0 } else { 1.0 }; blade(&mut p, path(t, &[(0.0, [1.10 * g, -0.86, 0.0]), (6.0, [1.25 * g, -0.42, 0.24])])) }
        Act::Dive => { right(&mut p, [-0.20, -1.00, 0.28]); blade(&mut p, [0.02, -2.55, 0.04]); }
        Act::Swat => left(&mut p, path(t, &[(0.0, [0.40, -0.40, 1.20]), (4.0, [0.40, -0.46, 1.62]), (9.0, [0.26, -0.72, 1.06])])),
        Act::Draw => blade(&mut p, if m.wind > 0 { path(m.wind as f32, &[(0.0, [0.16, -1.30, 0.0]), (3.0, [0.44, -1.10, 0.0]), (8.0, [-0.42, -1.42, 0.0]), (14.0, [-0.42, -1.42, 0.0]), (22.0, [0.16, -1.30, 0.0])]) } else { [0.16, -1.30, 0.0] }),
        Act::Cup => { left(&mut p, [0.24, -0.16, 1.92]); right(&mut p, [-0.24, -0.16, 1.92]); blade(&mut p, [-0.24, -0.20, 3.3]); }
        Act::Joy if m.kind == K_HUG => { left(&mut p, [0.34, -0.60, 1.34]); right(&mut p, [-0.34, -0.52, 1.40]); blade(&mut p, [-0.62, 0.08, 2.62]); }
        // the fist out to each mate as he goes by
        Act::Joy if m.kind == K_BUMP => { let b = (0.5 - 0.5 * (t / 15.0 * TAU).cos()).powi(2); if m.hand { right(&mut p, [mix(-0.62, -0.80, b), -0.34, mix(1.18, 1.26, b)]); blade(&mut p, [-0.76, -0.20, 2.62]); } else { left(&mut p, [mix(0.60, 0.80, b), -0.34, mix(1.18, 1.26, b)]); } }
        Act::Give => right(&mut p, if m.wind > 0 { path(m.wind as f32, &[(0.0, [-0.10, -0.66, 1.18]), (3.0, [-0.10, -0.70, 1.12]), (12.0, [-0.30, -0.46, 1.36])]) } else { path(t, &[(0.0, [-0.50, -0.40, 1.10]), (16.0, [-0.10, -0.66, 1.18])]) }),
        Act::Fight(b) => match b {
            Blow::Jab => left(&mut p, [0.03, -0.93, 1.47]), Blow::Cross => right(&mut p, [0.03, -0.98, 1.45]), Blow::Hook => left(&mut p, [0.0, -0.85, 1.48]), Blow::Upper => right(&mut p, [-0.02, -0.78, 1.42]), Blow::Low => right(&mut p, [-0.04, -0.92, 1.04]),
            Blow::Reach => { left(&mut p, [0.17, -0.86, 1.34]); right(&mut p, [-0.20, -0.80, 1.26]); } Blow::Hold => left(&mut p, [0.19, -0.49, 1.31]), Blow::Pound => right(&mut p, if m.kind & 1 == 0 { [-0.03, -0.62, 1.46] } else { [-0.05, -0.52, 1.32] }),
            Blow::Pull => { let (x, s) = (0.13, path(t, &[(0.0, [0.0, -0.60, 1.24]), (10.0, [0.0, -0.82, 1.22]), (20.0, [0.0, -0.62, 1.62]), (31.0, [0.0, -0.50, 1.14])])); left(&mut p, [x, s[1], s[2]]); right(&mut p, [-x, s[1], s[2]]); }
            Blow::Swing => { let s = path(t, &[(10.0, [0.0, -0.62, 1.24]), (24.0, [0.0, -0.72, 1.20]), (33.0, [0.0, -0.70, 0.86])]); left(&mut p, [0.15, s[1], s[2]]); right(&mut p, [-0.18, s[1], s[2]]); } Blow::Shove => { left(&mut p, [0.16, -0.86, 1.26]); right(&mut p, [-0.16, -0.86, 1.24]); }
            Blow::Pin => { left(&mut p, [0.13, -0.52, 0.42]); let (up, down) = ([-0.34, -0.14, 1.12], [-0.16, -0.60, 0.38]); right(&mut p, path(t, &[(8.0, up), (16.0, down), (32.0, up), (40.0, down), (56.0, [-0.20, -0.30, 0.92])])); } _ => {} },
        _ => {}
    } p
}
/// (over forwards, round to the left, up)
pub fn whole(m: &Skater, t: f32) -> (f32, f32, f32) {
    let hop = |a: f32, b: f32, h: f32| { let k = ((t - a) / (b - a)).clamp(0.0, 1.0); 4.0 * h * k * (1.0 - k) };
    match m.act {
        Act::Over => (0.0, 0.0, hop(2.0, 34.0, 0.34) + 0.20 * ease((t - 20.0) / 24.0)), Act::Boxed | Act::Bench => (0.0, 0.0, 0.20),
        Act::Spin => { let k = (t / 30.0).clamp(0.0, 1.0); (0.0, if m.kind & 1 == 0 { TAU } else { -TAU } * (1.0 - (1.0 - k) * (1.0 - k)), 0.0) }
        // into the glass with his shoulder
        Act::Joy if m.kind == K_LEAP => (0.0, -1.25 * ease((t - 4.0) / 9.0) * (1.0 - ease((t - 28.0) / 14.0)), hop(5.0, 27.0, 0.22)), _ => (0.0, 0.0, 0.0),
    }
}
fn feet(mut p: Pose, l: [f32; 6], r: [f32; 6]) -> Pose { foot(&mut p, LF, l); foot(&mut p, RF, r); p }
/// upright, the arms at his sides
fn tall() -> Pose { feet(with(&READY, &[(HX, 0.0), (HY, 0.03), (HZ, 0.735), (HL, 0.02), (HR, 0.0), (HW, 0.0), (CL, 0.05), (CR, 0.0), (CW, 0.0), (NL, 0.02), (NW, 0.0), (GR, 0.0), (FX, 0.50), (FY, -0.06), (FZ, 0.80), (TX, -0.50), (TY, -0.06), (TZ, 0.80), (BX, 0.0), (BY, 0.0), (BZ, 0.0)]), [0.19, -0.05, 0.0, 0.0, 0.0, 0.18], [-0.19, 0.05, 0.0, 0.0, 0.0, -0.18]) }
/// At the wheel of the ice machine: nobody has recorded that
pub fn drive(m: &Skater, time: f32) -> Pose {
    let a = m.turning; let w = (time * 1.3).sin(); let g = |a: f32| (0.19 * a.cos(), 0.12 * a.sin()); let (l, r) = (g(a), g(a + PI));
    let sit = feet(with(&tall(), &[(HX, 0.0), (HY, 0.06), (HZ, 0.575), (HL, -0.04), (CL, 0.10 + 0.015 * w), (CR, 0.10 * a.clamp(-1.0, 1.0)), (NL, 0.08), (NW, m.wobble as u8 as f32 * 0.0 + m.push), (FX, l.0 + 0.150), (FY, -0.34 - l.1 * 1.2), (FZ, 1.085 + l.1), (TX, r.0 - 0.150), (TY, -0.34 - r.1 * 1.2), (TZ, 1.085 + r.1), (BX, 0.5), (BY, 0.5), (BZ, 0.25)]), [0.20, -0.44, 0.0, 0.0, 0.0, 0.12], [-0.20, -0.42, 0.0, 0.0, 0.0, -0.12]);
    let hi = (time * 9.0).sin(); let wave = with(&sit, &[(TX, -0.42 - 0.13 * hi), (TY, -0.20), (TZ, 1.74 + 0.03 * hi.abs()), (BY, 1.2), (BZ, 0.2), (CR, 0.04 * hi), (NW, m.push)]); between(&sit, &wave, m.breath)
}
/// The referee with the goal in his hands: both on the bar, his weight against it; where there is no room behind it he leans back and pulls. That has not been recorded, either
pub fn push_goal(q: &Pose, back: bool, time: f32) -> Pose {
    let mut q = *q; let c = (time * 5.2).sin();
    for (i, v) in [(FX, 0.36), (TX, -0.36), (FY, if back { -0.70 } else { -0.60 }), (TY, if back { -0.70 } else { -0.60 }), (FZ, 1.16), (TZ, 1.16), (BX, 0.0), (BY, 0.0), (BZ, 0.25), (GR, 0.0), (HX, 0.0), (HY, if back { 0.26 } else { 0.16 }), (HZ, 0.72), (HL, if back { 0.05 } else { 0.34 }), (CL, if back { 0.20 } else { 0.46 }), (CW, 0.03 * c), (CR, 0.0), (NL, -0.10), (NW, 0.0)] { q[i] = v; } foot(&mut q, LF, [0.17, if back { -0.22 } else { 0.10 } + 0.16 * c, 0.0, 0.0, 0.0, 0.22]); foot(&mut q, RF, [-0.17, if back { -0.22 } else { 0.10 } - 0.16 * c, 0.0, 0.0, 0.0, -0.22]);
    q
}
