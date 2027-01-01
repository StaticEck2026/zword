//! lifts [MINUTES]: does a stick that lifts another really meet it? The nearest the two shafts come to each other while it goes up, over whole matches
use rink_core::{body::{*, solid::*}, bot, extra::*, game::*, math::*, mind, doll};
fn look(seed: u32, minutes: u32) -> Vec<(f32, f32, f32, f32, String)> {
    let j = Joints::new(&MAN); let mut g = Game::teams(5, 5, true); g.dice = Dice(seed); g.laws(true, true, true); g.watch = true; g.think_with(mind::ALL); g.match_of(3 * 3600); let mut b: Vec<_> = g.men.iter().map(|_| Body::new()).collect(); let mut o = vec![]; let mut now = vec![None; g.men.len()];
    for _ in 0..3600 * minutes { let y = g.you; g.step(bot::think(&g, y)); g.told.clear(); if g.time.stage != Stage::Play { break; }
        let there = gather(g.men.iter().zip(&b).map(|(m, b)| (m, b, m.p, m.face))); for i in 0..g.men.len() { b[i].among(i, &g.men[i], g.men[i].p, g.men[i].face, &there); let m = &g.men[i]; b[i].step(m, m.p, m.face, (g.holder == Some(i)).then_some(g.puck.p), 0.0, TICK, &MAN, &j); }
        let was = std::mem::take(&mut g.limbs); g.limbs = (0..g.men.len()).map(|i| b[i].limbs(was.get(i).map(|w| (w, TICK)))).collect(); g.rods = b.iter().map(|b| b.rod_at()).collect();
        let rod = |i: usize| { let m = &g.men[i]; let s = doll::stand(&b[i].bones, m.p, m.face); let q: [(M3, V3); 18] = std::array::from_fn(|k| (s[k].0.m(), s[k].1)); shaft(&q, 1.38) };
        for i in 0..g.men.len() { let m = &g.men[i]; if m.act != Act::Lift { if let Some((_, e)) = now[i].take() { o.push(e); } continue; } if now[i].is_none() { let Some(h) = m.tie else { continue; }; now[i] = Some((h, (9.0f32, 0.0, (m.p - g.men[h].p).len(), wrap((g.puck.flat() - m.p).angle() - m.face), String::new()))); }
            let (h, e) = now[i].as_mut().unwrap(); if !(5..=12).contains(&m.t) { continue; } if let (Some(a), Some(c)) = (rod(i), rod(*h)) { let d = a.apart(&c); if d < e.0 { e.0 = d; e.1 = a.b.z; } } if matches!(m.t, 5 | 9 | 12) { let o = &g.men[*h]; let sp = m.p + m.spot; let bl = rod(i).map_or(V2::default(), |s| v2(s.b.x, -s.b.y)); let fo = rod(*h).map_or(V2::default(), |s| v2(s.b.x, -s.b.y)); e.4 += &format!(" | t{} {:?} has {} want {:.1},{:.1} blade {:.1},{:.1} his {:.1},{:.1} him {:.1},{:.1}", m.t, o.act, g.holder == Some(*h), m.spot.x, m.spot.y, bl.x - m.p.x, bl.y - m.p.y, fo.x - m.p.x, fo.y - m.p.y, o.p.x - m.p.x, o.p.y - m.p.y); let _ = sp; } } }
    o
}
fn main() {
    let mins: u32 = std::env::args().nth(1).and_then(|a| a.parse().ok()).unwrap_or(4); let mut l: Vec<_> = (0..4).map(|k| std::thread::spawn(move || look(k * 77 + 5, mins))).collect::<Vec<_>>().into_iter().flat_map(|t| t.join().unwrap()).collect(); l.sort_by(|a, b| a.0.total_cmp(&b.0));
    println!("{} lifts; {} % touch, {} % within 10 cm, half of them nearer than {:.2} m", l.len(), l.iter().filter(|e| e.0 < 0.03).count() * 100 / l.len().max(1), l.iter().filter(|e| e.0 < 0.1).count() * 100 / l.len().max(1), l.get(l.len() / 2).map_or(0.0, |e| e.0)); if std::env::var("SEE").is_ok() { for e in &l { println!("apart {:.2} blade up {:.2} men {:.2} angle {:.2}{}", e.0, e.1, e.2, e.3, e.4); } }
}
