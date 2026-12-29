//! Offside, icing, penalties: whole matches of the computer against itself with every rule on
use rink_core::{bot, extra::*, game::*, law::*, math::*, rink::*};
use std::collections::BTreeMap;
const NAMES: [&str; 17] = ["offside", "icing", "washout", "goal", "arm", "hooking", "holding", "tripping", "slashing", "cross-checking", "elbowing", "high-sticking", "boarding", "charging", "interference", "roughing", "penalty shot"];
#[test] fn whole_matches() {
    let runs: Vec<_> = (1..=48u32).map(|s| std::thread::spawn(move || {
        let mut g = Game::teams(5, 5, true); g.dice = Dice(s.wrapping_mul(2654435761) | 1); g.laws(true, true, true); g.match_of(5 * 3600); let mut n: BTreeMap<String, u32> = BTreeMap::new(); let mut quiet = 0u32; let mut longest = 0; let mut last = g.puck.flat(); let (mut close, mut hidden) = (9.0f32, 0u32); let mut ref_out = 0.0f32; let mut five = 0u32; let mut played = 0u32; let mut slow = 0u32;
        for t in 0..60 * 60 * 80u32 {
            let p = bot::think(&g, g.you); g.step(p);
            for (k, how, who) in g.told.drain(..) { let what = match k { Tell::Penalty => NAMES[how as usize].to_string(), Tell::Offside => { *n.entry(format!("offside: {} man's stick, {:?}", if g.holder.is_some() { "on a" } else { "off a" }, g.men[g.last].act)).or_default() += 1; "offside".into() } Tell::Icing => "icing".into(), Tell::Wash => "washout".into(), Tell::Arm => "arm up".into(), Tell::Back => "back on the ice".into(), Tell::Shot | Tell::Slap => "shots".into(), Tell::Pass => "passes".into(), _ => continue }; let _ = who; *n.entry(what).or_default() += 1; }
            let live = g.pause == 0 && g.draw == 0 && g.time.stage == Stage::Play; if live { played += 1; if g.on_ice(0) < 5 || g.on_ice(1) < 5 { slow += 1; } }
            for (i, m) in g.men.iter().enumerate() { assert!(m.p.x.is_finite() && m.p.x.abs() < 31.5, "{i} {:?}", m.p); assert!(wall(m.p).0 > 0.2 || m.outside(), "{t}: {i} {:?} {:?} banned {} outside", m.p, m.act, m.banned);
                if m.act == Act::Boxed { assert!(m.banned || g.pause > 0 || g.time.stage != Stage::Play, "{t}: {i} sits there for nothing"); assert!((m.p.x - box_of(m.team)).abs() < 2.0 && m.p.y > WIDE + 0.8, "{t}: {i} team {} role {} at {:?} banned {} t {} from {:?} spot {:?} serving {}", m.team, m.role, m.p, m.banned, m.t, m.from, m.spot, g.law.serving.len()); assert!(g.holder != Some(i)); }
                if live && m.banned { assert!(m.outside(), "{t}: play goes on and {i} is still on the ice {:?} {:?}", m.p, m.act); } }
            for q in 0..2u8 { let a = g.on_ice(q); assert!((3..=5).contains(&a), "{t}: {a} men"); if live { assert!(g.men.iter().any(|m| m.team == q && m.role == 4 && !m.banned), "no centre"); let mut r: Vec<u8> = g.men.iter().filter(|m| m.team == q && !m.banned && m.role != 0).map(|m| m.role).collect(); r.sort(); let l = r.len(); r.dedup(); assert_eq!(l, r.len(), "two in one place"); } }
            if live { let d = (g.official.p - g.puck.flat()).len(); if d < close { close = d; } if d > 22.0 { hidden += 1; } } ref_out = ref_out.max(-wall(g.official.p).0); assert!(!g.men[g.you].banned || g.pause > 0, "you steer a man in the box");
            if (g.puck.flat() - last).len() > 0.02 || !live { last = g.puck.flat(); quiet = 0; } else { quiet += 1; longest = longest.max(quiet); } five += 1;
            if g.time.stage == Stage::Break { g.go_on(); } if g.time.stage == Stage::Done { break; }
        }
        if g.time.stage != Stage::Done { panic!("never over"); } assert!(g.law.serving.is_empty() && g.men.iter().all(|m| !m.banned)); (n, g.score, g.law.power, g.law.count, five, played, slow, longest, close, hidden, ref_out)
    })).collect();
    let mut all: BTreeMap<String, u32> = BTreeMap::new(); let (mut pp, mut goals, mut fouls) = (0, 0, 0);
    for r in runs { let (n, score, power, count, t, played, slow, longest, close, hidden, out) = r.join().unwrap(); println!("{score:?} power-play goals {power:?} fouls {count:?} {:.1} min, played {:.1}, uneven {:.0}%, puck still for {:.1} s at most; referee nearest {close:.1} m, far off {:.1}%, over the boards {out:.2}", t as f32 / 3600.0, played as f32 / 3600.0, 100.0 * slow as f32 / played as f32, longest as f32 / 60.0, 100.0 * hidden as f32 / played as f32); for (k, v) in n { *all.entry(k).or_default() += v; } pp += power[0] + power[1]; goals += score[0] + score[1]; fouls += count[0] + count[1]; }
    println!("in 48 matches {all:#?}; goals {goals}, with a man more {pp}, fouls {fouls}");
    let per = |k: &str| *all.get(k).unwrap_or(&0) as f32 / 48.0; assert!((1.5..9.0).contains(&per("offside")), "offside {}", per("offside")); assert!((0.5..6.0).contains(&per("icing")), "icing {}", per("icing")); assert!((2.0..8.0).contains(&(fouls as f32 / 48.0)), "fouls {}", fouls as f32 / 48.0);
}
// ---------------------------------------------------------------- one thing at a time
fn fresh(seed: u32, laws: bool) -> Game { let mut g = Game::teams(5, 5, true); g.dice = Dice(seed.wrapping_mul(2654435761) | 1); g.laws(laws, laws, laws); g.match_of(5 * 3600); let mut n = 0; while g.draw > 0 { g.step(Pad::default()); n += 1; assert!(n < 900); } g.told.clear(); g }
fn stand(g: &mut Game, i: usize, p: V2) { let m = &mut g.men[i]; m.p = p; m.v = v2(0.0, 0.0); m.go(Act::Free); m.was = (m.p, m.face); }
fn own(g: &mut Game, i: usize) { g.holder = Some(i); g.last = i; let p = g.on_stick(i); g.puck.p = v3(p.x, 0.0, p.y); g.puck.v = v3(0.0, 0.0, 0.0); g.puck_was = g.puck.p; }
/// computer against computer until something is told
fn wait_for(g: &mut Game, k: Tell, n: u32) -> Option<u32> { for t in 0..n { let p = bot::think(g, g.you); g.step(p); if g.told.iter().any(|x| x.0 == k) { return Some(t); } } None }
/// he alone in one corner, everybody else at the other end
fn clear(g: &mut Game, i: usize) { for k in 0..g.men.len() { if g.men[k].role != 0 { stand(g, k, if k == i { v2(18.0, 9.0) } else { v2(-12.0, -9.0 + 1.6 * k as f32) }); } } }
fn man(g: &Game, t: u8, role: u8) -> usize { g.men.iter().position(|m| m.team == t && m.role == role).unwrap() }
#[test] fn a_long_puck_is_icing_but_not_with_a_man_less() {
    for less in [false, true] {
        let mut g = fresh(3, true); let c = man(&g, 0, 4); let bad = man(&g, 0, 5); if less { g.law.wait = Some((bad, HOOKING, 60, 7)); own(&mut g, bad); assert!(wait_for(&mut g, Tell::Penalty, 5).is_some()); let mut n = 0; while g.pause > 0 || g.draw > 0 { g.step(Pad::default()); n += 1; assert!(n < 1500); } g.told.clear(); assert_eq!(g.on_ice(0), 4); }
        let c = if g.men[c].banned { man(&g, 0, 1) } else { c }; for i in 0..g.men.len() { if g.men[i].role != 0 && !g.men[i].banned { let y = -8.0 + 1.6 * i as f32; let p = if g.men[i].team == 1 { v2(9.0, y - 7.0) } else { v2(-12.0, y) }; stand(&mut g, i, p); } }
        stand(&mut g, c, v2(-6.0, 9.0)); own(&mut g, c); let s = g.shot; g.holder = None; g.puck.p = v3(-5.0, 0.0, 10.5); g.puck_was = g.puck.p; g.puck.v = v3(22.0, 0.0, -4.0); g.shot = s + 1; g.law_sent(c);
        let called = wait_for(&mut g, Tell::Icing, 600); println!("a man less {less}: icing {called:?}"); assert_eq!(called.is_some(), !less); if !less { let mut n = 0; while g.draw == 0 { g.step(Pad::default()); n += 1; assert!(n < 600); } assert!(g.puck.p.x < -15.0, "the face-off is at his own end, not {:?}", g.puck.p); }
    }
}
#[test] fn into_the_box_and_back() { let full = (1..=24).filter(|s| sits(*s)).count(); println!("{full} of 24 sit it out, the others are let out by a goal"); assert!(full >= 6); }
fn sits(seed: u32) -> bool {
    let mut g = fresh(seed, true); let bad = man(&g, 1, 2); clear(&mut g, bad); own(&mut g, bad); g.law.wait = Some((bad, TRIPPING, 60, 0)); assert!(wait_for(&mut g, Tell::Penalty, 5).is_some()); assert!(g.men[bad].banned && g.on_ice(1) == 4 && g.on_ice(0) == 5); let long = g.minor(); assert_eq!(long, 3600);
    let mut stood = 0; let (mut live, mut sat, mut n) = (0u32, false, 0); loop { let p = bot::think(&g, g.you); let play = g.pause == 0 && g.draw == 0; let shot = play && (g.law.solo.is_some() || g.law.fight.is_some()); if shot { stood += 1; } g.step(p); if g.men[bad].act == Act::Boxed { sat = true; } if g.told.iter().any(|x| x.0 == Tell::Back) { break; } if g.score[0] > 0 { assert!(!g.men[bad].banned || g.on_ice(0) < 5); return false; } live += (play && !shot) as u32; n += 1; assert!(n < 60 * 240, "never comes back"); g.told.clear(); }
    if (live as i32 - long as i32).abs() >= 40 { println!("seed {seed}: live {live}, long {long}, of it a penalty shot or a fight {stood}"); } assert!(sat && (live as i32 - long as i32).abs() < 40); let others = g.men.iter().enumerate().filter(|(i, m)| m.team == 1 && m.banned && *i != bad).count(); assert_eq!(g.on_ice(1) as usize, 5 - others.min(2)); let mut k = 0; while g.men[bad].outside() { let p = bot::think(&g, g.you); g.step(p); k += 1; assert!(k < 200, "stays in the box"); } true
}
#[test] fn a_goal_with_a_man_more_lets_him_out() {
    let mut g = fresh(8, true); let bad = man(&g, 1, 3); own(&mut g, bad); g.law.wait = Some((bad, SLASHING, 60, 0)); assert!(wait_for(&mut g, Tell::Penalty, 5).is_some()); let mut n = 0; while g.pause > 0 || g.draw > 0 { g.step(Pad::default()); n += 1; assert!(n < 1500); } assert_eq!((g.men[bad].act, g.on_ice(1)), (Act::Boxed, 4));
    let c = man(&g, 0, 4); let s = g.men[c].attack(); for i in 0..g.men.len() { if !g.men[i].banned && i != c { let p = v2(-10.0 * s, -8.0 + 1.6 * i as f32); stand(&mut g, i, p); } } stand(&mut g, c, v2(22.0 * s, 0.0)); g.holder = None; g.last = c; g.puck.p = v3(24.0 * s, 0.1, 0.0); g.puck_was = g.puck.p; g.puck.v = v3(25.0 * s, 0.0, 0.0);
    for _ in 0..60 { g.step(Pad::default()); } assert_eq!(g.score, [1, 0]); assert_eq!(g.law.power, [1, 0]); assert!(!g.men[bad].banned && g.law.serving.is_empty() && g.on_ice(1) == 5); assert!(g.time.goals.last().unwrap().more); let mut n = 0; while g.draw == 0 { g.step(Pad::default()); n += 1; assert!(n < 1500); } assert!(!g.men[bad].outside());
}
#[test] fn alone_against_the_goalkeeper() {
    let (mut goals, mut all) = (0, 0); let mut by = [[0u32; 2]; 4]; for seed in 1..=150u32 { for t in 0..2u8 {
        let mut g = fresh(seed, true); let bad = man(&g, 1 - t, 2); let on = man(&g, t, 4); clear(&mut g, bad); own(&mut g, bad); g.law.wait = Some((bad, HOOKING, 60, on)); g.lone(on); assert!(wait_for(&mut g, Tell::Penalty, 5).is_some()); assert_eq!(g.law.call.unwrap().0, PENALTY_SHOT); assert_eq!((g.on_ice(0), g.on_ice(1)), (5, 5));
        while g.pause > 0 || g.draw > 0 { g.step(Pad::default()); } let kind = g.mood % 10; let mut n = 0; while g.law.solo.is_some() { let p = bot::think(&g, g.you); g.step(p); n += 1; assert!(n < 60 * 40, "it never ends"); if g.pause == 0 && g.draw == 0 && g.law.solo.is_some() { for (i, m) in g.men.iter().enumerate() { assert!(i == on || m.role == 0 || m.p.y < -WIDE + 3.0, "{i} joins in"); } } } let hit = g.score[t as usize]; assert_eq!(g.score[1 - t as usize], 0); goals += hit; all += 1; let k = t as usize * 2 + (kind < 5) as usize; by[k][0] += hit; by[k][1] += 1;
        while g.draw == 0 { g.step(Pad::default()); n += 1; assert!(n < 60 * 60, "no face-off after it"); }
    } } println!("{goals} of {all} go in: {by:?}"); assert!((18..45).contains(&(goals * 100 / all))); for b in by { assert!(b[0] * 100 / b[1] > 12, "{by:?}"); }
}
#[test] fn switched_off_means_off() {
    let runs: Vec<_> = (1..=4u32).map(|s| std::thread::spawn(move || { let mut g = fresh(s, false); for t in 0..60 * 60 * 14u32 { let p = bot::think(&g, g.you); g.step(p); for (k, _, _) in g.told.drain(..) { assert!(!matches!(k, Tell::Arm | Tell::Penalty | Tell::Offside | Tell::Icing | Tell::Wash | Tell::Back), "{t}: {k:?}"); } if g.time.stage == Stage::Break { g.go_on(); } if g.time.stage == Stage::Done { break; } } })).collect(); for r in runs { r.join().unwrap(); }
}
