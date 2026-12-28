//! Fights from the first word to the penalty box: do they end, is it even, do fists arrive where they should, does no bone leap?
use rink_core::{body::*, bot, extra::*, fight::{Blow, Blow::*}, game::*, law::*, math::*, rink::*};
use std::collections::BTreeMap;
fn world(m: &Skater, b: &Body, k: usize, q: V3) -> V3 { let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); let v = b.bones[k].0 * q + b.bones[k].1; let w = m.p + l * v.x + f * -v.y; v3(w.x, w.y, v.z) }
#[derive(Default)] struct Seen { won: [u32; 3], ticks: u64, jerk: f32, what: String, short: f32, near: f32, close: String, far: BTreeMap<String, (f32, f32, u32)>, did: BTreeMap<String, u32>, hood: u32, longest: u32 }
fn one(seed: u32, s: &mut Seen) {
    let mut g = Game::teams(5, 5, true); g.dice = Dice(seed * 7919 + 13); g.laws(true, true, true); g.fights(true); g.watch = true; g.match_of(5 * 3600); for _ in 0..(200 + seed * 37 % 900) { let y = g.you; g.step(bot::think(&g, y)); if g.pause > 0 || g.draw > 0 { continue; } }
    while g.pause > 0 || g.draw > 0 || g.law.serving.len() > 0 || g.law.fight.is_some() || g.law.solo.is_some() || !g.men.iter().enumerate().any(|(_, m)| m.role != 0 && m.team == 0 && m.free()) || !g.men.iter().any(|m| m.role != 0 && m.team == 1 && m.free()) { let y = g.you; g.step(bot::think(&g, y)); if g.time.stage != Stage::Play { return; } }
    let near = |g: &Game| { let mut best = (0, 0, f32::MAX); for (i, a) in g.men.iter().enumerate() { for (k, b) in g.men.iter().enumerate() { if a.team == 0 && b.team == 1 && a.role * b.role != 0 && a.free() && b.free() { let d = (a.p - b.p).len(); if d < best.2 { best = (i, k, d); } } } } best }; let (a, b, _) = near(&g); if a == b { return; } let clock = g.time.clock;
    let j = Joints::new(&POWER); let mut body = [Body::new(), Body::new()]; for (k, i) in [a, b].into_iter().enumerate() { for _ in 0..60 { let m = &g.men[i]; body[k].step(m, m.p, m.face, None, 0.0, TICK, &POWER, &j); } }
    g.square_up(a, b); let mut last = [body[0].bones, body[1].bones]; let mut n = 0; let mut hooded = false; let head = |m: &Skater, b: &Body| world(m, b, 4, v3(0.0, -0.02, 0.10));
    while g.law.fight.is_some() || g.men[a].kit != 0 && n < 6000 {
        g.told.clear(); let y = g.you; let p = bot::think(&g, y); g.step(p); n += 1; assert!(n < 6000, "no end: {:?} {:?}", g.men[a].act, g.men[b].act);
        for (k, i) in [a, b].into_iter().enumerate() {
            let m = &g.men[i]; assert!(m.p.x.is_finite() && (wall(m.p).0 > 0.45 || m.outside()), "{:?} out of the rink", m.act); let kit = body[k].bones; body[k].step(m, m.p, m.face, None, 0.0, TICK, &POWER, &j); let _ = kit;
            for q in 0..17 { let d = (body[k].bones[q].1 - last[k][q].1).len(); if d > s.jerk { s.jerk = d; s.what = format!("{} {:?} {} right {}", BONES[q], m.act, m.t, m.card.right); } } last[k] = body[k].bones; s.short = s.short.max(body[k].short); if m.hood > 0.9 && !hooded { hooded = true; s.hood += 1; }
            if let Act::Fight(w) = m.act { if m.t == 1 { *s.did.entry(format!("{w:?}")).or_default() += 1; } }
        }
        if let Some(f) = &g.law.fight && f.t > 80 && f.down.is_none() && f.over == 0 {
            let (h0, h1) = (head(&g.men[a], &body[0]), head(&g.men[b], &body[1])); let d = (h0 - h1).len(); if d < s.near { s.near = d; s.close = format!("{:?} {} / {:?} {}", g.men[a].act, g.men[a].t, g.men[b].act, g.men[b].t); }
            for k in 0..2 { let (i, o) = ([a, b][k], [a, b][1 - k]); if let Act::Fight(w) = g.men[i].act && w.blow() && g.men[i].t == w.is().0 + 1 && (g.men[i].p - g.men[o].p).len() < w.is().2 && !matches!(g.men[o].act, Act::Fight(Duck)) {
                let m = &g.men[i]; let to = if w == Low { world(&g.men[o], &body[1 - k], 1, v3(0.0, -0.10, 0.10)) } else { [h0, h1][1 - k] }; let e = [7, 10].map(|q| { let v = (body[k].bones[q].1 - body[k].bones[q - 1].1).unit() * 0.10; let v = body[k].bones[q].1 + v; let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); let w = m.p + l * v.x + f * -v.y; (v3(w.x, w.y, v.z) - to).len() }); let e = e[0].min(e[1]); let q = s.far.entry(format!("{w:?}{}", if m.hood + g.men[o].hood > 0.5 { " hooded" } else { "" })).or_insert((0.0, 0.0, 0)); q.0 += e; q.1 = q.1.max(e); q.2 += 1; } }
        }
        if let Some(f) = &g.law.fight { if f.over == 250 { s.won[f.down.map_or(2, |k| 1 - k)] += 1; s.ticks += f.t as u64; s.longest = s.longest.max(f.t); } assert_eq!(g.time.clock, clock); }
    }
    // both sit, four against four, and come back after five minutes
    assert_eq!((g.on_ice(0), g.on_ice(1)), (4, 4)); assert!(g.men[a].act == Act::Boxed && g.men[b].act == Act::Boxed, "{:?} {:?}", g.men[a].act, g.men[b].act); assert!(g.law.serving.iter().all(|s| s.foul == FIGHTING)); let mut t = 0; while g.men[a].banned || g.men[b].banned { let y = g.you; g.step(bot::think(&g, y)); if g.time.stage != Stage::Play { g.go_on(); } t += 1; assert!(t < 60 * 900, "never let out"); }
}
#[test] fn they_fight() {
    let r: Vec<_> = (0..4u32).map(|k| std::thread::spawn(move || { let mut s = Seen { near: 9.0, ..Seen::default() }; for i in 0..30 { one(k * 30 + i + 1, &mut s); } s })).collect(); let mut all = Seen { near: 9.0, ..Seen::default() };
    for q in r { let s = q.join().unwrap(); for i in 0..3 { all.won[i] += s.won[i]; } all.ticks += s.ticks; all.hood += s.hood; all.longest = all.longest.max(s.longest); if s.jerk > all.jerk { all.jerk = s.jerk; all.what = s.what; } if s.near < all.near { all.near = s.near; all.close = s.close; } all.short = all.short.max(s.short); for (k, v) in s.far { let e = all.far.entry(k).or_insert((0.0, 0.0, 0)); e.0 += v.0; e.1 = e.1.max(v.1); e.2 += v.2; } for (k, v) in s.did { *all.did.entry(k).or_default() += v; } }
    let n: u32 = all.won.iter().sum(); println!("{n} fights: blue {} red {} nobody {}; {:.1} s on average, longest {:.1}; jersey over the head in {}", all.won[0], all.won[1], all.won[2], all.ticks as f32 / 60.0 / n as f32, all.longest as f32 / 60.0, all.hood);
    println!("fastest bone {:.3} m a tick ({}); limbs short by {:.3}; heads {:.2} m apart at the nearest ({})", all.jerk, all.what, all.short, all.near, all.close); for (k, v) in &all.far { println!("  {k:14} fist {:.2} m from the middle of its goal, at most {:.2}, {} times", v.0 / v.2 as f32, v.1, v.2); } println!("  {:?}", all.did);
    assert!(n > 90 && all.won[0] > n / 5 && all.won[1] > n / 5); assert!(all.jerk < 0.5); assert!(all.near > 0.24); let _: Blow = Guard;
}
/// how often it comes to that in a match, and not at all when it is switched off
#[test] fn now_and_then() { for on in [true, false] { let r: Vec<_> = (0..4u32).map(|k| std::thread::spawn(move || { let (mut n, mut hits) = (0, 0); for i in 0..8 { let mut g = Game::teams(5, 5, true); g.dice = Dice(k * 100 + i * 7 + 3); g.laws(true, true, true); g.fights(on); g.watch = true; g.match_of(5 * 3600); let mut was = 0; while g.time.stage != Stage::Done { if g.time.stage == Stage::Break { n += g.law.fought; g.go_on(); } let y = g.you; g.step(bot::think(&g, y)); was += 1; assert!(was < 400_000); } n += g.law.fought; hits += g.time.stats[0].hits + g.time.stats[1].hits; } (n, hits) })).collect(); let mut all = (0, 0); for q in r { let q = q.join().unwrap(); all.0 += q.0; all.1 += q.1; } println!("switched on {on}: {} fights in 32 matches, {} checks a match", all.0, all.1 / 32); assert!(if on { (10..60).contains(&all.0) } else { all.0 == 0 }); } }
