//! Hands on the stick, blade at the puck, feet on the ice, nothing jerks.
use rink_core::{body::*, game::*, math::*};
pub fn blade(b: &Body) -> V3 { let s = b.bones[17]; s.1 + s.0 * v3(0.0, -0.19 * 0.72, -1.41 - 0.19 * 0.72) }
#[test] fn blade_at_the_puck() {
    let j = Joints::new(&MAN); let mut worst = 0.0f32; let mut sum = 0.0; let mut n = 0.0;
    for k in 0..6 {
        let mut g = Game::new(0, 0); g.men[0].p = v2(-10.0, 0.0); g.holder = Some(0); let p = g.on_stick(0); g.puck.p = v3(p.x, 0.0, p.y); g.puck_was = g.puck.p; let mut b = Body::new();
        for t in 0..200 { let a = [0.0, 0.03, -0.03, 0.06, -0.06, 0.015][k] * t as f32; g.step(Pad { stick: V2::turned(a), held: 0 }); if g.holder != Some(0) { break; } let m = &g.men[0]; b.step(m, m.p, m.face, Some(g.puck.p), 0.0, TICK, &MAN, &j);
            if t > 30 { let f = V2::turned(m.face); let l = f.left(); let q = blade(&b); let w = m.p + l * q.x - f * q.y; let d = v3(w.x - g.puck.p.x, q.z, w.y - g.puck.p.z); worst = worst.max(d.len()); sum += d.len(); n += 1.0; if t % 50 == 0 { println!("way {k} tick {t}: blade off by left {:.3} ahead {:.3} up {:.3}", v2(d.x, d.z).dot(l), v2(d.x, d.z).dot(f), d.y); } } }
    }
    println!("blade to puck: {:.3} on average, {:.3} at worst", sum / n, worst); assert!(sum / n < 0.16 && worst < 0.45);
}
fn wild(name: &str, mut g: Game, seed: u32, minutes: u32, most: i32) -> i32 {
    let j = Joints::new(&MAN); let mut d = Dice(seed); let men = g.men.len(); let mut bodies = vec![Body::new(); men]; for (i, b) in bodies.iter_mut().enumerate() { let m = &g.men[i]; b.step(m, m.p, m.face, None, 0.0, TICK, &MAN, &j); } let mut last: Vec<_> = bodies.iter().map(|b| b.bones).collect(); let mut line = vec![0u8; men]; let mut prev = vec![(String::new(), String::new()); men]; let mut p = Pad::default(); let (mut jerk, mut what) = (0.0f32, String::new()); let mut low = 0.0f32; let mut count = 0; let mut short = 0.0f32;
    for t in 0..60 * 60 * minutes {
        if d.next() < 0.05 { p.stick = V2::turned(d.next() * 6.283); } if d.next() < 0.08 { p.held = (d.next() * 8.0) as u8; } g.step(p);
        for i in 0..men {
            let m = &g.men[i]; if m.t <= 1 && prev[i].0 != format!("{:?}{}", m.act, m.kind) { prev[i].1 = std::mem::replace(&mut prev[i].0, format!("{:?}{}", m.act, m.kind)); } if m.line != line[i] { line[i] = m.line; bodies[i] = Body::new(); for _ in 0..60 { bodies[i].step(m, m.p, m.face, None, 0.0, TICK, &MAN, &j); } last[i] = bodies[i].bones; } let was = bodies[i].pose; bodies[i].step(m, m.p, m.face, (g.holder == Some(i)).then_some(g.puck.p), 0.0, TICK, &MAN, &j); let b = &bodies[i]; assert!(b.pose.iter().all(|v| v.is_finite()), "{was:?}"); short = short.max(b.short);
            for k in 0..18 { let q = b.bones[k]; if k == 17 && (q.0.2.len() < 0.5 || last[i][17].0.2.len() < 0.5) { continue; } assert!(q.1.len() < 4.0 && (q.0.0.cross(q.0.1).dot(q.0.2) - 1.0).abs() < 0.02, "bone {} broken", BONES[k]); let s = (q.1 - last[i][k].1).len(); let swung = rink_core::body::reel::on() && (5..11).contains(&k) | (k == 17) && matches!(m.act, Act::Wind | Act::Shot | Act::Pass | Act::Saucer) && s < 0.55; if s > 0.3 && !swung { count += 1; if count < 60 { println!("  jerk {s:.2} {} {:?}{} {} after {} has {} side {:.1} grip {:.2} blade {:.2} {:.2} {:.2} top {:.2} {:.2} {:.2}", BONES[k], m.act, m.kind, m.t, prev[i].1, g.holder == Some(i), m.side, b.pose[30], b.pose[27], b.pose[28], b.pose[29], b.pose[24], b.pose[25], b.pose[26]); } } if s > 0.5 && t > 5 && std::env::var("SHOW").is_ok() { println!("BIG {s:.2} t {t} man {i} {} {:?} {} right {} was {:?} before {:?} pose x {:?}", BONES[k], m.act, m.t, m.card.right, last[i][k].1, q.1, &b.pose[24..34]); } if s > jerk && t > 5 { jerk = s; what = format!("{} {:?} {}", BONES[k], m.act, m.t); } if q.1.z < low { low = q.1.z; if low < -0.03 { println!("  low {low:.3} {} {:?} {}", BONES[k], m.act, m.t); } } }
            last[i] = b.bones;
        }
        g.told.clear();
    }
    println!("{name}: {count} jerks; fastest bone in one tick {jerk:.3} m ({what}); lowest joint {low:.3}; limbs short by {short:.3}"); assert!(low > -0.05 && count < most + if rink_core::body::reel::on() { 10 } else { 0 } && jerk < if rink_core::body::reel::on() { 0.6 } else { 0.5 }); count
}
/// how many depends much on the luck of one run, so it is the average of twelve
#[test] fn wild_but_whole() { let r: Vec<_> = (0..12).map(|k| std::thread::spawn(move || wild("few", Game::new(1, 2), 4711 + k * 97, 6, 30))).collect(); let n: i32 = r.into_iter().map(|q| q.join().unwrap()).sum(); println!("{:.1} jerks on average", n as f32 / 12.0); assert!(n < 21 * 12); }
#[test] fn whole_teams() { let r: Vec<_> = (1..=4).map(|k| std::thread::spawn(move || wild("teams", Game::teams(5, 5, true), k * 811, 6, 45))).collect(); for q in r { q.join().unwrap(); } }
