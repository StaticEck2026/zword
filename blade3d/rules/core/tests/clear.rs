//! Stick, hands and legs keep out of the body: how deep the shaft goes into the trunk, by what he is doing.
use rink_core::{body::*, bot, extra::*, game::*, math::*};
use std::collections::BTreeMap;
/// the nearest two pieces come to each other
fn apart(a: V3, b: V3, c: V3, d: V3) -> f32 { let mut best = 9.0f32; for i in 0..=24 { let p = a.mix(b, i as f32 / 24.0); let u = d - c; let t = ((p - c).dot(u) / u.dot(u)).clamp(0.0, 1.0); best = best.min((p - (c + u * t)).len()); } best }
fn look(seed: u32) -> BTreeMap<String, (u32, u32, f32, u16)> {
    let j = Joints::new(&MAN); let mut g = Game::teams(5, 5, true); g.dice = Dice(seed); g.laws(true, true, true); g.watch = true; g.match_of(3 * 3600); let mut b: Vec<_> = g.men.iter().map(|_| Body::new()).collect(); let mut o = BTreeMap::new();
    for t in 0..60 * 150 { let y = g.you; g.step(bot::think(&g, y)); g.told.clear(); if g.time.stage != Stage::Play { break; }
        for i in 0..g.men.len() { let m = &g.men[i]; b[i].step(m, m.p, m.face, (g.holder == Some(i)).then_some(g.puck.p), 0.0, TICK, &MAN, &j); if t < 60 || m.kit != 0 || m.role == 0 { continue; }
            let k = &b[i].bones; if k[17].0.2.len() < 0.5 { continue; } let (top, end) = (k[17].1, k[17].1 - k[17].0.2 * 1.35); let d = apart(top, end, k[1].1, k[3].1); let name = format!("{:?}", m.act); let name = name.split(['(', ' ']).next().unwrap().to_string(); let e = o.entry(name).or_insert((0, 0, 9.0, 0)); e.0 += 1; if d < 0.115 { e.1 += 1; } if d < e.2 { e.2 = d; e.3 = m.t as u16; } } }
    o
}
#[test] fn stick_beside_the_body() {
    let r: Vec<_> = (0..8).map(|k| std::thread::spawn(move || look(k * 77 + 5))).collect(); let mut all: BTreeMap<String, (u32, u32, f32, u16)> = BTreeMap::new(); for q in r { for (n, v) in q.join().unwrap() { let e = all.entry(n).or_insert((0, 0, 9.0, 0)); e.0 += v.0; e.1 += v.1; if v.2 < e.2 { e.2 = v.2; e.3 = v.3; } } }
    let (mut n, mut bad) = (0, 0); for (k, v) in &all { n += v.0; bad += v.1; println!("{k:10} {:6} ticks, {:5.2} % with the stick in him, nearest {:.3} at tick {}", v.0, v.1 as f32 * 100.0 / v.0 as f32, v.2, v.3); } println!("{:.3} % in all", bad as f32 * 100.0 / n as f32); assert!(bad * 200 < n, "{bad} of {n}");
}
