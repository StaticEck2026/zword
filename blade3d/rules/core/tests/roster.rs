//! The players: made up, each different, and what they are good at shows on the ice.
use rink_core::{body::*, game::*, math::*, roster::*};
#[test] fn everybody_is_somebody() {
    let mut names = std::collections::HashSet::new(); let mut n = [0u32; 7]; let mut right = 0;
    for t in 0..2 { for l in 0..2 { for r in 0..6 { let p = player(t, r, l); if r == 0 { assert!(p.good() > 0.4 && p.good() < 0.7, "{} {}", p.name, p.good()); continue; } assert!(names.insert(p.name)); assert!((165..205).contains(&p.cm) && (70..115).contains(&p.kg) && (18..42).contains(&p.age)); right += p.right as u32; for v in p.is { assert!(v < 7); n[v as usize] += 1; }
        println!("{:18} {:12} {} {:?} all in all {}", p.name, p.from, if p.right { "R" } else { "L" }, p.is, p.all(r)); } } }
    // as widely spread as in the classic, where most are 2 to 4
    let all: u32 = n.iter().sum(); assert!((n[2] + n[3] + n[4]) as f32 / all as f32 > 0.6, "{n:?}"); assert!((4..=9).contains(&right));
}
/// the mirror: a man with the blade on his right does exactly what the other does, seen the other way round
#[test] fn right_is_left_in_a_mirror() {
    let j = Joints::new(&MAN); let mut worst = 0.0f32;
    for act in [Act::Free, Act::Wind, Act::Shot, Act::Poke, Act::Burst, Act::Draw, Act::Bench] {
        let g = Game::teams(5, 5, true); let mut a = g.men[1].clone(); a.card = Card::PLAIN; a.act = act; a.side = 1.0; a.p = v2(2.0, 1.0); a.v = v2(6.0, 2.0); a.face = 0.4; a.drive = 0.4; a.push = 1.0; a.turning = 1.2; let mut b = a.clone(); b.card.right = true; b.side = -1.0; b.p.y = -1.0; b.v.y = -2.0; b.face = -0.4; b.drive = -0.4; b.turning = -1.2; b.kind ^= 1; // (the foot he sets off with too)
        let (mut x, mut y) = (Body::new(), Body::new()); y.step(&b, b.p, b.face, None, 0.0, 0.0, &MAN, &j); for _ in 0..8 { x.step(&a, a.p, a.face, None, 0.0, 0.1, &MAN, &j); } x.step(&a, a.p, a.face, None, 0.0, 0.0, &MAN, &j);
        for t in 0..60 { a.t = t; b.t = t; a.beat = t as f32 * 0.03; b.beat = a.beat; x.step(&a, a.p, a.face, None, 0.0, 1.0 / 60.0, &MAN, &j); y.step(&b, b.p, b.face, None, 0.0, 1.0 / 60.0, &MAN, &j);
            for i in 0..18 { let k = match i { 5 | 6 | 7 | 11 | 12 | 13 => i + 3, 8 | 9 | 10 | 14 | 15 | 16 => i - 3, _ => i }; let (p, q) = (x.bones[i].1, y.bones[k].1); worst = worst.max((p - v3(-q.x, q.y, q.z)).len()); assert!((y.bones[k].0.0.cross(y.bones[k].0.1) - y.bones[k].0.2).len() < 1e-3); } } }
    println!("largest difference {worst}"); assert!(worst < 1e-3);
}
#[test] fn the_numbers_count() {
    // speed: how fast flat out; stamina: how fast after 40 seconds of it
    let run = |c: Card, s: f32| { let mut g = Game::new(0, 0); g.men[0].card = c; g.drop_puck(); g.draw = 0; let mut far = 0.0; let mut last = 0.0; for i in 0..(s * 60.0) as u32 { let a = i as f32 * 0.012; g.holder = None; g.puck.p = v3(28.0, 0.0, 11.0); g.run(1.0 / 60.0, Pad { stick: v2(a.cos(), a.sin()), held: 0 }); far = g.men[0].v.len(); last = g.men[0].breath; } (far, last) };
    let base = Card::PLAIN; let (slow, fast) = (run(Card { speed: 0.42 + 0.12, ..base }, 6.0).0, run(Card { speed: 0.42 + 0.30, ..base }, 6.0).0); println!("speed 2: {slow:.1}  5: {fast:.1} m/s"); assert!(fast > slow + 0.7);
    let (weak, strong) = (run(Card { stay: 1.0 / 6.0, ..base }, 40.0), run(Card { stay: 5.0 / 6.0, ..base }, 40.0)); println!("after 40 s, stamina 1: {weak:?}  5: {strong:?}"); assert!(weak.0 < strong.0 - 0.5 && strong.1 > 0.9);
    let hard = |p: f32| { let mut g = Game::new(0, 0); g.men[0].card.power = p; g.drop_puck(); g.draw = 0; g.men[0].p = v2(10.0, 0.0); g.men[0].face = 0.0; g.holder = Some(0); let mut top = 0.0f32; for i in 0..60 { g.run(1.0 / 60.0, Pad { stick: v2(1.0, 0.0), held: if i < 20 { C } else { 0 } }); if g.holder.is_none() && i > 5 { top = top.max(g.puck.v.x.hypot(g.puck.v.z)); } } top }; let (a, b) = (hard(0.91), hard(1.06)); println!("shot power 0: {a:.1}  5: {b:.1} m/s"); assert!(b > a * 1.1);
}
