//! After every period the sides change ends: goals, places and the bot go with it, benches and penalty boxes stay.
use rink_core::{extra::*, game::*, rink::*};
fn all(seed: u32, ends: bool) -> [[u32; 2]; 2] {
    let mut g = Game::teams(5, 5, true); g.dice = rink_core::math::Dice(seed); g.time.ends = ends; g.laws(true, true, true); g.match_of(60 * 60 * 6); let mut goals = [[0; 2]; 2]; let mut deep = [0u32; 2];
    while g.time.stage != Stage::Done {
        if g.time.stage == Stage::Break { g.go_on(); } let back = ends && g.time.period % 2 == 0; let up = if back { -1.0 } else { 1.0 };
        let you = g.you; g.step(rink_core::bot::think(&g, you));
        if g.draw == 1 { for m in &g.men { let s = if m.team == 0 { up } else { -up }; assert_eq!(m.attack(), s); assert!((m.p.x - g.spot.x) * s < 0.0 || m.banned || m.role == 0 && m.p.x * s < 0.0, "{} of {} on the wrong side", m.role, m.team); } }
        for m in &g.men { let s = if m.team == 0 { 1.0 } else { -1.0 }; if m.act == Act::Boxed || m.act == (Act::Vault { out: false }) { assert!(m.p.x * s > 0.0, "the wrong bench or box: {:?} {:?}", m.act, m.p); } if m.role == 0 && m.p.x * m.attack() < -GOAL + 9.0 { deep[m.team as usize] += 1; } }
        for (t, how, _) in g.told.drain(..) { if let Tell::Goal(s) = t { let team = how as usize; assert_eq!(s as f32, if team == 0 { up } else { -up }); goals[back as usize][team] += 1; } }
    }
    let n = g.time.goals.len() as u32; assert_eq!(n, g.score[0] + g.score[1]); assert!(deep[0] > 40000 && deep[1] > 40000, "goalkeepers at home {deep:?}"); goals
}
#[test] fn they_change_ends() {
    let r: Vec<_> = (0..4).map(|k| std::thread::spawn(move || (0..16).map(|i| all(k * 100 + i * 7 + 3, true)).collect::<Vec<_>>())).collect(); let mut sum = [[0; 2]; 2];
    for q in r { for g in q.join().unwrap() { for a in 0..2 { for b in 0..2 { sum[a][b] += g[a][b]; } } } }
    println!("goals blue:red at the usual ends {:?}, after changing {:?}", sum[0], sum[1]); assert!(sum[1][0] > 1 && sum[1][1] > 1); assert_eq!(all(5, false)[1], [0, 0]);
}
