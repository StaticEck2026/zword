//! level MINUTES [MASK] [SEED]: how hard the goalkeepers are to beat, with the bodies as they are drawn: goals and shots
use rink_core::{body::*, bot, extra::*, game::*, math::*};
fn look(seed: u32, minutes: u32, mask: u16) -> [f32; 3] {
    let j = Joints::new(&MAN); let mut n = [0.0; 3]; let mut left = 3600 * minutes as i64; let mut round = 0;
    while left > 0 { round += 1; let mut g = Game::teams(5, 5, true); g.dice = Dice(seed + round * 7919); g.wits = mask; g.keen = std::env::var("KEEN").ok().and_then(|k| k.parse().ok()).unwrap_or(1.0); g.laws(true, true, true); g.watch = true; g.match_of(3 * 3600); let mut b: Vec<_> = g.men.iter().map(|_| Body::new()).collect();
        while left > 0 { left -= 1; n[2] += 1.0 / 3600.0; let y = g.you; g.step(bot::think(&g, y)); for (q, ..) in &std::mem::take(&mut g.told) { match q { Tell::Goal(_) => n[0] += 1.0, Tell::Shot | Tell::Slap => n[1] += 1.0, _ => {} } } if g.time.stage != Stage::Play { break; }
            for i in 0..g.men.len() { let m = &g.men[i]; b[i].step(m, m.p, m.face, (g.holder == Some(i)).then_some(g.puck.p), 0.0, TICK, &MAN, &j); }
            let was = std::mem::take(&mut g.limbs); g.limbs = (0..g.men.len()).map(|i| b[i].limbs(was.get(i).map(|w| (w, TICK)))).collect(); } }
    n
}
fn main() { let a: Vec<f32> = std::env::args().skip(1).filter_map(|a| a.parse().ok()).collect(); let (mins, mask) = (a.first().copied().unwrap_or(4.0) as u32, a.get(1).copied().unwrap_or(1023.0) as u16); let seed = a.get(2).map_or(9, |s| *s as u32); let r: Vec<_> = (0..4).map(|k| std::thread::spawn(move || look(k * 131 + seed, mins, mask))).collect(); let mut s = [0.0f32; 3]; for q in r { let v = q.join().unwrap(); for i in 0..3 { s[i] += v[i]; } } println!("mask {mask}: {:.0} min, goals {:.0} = {:.2} per 15 min (+-{:.2}), shots {:.1}, in {:.2} %", s[2], s[0], s[0] / s[2] * 15.0, s[0].sqrt() / s[2] * 15.0, s[1] / s[2] * 15.0, 100.0 * s[0] / s[1]); }
