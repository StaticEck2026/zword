use rink_core::{body::*, doll, edit, game::*, math::*, scene::*};
use std::sync::Mutex;
static ONE: Mutex<()> = Mutex::new(()); // the changed moves are the same for everybody
struct Show { g: Game, b: Vec<Body>, j: Joints }
impl Show {
    fn new(s: &Scene) -> Show { let g = stage(s); let b = vec![Body::new(); 13]; let mut o = Show { g, b, j: Joints::new(&MAN) }; o.after(0.0); o }
    fn after(&mut self, dt: f32) { let feel = doll::Feel::default(); for i in 0..12 { if self.g.men[i].p.y < -50.0 { continue; } let m = &self.g.men[i]; self.b[i].step(m, m.p, m.face, None, 0.0, dt, &MAN, &self.j); self.b[i].limp(m, m.p, m.face, dt, &self.j, &feel, &[]); } }
    fn frame(&mut self) { for (m, b) in self.g.men.iter_mut().zip(self.b.iter_mut()) { b.lead(m); } self.g.step(Pad::default()); self.after(TICK); }
}
fn first() -> Vec<Scene> { read(include_str!("../../../app/scenes.txt")) }

/// where his hips are in the rink, as one sees them
fn hips(m: &Skater, b: &Body) -> V3 { let (f, q) = (V2::turned(m.face), b.bones[0].1); let w = m.p + f.left() * q.x - f * q.y; v3(w.x, w.y, q.z) }
#[test] fn what_the_first_scenes_show() {
    let _l = ONE.lock().unwrap(); edit::take("move = JAB\n"); let all = first(); assert_eq!(all.len(), 5);
    for s in &all { let mut w = Show::new(s); let mut told = String::new(); let mut acts = std::collections::BTreeSet::new(); let mut most = 0.0f32; let mut was: Vec<V2> = w.g.men.iter().map(|m| m.p).collect(); let mut seen: Vec<V3> = (0..12).map(|i| hips(&w.g.men[i], &w.b[i])).collect(); let mut limp = [false; 12]; let mut sight = 0.0f32;
        for f in 0..s.len { w.frame(); for t in w.g.told.drain(..) { if !matches!(t.0, Tell::Push | Tell::Puck(_)) { told += &format!("{f}:{:?}({}) ", t.0, t.2); } } for i in 0..12 { let m = &w.g.men[i]; if m.p.y < -50.0 { continue; } acts.insert(format!("{i}{:?}", m.act)); let d = (m.p - was[i]).len(); if d > most { most = d; } let h = hips(m, &w.b[i]); let e = (h - seen[i]).len(); seen[i] = h; sight = sight.max(e); assert!(e < 0.35, "{} {f} man {i} is seen to jump {e} {:?}", s.name, m.act);
            // as he comes out of a fall behind the boards his place in the rules goes to the bench, he himself stays where he lies
            let over = limp[i] && w.b[i].doll().is_none() && m.act == Act::Over; limp[i] = w.b[i].doll().is_some(); assert!(d < if over { 0.60 } else { 0.40 }, "{} {f} man {i} jumps {d} {:?}", s.name, m.act); for q in &w.b[i].bones { assert!(q.1.x.is_finite() && q.1.len() < 5.0); } } was = w.g.men.iter().map(|m| m.p).collect(); }
        println!("{}: score {:?}, fastest step {most:.2}, as seen {sight:.2}\n   {told}\n   {acts:?}", s.name, w.g.score);
        match s.name.as_str() { "OVER THE BOARDS" => assert!(acts.contains("6Over") && acts.iter().any(|a| a.starts_with("6Vault"))), "ONE-TIMER" => assert!(told.contains("Slap") || told.contains("Shot")), "TWO AGAINST ONE" => assert!(acts.contains("1Shot") && acts.iter().any(|a| a.starts_with("10Down"))), "HEAD OVER HEELS" => assert!(acts.contains("8Heels")), _ => assert!(acts.contains("8Boards")) } }
}
/// everybody is exactly where he was put, at exactly that frame, and stays in one piece on the way
#[test] fn on_the_mark() {
    let _l = ONE.lock().unwrap(); let mut s = Scene::new("marks"); let mut d = Dice(5); for i in [0usize, 3, 7, 5] { let mut p = v2(20.0 * d.both(), 9.0 * d.both()); for k in 0..6u16 { s.men[i].path.push(Spot { f: k * 50, p, face: if k % 3 == 1 { Some(d.both() * 3.0) } else { None } }); p = v2((p.x + 6.0 * d.both()).clamp(-24.0, 24.0), (p.y + 6.0 * d.both()).clamp(-11.0, 11.0)); } }
    s.tidy(); let mut w = Show::new(&s); for f in 0..=260u16 { for i in [0usize, 3, 7, 5] { if let Some(q) = s.men[i].path.iter().find(|q| q.f == f) { let m = &w.g.men[i]; assert!((m.p - q.p).len() < 0.02, "man {i} frame {f}: {:?} {:?}", m.p, q.p); if let Some(a) = q.face { assert!(wrap(m.face - a).abs() < 0.01, "man {i} frame {f} looks to {} not {a}", m.face); } } } w.frame(); }
}
/// the same scene looks the same every time, also when it goes on from a copy in the middle
#[test] fn the_same_again() {
    let _l = ONE.lock().unwrap(); for s in first() { let mut a = Show::new(&s); let mut half = None; for f in 0..300 { if f == 97 { half = Some(Show { g: a.g.clone(), b: a.b.clone(), j: Joints::new(&MAN) }); } a.frame(); } let mut b = half.unwrap(); for _ in 97..300 { b.frame(); } for i in 0..12 { assert_eq!(a.g.men[i].p, b.g.men[i].p); assert_eq!(a.b[i].bones[4].1, b.b[i].bones[4].1); } assert_eq!(a.g.puck.p, b.g.puck.p); }
}
#[test] fn as_text_and_back() {
    let all = first(); assert_eq!(read(&write(&all)), all); let mut d = Dice(9); let line = write(&all);
    for _ in 0..400 { // damaged files break nothing
        let mut t: Vec<char> = line.chars().collect(); for _ in 0..30 { let k = (d.next() * t.len() as f32) as usize % t.len(); t[k] = ['9', ';', '-', '.', '\n', 'x', '=', ' '][(d.next() * 8.0) as usize % 8]; } let t: String = t.into_iter().collect(); for s in read(&t) { let mut w = Show::new(&s); for _ in 0..3 { w.frame(); } } }
}
#[test] fn it_goes_on_as_a_match() {
    let _l = ONE.lock().unwrap(); for s in first() { let mut w = Show::new(&s); for _ in 0..60 { w.frame(); } let mut g = Game::teams(5, 5, true); g.match_of(3600 * 5); let k = s.men.iter().position(|m| !m.path.is_empty()).unwrap(); let p = w.g.men[k].p; g.play_on(&w.g); assert_eq!(g.men[k].p, p); for _ in 0..1200 { let p = rink_core::bot::think(&g, g.you); g.step(p); for m in &g.men { assert!(m.p.x.is_finite() && m.p.y.abs() < 20.0); } } }
}

