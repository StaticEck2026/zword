//! Goalkeepers and whole teams: does it play like ice hockey?
use rink_core::{bot, game::*, keeper, math::*, puck::*, rink::*};
fn pad(s: V2, b: u8) -> Pad { Pad { stick: s, held: b } }
/// one shot at a goalkeeper: from there, aimed there, held so long. Does it go in?
fn shot(from: V2, aim: V2, hold: u32, seed: u32, run: V2) -> (bool, bool) {
    let mut g = Game::teams(1, 0, false); let k = Game::teams(0, 1, true).men.last().unwrap().clone(); assert_eq!(k.role, 0); g.men.push(k); g.dice = Dice((seed * 7919 + 13).wrapping_mul(2654435761) | 1); let face = (v2(GOAL, 0.0) - from).angle(); { let m = &mut g.men[0]; m.p = from; m.face = face; m.drive = face; m.v = run; } g.holder = Some(0); let p = g.on_stick(0); g.puck.p = v3(p.x, 0.0, p.y); g.puck_was = g.puck.p;
    let q = keeper::stand(GOAL - g.puck.p.x, g.puck.p.z); g.men[1].p = v2(GOAL - q.x, q.y); g.men[1].face = std::f32::consts::PI; for _ in 0..25 { let v = g.men[0].v; g.step(pad(v2(0.0, 0.0), 0)); g.men[0].p = from; g.men[0].v = v; g.men[0].face = face; }
    g.men[0].v = run; let mut t = 0; while t < 150 && g.score[0] == 0 && !(g.holder == Some(1)) { g.step(pad(aim, if t < hold { C } else { 0 })); t += 1; if t > 40 && g.holder.is_none() && g.puck.v.x < -0.5 { break; } } (g.score[0] > 0, g.saves[1] > 0)
}
#[test] fn he_stops_most() {
    let mut bad = vec![]; let mut all = (0, 0); let up = 1.0; println!("goals out of 100");
    for (what, from, run) in [("16 m, middle", v2(11.0, 0.0), v2(3.0, 0.0)), ("10 m, middle", v2(17.0, 0.5), v2(4.0, 0.0)), ("10 m, side", v2(19.0, 6.0), v2(4.0, 0.0)), ("6 m, middle", v2(21.0, -0.5), v2(3.0, 0.0)), ("6 m, across", v2(21.0, 2.0), v2(1.0, -8.0)), ("3.5 m", v2(23.6, 0.8), v2(1.0, 0.0))] {
        let mut row = vec![]; for (a, q) in [(up, 0.9), (up, 0.0), (up, -0.9), (0.0, 0.9), (0.0, 0.0), (0.0, -0.9), (-up, 0.9), (-up, 0.0), (-up, -0.9)] { for hold in [4, 30] { let n = 100; let goals = (0..n).filter(|k| shot(from, v2(a, q), hold, *k as u32 + 1, run).0).count(); row.push(goals); all.0 += goals; all.1 += n; } }
        println!("{what:13} wrist {:?}  slap {:?}", row.iter().step_by(2).collect::<Vec<_>>(), row.iter().skip(1).step_by(2).collect::<Vec<_>>()); let sum: usize = row.iter().sum(); if !(8..700).contains(&sum) { bad.push(format!("{what}: {sum} of 1800")); }
    }
    println!("in all {} of {}", all.0, all.1); assert!(bad.is_empty(), "{bad:?}");
}
/// skating across the front of the goal and shooting back or on; and a pass across that is hit at once
#[test] fn ways_to_beat_him() {
    for (what, far) in [("across, to where he comes from", -1.0f32), ("across, on to the far side", 1.0)] { let mut row = vec![]; for go in [-0.6f32, 0.0, 0.6, 1.0, 1.4] { let mut goals = 0; for k in 0..200u32 {
        let mut g = Game::teams(1, 0, false); let q = Game::teams(0, 1, true).men.last().unwrap().clone(); g.men.push(q); g.dice = Dice(k * 977 + 11); let m = &mut g.men[0]; m.p = v2(23.4, -5.5); m.face = 1.4; m.drive = 1.4; m.v = v2(1.0, 7.5); g.holder = Some(0); let p = g.on_stick(0); g.puck.p = v3(p.x, 0.0, p.y); g.puck_was = g.puck.p; let mut shot = 0;
        for _ in 0..160 { let y = g.men[0].p.y; let p = if y < go && shot == 0 { pad(v2(0.12, 1.0), 0) } else { shot += 1; pad(v2(-1.0, far), if shot < 5 { C } else { 0 }) }; g.step(p); if g.score[0] > 0 { break; } } goals += g.score[0]; } row.push(goals / 2); } println!("{what}: {row:?} of 100"); }
    let mut goals = 0; let mut hit = 0; for k in 0..200u32 {
        let mut g = Game::teams(2, 0, false); let q = Game::teams(0, 1, true).men.last().unwrap().clone(); g.men.push(q); g.dice = Dice(k * 977 + 11); for (i, p, f) in [(0, v2(20.5, -6.0), 1.5f32), (1, v2(21.5, 4.5), -0.6)] { let m = &mut g.men[i]; m.p = p; m.face = f; m.drive = f; } g.holder = Some(0); let p = g.on_stick(0); g.puck.p = v3(p.x, 0.0, p.y); g.puck_was = g.puck.p; let mut quick = false;
        for t in 0..150 { let p = if t < 40 { pad(v2(0.0, 0.0), 0) } else if t < 44 { pad(v2(0.1, 1.0), B) } else { pad(v2(if k % 2 == 0 { 1.0 } else { -1.0 }, if k % 4 < 2 { 0.9 } else { -0.9 }), C) }; g.step(p); quick |= g.quick; if g.score[0] > 0 { break; } } goals += g.score[0]; hit += quick as u32; } println!("one-timers: {hit} of 200 hit, {goals} in"); assert!(hit > 100);
}
#[test] fn he_stands_where_the_classic_one_does() {
    for (d, y, out, side) in [(12.0, 0.0, 1.95, 0.0), (18.0, 9.0, 1.9, 0.72), (45.0, 5.0, 1.85, 0.0), (12.0, 9.0, 1.55, 1.15)] { let q = keeper::stand(d, y); println!("puck {d} out {y} across: he is {:.2} out {:.2} across, original {out} {side}", q.x, q.y); assert!((q.x - out).abs() < 0.4 && (q.y - side).abs() < 0.4); }
}
/// whole matches, everybody led by the computer or your man left standing
fn game(seed: u32, ticks: usize, you: u8) -> (Game, Vec<usize>, [f32; 2], Vec<[f32; 2]>) {
    let mut g = Game::teams(5, 5, true); g.dice = Dice(seed * 7717 + 3); let mut n = vec![0; 30]; let mut had = [0.0, 0.0]; let mut d = Dice(seed * 31 + 7); let mut p = Pad::default(); let mut sum = vec![[0.0f32; 2]; 12]; let mut c = 0.0;
    for _ in 0..ticks {
        let q = match you { 0 => bot::think(&g, g.you), 1 => Pad::default(), _ => { if d.next() < 0.05 { p.stick = V2::turned(d.next() * 6.283); } if d.next() < 0.08 { p.held = (d.next() * 8.0) as u8; } p } }; g.step(q); assert_ne!(g.men[g.you].role, 0, "nobody steers a goalkeeper"); assert_eq!(g.men[g.you].team, 0);
        for (i, m) in g.men.iter().enumerate() { assert!(m.p.x.is_finite() && m.v.len() < 30.0 && (wall(m.p).0 > 0.2 || m.outside()), "{i} left the ice {:?}", m.p); if m.role == 0 { let x = GOAL + m.p.x * m.attack(); assert!((-0.6..9.5).contains(&x) && m.p.y.abs() < 9.0, "goalkeeper away from home: {x} {:?}", m.act); } sum[i][0] += m.p.x; sum[i][1] += m.p.y; } c += 1.0;
        let q = &g.puck; assert!(q.p.x.is_finite() && q.p.y >= 0.0 && q.p.y < 8.0 && wall(q.flat()).0 > -0.05, "{:?} {:?} {:?} last {:?}", q.p, q.v, g.holder, g.men[g.last].act); if g.pause == 0 && g.draw == 0 { n[29] += 1; if let Some(h) = g.holder { had[g.men[h].team as usize] += 1.0; } }
        for (t, _, who) in g.told.drain(..) { let k = match t { Tell::Goal(s) => if s > 0 { 0 } else { 1 }, Tell::Shot | Tell::Slap => 2 + g.men[who].team as usize, Tell::Pass => 4 + g.men[who].team as usize, Tell::Save => 6, Tell::Caught => 7, Tell::Whistle => 8, Tell::Check => 9, Tell::Block => 10, Tell::Drop => 11, Tell::Pick => 12, Tell::Puck(Touch::Post) => 13, Tell::Poke => 14, _ => 20 }; n[k] += 1; }
    }
    for s in sum.iter_mut() { s[0] /= c; s[1] /= c; } (g, n, had, sum)
}
#[test] fn matches() {
    for you in [0u8, 1, 2] {
        let mut n = vec![0; 30]; let mut had = [0.0; 2]; let mut last = vec![]; for r in (1..=4).map(|s| std::thread::spawn(move || game(s, 3600 * 15, you))).collect::<Vec<_>>() { let (_, a, h, sum) = r.join().unwrap(); for i in 0..30 { n[i] += a[i]; } had[0] += h[0]; had[1] += h[1]; last = sum; }
        println!("{}: an hour. goals {}:{} shots {}:{} passes {}:{} stops {} caught {} whistles {} checks {} blocks {} face-offs {} picks {} posts {} pokes {} puck {:.0}%:{:.0}%", ["all computer", "you stand still", "you go wild"][you as usize], n[0], n[1], n[2], n[3], n[4], n[5], n[6], n[7], n[8], n[9], n[10], n[11], n[12], n[13], n[14], had[0] * 100.0 / n[29] as f32, had[1] * 100.0 / n[29] as f32);
        if you == 1 { assert!(had[0] * 100.0 / (n[29] as f32) < 60.0, "standing still must not keep the puck"); }
        if you == 0 { println!("mean places {:?}", last.iter().map(|q| (q[0].round() as i32, q[1].round() as i32)).collect::<Vec<_>>()); assert!(n[0] + n[1] > 15 && n[0] + n[1] < 200, "goals"); assert!(n[2] > 100 && n[3] > 100, "shots"); assert!(n[4] > 200 && n[5] > 200, "passes"); }
    }
}
#[test] fn faceoffs() {
    let play = |press: i32| (0..300u32).filter(|k| { let mut g = Game::teams(5, 5, true); g.dice = Dice(k * 991 + 5); g.drop_puck(); let (mut t, mut since) = (0, -1); while g.draw > 0 && t < 400 { g.step(pad(v2(-1.0, 0.0), if since >= press && press >= 0 && since < press + 4 { B } else { 0 })); if since >= 0 { since += 1; } else if g.told.iter().any(|q| q.0 == Tell::Drop) { since = 0; } t += 1; } assert!(g.draw == 0); let won = g.men[g.last].team == 0; assert!(!won || press < 0 || g.puck.v.x < 0.0); won }).count() as i32 / 3;
    let none = play(-1); let row: Vec<_> = [0, 5, 10, 15, 20, 25, 30, 33].iter().map(|k| (*k, play(*k))).collect(); println!("face-offs won in %: doing nothing {none}, pressing so many ticks after the puck is let go {row:?}"); assert!(none < 30 && row[4].1 > 70 && row[5].1 > 70 && row[6].1 > 60 && row[0].1 < 40);
}
