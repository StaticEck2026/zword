//! What the computer's men do with the puck, and how they come to lose it. The numbers in brackets were measured in the classic, two
//! computers against each other for ten minutes.
use rink_core::{bot, game::*, math::*, rink::*};
#[derive(Default, Clone, Debug)]
struct Habits { live: f32, held: f32, near: f32, passes: u32, made: u32, shots: Vec<f32>, long: Vec<f32>, lens: Vec<f32>, lost: [u32; 6], other: u32, quick: u32, all: u32, goals: [[u32; 2]; 4] }
const WHY: [&str; 6] = ["checked", "bumped", "poked", "hooked or held", "stick on the puck", "goalkeeper"];
fn watch(seed: u32, ticks: usize) -> Habits {
    let mut g = Game::teams(5, 5, true); g.dice = Dice(seed * 7717 + 3); g.mood = seed * 911; let mut h = Habits::default(); let mut since = 0.0; let mut kind = 0usize; let mut pass: Option<(usize, V2)> = None;
    for _ in 0..ticks {
        let had = g.holder.filter(|i| g.men[*i].role != 0); let q = bot::think(&g, g.you); g.step(q); let live = g.pause == 0 && g.draw == 0; if live { h.live += TICK; }
        if let (Some((by, from)), Some(k)) = (pass, g.holder) { h.long.push((g.men[k].p - from).len()); h.made += (g.men[k].team == g.men[by].team) as u32; pass = None; }
        if let Some(i) = g.holder.filter(|i| live && g.men[*i].role != 0) { h.held += TICK; since += TICK; let me = &g.men[i]; if g.men.iter().any(|o| o.team != me.team && o.role != 0 && (o.p - me.p).len() < 1.5) { h.near += TICK; } }
        if let Some(i) = had && g.holder != Some(i) { let m = &g.men[i]; if live { h.lens.push(since); }
            let by = |f: &dyn Fn(&Skater) -> bool| g.men.iter().any(|o| o.team != m.team && o.role != 0 && (o.p - m.p).len() < 2.6 && f(o));
            match m.act { _ if !live => h.other += 1, Act::Pass => { h.passes += 1; pass = Some((i, m.p)); } Act::Shot => h.shots.push((v2(m.attack() * GOAL, 0.0) - m.p).len()),
                Act::Down { .. } | Act::Boards | Act::Over | Act::Heels | Act::Hurt { .. } => h.lost[0] += 1, Act::Spin | Act::Reel => h.lost[1] += 1, Act::Held => h.lost[3] += 1,
                _ if by(&|o| o.act == Act::Poke) => h.lost[2] += 1, _ if by(&|o| o.act == Act::Hook) => h.lost[3] += 1,
                _ if g.men.iter().any(|o| o.role == 0 && o.team != m.team && (o.p - m.p).len() < 2.6) => h.lost[5] += 1, _ => h.lost[4] += 1 } }
        if g.holder.is_none() || g.holder != had { since = 0.0; } for q in g.told.drain(..) { if matches!(q.0, Tell::Shot | Tell::Slap) { h.all += 1; h.quick += g.quick as u32; let far = (v2(g.men[q.2].attack() * GOAL, 0.0) - g.men[q.2].p).len(); kind = if g.quick { 0 } else if far < 5.0 { 1 } else if far < 10.3 { 2 } else { 3 }; h.goals[kind][0] += 1; } if matches!(q.0, Tell::Goal(_)) { h.goals[kind][1] += 1; } }
    }
    h
}
fn part(v: &mut [f32]) -> [f32; 3] { v.sort_by(f32::total_cmp); [0.1, 0.5, 0.9].map(|q| v.get((v.len() as f32 * q) as usize).copied().unwrap_or(0.0)) }
fn all(n: u32, ticks: usize) -> Habits { let mut a = Habits::default(); for r in (1..=n).map(|s| std::thread::spawn(move || watch(s, ticks))).collect::<Vec<_>>() { let h = r.join().unwrap(); a.live += h.live; a.held += h.held; a.near += h.near; a.passes += h.passes; a.made += h.made; a.other += h.other; a.quick += h.quick; for k in 0..4 { for q in 0..2 { a.goals[k][q] += h.goals[k][q]; } } a.all += h.all; a.shots.extend(h.shots); a.long.extend(h.long); a.lens.extend(h.lens); for k in 0..6 { a.lost[k] += h.lost[k]; } } a }
#[test] fn with_the_puck() {
    let mut h = all(4, 3600 * 12); let m = h.live / 60.0; let lost: u32 = h.lost.iter().sum();
    println!("{m:.0} minutes of play. somebody has it {:.0}% (60)", h.held / h.live * 100.0);
    println!("a minute: passes {:.1} (13.9), {:.0}% arrive (74); shots {:.1} (4.3); lost otherwise {:.1} (5.7)", h.passes as f32 / m, h.made as f32 * 100.0 / h.long.len() as f32, h.shots.len() as f32 / m, lost as f32 / m);
    println!("  shots with the one-timers {:.1}, {:.0}% of them one-timers (in the classic every second or more)", h.all as f32 / m, h.quick as f32 * 100.0 / h.all as f32);
    println!("  goals in 15 minutes {:.1} (about 5); shots and goals from one-timers, near, middle, far {:?}", h.goals.iter().map(|q| q[1]).sum::<u32>() as f32 * 15.0 / m, h.goals);
    println!("a possession {:.1?} s (0.3 1.0 3.2); shots from {:.1?} m (4.0 7.7 15.2); passes {:.1?} m (2.0 8.3 16.0)", part(&mut h.lens), part(&mut h.shots), part(&mut h.long));
    println!("an opponent on him {:.1} s a minute (5.9), lost per second of that {:.2} (0.97)", h.near / m, lost as f32 / h.near);
    for k in 0..6 { println!("  {:18} {:.2} a minute", WHY[k], h.lost[k] as f32 / m); }
}
/// two men skate into each other, one has the puck. `kind`: 0 the other only runs into him, 1 the computer does with the other what it likes, 2 a check
fn into(seed: u32, angle: f32, pace: f32, kind: u8) -> (bool, bool) {
    let mut g = Game::teams(1, 1, false); g.draw = 0; g.men[0].act = Act::Free; g.men[1].act = Act::Free; g.dice = Dice(seed * 7919 + 5); g.mood = seed * 31; let b = V2::turned(angle); let at = v2(-8.0, 1.0);
    { let m = &mut g.men[0]; m.p = at; m.face = 0.0; m.drive = 0.0; m.v = v2(pace, 0.0); } { let m = &mut g.men[1]; m.p = at + v2(2.5, 0.0) + b * 2.5; m.face = angle + std::f32::consts::PI; m.drive = m.face; m.v = b * -pace; }
    g.holder = Some(0); let p = g.on_stick(0); g.puck.p = v3(p.x, 0.0, p.y); g.puck_was = g.puck.p; let mut met = 0;
    for _ in 0..100 { let q = g.men[0].p - g.men[1].p; if q.len() < 1.25 || met > 0 { met += 1; }
        if kind != 1 && met == 0 { let m = &mut g.men[1]; m.act = if kind == 2 { Act::Burst } else { Act::Reel }; m.t = 2; m.v = q.unit() * pace; m.face = q.angle(); }
        g.step(Pad { stick: v2(1.0, 0.0), held: 0 }); if met > 30 { break; } } (met > 0, g.holder == Some(0))
}
#[test] fn running_into_somebody() {
    let run = |kind: u8, pace: f32| { let mut n = [0u32; 2]; for k in 0..400 { let (met, kept) = into(k + 1, [0.0, 0.5, -0.5, 1.1, -1.1, 1.57, -1.57, 0.2][k as usize % 8], pace, kind); if met { n[0] += 1; n[1] += kept as u32; } } (n[0], n[1] * 100 / n[0].max(1)) };
    for pace in [4.0, 7.0, 9.5] { let r = [run(0, pace), run(1, pace), run(2, pace)]; println!("at {pace} m/s, met (times) and kept the puck (%): bumped {:?}, the computer's man {:?}, checked {:?}", r[0], r[1], r[2]); assert!(r[0].0 > 100 && r[0].1 >= 90, "a mere bump must not take the puck"); assert!(pace < 5.0 || r[2].1 < 45, "a check should"); }
}