// ---------------------------------------------------------------- moves changed by hand
#[test] fn every_move_can_be_changed() {
    let _l = ONE.lock().unwrap(); edit::take("move = JAB\n"); let j = Joints::new(&MAN); let mut st = edit::Stage::new();
    for n in 0..edit::SLOTS.len() { let s = &edit::SLOTS[n]; edit::set(n, vec![]); let f = s.len as i32 / 2; st.seek(n, f, true, &j); let plain = st.body.bones; let h = st.handles();
        for p in 0..edit::POINTS { let w = st.moves(p); if w.is_empty() || h[p].is_none() { continue; } let d = st.pull(p, v3(0.03, 0.0, 0.02), &j); assert!(d.iter().all(|v| v.is_finite()), "{} {p}", s.name); }
        // the left hand or, on the stick, the hips: pulled where they shall go, there they go
        let d = st.pull(2, v3(0.04, 0.0, -0.05), &j); edit::set(n, vec![(f as u16, d)]); st.seek(n, f, true, &j); let now = st.handles()[2].unwrap() - h[2].unwrap(); assert!((now - v3(0.04, 0.0, -0.05)).len() < 0.02, "{}: {now:?}", s.name);
        for q in &st.body.bones { assert!(q.1.len() < 4.0 && q.1.z > -0.5); } edit::set(n, vec![]); st.seek(n, f, true, &j); for k in 0..18 { assert!((st.body.bones[k].1 - plain[k].1).len() < 1e-5); } }
}
#[test] fn moves_as_text() {
    let _l = ONE.lock().unwrap(); let mut p = [0.0; N]; p[2] = -0.125; p[9] = 0.5; edit::set(6, vec![(0, p), (11, p)]); edit::set(0, vec![(24, p)]); let t = edit::text(); println!("{t}"); assert_eq!(edit::take(&t), 5); assert_eq!(edit::text(), t); assert_eq!(edit::take("nothing here"), 0); assert_eq!(edit::text(), t);
    // in the match: the shot is lower, afterwards nothing of it is left
    let j = Joints::new(&MAN); let mut g = Game::teams(5, 5, true); g.draw = 0; let run = |g: &Game| { let mut m = g.men[0].clone(); m.v = v2(0.0, 0.0); let mut b = Body::new(); let mut o = vec![]; let mut last = 9.0f32; for t in 0..90u16 { m.act = if t < 40 { Act::Free } else if t < 62 { Act::Shot } else { Act::Free }; m.t = if t >= 40 && t < 62 { t - 40 } else { t }; b.step(&m, m.p, m.face, None, 0.0, TICK, &MAN, &j); let z = b.bones[0].1.z; if last < 9.0 { assert!((z - last).abs() < 0.09, "hips jump at {t}: {last} {z}"); } last = z; o.push(z); } o };
    let changed = run(&g); edit::set(6, vec![]); edit::set(0, vec![]); let plain = run(&g); println!("{:.3} {:.3} {:.3}", plain[50] - changed[50], plain[39] - changed[39], plain[88] - changed[88]); assert!(plain[50] - changed[50] > 0.06 && (plain[88] - changed[88]).abs() < 0.01 && (plain[39] - changed[39]).abs() < 0.01); edit::take("move = JAB\n");
}
#[test] #[ignore] fn look() { let s = first().remove(1); let mut w = Show::new(&s); for f in 0..150 { w.frame(); if f > 70 && f % 3 == 0 { let g = &w.g; println!("{f} puck {:.1} {:.1} {:.1} to {:?} man {:?} rest {} armed {} reach {:?} {:?} holder {:?}", g.puck.p.x, g.puck.p.z, g.puck.p.y, g.to, g.men[0].p, g.men[0].rest, g.men[0].armed, reach(&g.men[0]), g.men[0].act, g.holder); } } }
/// a change late in a scene leaves everything before the frame it names as it was
#[test] fn what_a_change_reaches() {
    let _l = ONE.lock().unwrap(); let mut d = Dice(31); for s in first() { for _ in 0..12 { let mut o = s.clone(); let i = loop { let i = (d.next() * 12.0) as usize % 12; if o.men[i].path.len() > 1 { break i; } }; let n = o.men[i].path.len(); let k = (d.next() * n as f32) as usize % n;
        match (d.next() * 4.0) as u32 { 0 => o.men[i].path[k].p += v2(1.5, 0.7), 1 => { o.men[i].path.remove(k); } 2 => { let f = o.men[i].path[k].f + 9; o.men[i].deeds.push(Deed { f, what: What::Fall, how: 2, way: None }); } _ => { let p = o.men[i].path[k]; o.men[i].path.push(Spot { f: p.f + 13, p: p.p + v2(1.0, -1.0), face: Some(1.0) }); } } o.tidy();
        let from = differs(&s, &o).min(s.len); let (mut a, mut b) = (Show::new(&s), Show::new(&o)); for f in 0..from { for q in 0..12 { assert_eq!(a.g.men[q].p, b.g.men[q].p, "{} man {i} key {k}: differs at {f}, said {from}", s.name); } assert_eq!(a.g.puck.p, b.g.puck.p); a.frame(); b.frame(); } } }
}
