//! The rarer things a body does: every kind of check and fall, over the boards, holding on, cheering, stretching. All poses are
//! new; what happens when, and how long it takes, follows the classic. `whole` turns and lifts the body as one piece.
use super::*;
fn feet(mut p: Pose, l: [f32; 6], r: [f32; 6]) -> Pose { foot(&mut p, LF, l); foot(&mut p, RF, r); p }
pub fn spread() -> Pose { with(&lying(true), &[(FX, 0.86), (FY, 0.30), (FZ, 0.10), (TX, -0.80), (TY, 0.26), (TZ, 0.12), (BX, -2.0), (BY, -0.35), (BZ, 0.0), (NW, -0.35)]) }
fn tucked() -> Pose { feet(with(&READY, &[(HY, 0.10), (HZ, 0.62), (HL, 0.75), (CL, 1.05), (NL, 0.55), (GR, 0.0), (FX, 0.72), (FY, -0.42), (FZ, 0.95), (TX, -0.66), (TY, -0.38), (TZ, 1.0), (BX, -1.5), (BY, -0.9), (BZ, 1.1)]), [0.24, 0.10, 0.26, 0.5, 0.0, 0.2], [-0.24, -0.06, 0.20, 0.2, 0.0, -0.2]) }
fn on_knees() -> Pose { feet(with(&READY, &[(HY, 0.08), (HZ, 0.40), (HL, 0.55), (CL, 0.86), (NL, 0.42), (NW, 0.2), (GR, 0.0), (FX, 0.36), (FY, -0.44), (FZ, 0.13), (TX, -0.46), (TY, -0.36), (TZ, 0.32), (BX, -1.55), (BY, -0.30), (BZ, 0.0)]), [0.22, 0.44, 0.09, 1.15, 0.0, 0.1], [-0.22, 0.48, 0.09, 1.15, 0.0, -0.1]) }
fn against() -> Pose { feet(with(&READY, &[(HX, 0.0), (HY, -0.02), (HZ, 0.21), (HL, -0.12), (CL, 0.10), (NL, 0.42), (NW, 0.25), (GR, 0.0), (FX, 0.50), (FY, 0.02), (FZ, 0.13), (TX, -0.46), (TY, -0.22), (TZ, 0.46), (BX, -1.45), (BY, -0.95), (BZ, 0.0)]), [0.28, -0.64, 0.0, -0.30, 0.0, 0.30], [-0.24, -0.50, 0.0, -0.18, 0.0, -0.25]) }
/// on the bench, now and then on his feet
pub fn seated(m: &Skater, time: f32) -> Pose { let w = (time * (0.7 + 0.13 * m.kind as f32) + m.kind as f32 * 1.7).sin(); let mut sit = feet(with(&READY, &[(HX, 0.0), (HY, 0.06), (HZ, 0.575), (HL, 0.10), (HR, 0.0), (HW, 0.0), (CL, 0.34 + 0.03 * w), (CR, 0.03 * w), (CW, 0.0), (NL, 0.04), (NW, m.turning), (GR, 0.0), (FX, 0.24), (FY, -0.44), (FZ, 0.70), (TX, -0.38), (TY, -0.44), (TZ, 1.06), (BX, 0.60 + 0.02 * w), (BY, -0.80), (BZ, 0.02)]), [0.24, -0.46, 0.0, 0.0, 0.0, 0.15], [-0.24, -0.42, 0.0, 0.0, 0.0, -0.15]);
            if m.kind % 3 == 1 { sit = with(&sit, &[(CL, 0.62 + 0.03 * w), (NL, -0.28), (TY, -0.52), (TZ, 0.98), (FY, -0.58), (FZ, 0.86), (FX, 0.06)]); } if m.kind % 3 == 2 { sit = with(&sit, &[(CL, 0.06), (HL, 0.0), (NL, 0.06), (FX, 0.30), (FY, -0.36)]); }
            let j = (time * (6.0 + 0.4 * m.kind as f32) + m.kind as f32).sin(); let up = feet(with(&READY, &[(HX, 0.0), (HY, -0.20), (HZ, 0.70 + 0.02 * j), (HL, 0.05), (CL, 0.0), (CR, 0.08 * j), (CW, 0.0), (NL, -0.12), (NW, m.turning), (GR, 0.0), (FX, 0.44), (FY, -0.40), (FZ, 1.70 + 0.10 * j), (TX, -0.44), (TY, -0.40), (TZ, 1.62 + 0.08 * j), (BX, -0.60), (BY, -0.56), (BZ, 2.9)]), [0.20, -0.26, 0.0, 0.0, 0.0, 0.1], [-0.20, -0.20, 0.0, 0.0, 0.0, -0.1]); let both = between(&sit, &up, m.breath); if m.push < 0.01 { return both; }
            // up at the boards, the fist out for whoever comes past
            let out = feet(with(&READY, &[(HX, 0.0), (HY, -0.62), (HZ, 0.74), (HL, 0.16), (CL, 0.34), (CR, 0.06), (CW, 0.22), (NL, 0.02), (NW, m.turning), (GR, 0.0), (FX, 0.22), (FY, -1.32), (FZ, 1.34), (TX, -0.42), (TY, -0.72), (TZ, 1.12), (BX, -0.52), (BY, -0.60), (BZ, 2.4)]), [0.18, -0.74, 0.0, 0.0, 0.0, 0.1], [-0.20, -0.56, 0.0, 0.0, 0.0, -0.1]); between(&both, &out, m.push.min(1.0)) }
