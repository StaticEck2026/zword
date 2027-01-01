//! For the two editors in the game: moves changed by hand and scenes, seen frame by frame. The match waits meanwhile.
use crate::*;
use rink_core::{edit, scene::{self, Scene}};

type Shot = (Game, Vec<Body>);
/// a scene as a film: every so often it is kept as it stands, so that one can go to and fro
#[derive(Default)]
pub struct Reel { scene: Option<Scene>, kept: Vec<Shot>, now: Option<(Shot, u16)>, shown: bool }
const EVERY: u16 = 12;
impl Reel {
    fn load(&mut self, s: Scene) {
        let from = match &self.scene { Some(o) => scene::differs(o, &s), None => 0 }; if from == u16::MAX && self.now.is_some() { self.scene = Some(s); return; } self.shown = false;
        // what comes before the change stays
        let n = if from == 0 { 0 } else { (from - 1) as usize / EVERY as usize + 1 }; self.kept.truncate(n); let a = std::sync::Arc::new(s.clone()); for k in self.kept.iter_mut() { if let Some(p) = &mut k.0.play { p.scene = a.clone(); } }
        self.now = self.kept.last().cloned().map(|k| (k, (self.kept.len() as u16 - 1) * EVERY)); self.scene = Some(s);
    }
    /// goes to a frame, or as far as the time allows; whether it is there
    fn seek(&mut self, f: u16, joints: &Joints, feel: &Feel, limit: std::time::Duration, thuds: &mut Vec<[f32; 6]>) -> bool {
        let Some(s) = &self.scene else { return true; }; let start = std::time::Instant::now(); let k = ((f / EVERY) as usize).min(self.kept.len().saturating_sub(1));
        if self.now.is_none() && self.kept.is_empty() { let g = scene::stage(s); let mut b = vec![Body::new(); g.men.len() + 1]; let mut o = (g, vec![]); for _ in 0..3 { follow(&mut o.0, &mut b, joints, feel, 0.1, thuds); } o.1 = b; self.kept.push(o.clone()); self.now = Some((o, 0)); self.shown = false; }
        let at = self.now.as_ref().map_or(u16::MAX, |n| n.1); if at > f || (k as u16) * EVERY > at { self.now = Some((self.kept[k].clone(), k as u16 * EVERY)); self.shown = false; }
        let (o, at) = self.now.as_mut().unwrap();
        while *at < f { if start.elapsed() > limit { return false; } self.shown = false; o.0.dolls = feel.on; for (m, b) in o.0.men.iter_mut().zip(o.1.iter_mut()) { b.lead(m); } o.0.step(Pad::default()); o.0.left = 1.0; follow(&mut o.0, &mut o.1, joints, feel, TICK, thuds); *at += 1; if *at % EVERY == 0 && self.kept.len() == (*at / EVERY) as usize { let mut k = o.clone(); k.0.told.clear(); self.kept.push(k); } } true
    }
}
fn list(p: &[f32; N]) -> PackedFloat32Array { p.iter().copied().collect() }
#[godot_api(secondary)]
impl Rules {
    /// the match steps aside for the editors, or comes back
    #[func] fn aside(&mut self, on: bool) {
        if on && self.kept.is_none() { let mut g = Game::teams(5, 5, true); g.draw = 0; g.puck.temper = self.g.puck.temper; g.official.go(Act::Free); let b = vec![Body::new(); g.men.len() + 1]; self.kept = Some((std::mem::replace(&mut self.g, g), std::mem::replace(&mut self.bodies, b))); self.reel = Reel::default(); self.clear_away(); }
        if !on && let Some((g, b)) = self.kept.take() { self.g = g; self.bodies = b; self.g.told.clear(); self.thuds.clear(); self.reel = Reel::default(); }
    }
    fn clear_away(&mut self) { let n = self.g.men.len(); for i in 0..=n { let m = if i < n { &mut self.g.men[i] } else { &mut self.g.official }; m.p = v2(0.0, -300.0 - 4.0 * i as f32); m.was = (m.p, m.face); m.v = v2(0.0, 0.0); m.go(Act::Free); m.kit = 0; m.hood = 0.0; } self.g.holder = None; self.g.puck.p = v3(0.0, 0.0, -300.0); self.g.puck_was = self.g.puck.p; self.g.told.clear(); }

    // ------------------------------------------------------------ moves
    /// group, name, frames, how it goes on (0 once, 1 round and round, 2 stays)
    #[func] fn moves(&self) -> PackedStringArray { edit::SLOTS.iter().map(|s| GString::from(&format!("{}|{}|{}|{}", s.group, s.name, s.len, s.way as u8))).collect() }
    #[func] fn move_parts(&self) -> PackedStringArray { edit::PARTS.iter().map(|s| GString::from(*s)).collect() }
    #[func] fn move_turns(&self, k: i64) -> bool { edit::turns(k as usize) }
    /// the frames that have a key
    #[func] fn move_keys(&self, n: i64) -> PackedInt32Array { edit::keys(n as usize).iter().map(|k| k.0 as i32).collect() }
    /// what is changed at a frame, between two keys as well
    #[func] fn move_at(&self, n: i64, f: i64) -> PackedFloat32Array { list(&edit::at(n as usize, f as f32)) }
    #[func] fn move_key(&mut self, n: i64, f: i64, p: PackedFloat32Array) { let mut k = edit::keys(n as usize); k.retain(|q| q.0 as i64 != f); let mut o = [0.0; N]; for (a, b) in o.iter_mut().zip(p.as_slice()) { *a = *b; } k.push((f.clamp(0, 9999) as u16, o)); edit::set(n as usize, k); }
    #[func] fn move_drop(&mut self, n: i64, f: i64) { let mut k = edit::keys(n as usize); k.retain(|q| f >= 0 && q.0 as i64 != f); edit::set(n as usize, k); }
    /// for a moment everything as the game has it
    #[func] fn move_plain(&self, on: bool) { edit::plain(on); }
    #[func] fn moves_text(&self) -> GString { GString::from(&edit::text()) }
    /// how many lines were understood; without any, all stays as it is
    #[func] fn moves_take(&mut self, t: GString) -> i64 { edit::take(&t.to_string()) as i64 }
    #[func] fn moves_clear(&mut self) { for n in 0..edit::SLOTS.len() { edit::set(n, vec![]); } }
    /// one man alone at this frame of a move; which one of them it is
    #[func] fn move_show(&mut self, n: i64, f: i64, fresh: bool, at: Vector2, face: f64) -> i64 {
        let n = (n.max(0) as usize).min(edit::SLOTS.len() - 1); self.stand.seek(n, f as i32, fresh, &self.joints); let mut m = self.stand.man().clone(); let i = if m.role == 0 { 5 } else if m.team > 1 { self.g.men.len() } else { 0 }; self.clear_away();
        m.p = v2(at.x, at.y); m.v = v2(0.0, 0.0); m.face = face as f32; m.was = (m.p, m.face); self.bodies[i] = self.stand.body.clone(); let o = if i < self.g.men.len() { &mut self.g.men[i] } else { &mut self.g.official }; m.own = o.own; m.role = o.role; m.line = o.line; m.team = o.team; *o = m; i as i64
    }
    /// one man alone at this frame of a recorded move, anything between two frames as well; which one of them it is. `along`: he goes and turns as he did
    #[func] fn reel_look(&mut self, n: i64, f: f64, along: bool) -> i64 {
        let Some(c) = reel::clips().get(n.max(0) as usize) else { return 0; }; let i = if c.kind == 1 { 5 } else if c.group.starts_with("ref") { self.g.men.len() } else { 0 }; self.clear_away();
        let w = if along { c.way(f as f32) } else { [0.0; 3] }; let b = &mut self.bodies[i]; b.fitted(c.kind, c.at(f as f32), &MAN, &self.joints); let o = if i < self.g.men.len() { &mut self.g.men[i] } else { &mut self.g.official };
        o.p = v2(0.0, -w[0]) + v2(-w[1], 0.0); o.face = -w[2]; o.was = (o.p, o.face); o.v = v2(0.0, 0.0); o.kit = if c.kind == 2 && i == 0 { 7 } else { 0 }; i as i64
    }
    /// the points one can take hold of; far down where there is none
    #[func] fn move_points(&self) -> PackedVector3Array { self.stand.handles().iter().map(|p| p.map_or(Vector3::new(0.0, -99.0, 0.0), turned_over)).collect() }
    /// a point is pulled this far: what has to be added to the numbers
    #[func] fn move_pull(&self, point: i64, by: Vector3) -> PackedFloat32Array { list(&self.stand.pull(point as usize, v3(by.x, -by.z, by.y), &self.joints)) }

    // ------------------------------------------------------------ scenes
    /// a text in the way it is written into the file: only what makes sense, everything in its place
    #[func] fn scenes_tidy(&self, t: GString) -> GString { GString::from(&scene::write(&scene::read(&t.to_string()))) }
    /// name, how many different ways there are
    #[func] fn scene_deeds(&self) -> PackedStringArray { scene::WHATS.iter().map(|w| GString::from(&format!("{}|{}", w.1, (0..w.2).map(|k| scene::how(w.0, k)).collect::<Vec<_>>().join("|")))).collect() }
    #[func] fn scene_load(&mut self, t: GString) -> bool { let Some(s) = scene::read(&t.to_string()).into_iter().next() else { return false; }; self.reel.load(s); true }
    /// shows this frame; false: not there yet, ask again. `heard`: with everything that happened in it
    #[func] fn scene_seek(&mut self, f: i64, heard: bool, ms: f64) -> bool {
        let mut thuds = vec![]; if !self.reel.seek(f.clamp(0, scene::LONGEST as i64 * 2) as u16, &self.joints, &self.feel, std::time::Duration::from_secs_f64(ms.max(0.0) * 0.001), &mut thuds) { return false; }
        if !self.reel.shown && let Some(((g, b), _)) = &mut self.reel.now { let told = std::mem::take(&mut g.told); let mut before = std::mem::take(&mut self.g.told); self.g = g.clone(); self.bodies.clone_from(b); if heard { before.extend(told); self.g.told = before; self.thuds.append(&mut thuds); } self.reel.shown = true; } true
    }
    /// where the path of a man goes, a place every third frame
    #[func] fn scene_path(&self, i: i64) -> PackedVector2Array { let mut o = PackedVector2Array::new(); if let Some(s) = &self.reel.scene && let Some(q) = s.men[i as usize].path.last() { let mut f = 0; while f < q.f + 3 { if let Some(p) = s.at(i as usize, f.min(q.f) as f32) { o.push(Vector2::new(p.x, p.y)); } f += 3; } } o }
    /// where the path has him, whether he is there or not
    #[func] fn scene_at(&self, i: i64, f: i64) -> Vector2 { self.reel.scene.as_ref().and_then(|s| s.at(i as usize, f as f32)).map_or(Vector2::new(0.0, -300.0), |p| Vector2::new(p.x, p.y)) }
    #[func] fn scene_himself(&self, i: i64) -> bool { self.reel.scene.as_ref().is_some_and(|s| s.himself(i as usize)) }
    #[func] fn scene_out(&self, i: i64) -> bool { self.g.men.get(i as usize).is_none_or(|m| m.p.y < -50.0) }
    #[func] fn scene_looks(&self, i: i64) -> f64 { self.g.men[i as usize].face as f64 }
    /// the match goes on from the scene as it stands; false: that match had no whole teams
    #[func] fn scene_play_on(&mut self) -> bool { let Some((mut g, b)) = self.kept.take() else { return false; }; if g.men.len() != self.g.men.len() || g.time.stage != Stage::Play { self.kept = Some((g, b)); return false; } g.play_on(&self.g); self.g = g; self.reel = Reel::default(); self.thuds.clear(); true }
    /// a scene that begins as the match stands at this moment, everybody skating on for a second
    #[func] fn scene_from_match(&self) -> GString {
        let Some((g, _)) = &self.kept else { return GString::new(); }; if g.men.len() != scene::MEN { return GString::new(); } let mut s = Scene::new("FROM THE MATCH"); s.puck = vec![(0, g.puck.p)]; s.holder = g.holder;
        for (i, m) in g.men.iter().enumerate() { if m.outside() || m.p.y.abs() > 12.9 { continue; } s.men[i].path.push(scene::Spot { f: 0, p: m.p, face: (m.v.len() < 0.6 || m.role == 0).then_some(m.face) }); if m.role != 0 && m.v.len() >= 0.6 { s.men[i].path.push(scene::Spot { f: 60, p: m.p + m.v * 0.9, face: None }); } } s.tidy(); GString::from(&scene::write(&[s]))
    }
}
