//! What the puck runs into in a match, with the sticks and legs where the picture shows them, and what becomes of it.
use rink_core::{body::*, bot, game::*, math::*, puck::*};
use std::collections::BTreeMap;
type Count = BTreeMap<&'static str, f32>;
fn watch(seed: u32, bodies: bool, temper: Temper) -> Count {
    let j = Joints::new(&MAN); let mut g = Game::teams(5, 5, true); g.dice = Dice(seed * 7717 + 3); g.mood = seed * 911; g.puck.temper = temper; let mut b: Vec<_> = g.men.iter().map(|_| Body::new()).collect(); let mut o = Count::new(); let mut saved = 999; let mut stops = 0; let mut edge = 0; let mut was = g.puck.p; let mut before = g.holder; let mut fast = 0.0f32;
    for _ in 0..3600 * 6 {
        let y = g.you; g.step(bot::think(&g, y)); let mut add = |k: &'static str, v: f32| *o.entry(k).or_insert(0.0) += v; saved += 1; let live = g.pause == 0 && g.draw == 0;
        let told: Vec<_> = g.told.drain(..).collect(); for (t, how, who) in told { match t { Tell::Puck(Touch::Blade) => add(if how == 3.0 { "not tamed at once" } else { "off a blade" }, 1.0), Tell::Puck(Touch::Skate) => add("off a skate", 1.0), Tell::Block => add("off a leg or body", 1.0), Tell::Puck(Touch::Post) => add("iron", 1.0), Tell::Puck(Touch::Board) if how > 4.0 => add("boards, hard", 1.0), Tell::Puck(Touch::Glass) => add("glass", 1.0), Tell::Save => { if g.saves[0] + g.saves[1] > stops { add("saves let go", 1.0); saved = 0; } else { add("squeezed past him", 1.0); } } Tell::Caught => add("held", 1.0), Tell::Shot | Tell::Slap => { add("shots", 1.0); if saved < 150 { add("shots at a rebound", 1.0); } } Tell::Goal(_) => { add("goals", 1.0); if saved < 150 { add("goals from a rebound", 1.0); } if fast < 9.5 { add("goals that trickled in", 1.0); } } Tell::Puck(Touch::Ice) => add("hops on the ice", 1.0), _ => { let _ = who; } } }
        if live { add("s live", TICK); if g.holder.is_none() { add("s loose", TICK); if g.puck.tilt() > 0.8 { add("s on its edge", TICK); } if g.puck.tilt() > 0.9 && g.puck.p.y < 0.10 { edge += 1; } else { if edge > 20 { add("rolls on its edge", 1.0); } if edge > 50 { add("  of them longer than 0.8 s", 1.0); } edge = 0; } if g.puck.p.y > 0.1 { add("s in the air", TICK); } let s = g.puck.p.x.signum(); let front = g.men.iter().filter(|m| m.role != 0 && (m.p - g.puck.flat()).len() < 3.0).count(); if g.puck.p.x * s > 21.0 && g.puck.p.z.abs() < 4.0 && front >= 3 { add("s scramble before a goal", TICK); } } }
        if before.is_none() && g.holder.is_none() && live { assert!((g.puck.p - was).len() < 1.1, "the puck leaps {:?} -> {:?}, last {:?}", was, g.puck.p, g.men[g.last].act); } was = g.puck.p; before = g.holder; stops = g.saves[0] + g.saves[1]; if g.puck.netted == 0 { fast = g.puck.v.len(); }
        if bodies { let n = g.men.len(); for i in 0..n { let m = &g.men[i]; b[i].step(m, m.p, m.face, (g.holder == Some(i)).then_some(g.puck.p), 0.0, TICK, &MAN, &j); } let was = std::mem::take(&mut g.limbs); g.limbs = (0..n).map(|i| b[i].limbs(was.get(i).map(|w| (w, TICK)))).collect(); }
    } o
}
fn all(n: u32, bodies: bool, t: Temper) -> Count { let mut a = Count::new(); for r in (1..=n).map(|s| std::thread::spawn(move || watch(s, bodies, t))).collect::<Vec<_>>() { for (k, v) in r.join().unwrap() { *a.entry(k).or_insert(0.0) += v; } } a }
#[test] fn in_a_match() {
    let usual = Temper::default(); let a = all(24, true, usual); let b = all(24, false, usual); let c = all(12, true, Temper { bounce: 1.5, wild: 2.0, rebound: 1.6 }); let d = all(12, true, Temper { bounce: 0.3, wild: 0.0, rebound: 0.3 }); let q = |m: &Count, k: &str| m.get(k).copied().unwrap_or(0.0) * 900.0 / m["s live"];
    println!("in 15 minutes of play        with bodies  without  wild   tame"); for k in a.keys() { println!("  {k:26} {:8.1} {:8.1} {:7.1} {:6.1}", q(&a, k), q(&b, k), q(&c, k), q(&d, k)); }
    assert!(q(&a, "off a blade") > 1.0 && q(&a, "off a leg or body") > 1.0); assert!((2.0..11.0).contains(&q(&a, "goals")));
}
