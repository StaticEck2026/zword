//! what a sixtieth of a second costs: the rules by themselves, then with all the bodies
use rink_core::{body::{*, solid::*}, bot, game::*, math::*};
fn main() {
    let j = Joints::new(&MAN); for with in [false, true, false, true] { let mut g = Game::teams(5, 5, true); g.dice = Dice(5); g.laws(true, true, true); g.watch = true; g.match_of(3 * 3600); let mut b: Vec<_> = g.men.iter().map(|_| Body::new()).collect(); let t0 = std::time::Instant::now(); let n: usize = std::env::args().nth(1).and_then(|a| a.parse().ok()).unwrap_or(6000); let mut sum = 0.0f64;
        for _ in 0..n { let y = g.you; g.step(bot::think(&g, y)); g.told.clear(); if !with { continue; }
            let there = gather(g.men.iter().zip(&b).map(|(m, b)| (m, b, m.p, m.face))); for i in 0..g.men.len() { b[i].among(i, &g.men[i], g.men[i].p, g.men[i].face, &there); let m = &g.men[i]; b[i].step(m, m.p, m.face, (g.holder == Some(i)).then_some(g.puck.p), 0.0, TICK, &MAN, &j); sum += b[i].bones[6].1.z as f64; } }
        println!("bodies {with}: {:.3} ms, sum {sum:.9}", t0.elapsed().as_secs_f64() * 1000.0 / n as f64); } }
