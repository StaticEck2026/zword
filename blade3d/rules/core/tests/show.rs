//! What belongs to the evening round the match: the teams coming out, the shoot-out, everybody's own celebration, the gloves along the bench.
use rink_core::{duel::*, extra::*, game::*, law::BLUE, math::*, parade, party::*, rink::*};
fn seed(g: &mut Game, s: u32) { g.dice = Dice(s.wrapping_mul(2654435761) ^ 0x5bd1e995 | 1); for _ in 0..4 { g.dice.next(); } }
#[test] fn the_home_team_comes_out() {
    for flip in [false, true] {
        let mut g = Game::teams(5, 5, true); g.match_of(5 * 3600); if flip { for m in g.men.iter_mut() { m.way = -m.way; } } g.enter(); assert!(g.parade.is_some());
        let (mut near, mut wall_at, mut quick, mut turn, mut t) = (9.0f32, 9.0f32, 0.0f32, 0.0f32, 0); let mut last: Vec<(V2, f32)> = g.men.iter().map(|m| (m.p, m.face)).collect(); let mut ice = 0;
        while g.parade.is_some() { g.step(Pad::default()); t += 1; assert!(t < 60 * 40, "they never get there");
            for i in 0..12 { let m = &g.men[i]; if m.p.x.abs() < LONG { ice = ice.max(1); wall_at = wall_at.min(if m.p.x > 27.0 && m.p.y.abs() < 2.0 { 9.0 } else { wall(m.p).0 }); } for k in 0..i { let d = (m.p - g.men[k].p).len(); if m.p.x < 31.0 && g.parade.is_some() { if d < 0.5 { println!("{} {} {:?} {} {} {:?} t {t}", m.team, m.role, m.p, g.men[k].team, g.men[k].role, g.men[k].p); } near = near.min(d); } } if g.parade.is_some() { quick = quick.max((m.p - last[i].0).len() * 60.0); turn = turn.max(wrap(m.face - last[i].1).abs()); } last[i] = (m.p, m.face);
                // nobody through a goal
                for s in [-1.0f32, 1.0] { let q = m.p - v2(s * (GOAL + 0.5), 0.0); assert!(q.x.abs() > 0.9 || q.y.abs() > 1.3 || m.role == 0 && g.parade.is_none(), "{} in the goal at {:?}", m.role, m.p); } } 
            if g.parade.as_ref().is_some_and(|q| q.still == 1) { for m in &g.men { assert!((m.p.x.abs() - BLUE - 0.35).abs() < 0.3 && m.p.y.abs() < 5.5, "not on his line: {:?}", m.p); assert!(m.p.x * g.way(m.team) < 0.0); } } }
        println!("{t} ticks ({:.1} s), nearest {near:.2}, to the boards {wall_at:.2}, fastest {quick:.1} m/s, turning {turn:.3}", t as f32 / 60.0); assert!(near > 0.9 && wall_at > 0.55 && quick < 9.5 && turn < 0.14); assert!(g.draw > 0 && g.holder.is_none()); let b = g.time.clock; for _ in 0..600 { let p = rink_core::bot::think(&g, g.you); g.step(p); } assert!(g.time.clock < b, "no face-off afterwards");
    }
    // a button ends it
    let mut g = Game::teams(5, 5, true); g.match_of(3600); g.enter(); for _ in 0..40 { g.step(Pad::default()); } g.step(Pad { stick: v2(0.0, 0.0), held: 1 }); assert!(g.parade.is_none() && g.draw > 0); let _ = parade::GATE;
}
#[test] fn shoot_outs() {
    let runs: Vec<_> = (0..24u32).map(|s| std::thread::spawn(move || { let mut g = Game::teams(5, 5, true); seed(&mut g, s + 1); g.match_of(5 * 3600); g.think_with(1023); g.cheers = s % 2 == 0; g.score = [2, 2]; g.duel_now(); let mut t = 0; let (mut shots, mut alone) = (0, 0);
        while g.time.stage == Stage::Play { let p = rink_core::bot::think(&g, g.you); g.step(p); t += 1; for q in g.told.drain(..) { if matches!(q.0, Tell::Next) { shots += 1; } if matches!(q.0, Tell::Tried) { alone += 1; } } assert!(t < 60 * 60 * 12, "seed {s}: no end"); }
        let d = g.time.duel.clone().unwrap(); (g.score, d.won.unwrap(), d.shots.clone(), t, shots, alone, d.by) })).collect();
    let (mut hit, mut all, mut long) = (0, 0, 0); for r in runs { let (score, won, shots, t, n, a, by) = r.join().unwrap(); assert_eq!(score[won as usize], 3); assert_eq!(score[1 - won as usize], 2); assert_eq!(n, a); assert_eq!(n, shots[0].len() + shots[1].len()); assert!(shots[0].len().abs_diff(shots[1].len()) < 2); assert!(by[0].len() == shots[0].len()); hit += shots.iter().flatten().filter(|q| **q).count(); all += n; long = long.max(t); println!("{shots:?} {won} {:.0} s", t as f32 / 60.0); }
    println!("{hit} of {all} in, {:.1} attempts, longest {:.0} s", all as f32 / 24.0, long as f32 / 60.0); let k = hit as f32 / all as f32; assert!((0.15..0.6).contains(&k), "{k}");
}
#[test] fn how_a_draw_ends() {
    for (decide, want) in [(DRAW, false), (SHOTS, true), (ON, true)] { let mut shoot = 0; for s in 0..6 { let mut g = Game::teams(5, 5, true); seed(&mut g, s + 40); g.match_of(1200); g.time.decide = decide; let mut t = 0; while g.time.stage != Stage::Done { let p = rink_core::bot::think(&g, g.you); g.step(p); if g.time.stage == Stage::Break { g.go_on(); } t += 1; assert!(t < 60 * 60 * 90); if g.time.period < 3 { g.score = [0, 0]; } } shoot += g.time.duel.is_some() as u32; assert!(!want || g.score[0] != g.score[1], "{decide}: a draw"); } println!("{decide}: {shoot} of 6 by shoot-out"); }
}
#[test] fn his_own_way_and_the_gloves() {
    let mut own_n = 0; let mut n = 0; for s in 0..40 { let mut g = Game::teams(5, 5, true); seed(&mut g, s + 7); g.match_of(5 * 3600); g.cheers = true; for _ in 0..1500 { let p = rink_core::bot::think(&g, g.you); g.step(p); } if g.pause > 0 || g.draw > 0 { continue; } g.goal_now((s % 2) as usize); let Some(q) = g.party else { continue; }; n += 1; let m = &g.men[q.by]; own_n += (own(m.team, m.own, m.line) == q.what) as u32;
        for _ in 0..240 { g.step(Pad::default()); } g.taps(); let b = bench(q.team); let mut met = vec![false; 12]; let mut near = 9.0f32; let mut wait = 0; while g.draw == 0 { g.step(Pad::default()); wait += 1; for i in 0..12 { let m = &g.men[i]; if m.team == q.team && m.kind == K_BUMP && m.act == Act::Joy && (b.0.min(b.1)..b.1.max(b.0)).contains(&m.p.x) && m.p.y < -11.5 { met[i] = true; } for k in 0..i { if g.party.is_some() && m.team == q.team && g.men[k].team == q.team && m.role != 0 && g.men[k].role != 0 { near = near.min((m.p - g.men[k].p).len()); } } } assert!(wait < 900); }
        let k = met.iter().filter(|q| **q).count(); assert!(k >= 4, "seed {s}: only {k} along the bench"); assert!(near > 0.45, "{near}"); if s < 4 { println!("{k} gloves, face-off after {:.1} s, nearest {near:.2}", wait as f32 / 60.0); } }
    println!("his own way {own_n} of {n}"); assert!(own_n * 2 > n && own_n < n);
}
