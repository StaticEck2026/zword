//! The play seen from straight above, as text for a drawing: `above SEED FROM TO EVERY [bits]`
use rink_core::{bot, extra::Stage, game::*, mind::*};
fn main() {
    let a: Vec<u32> = std::env::args().skip(1).map(|v| v.parse().unwrap()).collect(); let mut g = Game::teams(5, 5, true); g.dice = Dice(a[0] * 7919 + 11); g.mood = a[0] * 31; g.laws(true, true, true); g.watch = true; g.think_with(a.get(4).copied().unwrap_or(1023) as u16); g.match_of(300 * 60);
    for t in 0..a[2] * 6 { let y = g.you; let p = bot::think(&g, y); g.step(p); g.told.clear(); if g.time.stage != Stage::Play { g.go_on(); }
        if t >= a[1] * 6 && (t - a[1] * 6) % a[3] == 0 { let f = |p: &Plan| format!("{:?} {}", p.phase, p.shape.name()); println!("F {} {}|{}|{} {} {}", g.tick, f(&g.plans[0]), f(&g.plans[1]), g.score[0], g.score[1], if g.pause > 0 { "pause" } else if g.scrum.is_some() { "scrum" } else { "" }); println!("P {} {} {}", g.puck.p.x, g.puck.p.z, g.puck.p.y); for (i, m) in g.men.iter().enumerate() { let q = g.minds.get(i).copied().unwrap_or_default(); println!("M {} {} {} {} {} {} {} {} {:?} {} {} {:?}", m.team, m.role, m.p.x, m.p.y, m.face, (g.holder == Some(i)) as u8, q.to.x, q.to.y, q.job, m.v.x, m.v.y, m.act); } } }
}
use rink_core::math::Dice;
