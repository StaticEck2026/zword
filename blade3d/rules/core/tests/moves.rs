use rink_core::{body::*, extra::*, game::*, math::*, rink::*};
use std::collections::BTreeMap;
fn name(m: &Skater) -> String { let a = format!("{:?}", m.act); if matches!(m.act, Act::Joy) { format!("Joy{}", m.kind) } else if matches!(m.act, Act::Boards) { format!("Boards{}", m.kind & 3) } else if matches!(m.act, Act::Shot) { format!("Shot{}", if m.hand { " backhand" } else if m.wobble { " off balance" } else { "" }) } else { a } }
/// whole matches, three times five minutes: every move has to happen by itself, the bodies stay whole, the clock is right
#[test] fn whole_matches() {
    let runs: Vec<_> = (1..=12u32).map(|s| std::thread::spawn(move || {
        let mut g = Game::teams(5, 5, true); g.dice = Dice(s.wrapping_mul(2654435761) | 1); g.match_of(5 * 3600); let mut seen: BTreeMap<String, u32> = BTreeMap::new(); let mut was: Vec<(Act, u8)> = vec![(Act::Free, 0); 12]; let (z, j) = (MAN, Joints::new(&MAN)); let mut b = vec![Body::new(); 12]; let mut short = 0.0f32; let mut worst = String::new(); let mut ticks = 0u32; let mut told: BTreeMap<String, u32> = BTreeMap::new();
        for t in 0..60 * 60 * 60u32 {
            let p = rink_core::bot::think(&g, g.you); g.step(p); ticks = t; for q in g.told.drain(..) { *told.entry(format!("{:?}", q.0).split('(').next().unwrap().to_string()).or_default() += 1; }
            for i in 0..12 { let m = &g.men[i]; let now = (m.act, if m.act == Act::Joy { m.kind } else { 0 }); if now != was[i] { was[i] = now; *seen.entry(name(m)).or_default() += 1; } assert!(m.p.x.is_finite() && m.p.x.abs() < 31.0); let (d, _) = wall(m.p); assert!(d > 0.3 || m.outside(), "{i} {:?} outside at {:?}", m.act, m.p);
                if s <= 2 && t % 2 == 0 { b[i].step(&g.men[i], m.p, m.face, None, 0.0, 1.0 / 30.0, &z, &j); if b[i].short > short { short = b[i].short; worst = format!("{:?} {}", m.act, m.t); } for q in b[i].bones.iter() { assert!(q.1.x.is_finite() && q.1.z > -0.12 && q.1.z < 3.6, "{:?} {} bone at {:?}", g.men[i].act, g.men[i].t, q.1); } } }
            if g.time.stage == Stage::Break { g.go_on(); } if g.time.stage == Stage::Done { break; }
        }
        assert!(g.time.stage == Stage::Done, "it never ended"); assert_eq!(g.time.goals.iter().filter(|q| q.team == 0).count() as u32, g.score[0]); assert_eq!(g.time.goals.len() as u32, g.score[0] + g.score[1]); assert!(g.score[0] != g.score[1] || g.time.period == 4);
        let help = g.time.goals.iter().filter(|q| q.help[0].is_some()).count(); (seen, told, g.score, g.time.period, g.time.stats, ticks, (short, worst), help)
    })).collect();
    let mut all: BTreeMap<String, u32> = BTreeMap::new(); let mut news: BTreeMap<String, u32> = BTreeMap::new();
    for r in runs { let (s, t, score, period, st, ticks, (short, worst), help) = r.join().unwrap(); println!("{}:{} after {} periods, {:.1} minutes long, face-offs {}:{} checks {}:{} passes {}/{} {}/{} limbs {:?} goals with help {}", score[0], score[1], period, ticks as f32 / 3600.0, st[0].draws, st[1].draws, st[0].hits, st[1].hits, st[0].made, st[0].passes, st[1].made, st[1].passes, short, help); for (k, v) in s { *all.entry(k).or_default() += v; } for (k, v) in t { *news.entry(k).or_default() += v; } }
    println!("in twelve matches: {all:?}\n{news:?}");
    for k in ["Hit(0)", "Hit(1)", "Hit(2)", "Hit(3)", "Grab", "Tug { stick: true }", "Tug { stick: false }", "Held", "Spin", "Boards0", "Boards1", "Boards2", "Boards3", "Over", "Vault { out: true }", "Vault { out: false }", "Heels", "Recoil", "Swat", "Drag", "Reverse", "Leave", "Saucer", "Wrap", "Tuck", "Block", "Dive", "Hip", "Tip", "Joy0", "Joy1", "Joy2", "Joy3", "Joy4", "Joy5", "Joy6", "Joy10", "Joy11", "Shot backhand", "Shot off balance", "Limber(0)", "Limber(1)"] { assert!(all.contains_key(k), "{k} never happens"); }
}
#[test] fn clock() {
    let mut g = Game::teams(5, 5, true); g.match_of(600); let mut n = 0; while g.time.stage == Stage::Play { let was = g.time.clock; let still = g.draw > 0 || g.pause > 0; g.step(Pad::default()); if still && g.draw > 0 { assert_eq!(was, g.time.clock); } n += 1; assert!(n < 9000); } assert_eq!(g.time.stage, Stage::Break); let at = g.men[3].p; for _ in 0..200 { g.step(Pad::default()); } assert!((g.men[3].p - at).len() < 14.0 && g.time.clock == 0);
    g.score = [2, 2]; g.go_on(); assert_eq!((g.time.period, g.time.clock), (2, 600)); while g.time.stage == Stage::Play { g.step(Pad::default()); } g.go_on(); while g.time.stage == Stage::Play { g.score = [2, 2]; g.step(Pad::default()); } assert_eq!(g.time.stage, Stage::Break); g.go_on(); assert_eq!(g.time.period, 4);
    // sudden death
    while g.draw > 0 { g.step(Pad::default()); } g.holder = None; let s = g.way(0); assert_eq!(s, -1.0, "overtime at the other ends"); g.puck.p = v3(20.0 * s, 0.1, 0.0); g.puck.v = v3(38.0 * s, 0.0, 0.3); for m in g.men.iter_mut() { m.p.y = 8.0 * if m.p.y < 0.0 { -1.0 } else { 1.0 }; } for _ in 0..400 { g.step(Pad::default()); } assert_eq!(g.time.stage, Stage::Done); assert_eq!(g.score, [3, 2]); assert!(g.trophy(-1.0).is_some()); for _ in 0..300 { g.step(Pad::default()); }
}
