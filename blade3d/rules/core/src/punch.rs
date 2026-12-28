//! How it looks when two of them fight: poses for `fight.rs`. Without stick and gloves TX.. is the right fist, FX.. the left
//! one, BX and BY how the hands are turned, BZ how high the elbows are.
use super::*;
use crate::fight::Blow::{self, *};
fn feet(mut p: Pose, l: [f32; 6], r: [f32; 6]) -> Pose { foot(&mut p, LF, l); foot(&mut p, RF, r); p }
/// left side in front, both fists before the chin, knees bent; he bobs and shuffles
fn guard(m: &Skater, time: f32) -> Pose {
    let b = time * 5.2 + m.team as f32 * 2.1; let (s, c) = b.sin_cos(); let sway = (time * 1.9 + m.team as f32).sin(); let tired = m.gone * 0.09; let quick = (m.v.len() / 1.2).min(1.0); let step = (time * 8.0).sin() * quick; let lift = |v: f32| 0.05 * quick * v.max(0.0);
    feet(with(&READY, &[(HX, 0.035 * sway), (HY, 0.05), (HZ, 0.685 + 0.012 * s), (HL, 0.12), (HR, 0.03 * sway), (HW, -0.22), (CL, 0.27 + 0.02 * c), (CR, 0.05 * sway), (CW, -0.36 + 0.04 * s), (NL, 0.14), (NR, 0.05 * sway), (NW, 0.04),
        (GR, 0.0), (FX, 0.16 + 0.03 * sway), (FY, -0.50 + 0.03 * s), (FZ, 1.32 - tired + 0.025 * c), (TX, -0.15 + 0.02 * sway), (TY, -0.35 + 0.02 * c), (TZ, 1.27 - tired + 0.025 * s), (BX, 0.6), (BY, 0.6), (BZ, -1.0)]),
        [0.15, -0.27 - 0.06 * step, lift(step), 0.0, 0.0, 0.05], [-0.20, 0.22 + 0.06 * step, lift(-step), 0.05, 0.0, -0.50])
}
/// each with the left hand in the other's collar; `w` how it goes to and fro
fn hold(m: &Skater, time: f32) -> Pose {
    let e = if m.team == 0 { 1.0 } else { -1.0 }; let w = (time * 3.1).sin() * e; let v = (time * 2.2 + 0.7).sin();
    feet(with(&READY, &[(HX, 0.03 * v), (HY, 0.13 + 0.035 * w), (HZ, 0.635), (HL, 0.20), (HR, 0.04 * v), (HW, -0.08), (CL, 0.36 + 0.06 * w), (CR, 0.12 + 0.05 * v), (CW, -0.14 + 0.08 * v), (NL, 0.20), (NR, 0.10), (NW, -0.10),
        (GR, 0.0), (FX, 0.19), (FY, -0.49 + 0.02 * w), (FZ, 1.31 + 0.03 * v), (TX, -0.24), (TY, -0.47 + 0.02 * w), (TZ, 1.16 - 0.03 * v), (BX, 0.3), (BY, 0.4), (BZ, 0.45)]),
        [0.24, -0.20 + 0.05 * w, 0.0, 0.0, 0.0, 0.15], [-0.24, 0.27 + 0.05 * w, 0.02, 0.18, 0.0, -0.35])
}
/// bent double inside his own jersey, the arms caught in the sleeves
fn blind(time: f32) -> Pose {
    let w = (time * 7.3).sin(); let v = (time * 5.1).cos(); feet(with(&READY, &[(HX, 0.04 * v), (HY, 0.24), (HZ, 0.60), (HL, 0.46), (HR, 0.05 * v), (HW, 0.05 * w), (CL, 0.88 + 0.05 * w), (CR, 0.08 * v), (CW, 0.14 * w), (NL, 0.42), (NR, 0.08 * w), (NW, 0.12 * v), (GR, 0.0), (FX, 0.26 + 0.05 * v), (FY, -0.60 + 0.09 * w), (FZ, 1.00 + 0.09 * v), (TX, -0.26 + 0.05 * w), (TY, -0.60 - 0.09 * v), (TZ, 0.98 - 0.09 * w), (BX, 0.4), (BY, 0.4), (BZ, 0.5)]),
        [0.27, -0.10, 0.0, 0.0, 0.0, 0.25], [-0.27, 0.30, 0.02, 0.15, 0.0, -0.35])
}
pub fn pose(b: Blow, m: &Skater, q: &Pose, t: f32, time: f32) -> Pose {
    let g = guard(m, time); let hold = hold(m, time); let hood = m.hood; let hit = b.is().0 as f32; let all = b.is().1 as f32; let shake = |every: f32| (t / every * TAU).sin();
    match b {
        // the stick flies off to the side, then he shakes off one glove after the other
        Square => {
            if m.kit & 1 == 0 { let p = with(q, &[(HL, 0.06), (CL, 0.22), (CW, 0.24), (HZ, 0.68), (GR, 0.0), (FX, 0.42), (FY, -0.34), (FZ, 0.98), (TX, -0.52), (TY, -0.42), (TZ, 1.02), (BX, -1.15), (BY, -1.42), (BZ, 0.42), (NL, 0.0), (NW, 0.05)]); return keys(t, &[(0.0, *q), (10.0, p), (40.0, p)]); }
            let base = with(&g, &[(CL, 0.10), (HL, 0.04), (HY, 0.02), (HZ, 0.685), (CW, -0.10), (HW, -0.10), (NL, 0.02), (BX, 0.1), (BY, 0.1)]);
            let gone = with(&base, &[(TX, -0.72), (TY, -0.24), (TZ, 0.96), (FX, 0.40), (FY, -0.34), (FZ, 0.94), (CW, 0.10)]);
            let left = with(&base, &[(FX, 0.60), (FY, -0.24 + 0.05 * shake(5.0)), (FZ, 0.80 + 0.07 * shake(5.0)), (TX, -0.42), (TY, -0.30), (TZ, 0.94), (CR, 0.08)]);
            let right = with(&base, &[(TX, -0.60), (TY, -0.24 + 0.05 * shake(5.0)), (TZ, 0.80 + 0.07 * shake(5.0)), (FX, 0.34), (FY, -0.46), (FZ, 1.12), (CR, -0.08)]);
            // come on then
            let come = with(&base, &[(FX, 0.24), (FY, -0.66 + 0.05 * shake(9.0)), (FZ, 1.24 + 0.05 * shake(9.0)), (TX, -0.24), (TY, -0.44), (TZ, 1.24), (BX, 1.2), (NL, -0.08)]);
            let o = if m.team == 0 { 0.0 } else { 7.0 }; keys(t - o, &[(13.0, gone), (20.0, left), (28.0, left), (34.0, right), (40.0, right), (49.0, if m.kind & 1 == 0 { come } else { g }), (57.0, g)])
        }
        Guard => g,
        Jab => { let back = with(&g, &[(FY, -0.46), (CW, -0.26)]); let p = with(&g, &[(FX, 0.03), (FY, -0.93), (FZ, 1.47), (BX, 1.45), (CW, -0.62), (CL, 0.36), (HL, 0.16), (HY, 0.0), (HW, -0.34), (TX, -0.13), (TY, -0.30), (TZ, 1.38)]); keys(t, &[(0.0, back), (hit, p), (hit + 2.0, p), (all, g)]) }
        Cross => { let back = with(&g, &[(TX, -0.30), (TY, -0.12), (TZ, 1.28), (CW, -0.70), (HW, -0.42), (HY, 0.10), (CL, 0.22)]); let p = with(&g, &[(TX, 0.03), (TY, -0.98), (TZ, 1.45), (BY, 1.45), (BZ, 0.0), (CW, 0.58), (HW, 0.24), (CL, 0.46), (HL, 0.22), (HY, -0.03), (HZ, 0.63), (FX, 0.24), (FY, -0.36), (FZ, 1.34), (RF + 1, 0.30), (RF + 2, 0.04), (RF + 3, 0.45)]); let past = with(&p, &[(TX, 0.16), (TY, -0.84), (TZ, 1.32), (CW, 0.74)]); keys(t, &[(0.0, g), (5.0, back), (hit, p), (hit + 5.0, past), (all, g)]) }
        Hook => { let back = with(&g, &[(FX, 0.52), (FY, -0.20), (FZ, 1.28), (CW, 0.34), (HW, 0.10), (HX, 0.06), (BZ, 0.8), (CL, 0.24)]); let p = with(&g, &[(FX, 0.00), (FY, -0.85), (FZ, 1.48), (BX, 0.9), (BZ, 1.0), (CW, -0.72), (HW, -0.42), (CL, 0.34), (HX, -0.03), (HZ, 0.64), (LF + 5, -0.35), (LF + 2, 0.03), (LF + 3, 0.3)]); let past = with(&p, &[(FX, -0.26), (FY, -0.56), (FZ, 1.44), (CW, -1.0)]); keys(t, &[(0.0, g), (6.0, back), (hit, p), (hit + 5.0, past), (all, g)]) }
        Upper => { let back = with(&g, &[(TX, -0.28), (TY, -0.16), (TZ, 0.86), (CW, -0.50), (CR, -0.14), (HZ, 0.58), (CL, 0.42), (BY, 1.6)]); let p = with(&g, &[(TX, -0.02), (TY, -0.78), (TZ, 1.42), (BY, 2.4), (CW, 0.34), (HW, 0.14), (CL, 0.20), (HZ, 0.68), (HY, 0.0)]); let past = with(&p, &[(TX, 0.05), (TY, -0.56), (TZ, 1.72), (CL, 0.02), (HZ, 0.72), (CW, 0.50), (NL, -0.05)]); keys(t, &[(0.0, g), (7.0, back), (hit, p), (hit + 5.0, past), (hit + 8.0, past), (all, g)]) }
        Low => { let back = with(&g, &[(TX, -0.32), (TY, -0.12), (TZ, 1.02), (CW, -0.56), (HZ, 0.58), (CL, 0.46)]); let p = with(&g, &[(TX, -0.04), (TY, -0.92), (TZ, 1.04), (BY, 1.2), (CW, 0.46), (HW, 0.20), (HZ, 0.55), (HL, 0.32), (CL, 0.62), (NL, -0.10), (HY, 0.02)]); keys(t, &[(0.0, g), (4.0, back), (hit, p), (hit + 3.0, p), (all, g)]) }
        Blow::Block => { let p = with(&g, &[(FX, 0.11), (FY, -0.36), (FZ, 1.44), (TX, -0.11), (TY, -0.33), (TZ, 1.42), (CL, 0.36), (NL, 0.30), (HY, 0.12), (BX, 1.0), (BY, 1.0)]); keys(t, &[(0.0, p), (5.0, p), (13.0, g)]) }
        Duck => { let e = if m.kind & 1 == 0 { 1.0 } else { -1.0 }; let p = with(&g, &[(HZ, 0.47), (HY, 0.18), (HX, 0.10 * e), (CL, 0.70), (CR, 0.22 * e), (NL, 0.10), (FX, 0.14), (FY, -0.46), (FZ, 1.10), (TX, -0.14), (TY, -0.40), (TZ, 1.08)]); keys(t, &[(0.0, g), (4.0, p), (14.0, p), (22.0, g)]) }
        Reach => { let p = with(&g, &[(FX, 0.17), (FY, -0.86), (FZ, 1.34), (TX, -0.20), (TY, -0.80), (TZ, 1.26), (CW, -0.05), (HW, 0.0), (CL, 0.52), (HL, 0.26), (HY, 0.02), (BX, 0.2), (BY, 0.2), (BZ, 0.35)]); keys(t, &[(0.0, g), (hit, p), (hit + 4.0, p), (all, g)]) }
        Hurt(k) => {
            let held = hood > 0.3; let base = if held { blind(time) } else if m.wobble { hold } else { g };
            let p = match k { 0 => with(&base, &[(NL, base[NL] - 0.72), (CL, base[CL] - 0.26), (HY, base[HY] - 0.01), (HL, base[HL] - 0.08), (HZ, 0.64)]), 3 => with(&base, &[(CL, base[CL] + 0.36), (HL, base[HL] + 0.14), (HY, base[HY] + 0.10), (HZ, 0.59), (NL, 0.30), (FZ, 1.10), (TZ, 1.06), (FY, -0.38), (TY, -0.32)]), _ => { let e = if k == 1 { 1.0 } else { -1.0 }; with(&base, &[(NW, 0.75 * e), (NR, 0.32 * e), (CR, base[CR] + 0.22 * e), (CW, base[CW] + 0.40 * e), (HX, base[HX] + 0.05 * e), (NL, 0.05)]) } };
            keys(t, &[(0.0, p), (5.0, p), (18.0, base)])
        }
        // his legs do not quite belong to him
        Dizzy => { let w = (t * 0.17).sin(); let v = (t * 0.13).cos(); let p = feet(with(&g, &[(HX, 0.09 * w), (HZ, 0.60 + 0.02 * v), (HR, 0.10 * w), (CL, 0.18 + 0.12 * v), (CR, 0.20 * w), (NL, 0.18 + 0.18 * v), (NR, 0.26 * w), (NW, 0.20 * v), (FX, 0.40), (FY, -0.36), (FZ, 1.02 + 0.08 * w), (TX, -0.40), (TY, -0.28), (TZ, 1.00 - 0.08 * w), (BX, 0.2), (BY, 0.2)]), [0.26, -0.18 - 0.08 * w, 0.0, 0.0, 0.0, 0.25], [-0.26, 0.20 + 0.08 * v, 0.0, 0.0, 0.0, -0.35]); let snap = with(&p, &[(NL, -0.62), (CL, -0.02)]); keys(t, &[(0.0, snap), (6.0, snap), (16.0, p), (50.0, p), (62.0, g)]) }
        Hold => if hood > 0.02 { let k = ease(hood * 1.3); between(&hold, &blind(time), k) } else { hold },
        // the left hand has him by the collar, the right one works
        Pound => { let (back, p) = if m.kind & 1 == 0 { (with(&hold, &[(TX, -0.50), (TY, -0.10), (TZ, 1.30), (CW, -0.52), (BZ, 0.6)]), with(&hold, &[(TX, -0.03), (TY, -0.62), (TZ, 1.46), (CW, 0.36), (BY, 1.2), (BZ, 0.8)])) } else { (with(&hold, &[(TX, -0.32), (TY, -0.08), (TZ, 0.88), (CW, -0.46), (HZ, 0.59), (BY, 1.4)]), with(&hold, &[(TX, -0.05), (TY, -0.52), (TZ, 1.32), (CW, 0.30), (HZ, 0.66), (BY, 2.2)])) }; keys(t, &[(0.0, hold), (5.0, back), (hit, p), (hit + 3.0, p), (all, hold)]) }
        // over his shoulder, a handful of jersey from the back, up and towards himself
        Pull => { let over = with(&hold, &[(TX, -0.10), (TY, -0.82), (TZ, 1.22), (FX, 0.14), (FY, -0.80), (FZ, 1.24), (CL, 0.62), (HL, 0.26), (HY, 0.06), (CW, 0.0), (HW, 0.0), (BZ, 0.9), (NW, 0.30)]); let up = with(&hold, &[(TX, -0.11), (TY, -0.62), (TZ, 1.62), (FX, 0.12), (FY, -0.62), (FZ, 1.60), (CL, 0.10), (HL, 0.08), (HY, 0.10), (HZ, 0.68), (CW, 0.0), (BZ, 0.9)]); let down = with(&hold, &[(TX, -0.10), (TY, -0.52), (TZ, 1.14), (FX, 0.12), (FY, -0.50), (FZ, 1.12), (CL, 0.32), (HL, 0.14), (HY, 0.20), (HZ, 0.62), (CW, 0.0), (BZ, 0.3)]); keys(t, &[(0.0, hold), (10.0, over), (20.0, up), (31.0, down), (all, hold)]) }
        // swings him round and lets him go
        Swing => { let e = if m.kind == 0 { 1.0 } else { -1.0 }; let load = with(&hold, &[(HZ, 0.57), (HY, 0.22), (HL, 0.24), (CL, 0.26), (CW, 0.42 * e), (HW, 0.20 * e), (FX, 0.15), (FY, -0.62), (FZ, 1.24), (TX, -0.18), (TY, -0.62), (TZ, 1.20)]); let turn = with(&load, &[(CW, -0.50 * e), (HW, -0.30 * e), (CR, -0.12 * e), (HY, 0.28), (CL, 0.10), (FY, -0.72), (TY, -0.72)]); let go = with(&load, &[(CW, -0.80 * e), (HW, -0.40 * e), (CL, 0.62), (HL, 0.34), (HZ, 0.58), (HY, 0.06), (FX, 0.20), (FY, -0.82), (FZ, 0.86), (TX, -0.22), (TY, -0.82), (TZ, 0.84)]); let rest = with(&g, &[(FZ, 1.02), (TZ, 1.0), (FY, -0.44), (CL, 0.34)]); keys(t, &[(0.0, hold), (9.0, load), (22.0, turn), (33.0, go), (38.0, go), (all, rest)]) }
        Flung => { let e = if m.kind == 0 { 1.0 } else { -1.0 }; let b = if hood > 0.3 { blind(time) } else { hold }; let off = feet(with(&b, &[(HZ, 0.57), (HY, 0.10), (HR, 0.22 * e), (CR, 0.34 * e), (HX, 0.10 * e), (CW, 0.24 * e)]), [0.30, 0.10, 0.08, 0.3, 0.1, 0.2], [-0.22, 0.34, 0.05, 0.4, 0.0, -0.3]); let last = with(&off, &[(HZ, 0.48), (HL, -0.10), (CL, 0.10), (HR, 0.40 * e), (CR, 0.50 * e), (NL, 0.10)]); keys(t, &[(0.0, b), (10.0, b), (24.0, off), (34.0, last)]) }
        Shove => { let back = with(&hold, &[(FX, 0.17), (FY, -0.34), (FZ, 1.24), (TX, -0.17), (TY, -0.34), (TZ, 1.22), (CL, 0.22), (HY, 0.16)]); let p = with(&hold, &[(FX, 0.16), (FY, -0.86), (FZ, 1.26), (TX, -0.16), (TY, -0.86), (TZ, 1.24), (CL, 0.52), (HL, 0.28), (HY, 0.02), (CW, 0.0)]); keys(t, &[(0.0, back), (hit, p), (hit + 4.0, p), (all, g)]) }
        // laid out: the knees go, then the back
        Floor => { let e = if m.kind & 1 == 0 { 1.0 } else { -1.0 }; let w = (time * 1.6).sin(); let go = with(&tumble(), &[(NL, -0.65), (CR, 0.20 * e), (FX, 0.60), (FZ, 1.25), (TX, -0.56), (TZ, 1.22)]); let l = with(&lying(true), &[(NW, 0.35 * e), (FX, 0.80), (FY, 0.28), (TX, -0.66), (TY, 0.10), (TZ, 0.14)]); let stir = with(&l, &[(NW, 0.35 * e + 0.25 * w), (FX, 0.46), (FY, 0.02), (FZ, 0.44), (NL, -0.80)]); let end = [(8.0, go), (17.0, l), (60.0, l), (90.0, stir)]; let mut k = vec![(0.0, *q)]; k.extend(end); keys(t, &k) }
        // over him on his knees: one hand in the jersey, two more with the other
        Pin => { let base = feet(with(&READY, &[(HX, 0.0), (HY, 0.16), (HZ, 0.41), (HL, 0.42), (HW, 0.0), (CL, 0.72), (CR, 0.0), (CW, 0.0), (NL, 0.30), (NW, 0.0), (GR, 0.0), (FX, 0.13), (FY, -0.52), (FZ, 0.42), (TX, -0.20), (TY, -0.30), (TZ, 0.92), (BX, 0.2), (BY, 0.8), (BZ, 0.4)]), [0.26, 0.40, 0.09, 1.15, 0.0, 0.2], [-0.26, 0.44, 0.09, 1.15, 0.0, -0.2]); let up = with(&base, &[(TX, -0.34), (TY, -0.14), (TZ, 1.12), (CW, -0.42), (CL, 0.52)]); let p = with(&base, &[(TX, -0.16), (TY, -0.60), (TZ, 0.38), (CW, 0.36), (CL, 0.90)]); keys(t, &[(0.0, *q), (8.0, up), (16.0, p), (20.0, p), (32.0, up), (40.0, p), (46.0, p), (60.0, base), (74.0, base), (90.0, with(&base, &[(HZ, 0.52), (CL, 0.40), (FZ, 0.80), (TZ, 0.80), (LF + 1, -0.20), (LF + 2, 0.0), (LF + 3, 0.0)]))]) }
        // to the crowd with both arms, first one, then the other
        Proud => { let w = (time * 6.0).sin(); let up = feet(with(&g, &[(HZ, 0.715 + 0.012 * w), (HY, 0.0), (HL, 0.0), (HW, 0.0), (CL, -0.10), (CR, 0.06 * w), (CW, 0.10 * w), (NL, -0.24), (FX, 0.40), (FY, -0.10), (FZ, 1.80 + 0.07 * w), (TX, -0.40), (TY, -0.10), (TZ, 1.80 - 0.07 * w), (BX, 0.6), (BY, 0.6), (BZ, 0.4)]), [0.20, -0.08, 0.0, 0.0, 0.0, 0.12], [-0.20, 0.10, 0.0, 0.0, 0.0, -0.15]); let one = with(&up, &[(FX, 0.44), (FY, -0.30), (FZ, 0.92), (TZ, 1.90 + 0.05 * w), (NW, 0.25)]); keys(t, &[(0.0, *q), (16.0, up), (90.0, up), (108.0, one), (170.0, one), (190.0, up)]) }
    }
}