/// the pose for one of these moves; q is what he would do otherwise
pub fn pose(m: &Skater, q: &Pose, t: f32, time: f32) -> Option<Pose> {
    let calm = (time * 1.7).sin(); let e = if m.kind & 1 == 0 { 1.0f32 } else { -1.0 };
    Some(match m.act {
        // the end of a check: high with the stick, low with the back, or a shoulder
        Act::Hit(k) => { let p = match k {
                0 => with(q, &[(HZ, 0.63), (HL, 0.34), (CL, 0.66), (CW, -0.10), (HY, 0.04), (TX, -0.30), (TY, -0.66), (TZ, 1.16), (BX, 0.95), (BY, -1.02), (BZ, 1.28), (LOW, 0.62), (NL, -0.05)]),
                1 => with(q, &[(HZ, 0.50), (HL, 0.80), (CL, 1.22), (CW, -0.22), (HY, 0.16), (GR, 0.0), (FX, 0.46), (FY, -0.62), (FZ, 0.86), (TX, -0.66), (TY, 0.10), (TZ, 0.86), (BX, -1.45), (BY, -0.30), (BZ, 0.22), (NL, -0.10)]),
                _ => { let s = if k == 2 { 1.0 } else { -1.0 }; with(q, &[(HX, 0.12 * s), (HZ, 0.59), (HR, 0.16 * s), (HL, 0.34), (CL, 0.62), (CR, 0.42 * s), (CW, -0.62 * s), (HW, -0.28 * s), (NW, 0.40 * s), (TX, -0.24), (TY, -0.46), (TZ, 0.86), (BX, -0.45 * s), (BY, -1.38), (BZ, 0.30)]) } };
            if k == 1 { keys(t, &[(0.0, *q), (7.0, p), (10.0, p), (24.0, *q)]) } else { keys(t, &[(0.0, *q), (5.0, p), (13.0, p), (24.0, *q)]) } }
        // pinned at the boards: wide and low, forearms before him, he digs for it with stick and skates; the other lies on his back and reaches past him
        Act::Scrum => { let w = (t * 0.17).sin(); let d = (t * 0.31).sin(); let kick = (t * 0.115).sin().max(0.0); let p = if m.kind & 2 == 0 {
                feet(with(q, &[(HX, 0.05 * w), (HY, 0.17), (HZ, 0.575), (HL, 0.30), (HR, 0.06 * w), (HW, 0.0), (CL, 0.50 + 0.05 * d), (CR, 0.10 * w), (CW, 0.14 * w), (NL, 0.34), (NW, 0.10 * w), (GR, 1.0), (LOW, 0.40), (TX, -0.34), (TY, -0.20), (TZ, 1.14 + 0.03 * d), (BX, 0.30 + 0.16 * d), (BY, -0.40 - 0.05 * w), (BZ, 0.02)]), [0.30, 0.06, 0.0, 0.0, 0.0, 0.30], [-0.28, 0.10 - 0.22 * kick, 0.03 * kick, 0.10 * kick, 0.0, -0.34])
            } else {
                feet(with(q, &[(HX, 0.04 * w), (HY, 0.02), (HZ, 0.60), (HL, 0.30), (HR, 0.05 * w), (HW, 0.05), (CL, 0.52 + 0.05 * w), (CR, 0.08 * w), (CW, 0.24 + 0.05 * d), (NL, 0.22), (NW, -0.20), (GR, 0.0), (FX, 0.20), (FY, -0.50 + 0.03 * w), (FZ, 1.20), (TX, -0.46), (TY, -0.30), (TZ, 0.98), (BX, -0.66 + 0.18 * d), (BY, -1.02), (BZ, 0.02)]), [0.24, -0.20, 0.0, 0.0, 0.0, 0.16], [-0.27, 0.34, 0.0, 0.14, 0.0, -0.40]) };
            keys(t, &[(0.0, *q), (10.0, p), (9999.0, p)]) }
        // two before the goal: he with the back to the other keeps low, his blade free on the ice; the other has a forearm in his back
        Act::Lean => { let w = (t * 0.12).sin(); let d = (t * 0.23 + 1.0).sin(); let p = if m.kind & 2 == 0 {
                feet(with(q, &[(HX, 0.04 * w), (HY, 0.20), (HZ, 0.57), (HL, 0.36), (HR, 0.05 * w), (CL, 0.66), (CR, 0.08 * w), (CW, 0.06 * d), (NL, 0.02), (NW, 0.20 * w), (GR, 1.0), (LOW, 0.44), (TX, -0.26), (TY, -0.48), (TZ, 0.86), (BX, 0.34 + 0.10 * d), (BY, -1.34), (BZ, 0.0)]), [0.33, 0.02, 0.0, 0.0, 0.0, 0.26], [-0.33, 0.12, 0.0, 0.0, 0.0, -0.28])
            } else {
                feet(with(q, &[(HX, 0.03 * w), (HY, 0.06), (HZ, 0.62), (HL, 0.24), (HR, 0.04 * w), (CL, 0.44 + 0.05 * w), (CR, 0.05 * w), (CW, 0.20), (NL, 0.05), (NW, 0.25 * w - 0.10), (GR, 0.0), (FX, 0.14), (FY, -0.54 + 0.03 * d), (FZ, 1.16), (TX, -0.50), (TY, -0.28), (TZ, 0.96), (BX, -0.86), (BY, -1.00 + 0.06 * d), (BZ, 0.0)]), [0.25, -0.16, 0.0, 0.0, 0.0, 0.18], [-0.26, 0.26, 0.0, 0.08, 0.0, -0.34]) };
            keys(t, &[(0.0, *q), (12.0, p), (9999.0, p)]) }
        // the blade under his stick, and up with it
        // his stick goes under the other's where that is low, and up with it; `spot`: where, seen from him
        Act::Lift => { let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); let (x, y) = if m.spot.len() > 0.5 { (m.spot.dot(l), -m.spot.dot(f)) } else { (0.06, -1.68) }; let a = x.atan2(-y); let c = a * 0.42; let tx = -0.16 + 0.24 * a.clamp(-1.0, 1.0);
            let low = with(q, &[(HZ, 0.58), (HL, 0.46), (CL, 0.86), (CW, 0.06 + c), (TX, tx), (TY, -0.56), (TZ, 0.74), (BX, x), (BY, y), (BZ, 0.04), (LOW, 0.50)]); let up = with(&low, &[(HZ, 0.64), (CL, 0.62), (TY, -0.48), (TZ, 0.90), (BX, x * 0.96), (BY, y * 0.96), (BZ, 0.78)]); let over = with(&up, &[(BX, x * 0.90 - 0.10), (BZ, 0.62)]); keys(t, &[(0.0, *q), (4.0, low), (6.0, low), (10.0, up), (15.0, over), (26.0, *q)]) }
        Act::Grab => { let p = with(q, &[(HL, 0.36), (CL, 0.58), (CW, -0.42), (CR, 0.12), (GR, 0.0), (FX, 0.24), (FY, -0.94), (FZ, 1.16), (TX, -0.50), (TY, -0.24), (TZ, 0.92), (BX, -0.72), (BY, -1.40), (BZ, 0.22), (NW, 0.10)]); keys(t, &[(0.0, *q), (7.0, p), (20.0, p), (30.0, *q)]) }
        Act::Tug { stick } => { let w = (t * 0.35).sin(); let p = if stick { with(q, &[(HL, 0.10), (HY, 0.22), (CL, 0.42 + 0.08 * w), (CW, 0.18 + 0.12 * w), (TX, -0.26), (TY, -0.42 + 0.08 * w), (TZ, 1.05), (BX, 0.16), (BY, -1.46 + 0.10 * w), (BZ, 0.95), (LOW, 0.62)]) } else { with(q, &[(HL, 0.16), (HY, 0.24), (CL, 0.52 + 0.08 * w), (CW, -0.30 + 0.10 * w), (GR, 0.0), (FX, 0.20), (FY, -0.76 + 0.10 * w), (FZ, 1.20), (TX, -0.42), (TY, -0.62 + 0.08 * w), (TZ, 1.05), (BX, -0.75), (BY, -1.75), (BZ, 0.35)]) }; keys(t, &[(0.0, p), (33.0, p), (40.0, *q)]) }
        Act::Held => { let w = (t * 0.42).sin(); let p = with(q, &[(HY, -0.10), (HL, -0.10), (HZ, 0.67), (CL, -0.02 + 0.10 * w), (CR, 0.14 * w), (CW, 0.22 * w), (NL, -0.16), (GR, 0.0), (FX, 0.62), (FY, -0.36), (FZ, 1.18 + 0.12 * w), (TX, -0.56), (TY, -0.40), (TZ, 1.06 - 0.10 * w), (BX, -0.62), (BY, -1.45), (BZ, 0.30)]); keys(t, &[(0.0, *q), (6.0, p), (32.0, p), (40.0, *q)]) }
        Act::Spin => { let p = feet(with(q, &[(HL, 0.12), (HZ, 0.64), (CL, 0.30), (CR, -0.18 * e), (HX, 0.05 * e), (GR, 0.0), (FX, 0.74), (FY, -0.10), (FZ, 1.22), (TX, -0.72), (TY, -0.12), (TZ, 1.12), (BX, -1.55), (BY, -0.85), (BZ, 0.45), (NW, 0.30 * e)]), if e > 0.0 { [0.12, 0.04, 0.0, 0.0, 0.0, 0.1] } else { [0.34, 0.26, 0.16, 0.7, 0.2, 0.3] }, if e > 0.0 { [-0.34, 0.26, 0.16, 0.7, -0.2, -0.3] } else { [-0.12, 0.04, 0.0, 0.0, 0.0, -0.1] }); keys(t, &[(0.0, *q), (7.0, p), (23.0, p), (32.0, *q)]) }
        // into the boards, face or back first, and down along them
        Act::Boards => { let (smack, low, up) = if m.kind & 2 == 0 {
                (feet(with(&READY, &[(HY, -0.16), (HZ, 0.72), (HL, 0.04), (CL, 0.05), (CR, 0.10 * e), (NL, -0.10), (NW, 0.75 * e), (GR, 0.0), (FX, 0.42), (FY, -0.36), (FZ, 1.52), (TX, -0.44), (TY, -0.34), (TZ, 1.36), (BX, -1.30), (BY, -0.38), (BZ, 2.0)]), [0.22, 0.10, 0.0, 0.2, 0.0, 0.3], [-0.24, 0.22, 0.05, 0.5, 0.0, -0.3]), with(&on_knees(), &[(CR, 0.16 * e), (NW, 0.35 * e), (NR, 0.15 * e)]), with(&kneeling(), &[(BX, -1.25), (BY, -0.55)]))
            } else { (feet(with(&READY, &[(HY, 0.12), (HZ, 0.68), (HL, -0.14), (CL, -0.20), (CR, 0.12 * e), (NL, -0.34), (NW, 0.2 * e), (GR, 0.0), (FX, 0.66), (FY, 0.02), (FZ, 1.16), (TX, -0.66), (TY, 0.0), (TZ, 1.18), (BX, -1.75), (BY, -0.55), (BZ, 0.95)]), [0.24, -0.34, 0.06, -0.4, 0.0, 0.2], [-0.22, -0.26, 0.0, -0.2, 0.0, -0.2]), with(&against(), &[(CR, 0.14 * e), (NR, 0.22 * e), (NW, 0.30 * e)]), with(&kneeling(), &[(BX, -0.9), (BY, -0.95)])) };
            let shaken = with(&low, &[(NL, low[NL] + 0.10 * (time * 5.0).sin()), (NW, low[NW] + 0.16 * (time * 7.0).sin())]);
            keys(t, &[(0.0, *q), (5.0, smack), (9.0, smack), (22.0, low), (60.0, shaken), (72.0, low), (84.0, up), (94.0, *q)]) }
        // fallen by himself, he gets to his knees from however he lies
        Act::Over if m.kind & 8 != 0 => keys(t, &[(92.0, if m.kind & 4 == 0 { sitting() } else { propped() }), (104.0, if m.kind & 4 == 0 { sitting() } else { propped() }), (122.0, kneeling()), (134.0, kneeling())]),
        Act::Over => keys(t, &[(0.0, *q), (10.0, tucked()), (30.0, tucked()), (44.0, spread()), (120.0, spread()), (134.0, sitting())]),
        // over the boards with hands and legs
        Act::Vault { out } => climb::pose(m, q, &{ let mut m = m.clone(); m.breath = 0.0; seated(&m, time) }, out, t),
        // head over heels
        Act::Heels => keys(t, &[(0.0, *q), (8.0, tucked()), (17.0, tucked()), (28.0, spread()), (98.0, spread()), (114.0, sitting()), (126.0, kneeling()), (140.0, *q)]),
        // it hurts
        Act::Hurt { out } => { let w = (time * 2.2).sin(); let pain = feet(with(&spread(), &[(NW, 0.45 * w), (NL, -0.80), (FX, 0.34), (FY, -0.10), (FZ, 0.42), (TZ, 0.17), (HZ, 0.19), (CR, 0.05 * w)]), [0.30, -0.62, 0.15, -1.15, 0.0, 0.45], [-0.20, -0.36 - 0.06 * w, 0.0, -0.1, 0.0, -0.15]);
            if out { let rest = with(&spread(), &[(NW, -0.4 + 0.06 * w)]); keys(t, &[(0.0, *q), (6.0, tumble()), (13.0, rest)]) } else { let dizzy = with(&sitting(), &[(NL, 0.42 + 0.08 * w), (NR, 0.14 * w), (FX, 0.14), (FY, -0.36), (FZ, 0.98), (CL, 0.34)]); keys(t, &[(0.0, *q), (6.0, tumble()), (13.0, spread()), (50.0, spread()), (66.0, pain), (140.0, pain), (165.0, dizzy), (214.0, dizzy), (240.0, kneeling())]) } }
        Act::Recoil => { let p = feet(with(q, &[(HY, 0.16), (HZ, 0.60), (HL, 0.26), (CL, 0.74), (CR, 0.18 * e), (CW, 0.22 * e), (GR, 0.0), (FX, 0.52), (FY, -0.52), (FZ, 1.02), (TX, -0.44), (TY, -0.42), (TZ, 0.98), (BX, -0.60), (BY, -1.55), (BZ, 0.25)]), [0.32, -0.34, 0.0, 0.0, 0.0, 0.2], [-0.30, 0.38, 0.0, 0.2, 0.0, -0.4]); keys(t, &[(0.0, *q), (5.0, p), (13.0, p), (24.0, *q)]) }
        // slaps a high puck down with the open hand
        Act::Swat => { let up = with(q, &[(GR, 0.0), (FX, 0.40), (FY, -0.46), (FZ, 1.62), (CL, 0.30), (NL, -0.15)]); let hit = with(q, &[(GR, 0.0), (FX, 0.26), (FY, -0.72), (FZ, 1.06), (CL, 0.62), (NL, 0.20)]); keys(t, &[(0.0, *q), (4.0, up), (9.0, hit), (18.0, *q)]) }
        Act::Joy if m.kind == 1 => { let t = t % 57.0; let p = feet(with(q, &[(HZ, 0.72), (HL, 0.05), (HY, 0.0), (CL, -0.06), (CR, -0.10), (NL, -0.24), (TX, -0.40), (TY, -0.18), (TZ, 1.78 + 0.05 * (time * 9.0).sin()), (BX, -0.52), (BY, -0.55), (BZ, 3.05), (GR, 0.0), (FX, 0.42), (FY, -0.28), (FZ, 0.92)]), [0.18, -0.12, 0.0, 0.0, 0.0, 0.05], [-0.20, 0.12, 0.0, 0.0, 0.0, -0.05]); keys(t, &[(0.0, *q), (12.0, p), (52.0, p), (57.0, *q)]) }
        Act::Joy if m.kind == 2 => { let w = (t * 0.262).sin(); let p = with(q, &[(HZ, 0.70 + 0.02 * w), (HL, 0.08), (HY, 0.0), (CL, -0.02), (CR, -0.14 * w), (CW, 0.16 * w), (NL, -0.20), (TX, -0.34), (TY, -0.34), (TZ, 1.62), (BX, -0.34 + 0.85 * w), (BY, -0.80), (BZ, 2.78), (LOW, 0.40), (GR, 0.0), (FX, 0.56), (FY, -0.30), (FZ, 1.55 - 0.15 * w)]); keys(t, &[(0.0, *q), (10.0, p), (150.0, p), (170.0, *q)]) }
        // on the bench with the stick between the knees; up with the arms at a goal
        Act::Bench | Act::Boxed => seated(m, time),
        Act::Cup => { let w = (time * 2.6).sin(); feet(with(&READY, &[(HY, 0.0), (HZ, 0.72 + 0.015 * w), (HL, 0.02), (CL, -0.10), (CR, 0.05 * w), (NL, -0.42), (NW, 0.0), (HW, 0.0), (CW, 0.0), (GR, 0.0), (FX, 0.24), (FY, -0.16), (FZ, 1.92 + 0.05 * w), (TX, -0.24), (TY, -0.16), (TZ, 1.92 + 0.05 * w), (BX, -0.24), (BY, -0.20), (BZ, 3.3)]), [0.20, -0.06, 0.0, 0.0, 0.0, 0.10], [-0.20, 0.08, 0.0, 0.0, 0.0, -0.10]) }
        // backhand: drawn back on the other side, swept through and up
        Act::Wind if m.hand => { let k = (m.wind as f32 / 12.0).min(1.0); feet(with(q, &[(HX, -0.06), (HY, 0.10), (HZ, 0.62), (HL, 0.30), (HW, -0.28), (CL, 0.60), (CW, -0.40 - 0.35 * k), (NW, -0.05), (TX, -0.06), (TY, -0.62), (TZ, 0.90), (BX, -0.62 - 0.30 * k), (BY, -0.86 + 0.42 * k), (BZ, 0.05 + 0.30 * k), (LOW, 0.55)]), [0.24, -0.22, 0.0, 0.0, 0.0, 0.0], [-0.26, 0.20, 0.0, 0.0, 0.0, -0.40]) }
        Act::Shot if m.hand => { let p = feet(with(q, &[(HX, 0.06), (HY, 0.04), (HZ, 0.62), (HL, 0.32), (HW, 0.10), (CL, 0.62), (CW, -0.10), (TX, -0.16), (TY, -0.56), (TZ, 0.96), (LOW, 0.55)]), [0.20, -0.30, 0.0, 0.0, 0.0, 0.0], [-0.30, 0.32, 0.03, 0.3, -0.1, -0.40]); let hit = with(&p, &[(BX, -0.36), (BY, -1.20)]); let thru = with(&p, &[(BX, 0.18), (BY, -1.66), (BZ, 0.32), (CW, 0.24), (HW, 0.24)]); let end = with(&p, &[(BX, 0.92), (BY, -1.28), (BZ, 1.05), (CW, 0.55), (HW, 0.36), (TX, -0.22), (TZ, 1.02), (HZ, 0.66)]); keys(t, &[(0.0, hit), (4.0, thru), (9.0, end), (14.0, end), (23.0, *q)]) }
        // a shot with somebody on his back: it comes off, he nearly falls over it
        Act::Shot if m.wobble => { let p = feet(with(q, &[(HX, -0.12), (HZ, 0.56), (HL, 0.42), (HR, -0.24), (CL, 0.74), (CR, -0.30), (CW, 0.0), (TX, -0.24), (TY, -0.52), (TZ, 0.90), (LOW, 0.56)]), [0.42, 0.42, 0.16, 0.7, 0.3, 0.5], [-0.16, -0.12, 0.0, 0.0, 0.0, 0.0]); let hit = with(&p, &[(BX, 0.28), (BY, -1.25)]); let end = with(&p, &[(BX, -0.72), (BY, -1.52), (BZ, 0.42), (CW, -0.50), (HW, -0.35)]); let trip = feet(with(&p, &[(GR, 0.0), (FX, 0.60), (FY, -0.50), (FZ, 0.66), (HR, 0.10), (CR, 0.16), (CL, 0.98), (HZ, 0.50), (TX, -0.50), (TY, -0.40), (TZ, 0.85), (BX, -1.0), (BY, -1.40), (BZ, 0.20)]), [0.30, -0.30, 0.0, 0.0, 0.0, 0.1], [-0.30, 0.40, 0.08, 0.9, 0.0, -0.2]); keys(t, &[(0.0, hit), (5.0, end), (14.0, end), (24.0, trip), (30.0, trip), (40.0, *q)]) }
        // over the dot; when he goes for the puck he lunges at it
        Act::Draw if m.wind > 0 => { let w = m.wind as f32; let p = with(q, &[(HZ, 0.49), (HL, 0.78), (CL, 1.24), (CW, -0.26), (TY, -0.70), (BX, -0.42), (BY, -1.42)]); let back = with(q, &[(HZ, 0.51), (CL, 1.18), (CW, 0.24), (BX, 0.44), (BY, -1.10)]); keys(w, &[(0.0, *q), (3.0, back), (8.0, p), (14.0, p), (22.0, with(q, &[(BY, -1.30 + 0.01 * calm)]))]) }
        Act::Give => give(m, t), Act::Sign(n) => sign(n, q, t),
        Act::Drive => { let a = m.turning; let w = (time * 1.3).sin(); let g = |a: f32| (0.19 * a.cos(), 0.12 * a.sin()); let (l, r) = (g(a), g(a + PI)); let sit = feet(with(&tall(), &[(HX, 0.0), (HY, 0.06), (HZ, 0.575), (HL, -0.04), (CL, 0.10 + 0.015 * w), (CR, 0.10 * a.clamp(-1.0, 1.0)), (NL, 0.08), (NW, m.wobble as u8 as f32 * 0.0 + m.push), (FX, l.0 + 0.150), (FY, -0.34 - l.1 * 1.2), (FZ, 1.085 + l.1), (TX, r.0 - 0.150), (TY, -0.34 - r.1 * 1.2), (TZ, 1.085 + r.1), (BX, 0.5), (BY, 0.5), (BZ, 0.25)]), [0.20, -0.44, 0.0, 0.0, 0.0, 0.12], [-0.20, -0.42, 0.0, 0.0, 0.0, -0.12]);
            let hi = (time * 9.0).sin(); let wave = with(&sit, &[(TX, -0.42 - 0.13 * hi), (TY, -0.20), (TZ, 1.74 + 0.03 * hi.abs()), (BY, 1.2), (BZ, 0.2), (CR, 0.04 * hi), (NW, m.push)]); between(&sit, &wave, m.breath) }
        _ => return feats::pose(m, q, t, time),
    })
}
/// upright, the arms at his sides
fn tall() -> Pose { feet(with(&READY, &[(HX, 0.0), (HY, 0.03), (HZ, 0.735), (HL, 0.02), (HR, 0.0), (HW, 0.0), (CL, 0.05), (CR, 0.0), (CW, 0.0), (NL, 0.02), (NW, 0.0), (GR, 0.0), (FX, 0.50), (FY, -0.06), (FZ, 0.80), (TX, -0.50), (TY, -0.06), (TZ, 0.80), (BX, 0.0), (BY, 0.0), (BZ, 0.0)]), [0.19, -0.05, 0.0, 0.0, 0.0, 0.18], [-0.19, 0.05, 0.0, 0.0, 0.0, -0.18]) }
/// bent over the dot with the puck in his right hand; when it is let go the hand springs back
fn give(m: &Skater, t: f32) -> Pose {
    let hold = feet(with(&tall(), &[(HY, 0.26), (HZ, 0.62), (HL, 0.52), (CL, 0.86), (CW, 0.24), (NL, 0.10), (FX, 0.34), (FY, 0.30), (FZ, 0.98), (TX, -0.10), (TY, -0.66), (TZ, 1.18), (BY, 0.7), (BZ, 0.15)]), [0.27, 0.04, 0.0, 0.0, 0.0, 0.25], [-0.27, 0.16, 0.0, 0.0, 0.0, -0.25]);
    let low = with(&hold, &[(TZ, 1.12), (TY, -0.70)]); let up = with(&hold, &[(TX, -0.30), (TY, -0.46), (TZ, 1.36), (CL, 0.62), (HY, 0.32), (BY, 0.2)]); if m.wind > 0 { keys(m.wind as f32, &[(0.0, hold), (3.0, low), (12.0, up), (40.0, up)]) } else { keys(t, &[(0.0, with(&tall(), &[(TY, -0.40), (TZ, 1.10)])), (16.0, hold)]) }
}
/// the signs. First the whistle, then the sign for as long as the clock stands
fn sign(n: u8, q: &Pose, t: f32) -> Pose {
    use crate::law::*; let s = tall(); let blow = with(&s, &[(TX, -0.115), (TY, -0.36), (TZ, 1.415), (BY, 0.9), (BZ, 0.10), (CL, 0.02), (NL, 0.0), (FX, 0.42), (FY, -0.10), (FZ, 0.84)]);
    // a beat that begins when the sign does
    let t0 = 34.0; let u = (t - t0).max(0.0); let wave = |every: f32| 0.5 - 0.5 * (u / every * TAU).cos(); let hit = |every: f32| { let k = (u / every).fract(); if k < 0.45 { ease(k / 0.45) } else if k < 0.62 { 1.0 - ((k - 0.45) / 0.17).powi(2) } else { 0.0 } };
    if n == ARM { return with(q, &[(TX, -0.32), (TY, -0.05), (TZ, 1.92 + (q[HZ] - 0.69)), (BY, 0.4), (BZ, 0.0), (CL, q[CL] * 0.6), (CR, -0.04), (NW, q[NW])]); }
    if n == WASH { let k = (t / 24.0).min(3.0); let c = 0.5 + 0.5 * (k * TAU).cos(); let near = with(q, &[(FX, -0.10), (FY, -0.44), (FZ, 1.10), (TX, 0.10), (TY, -0.48), (TZ, 1.04), (BX, 0.6), (BY, 0.6), (BZ, 0.6), (CL, 0.28)]); let far = with(q, &[(FX, 0.86), (FY, -0.16), (FZ, 1.20), (TX, -0.86), (TY, -0.16), (TZ, 1.20), (BX, 0.6), (BY, 0.6), (BZ, 0.5), (CL, 0.18)]); return keys(t, &[(0.0, *q), (8.0, between(&far, &near, c)), (66.0, between(&far, &near, c)), (76.0, *q)]); }
    let p = match n {
        // points along the blue line; at the goal
        OFFSIDE => with(&s, &[(TX, -0.27), (TY, -0.62), (TZ, 1.30), (BY, 0.9), (CW, 0.10), (NL, 0.0)]),
        GOAL_ => with(&s, &[(TX, -0.24), (TY, -0.60 - 0.02 * wave(40.0)), (TZ, 1.06), (BY, 0.9), (CW, 0.18), (CL, 0.14), (NL, 0.06)]),
        ICING => with(&s, &[(FX, -0.14), (FY, -0.33), (FZ, 1.10), (TX, 0.13), (TY, -0.39), (TZ, 1.05), (BX, 0.3), (BY, 0.3), (BZ, 0.25), (CL, 0.0)]),
        INTERFERENCE => with(&s, &[(FX, -0.17), (FY, -0.37), (FZ, 1.27), (TX, 0.17), (TY, -0.43), (TZ, 1.27), (BX, 0.9), (BY, 0.9), (BZ, 0.0)]),
        PENALTY_SHOT => with(&s, &[(FX, -0.07), (FY, -0.02), (FZ, 1.90), (TX, 0.07), (TY, -0.07), (TZ, 1.88), (BX, 0.4), (BY, 0.4), (BZ, 0.45), (CL, -0.04), (NL, -0.05)]),
        // pulls with both hands; holds his own wrist
        HOOKING => { let k = wave(34.0); with(&s, &[(FX, 0.12), (FY, mix(-0.60, -0.34, k)), (FZ, mix(1.08, 1.00, k)), (TX, -0.12), (TY, mix(-0.62, -0.36, k)), (TZ, mix(1.12, 1.04, k)), (BX, 0.5), (BY, 0.5), (BZ, 0.0), (CL, mix(0.18, 0.02, k)), (HY, mix(0.02, 0.08, k))]) }
        HOLDING => { let k = wave(46.0) * 0.03; with(&s, &[(FX, 0.05), (FY, -0.38), (FZ, 1.24 + k), (TX, -0.10), (TY, -0.40), (TZ, 1.05 + k), (BX, 0.2), (BY, 0.7), (BZ, 0.10)]) }
        STOP => with(&s, &[(TX, -0.115), (TY, -0.36), (TZ, 1.415), (BY, 0.9), (BZ, 0.10), (FX, 0.27), (FY, -0.03), (FZ, 1.93), (BX, 0.0)]),
        // slaps his leg; chops at his forearm
        TRIPPING => { let k = hit(40.0); feet(with(&s, &[(HX, 0.07), (HR, 0.10), (HZ, 0.74), (CL, 0.52), (CR, -0.10), (CW, -0.10), (NL, 0.05), (TX, mix(-0.24, -0.36, k)), (TY, mix(-0.36, -0.30, k)), (TZ, mix(0.62, 0.92, k)), (BY, 0.5), (FX, 0.56), (FY, -0.06), (FZ, 0.96)]), [0.13, 0.02, 0.0, 0.0, 0.0, 0.15], [-0.20, -0.16, 0.20, 0.10, 0.0, -0.1]) }
        SLASHING => { let k = hit(34.0); with(&s, &[(FX, 0.06), (FY, -0.52), (FZ, 1.05), (BX, 0.9), (TX, mix(-0.01, -0.12, k)), (TY, -0.45), (TZ, mix(1.12, 1.44, k)), (BY, 0.2), (BZ, 0.1), (CL, 0.10)]) }
        // both fists forward from the chest; taps his elbow
        CROSS => { let k = wave(38.0); with(&s, &[(FX, 0.17), (FY, mix(-0.34, -0.66, k)), (FZ, mix(1.24, 1.18, k)), (TX, -0.17), (TY, mix(-0.34, -0.66, k)), (TZ, mix(1.24, 1.18, k)), (BX, 0.8), (BY, 0.8), (BZ, 0.35), (CL, mix(0.0, 0.14, k))]) }
        ELBOW => { let k = hit(32.0); with(&s, &[(FX, 0.30), (FY, -0.46), (FZ, 1.18), (BX, 0.3), (TX, mix(0.31, 0.12, k)), (TY, mix(-0.27, -0.42, k)), (TZ, mix(1.08, 1.10, k)), (BY, 0.6), (BZ, 0.55), (CW, 0.06), (NW, 0.18)]) }
        // one fist above the other before his forehead; fist into the open hand
        HIGH => with(&s, &[(FX, -0.12), (FY, -0.46), (FZ, 1.26), (TX, -0.22), (TY, -0.42), (TZ, 1.47), (BX, 0.7), (BY, 0.7), (BZ, 0.35)]),
        BOARDING => { let k = hit(34.0); with(&s, &[(FX, 0.10), (FY, -0.44), (FZ, 1.10), (BX, 0.9), (TX, mix(-0.09, -0.34, k)), (TY, mix(-0.46, -0.44, k)), (TZ, mix(1.12, 1.16, k)), (BY, 0.9), (BZ, 0.45)]) }
        // the fists go round each other; one fist out to the side
        CHARGING => { let a = u / 26.0 * TAU; let (y, z) = (0.10 * a.cos(), 0.10 * a.sin()); with(&s, &[(FX, 0.06), (FY, -0.44 + y), (FZ, 1.12 + z), (TX, -0.06), (TY, -0.44 - y), (TZ, 1.12 - z), (BX, 0.6), (BY, 0.6), (BZ, 0.65)]) }
        _ => { let k = hit(46.0); with(&s, &[(TX, mix(-0.86, -0.52, k)), (TY, mix(-0.10, -0.20, k)), (TZ, mix(1.28, 1.18, k)), (BY, 0.5), (BZ, 0.15), (NW, -0.35), (CW, -0.10)]) }
    };
    let first = if n == GOAL_ || n == STOP { 6.0 } else { t0 }; keys(t, &if n == GOAL_ || n == STOP { vec![(0.0, *q), (first + 8.0, p)] } else { vec![(0.0, *q), (8.0, blow), (24.0, blow), (first, p)] })
}
/// what a goalkeeper does when he has nothing to do: stretches, knocks the snow off his pads
pub fn limber(kind: u8, q: &Pose, t: f32) -> Pose {
    if kind == 0 {
        let down = with(q, &[(HZ, 0.52), (CL, 0.86), (FX, 0.52), (FY, -0.62), (FZ, 0.55), (TX, -0.40), (TY, -0.62), (TZ, 0.60)]); let up = with(q, &[(HZ, 0.68), (HL, 0.12), (HY, 0.06), (CL, 0.05), (CR, 0.16), (NL, -0.12), (TX, -0.40), (TY, -0.18), (TZ, 1.74), (BX, -0.30), (BY, -0.55), (BZ, 2.25), (FX, 0.52), (FY, -0.30), (FZ, 0.86)]); let wide = with(&up, &[(CR, 0.0), (TX, -0.78), (TZ, 1.42), (BX, -1.45), (BY, -0.65), (BZ, 1.40), (FX, 0.82), (FY, -0.20), (FZ, 1.46)]);
        keys(t, &[(0.0, *q), (8.0, down), (17.0, down), (26.0, up), (33.0, wide), (41.0, wide), (49.0, *q)])
    } else {
        let low = feet(with(q, &[(HZ, 0.46), (HY, 0.22), (HL, 0.50), (CL, 0.70)]), [0.56, -0.02, 0.0, 0.0, -0.1, 0.5], [-0.56, -0.02, 0.0, 0.0, 0.1, -0.5]); let left = with(&low, &[(HX, 0.12), (BX, 0.52), (BY, -0.92), (BZ, 0.28), (TX, -0.06), (TY, -0.56), (TZ, 0.72)]); let right = with(&low, &[(HX, -0.12), (BX, -0.60), (BY, -0.90), (BZ, 0.28), (TX, -0.40), (TY, -0.44), (TZ, 0.76)]); let glove = with(&low, &[(HZ, 0.60), (CL, 0.30), (CR, 0.14), (FX, 0.52), (FY, -0.36), (FZ, 1.62), (NL, -0.10)]);
        keys(t, &[(0.0, *q), (8.0, left), (13.0, low), (20.0, right), (26.0, low), (34.0, glove), (41.0, glove), (49.0, *q)])
    }
}
/// the body as one piece: turned forwards, turned about itself, lifted
pub fn whole(m: &Skater, t: f32) -> (f32, f32, f32) {
    let hop = |a: f32, b: f32, h: f32| { let k = ((t - a) / (b - a)).clamp(0.0, 1.0); 4.0 * h * k * (1.0 - k) };
    match m.act {
        Act::Heels => { let k = ((t - 2.0) / 25.0).clamp(0.0, 1.0); (TAU * k * k * (3.0 - 2.0 * k), 0.0, hop(1.0, 28.0, 0.80)) }
        Act::Over => { let k = ((t - 3.0) / 41.0).clamp(0.0, 1.0); (if m.kind & 2 == 0 { TAU } else { -TAU } * k * k * (3.0 - 2.0 * k), 0.0, hop(0.0, 44.0, 1.25) + 0.20 * (t / 44.0).min(1.0)) }
        Act::Boxed | Act::Bench => (0.0, 0.0, 0.20),
        Act::Spin => { let k = (t / 30.0).clamp(0.0, 1.0); (0.0, if m.kind & 1 == 0 { TAU } else { -TAU } * (1.0 - (1.0 - k) * (1.0 - k)), 0.0) }
        _ => feats::whole(m, t),
    }
}
