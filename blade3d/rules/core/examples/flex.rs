use rink_core::{body::*, game::*, math::*};
fn main() { let right = std::env::var("RIGHT").is_ok(); let hold: usize = std::env::var("HOLD").ok().and_then(|v| v.parse().ok()).unwrap_or(24);
    let mut g = Game::new(1, 1); g.men[1].p = v2(-25.0, 9.0); let m = &mut g.men[0]; m.p = v2(8.0, 0.0); m.face = 0.0; m.drive = 0.0; m.v = v2(5.0, 0.0); m.card.right = right; g.holder = Some(0); g.you = 0; g.draw = 0;
    let j = Joints::new(&MAN); let mut b = Body::new(); let mut was = v3(0.0, 0.0, 0.0);
    for t in 0..(40 + hold + 40) { let held = if t >= 40 && t < 40 + hold { C } else { 0 }; g.step(Pad { stick: v2(1.0, 0.0), held }); let (p, f) = g.place(0); let puck = (g.holder == Some(0)).then(|| g.puck_at()); b.step(&g.men[0], p, f, puck, g.left, TICK, &MAN, &j);
        let (m, o) = b.bones[17]; let tip = o + m * v3(0.0, -0.18, -1.45); let v = (tip - was) * 60.0; was = tip; let x = m * v3(1.0, 0.0, 0.0);
        if t > 38 { println!("{t} {:?} {} tip l {:.2} f {:.2} z {:.2}  v {:.1} {:.1} {:.1}  face x ({:.2} {:.2} {:.2}) v along it {:.1} bend {:.3} {:?}", g.men[0].act, g.men[0].t, tip.x, -tip.y, tip.z, v.x, -v.y, v.z, x.x, -x.y, x.z, v.dot(x), b.flex(), g.told.iter().map(|q| (q.0, q.2, g.holder)).collect::<Vec<_>>()); } g.told.clear(); } }
