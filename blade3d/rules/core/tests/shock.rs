//! A push runs through him and he takes it up again: which way he gives way, how far, and that he stands as before soon after.
use rink_core::{body::*, game::*, math::*};
/// head, chest, hips and the lower foot after so many seconds; `right`: a right-handed man
fn push(v: V2, high: f32, at: V2, right: bool, secs: f32) -> Vec<([V3; 4], f32, [V3; 2])> {
    let j = Joints::new(&MAN); let mut g = Game::teams(5, 5, true); let i = g.men.iter().position(|m| m.role == 4).unwrap(); let m = &mut g.men[i]; m.card.right = right; m.act = Act::Free; m.v = v2(0.0, 0.0); m.face = 0.0; m.p = v2(0.0, 0.0); m.push = 0.0; let mut b = Body::new();
    for t in 0..90 { m.t = t; b.step(m, m.p, 0.0, None, 0.0, 1.0 / 60.0, &MAN, &j); } let n = m.jolt.n; m.jolt = rink_core::bump::Jolt { v, high, side: at.dot(V2::turned(m.face).left()), n: n + 1 }; let mut o = vec![];
    for t in 0..(secs * 60.0) as u32 { m.t = 90 + t as u16; b.step(m, m.p, 0.0, None, 0.0, 1.0 / 60.0, &MAN, &j); o.push(([b.bones[4].1, b.bones[2].1, b.bones[0].1, b.bones[13].1], b.shock.off(), [b.bones[7].1, b.bones[10].1])); } o
}
#[test] fn it_runs_through_him() {
    for right in [false, true] { for (what, v, axis, way) in [("from his right", v2(0.0, -4.0), 0, 1.0f32), ("from his left", v2(0.0, 4.0), 0, -1.0), ("from in front", v2(-4.0, 0.0), 1, 1.0), ("from behind", v2(4.0, 0.0), 1, -1.0)] { let (a, b) = (push(v, 1.15, v2(0.2, 0.0), right, 1.8), push(v2(0.0, 0.0), 1.15, v2(0.2, 0.0), right, 1.8)); let d = |t: usize, k: usize| { let q = a[t].0[k] - b[t].0[k]; if axis == 0 { q.x } else { q.y } };
        let best = (0..a.len()).map(|t| d(t, 1) * way).fold(0.0, f32::max); let peak = (0..a.len()).max_by(|x, y| (d(*x, 1) * way).total_cmp(&(d(*y, 1) * way))).unwrap(); let end = (0..4).map(|k| (a[a.len() - 1].0[k] - b[a.len() - 1].0[k]).len()).fold(0.0, f32::max); let jump = (1..a.len()).map(|t| (a[t].0[0] - a[t - 1].0[0]).len() * 60.0).fold(0.0, f32::max);
        let hands = (0..a.len()).map(|t| ((a[t].2[0] - a[t].2[1]).len() - (b[t].2[0] - b[t].2[1]).len()).abs()).fold(0.0, f32::max);
        println!("{what} {}: chest goes {best:.2} m after {:.2} s, head at most {jump:.1} m/s, hands {hands:.3} nearer or further, {end:.3} off at the end", if right { "right" } else { "left" }, peak as f32 / 60.0); assert!(best > 0.05 && best < 0.45 && end < 0.02 && jump < 7.0, "{what}"); } }
}
