//! Does it move like the classic? The numbers on the right were read off the original (metres, metres a second, ticks).
use rink_core::{game::*, math::*, puck::*, rink::*};
fn alone(p: V2, face: f32) -> Game { let mut g = Game::new(0, 0); g.men[0].p = p; g.men[0].face = face; g.puck.p = v3(25.0, 0.0, 11.0); g }
const UP: V2 = v2(1.0, 0.0);
const RIGHT: V2 = v2(0.0, 1.0);
fn pad(s: V2, b: u8) -> Pad { Pad { stick: s, held: b } }
fn close(what: &str, is: f32, was: f32, by: f32) { println!("{what:34} {is:7.2}  original {was:7.2}"); assert!((is - was).abs() <= by, "{what}: {is} instead of {was}"); }
#[test] fn skating() {
    let mut g = alone(v2(-15.4, 0.0), 0.0); let mut v = vec![0.0]; let mut x = vec![g.men[0].p.x];
    for t in 1..=230 { g.step(pad(if t <= 110 { UP } else { v2(0.0, 0.0) }, 0)); v.push(g.men[0].v.x); x.push(g.men[0].p.x); if t == 1 { v[1] = g.men[0].v.x; } }
    close("pace after 12 ticks", v[12], 3.75, 0.4); close("after 24", v[24], 6.85, 0.5); close("after 40", v[40], 10.16, 0.6); close("after 60", v[60], 13.29, 0.6); close("after 110", v[110], 13.84, 0.5);
    close("way in the first second", x[60] - x[0], 7.45, 0.6); close("gliding, 30 ticks on", v[140], 8.65, 0.5); close("gliding, 110 ticks on", v[220], 2.49, 0.3); close("way glided", x[220] - x[110], 12.0, 0.9);
}
#[test] fn stop_and_back() {
    let mut g = alone(v2(-15.4, 0.0), 0.0); for _ in 0..80 { g.step(pad(UP, 0)); } let mut stood = 0; let mut off = 0;
    for t in 1..=100 { g.step(pad(v2(-1.0, 0.0), 0)); if stood == 0 && g.men[0].v.len() < 0.2 { stood = t; } if off == 0 && g.men[0].v.x < -1.0 { off = t; } }
    close("ticks to stop", stood as f32, 41.0, 5.0); close("ticks until off the other way", off as f32, 61.0, 6.0);
}
#[test] fn turning() {
    let mut g = alone(v2(-15.4, 0.0), 0.0); for _ in 0..80 { g.step(pad(UP, 0)); } let p = g.men[0].p; let mut there = 0;
    for t in 1..=67 { g.step(pad(RIGHT, 0)); if there == 0 && g.men[0].face > 1.5 { there = t; } if t == 40 { close("40 ticks into a right turn, across", g.men[0].v.y, 7.09, 1.2); close("  and still ahead", g.men[0].v.x, 10.02, 1.2); } }
    close("ticks to turn a quarter", there as f32, 22.0, 4.0); let q = g.men[0].p - p; close("ahead after the turn", q.x, 12.4, 1.3); close("to the right", q.y, 5.85, 1.2); close("pace across", g.men[0].v.y, 12.16, 1.0); close("pace ahead", g.men[0].v.x, 6.56, 1.0);
}
#[test] fn burst() {
    let mut g = alone(v2(-20.0, 0.0), 0.0); for _ in 0..60 { g.step(pad(UP, 0)); } g.step(pad(UP, C)); close("the burst", g.men[0].v.x, 22.9, 1.0); for _ in 0..30 { g.step(pad(UP, 0)); } close("half a second later", g.men[0].v.x, 14.7, 1.0);
}
#[test] fn nine_places() {
    for (a, q) in [(1.0, 1.0), (1.0, 0.0), (1.0, -1.0), (0.0, 1.0), (0.0, 0.0), (0.0, -1.0), (-1.0, 1.0), (-1.0, 0.0), (-1.0, -1.0)] {
        let (mut goals, n) = (0, 60); let mut mean = v2(0.0, 0.0);
        for k in 0..n {
            let mut g = Game::new(0, 0); g.dice = Dice(77 + k * 1013); g.men[0].p = v2(15.0, 0.0); g.holder = Some(0); g.puck.p = v3(16.0, 0.0, 0.0); for _ in 0..3 { g.step(pad(v2(0.0, 0.0), 0)); }
            let s = v2(a, q); let hold = if k % 2 == 0 { 3 } else { 30 }; let mut t = 0; while g.score[0] == 0 && t < 150 { g.step(pad(s, if t < hold { C } else { 0 })); t += 1; if g.puck.netted == 1 && g.score[0] == 1 { mean += v2(g.puck.p.z, g.puck.p.y); } }
            goals += g.score[0];
        }
        let m = mean * (1.0 / goals.max(1) as f32); println!("aim {a:4} {q:4}: {goals} of {n} in, on average across {:.2} high {:.2}", m.x, m.y); assert!(goals * 10 > n * 6); if q != 0.0 { assert!(m.x * q > 0.35, "wrong side"); } if a > 0.0 { assert!(m.y > 0.6); } if a < 0.0 { assert!(m.y < 0.25); }
    }
}
#[test] fn shot_times() {
    for (hold, rel, pace) in [(3, 5.0, 17.0), (10, 12.0, 27.0), (14, 22.0, 31.6), (40, 37.0, 36.6)] {
        let mut g = alone(v2(10.0, 0.0), 0.0); g.holder = Some(0); g.puck.p = v3(11.0, 0.0, 0.0); let mut t = 0; while g.holder.is_some() && t < 99 { g.step(pad(v2(0.0, 0.0), if t < hold { C } else { 0 })); t += 1; }
        close(&format!("held {hold}: gone after"), t as f32, rel, 4.0); close("  pace", g.puck.pace().len(), pace, 1.6);
    }
}
#[test] fn passes() {
    let mut got = 0; let n = 200; let mut fell = 0;
    for k in 0..n {
        let mut g = Game::new(1, 0); g.dice = Dice(5 + k); let a = k as f32 * 0.7; g.men[0].p = v2(-5.0, 0.0); g.men[0].face = a; g.holder = Some(0); g.puck.p = v3(-4.0, 0.0, 0.0); g.men[1].p = v2(-5.0, 0.0) + V2::turned(a) * (4.0 + (k % 7) as f32); g.men[1].v = V2::turned(a * 1.7) * 8.0; if wall(g.men[1].p).0 < 1.0 { fell += 1; continue; }
        g.step(pad(V2::turned(a), B)); let mut t = 0; while g.holder.is_none() && t < 120 { g.step(pad(v2(0.0, 0.0), 0)); t += 1; } if g.holder == Some(1) { got += 1; } if g.holder == Some(1) { assert_eq!(g.you, 1, "the one with the puck is yours"); }
    }
    println!("{got} of {} passes arrive", n - fell); assert!(got * 10 >= (n - fell) * 9);
}
#[test] fn checks_pokes_hooks_and_flips() {
    let mut g = Game::new(0, 1); g.men[0].p = v2(-6.0, 0.0); g.men[1].p = v2(0.0, 0.1); g.men[1].v = v2(0.0, 0.0); g.holder = Some(1); g.puck.p = v3(0.0, 0.0, 1.0); let mut fell = false; for t in 0..60 { if !fell { g.men[1].p = v2(0.0, 0.1); g.men[1].v = v2(0.0, 0.0); } g.step(pad(UP, if t == 25 { C } else { 0 })); fell |= matches!(g.men[1].act, Act::Down { .. }); } assert!(fell, "a burst knocks him down"); assert_ne!(g.holder, Some(1));
    let mut g = Game::new(0, 1); g.men[0].p = v2(-6.0, 0.0); g.men[1].p = v2(0.0, 0.1); g.holder = Some(1); g.puck.p = v3(0.0, 0.0, 1.0); for t in 0..60 { if t < 24 { g.men[1].p = v2(0.0, 0.1); g.men[1].v = v2(0.0, 0.0); } g.step(pad(UP, 0)); assert!(g.men[1].standing(), "skating into him does not"); }
    let mut won = 0; for k in 0..100 { let mut g = Game::new(0, 1); g.dice = Dice(9 + k * 7919); g.men[0].p = v2(-2.6, 0.0); g.men[1].p = v2(0.0, 0.0); g.holder = Some(1); g.puck.p = v3(-1.2, 0.0, 0.0); for t in 0..20 { g.men[1].p = v2(0.0, 0.0); g.men[1].v = v2(0.0, 0.0); g.men[1].face = 3.1; g.step(pad(v2(0.0, 0.0), if t < 3 { B } else { 0 })); if g.holder != Some(1) { won += 1; break; } } } println!("poke wins {won} of 100"); assert!((45..98).contains(&won));
    let mut g = alone(v2(-10.0, 0.0), 0.0); g.holder = Some(0); g.puck.p = v3(-9.0, 0.0, 0.0); let mut high = 0.0f32; for t in 0..160 { g.step(pad(v2(0.0, 0.0), if t < 3 { A } else { 0 })); high = high.max(g.puck.p.y); } close("a flip rises", high, 3.6, 0.6);
    let mut g = alone(v2(-5.0, 0.0), 0.0); g.puck.p = v3(5.0, 0.0, 0.0); for _ in 0..70 { g.step(pad(v2(-1.0, 0.0), 0)); } assert!(g.men[0].back && g.men[0].v.x < -4.0, "home with the puck in front: backwards");
}
/// a wild player for hours: nothing gets lost and nothing breaks
#[test] fn soak() {
    let mut goals = 0; let (mut acts, mut picks, mut falls) = (0, 0, 0);
    for seed in 1..=8u32 {
        let mut d = Dice(seed * 7717); let mut g = Game::new((seed % 3) as usize, (seed % 4) as usize); g.dice = Dice(seed * 99); let mut p = Pad::default();
        for _ in 0..60 * 60 * 15 {
            if d.next() < 0.05 { p.stick = if d.next() < 0.1 { v2(0.0, 0.0) } else { V2::turned(d.next() * 6.283) }; } if d.next() < 0.08 { p.held = (d.next() * 8.0) as u8; } g.step(p);
            for m in &g.men { assert!(m.outside() || (m.p.x.is_finite() && m.v.len() < 30.0 && wall(m.p).0 > 0.2), "a skater left the ice: {:?} {:?}", m.p, m.v); } let q = &g.puck; assert!(q.p.x.is_finite() && q.p.y >= 0.0 && q.p.y < 7.5 && wall(q.flat()).0 > -0.05, "the puck left: {:?} {:?}", q.p, q.v);
            for (t, _, _) in g.told.drain(..) { match t { Tell::Goal(_) => goals += 1, Tell::Pick => picks += 1, Tell::Fall => falls += 1, Tell::Shot | Tell::Slap | Tell::Pass | Tell::Flip => acts += 1, _ => {} } }
        }
    }
    println!("two hours: {goals} goals, {picks} times taken up, {acts} shots and passes, {falls} falls"); assert!(goals > 20 && picks > 500);
}
#[test] fn pipes() { let mut n = 0; for k in 0..40 { let mut q = Puck { p: v3(20.0, 0.3, 0.0), ..Puck::default() }; let z = 0.80 + k as f32 * 0.006; let t = (GOAL - 20.0) / 30.0; q.v = v3(30.0, 0.5 * GRAVITY * t, z / t); let mut told = vec![]; for _ in 0..40 { q.step(TICK, &mut told); } let post = told.iter().any(|x| x.0 == Touch::Post); let goal = told.iter().any(|x| matches!(x.0, Touch::Goal(_))); if post { n += 1; } assert!(goal || post || z > 0.9, "through the post at {z}"); } println!("{n} of 40 hit the post"); assert!(n > 10); }
