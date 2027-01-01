//! The netting: does it hold a shot, swing back, and go to sleep?
use rink_core::{cloth::*, game::TICK, math::*, puck::*, rink::*};
fn net() -> Cloth { // a goal like the one in the arena, as the picture gives it
    let n = 14; let h = 0.915f32; let bow = |deep: f32, mid: f32, z: f32, sg: f32| -> Vec<V3> { (0..=n).map(|i| { let a = std::f32::consts::PI * i as f32 / n as f32; let y = h * (1.0 + a.cos()) / 2.0; let mut b = if i > 0 && i < n { deep * a.sin().powf(0.55) } else { 0.0 }; if a > 1.5708 { b = b.max(deep * mid); } v3(GOAL + b, z, -sg * y) }).collect() };
    let (mut p, mut uv, mut t) = (vec![], vec![], vec![]); let mut quad = |q: [V3; 4]| { let k = p.len() as u32; for v in q { p.push(v); uv.push(v2(0.0, 0.0)); } t.push([k, k + 1, k + 2]); t.push([k, k + 2, k + 3]); };
    for sg in [-1.0f32, 1.0] { let (top, foot) = (bow(0.56, 0.72, BAR, sg), bow(1.1, 0.80, 0.03, sg)); for i in 0..n { let (a, b) = (top[i], top[i + 1]); quad([v3(GOAL, BAR, a.z), a, b, v3(GOAL, BAR, b.z)]); let w = |q: V3, w: V3, u: f32| { let k = u.powf(1.35); v3(q.x + (w.x - q.x) * k, q.y + (w.y - q.y) * u, q.z + (w.z - q.z) * k) }; for j in 0..6 { let (u, v) = (j as f32 / 6.0, (j + 1) as f32 / 6.0); quad([w(a, foot[i], u), w(a, foot[i], v), w(b, foot[i + 1], v), w(b, foot[i + 1], u)]); } } }
    let (w, of) = joined(&p); let mut w = w; let t: Vec<[u32; 3]> = t.iter().map(|t| t.map(|k| of[k as usize])).filter(|t| t[0] != t[1] && t[1] != t[2] && t[0] != t[2]).collect(); let mut uv = vec![v2(0.0, 0.0); w.len()]; let t = finer(&mut w, &mut uv, &t); Cloth::new(w, &t)
}
#[test] fn it_catches_the_puck() {
    let mut c = net(); println!("{} points, {} tied, drawn out by {:.3}", c.p.len(), c.tied.iter().filter(|q| **q).count(), c.tight()); assert!(!c.step(TICK, None), "it sleeps");
    for (k, (y, z, v)) in [(0.0, 0.0, v3(34.0, 0.0, 3.0)), (0.7, 0.5, v3(30.0, 4.0, 2.0)), (1.0, -0.6, v3(25.0, 1.0, -6.0)), (0.3, 0.2, v3(12.0, 0.0, 9.0)), (0.0, 0.1, v3(5.0, 0.0, 0.0))].into_iter().enumerate() {
        let mut q = Puck { p: v3(GOAL - 0.3, y, z), luck: Dice(k as u32 * 7 + 1), flat: y == 0.0, ..Puck::default() }; q.v = v; let mut t = vec![]; let (mut most, mut tight, mut poke, mut asleep) = (0.0f32, 0.0f32, -9.0f32, None); for i in 0..400 { q.step(TICK, &mut t); let moved = c.step(TICK, (q.p.x > GOAL - 1.0).then_some((q.p + v3(0.0, HALF, 0.0), q.netted != 0))); if moved { asleep = None; } else if asleep.is_none() { asleep = Some(i); } most = most.max(c.bulge()); tight = tight.max(c.tight());
            // is there always net behind it?
            if q.netted != 0 { let far = c.p.iter().filter(|p| (p.z - q.p.z).abs() < 0.10 && (p.y - q.p.y - HALF).abs() < 0.10).map(|p| p.x).fold(0.0, f32::max); if far > 0.0 { poke = poke.max(q.p.x - far); } } }
        println!("{k}: pushed out {most:.2} m, threads {tight:.2}, the puck no further than {poke:.2} from it, asleep {asleep:?}, puck at {:?}", q.p); assert!(q.netted == 1 && poke < -0.05 && tight < 1.9 && asleep.is_some()); if y > 0.25 { assert!(most > 0.05, "{k}: {most}"); } } // low down it is the padded skirt that stops it
    c.knock(v3(1.5, 0.0, 0.5)); let mut n = 0; let mut most = 0.0f32; while c.step(TICK, None) && n < 2000 { n += 1; most = most.max(c.bulge()); } println!("knocked: {n} ticks awake, {most:.3} m"); assert!(n < 1200 && most > 0.01); assert!(c.bulge() < 0.06, "{}", c.bulge());
    let t = std::time::Instant::now(); for _ in 0..600 { c.awake = 1.0; c.step(TICK, None); } println!("{:.3} ms a tick", t.elapsed().as_secs_f32() * 1000.0 / 600.0);
}
