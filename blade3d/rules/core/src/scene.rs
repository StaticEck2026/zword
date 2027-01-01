//! Scenes made by hand in the game: who is where at which frame, what he does there, and where the puck begins.
//! The men skate along their paths; as soon as somebody shoots, falls or goes over the boards the rules of the game and the
//! falling bodies (doll.rs) take over, and afterwards he skates back to his path.
use crate::{extra::bench, game::*, keeper::{self, Kind}, math::*, puck::{Puck, Touch, GRAVITY}, rink::{net_between, wall, GOAL, WIDE}};
use std::f32::consts::PI;

pub const MEN: usize = 12; // as in Game::teams: centre, both wings, both defenders, goalkeeper; blue, then red
pub const NAMES: [&str; MEN] = ["BLUE 1", "BLUE 2", "BLUE 3", "BLUE 4", "BLUE 5", "BLUE KEEPER", "RED 1", "RED 2", "RED 3", "RED 4", "RED 5", "RED KEEPER"];
pub const LONGEST: u16 = 1800;
/// what somebody can be told to do; the number says how: where to, how hard, which one
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum What { Take, Shoot, Slap, Quick, Pass, Lift, Poke, Hook, Burst, Stop, Check, Spin, Stagger, Fall, Trip, Heels, Boards, Over, Hurt, Joy, Save, Lose, Drag, Twirl, Saucer, Block, Dive, Hip }
use What::*;
pub const WHATS: [(What, &str, u8); 28] = [(Take, "TAKES THE PUCK", 1), (Shoot, "SHOOTS", 9), (Slap, "SLAP SHOT", 9), (Quick, "SHOOTS AT ONCE", 9), (Pass, "PASSES TO", 13), (Lift, "LIFTS THE PUCK", 1), (Lose, "LOSES THE PUCK", 1), (Poke, "POKE CHECK", 1), (Hook, "HOOKS", 1), (Burst, "BURST OF SPEED", 1), (Stop, "HOCKEY STOP", 1),
    (Check, "CHECKS HIM", 5), (Spin, "IS SPUN ROUND", 2), (Stagger, "STAGGERS", 1), (Fall, "IS KNOCKED DOWN", 5), (Trip, "IS TRIPPED", 5), (Heels, "HEAD OVER HEELS", 5), (Boards, "INTO THE BOARDS", 5), (Over, "OVER THE BOARDS", 5), (Hurt, "STAYS DOWN HURT", 5), (Joy, "CELEBRATES", 16), (Save, "SAVES", 20),
    (Drag, "TOE DRAG", 2), (Twirl, "SPIN-O-RAMA", 2), (Saucer, "SAUCER PASS TO", 13), (Block, "BLOCKS THE SHOT", 3), (Dive, "DIVES AT THE PUCK", 1), (Hip, "HIP CHECK", 5)];
pub const SAVES: [(Kind, &str, f32, f32); 20] = [(Kind::Fly, "BUTTERFLY", 0.3, 0.1), (Kind::Kick(1), "KICK LEFT", 0.8, 0.2), (Kind::Kick(-1), "KICK RIGHT", -0.8, 0.2), (Kind::Stack(1), "PADS LEFT", 1.2, 0.2), (Kind::Stack(-1), "PADS RIGHT", -1.2, 0.2), (Kind::Glove, "GLOVE", 0.95, 1.2), (Kind::Block, "BLOCKER", -0.9, 1.15), (Kind::Body, "CHEST", 0.0, 1.0), (Kind::Stick(1), "STICK LEFT", 0.6, 0.0), (Kind::Stick(-1), "STICK RIGHT", -0.6, 0.0),
    (Kind::Dive, "DIVE", 0.0, 0.0), (Kind::Spread, "SPREAD OUT", 0.0, 0.0), (Kind::Split(1), "SPLITS LEFT", 1.1, 0.4), (Kind::Split(-1), "SPLITS RIGHT", -1.1, 0.4), (Kind::Slide(1), "SLIDES LEFT", 0.0, 0.0), (Kind::Slide(-1), "SLIDES RIGHT", 0.0, 0.0), (Kind::Lunge(1), "LUNGES LEFT", 1.4, 0.7), (Kind::Lunge(-1), "LUNGES RIGHT", -1.4, 0.7), (Kind::Paddle, "PADDLE DOWN", 0.0, 0.0), (Kind::Post(1), "AT THE POST", 0.0, 0.0)];
const PLACES: [&str; 9] = ["LOW LEFT", "LOW", "LOW RIGHT", "LEFT", "MIDDLE", "RIGHT", "HIGH LEFT", "HIGH", "HIGH RIGHT"];
const FORCE: [&str; 5] = ["GENTLY", "NORMAL", "HARD", "VERY HARD", "BRUTALLY"];
/// how something with this number is called
pub fn how(w: What, n: u8) -> &'static str { let n = n as usize; match w { Shoot | Slap | Quick => PLACES[n.min(8)], Pass | Saucer => if n < MEN { NAMES[n] } else { "STRAIGHT ON" }, Check | Fall | Trip | Heels | Boards | Over | Hurt | Hip => FORCE[n.min(4)], Spin | Drag | Twirl => ["LEFT", "RIGHT"][n.min(1)], Block => ["ON ONE KNEE", "SLIDES LEFT", "SLIDES RIGHT"][n.min(2)], Joy => ["BOTH ARMS", "ONE ARM", "WAVES HIS STICK", "ON ONE KNEE", "HUG", "GLOVE BUMP", "INTO THE GLASS", "RIDES HIS STICK", "STICK IN SHEATH", "BOW AND ARROW", "HAND TO THE EAR", "POINTS AT HIM", "BELLY SLIDE", "STICK TO THE STANDS", "FIST PUMP", "WINDMILL"][n.min(15)], Save => SAVES[n.min(19)].1, _ => "" } }

/// at this frame he is here; where he looks, if it was said
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Spot { pub f: u16, pub p: V2, pub face: Option<f32> }
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Deed { pub f: u16, pub what: What, pub how: u8, /// which way he is thrown; left out: away from who is nearest
    pub way: Option<f32> }
#[derive(Clone, PartialEq, Debug, Default)]
pub struct Actor { pub path: Vec<Spot>, pub deeds: Vec<Deed> }
#[derive(Clone, PartialEq, Debug)]
pub struct Scene { pub name: String, pub len: u16, pub men: [Actor; MEN], /// who has it at the start; or the places it is carried through by hand: frame, along, height, across
    pub holder: Option<usize>, pub puck: Vec<(u16, V3)> }
impl Scene {
    pub fn new(name: &str) -> Scene { Scene { name: clean(name), len: 300, men: Default::default(), holder: None, puck: vec![(0, v3(0.0, 0.0, 0.0))] } }
    /// a goalkeeper who was only given his place looks after himself
    pub fn himself(&self, i: usize) -> bool { i % 6 == 5 && self.men[i].path.len() == 1 && self.men[i].deeds.is_empty() }
    pub fn tidy(&mut self) {
        self.len = self.len.clamp(30, LONGEST); let len = self.len; let fit = |p: V2| { let mut p = v2(if p.x.is_finite() { p.x.clamp(-30.4, 30.4) } else { 0.0 }, if p.y.is_finite() { p.y.clamp(-12.9, 12.9) } else { 0.0 }); for _ in 0..3 { let (d, inw) = wall(p); if d < 0.52 { p += inw * (0.52 - d); } } p };
        for a in self.men.iter_mut() { a.path.retain(|s| s.f <= len); a.path.sort_by_key(|s| s.f); a.path.dedup_by_key(|s| s.f); a.path.truncate(80); for s in a.path.iter_mut() { s.p = fit(s.p); s.face = s.face.filter(|v| v.is_finite()).map(wrap); } a.deeds.retain(|d| d.f <= len); a.deeds.sort_by_key(|d| d.f); a.deeds.dedup_by_key(|d| d.f); a.deeds.truncate(40); for d in a.deeds.iter_mut() { let most = WHATS.iter().find(|w| w.0 == d.what).unwrap().2; d.how = d.how.min(most - 1); d.way = d.way.filter(|v| v.is_finite()).map(wrap); } if a.path.is_empty() { a.deeds.clear(); } }
        if self.holder.is_some_and(|h| h >= MEN || self.men[h].path.is_empty()) { self.holder = None; }
        self.puck.retain(|q| q.0 <= len); self.puck.sort_by_key(|q| q.0); self.puck.dedup_by_key(|q| q.0); self.puck.truncate(60); for q in self.puck.iter_mut() { q.1 = v3(if q.1.x.is_finite() { q.1.x.clamp(-30.2, 30.2) } else { 0.0 }, if q.1.y.is_finite() { q.1.y.clamp(0.0, 5.0) } else { 0.0 }, if q.1.z.is_finite() { q.1.z.clamp(-12.8, 12.8) } else { 0.0 }); }
        if self.puck.is_empty() { self.puck.push((0, v3(0.0, 0.0, 0.0))); }
    }
    /// where the path has him at this frame: a smooth curve that rests where two places are the same. Before the first place he stands there, after the last he stays
    pub fn at(&self, i: usize, f: f32) -> Option<V2> { let q = &self.men[i].path; if q.is_empty() { return None; } Some(v2(run(q.len(), f, true, |k| (q[k].f as f32, q[k].p.x)), run(q.len(), f, true, |k| (q[k].f as f32, q[k].p.y)))) }
    fn puck_at(&self, f: f32) -> V3 { let q = &self.puck; let g = |w: fn(&V3) -> f32| run(q.len(), f, false, |k| (q[k].0 as f32, w(&q[k].1))); v3(g(|p| p.x), g(|p| p.y), g(|p| p.z)) }
    /// where he was told to look, if this frame lies between two such places or on one
    fn told(&self, i: usize, f: f32) -> Option<f32> { let q = &self.men[i].path; let k = q.iter().rposition(|s| s.f as f32 <= f).unwrap_or(0); let a = q[k].face?; let Some(n) = q.get(k + 1) else { return Some(a); }; if f <= q[k].f as f32 { return Some(a); } let b = n.face?; Some(wrap(a + wrap(b - a) * ease((f - q[k].f as f32) / (n.f - q[k].f) as f32))) }
}
/// a curve through n points that never swings beyond them; at the ends it goes on as it came, or at the last one it comes to rest
fn run(n: usize, f: f32, rest: bool, q: impl Fn(usize) -> (f32, f32)) -> f32 {
    if n == 1 || f <= q(0).0 { return q(0).1; } if f >= q(n - 1).0 { return q(n - 1).1; } let i = (0..n - 1).find(|i| f < q(i + 1).0).unwrap(); let ((ta, a), (tb, b)) = (q(i), q(i + 1)); let h = tb - ta; let u = (f - ta) / h;
    let d = |k: usize| (q(k + 1).1 - q(k).1) / (q(k + 1).0 - q(k).0); let slope = |k: usize| if k == 0 { d(0) } else if k == n - 1 { if rest { 0.0 } else { d(n - 2) } } else { let (x, y) = (d(k - 1), d(k)); if x * y <= 0.0 { 0.0 } else { 2.0 * x * y / (x + y) } };
    let (u2, u3) = (u * u, u * u * u); (2.0 * u3 - 3.0 * u2 + 1.0) * a + (u3 - 2.0 * u2 + u) * h * slope(i) + (3.0 * u2 - 2.0 * u3) * b + (u3 - u2) * h * slope(i + 1)
}
/// from which frame on a changed scene looks different
pub fn differs(a: &Scene, b: &Scene) -> u16 {
    if a.holder != b.holder { return 0; } let mut from = u16::MAX; let mut touched = [false; MEN];
    let early = |fa: &[u16], fb: &[u16], n: usize| { let q = n.saturating_sub(2); fa.get(q).copied().unwrap_or(0).min(fb.get(q).copied().unwrap_or(0)) };
    for i in 0..MEN { let (x, y) = (&a.men[i], &b.men[i]); if x == y { continue; } if x.path.is_empty() != y.path.is_empty() || a.himself(i) != b.himself(i) { return 0; }
        if x.path != y.path { let n = x.path.iter().zip(&y.path).take_while(|(p, q)| p == q).count(); let f = |p: &[Spot]| p.iter().map(|s| s.f).collect::<Vec<_>>(); from = from.min(if n < 2 { 0 } else { early(&f(&x.path), &f(&y.path), n).saturating_sub(9) }); touched[i] = true; }
        if x.deeds != y.deeds { let n = x.deeds.iter().zip(&y.deeds).take_while(|(p, q)| p == q).count(); from = from.min(x.deeds.get(n).map_or(u16::MAX, |d| d.f)).min(y.deeds.get(n).map_or(u16::MAX, |d| d.f)); } }
    if a.puck != b.puck { let n = a.puck.iter().zip(&b.puck).take_while(|(p, q)| p == q).count(); let f = |p: &[(u16, V3)]| p.iter().map(|s| s.0).collect::<Vec<_>>(); from = from.min(if n < 2 || a.puck.len() < 3 || b.puck.len() < 3 { 0 } else { early(&f(&a.puck), &f(&b.puck), n).saturating_sub(2) }); }
    // a pass looks ahead to where the other one will be
    for s in [a, b] { for m in &s.men { for d in &m.deeds { if matches!(d.what, Pass | Saucer) && (d.how as usize) < MEN && touched[d.how as usize] && d.f < from && d.f + 400 > from { from = from.min(d.f); } } } } from
}
fn clean(s: &str) -> String { let t: String = s.to_uppercase().chars().filter(|c| c.is_ascii_graphic() && !matches!(c, '#' | ';' | '=') || *c == ' ').take(28).collect(); let t = t.trim(); if t.is_empty() { "SCENE".into() } else { t.into() } }

/// a scene that is being played
#[derive(Clone, Debug)]
pub struct Play { pub scene: std::sync::Arc<Scene>, pub f: u16, /// who is off his path just now, because he fell or was held up
    off: [bool; MEN], pub goal: bool }
/// the match in which the scene is played, everybody at his first place
pub fn stage(scene: &Scene) -> Game {
    let mut s = scene.clone(); s.tidy(); let mut g = Game::teams(5, 5, true); g.dice = Dice(0x2f6e2b1); g.draw = 0; g.drop = 0; g.pause = 0; g.you = 0; g.puck = Puck { luck: Dice(77), temper: g.puck.temper, ..Puck::default() }; g.told.clear(); g.dolls = true;
    for i in 0..MEN { let away = v2(0.0, -300.0 - 4.0 * i as f32); let far = s.men[i].path.is_empty(); let m = &mut g.men[i]; m.act = Act::Free; m.t = 0; m.p = if far { away } else { s.at(i, 0.0).unwrap() }; m.v = v2(0.0, 0.0); if !far { let next = s.at(i, 1.0).unwrap(); m.v = (next - m.p) * (1.0 / TICK); let ahead = s.men[i].path.iter().map(|q| q.p - m.p).find(|d| d.len() > 0.4); m.face = if let Some(a) = s.told(i, 0.0) { a } else if let Some(d) = ahead { d.angle() } else if i % 6 == 5 { (v2(-m.p.x.signum() * 3.0, 0.0)).angle() } else { (v2(s.puck[0].1.x, s.puck[0].1.z) - m.p).angle() }; m.drive = m.face; } m.was = (m.p, m.face); }
    g.official.p = v2(8.0, -330.0); g.official.was = (g.official.p, 0.0); g.official.act = Act::Free; g.puck.p = s.puck[0].1; if let Some(h) = s.holder { g.holder = Some(h); g.last = h; let p = g.on_stick(h); g.puck.p = v3(p.x, 0.0, p.y); } g.puck_was = g.puck.p; g.play = Some(Box::new(Play { scene: s.into(), f: 0, off: [false; MEN], goal: false })); g
}
impl Game {
    fn throw(&mut self, i: usize, d: &Deed) -> (V2, f32) {
        let m = &self.men[i]; let near = self.men.iter().enumerate().filter(|(k, o)| *k != i && o.p.y > -50.0 && (o.p - m.p).len() < 3.2).min_by(|a, b| (a.1.p - m.p).len().total_cmp(&(b.1.p - m.p).len())).map(|(_, o)| (m.p - o.p).unit());
        let dir = d.way.map(V2::turned).or(near).unwrap_or(if m.v.len() > 1.0 { m.v.unit() } else { -V2::turned(m.face) }); (dir, [4.5, 7.0, 10.0, 13.0, 16.0][d.how.min(4) as usize])
    }
    fn deed(&mut self, i: usize, d: &Deed) {
        if self.men[i].outside() || !self.men[i].standing() { return; } let has = self.holder == Some(i);
        match d.what {
            Take => { let p = self.on_stick(i); self.holder = Some(i); self.last = i; self.to = None; self.puck.settle(1.0); self.puck.v = v3(0.0, 0.0, 0.0); if (p - self.puck.flat()).len() > 1.5 { self.puck.p = v3(p.x, 0.0, p.y); self.puck_was = self.puck.p; } }
            Shoot | Slap | Quick => { let s = self.men[i].attack(); let spot = v2(s * ((d.how / 3) as f32 - 1.0), ((d.how % 3) as f32 - 1.0) * s); let m = &mut self.men[i]; m.spot = spot; if d.what == Quick { m.armed = 60; if has { m.wind = 6; m.armed = 0; m.hand = false; self.shoot(i); } } else { m.go(Act::Wind); m.wind = 1; m.letgo = false; m.hand = false; } }
            Pass | Saucer => { if !has { return; } if d.how as usize >= MEN || self.men[d.how as usize].p.y < -50.0 { let v = V2::turned(self.men[i].face); self.send(i, None, v); return; }
                // to where his path has him when the puck gets there
                let k = d.how as usize; let (scene, f) = { let q = self.play.as_ref().unwrap(); (q.scene.clone(), q.f as f32) }; let from = self.puck.flat(); let mut to = self.men[k].p; for _ in 0..6 { let t = (to - from).len() / 23.7; let a = scene.at(k, f + t * 60.0).unwrap_or(to); let b = scene.at(k, f + t * 60.0 + 3.0).unwrap_or(a); let way = if (b - a).len() > 0.05 { (b - a).unit() } else { V2::turned(self.men[k].face) }; to = a + way * 1.1; } let v = (to - from).unit() * 23.7; let over = d.what == Saucer; let up = if over { (0.5 * GRAVITY * 0.84 * (to - from).len() / 23.7).clamp(2.1, 4.4) } else { 0.0 }; self.puck.send(v3(v.x, up, v.y), if over { 38.0 } else { 16.0 }); self.gone(i); self.to = Some(k); self.men[i].go(if over { Act::Saucer } else { Act::Pass }); self.say(Tell::Pass, 1.0, i); }
            Drag => { let m = &mut self.men[i]; m.kind = d.how & 1; m.go(Act::Drag); } Twirl => { let m = &mut self.men[i]; m.kind = d.how & 1; m.go(Act::Reverse); self.say(Tell::Spray, 6.0, i); }
            Block => { let m = &mut self.men[i]; m.kind = [0, 1, 3][d.how.min(2) as usize]; m.go(Act::Block); self.say(Tell::Spray, 6.0, i); } Dive => self.dive(i),
            Hip => { let p = self.men[i].p; let team = self.men[i].team; let on = (0..MEN).filter(|k| self.men[*k].team != team && self.men[*k].standing() && (self.men[*k].p - p).len() < 2.4).min_by(|a, b| (self.men[*a].p - p).len().total_cmp(&(self.men[*b].p - p).len())); let l = V2::turned(self.men[i].face).left(); let dir = d.way.map(V2::turned).unwrap_or(on.map_or(l, |k| (self.men[k].p - p).unit())); let m = &mut self.men[i]; m.kind = if dir.dot(l) > 0.0 { 0 } else { 1 }; m.wind = 0; m.go(Act::Hip); if let Some(on) = on { self.hipped(i, on, dir, [0.0, 4.0, 7.0, 9.0, 12.0][d.how.min(4) as usize]); } }
            Lift => { if has { self.men[i].go(Act::Flip); } } Lose => { if has { self.loose(i, v2(0.0, 0.0)); } }
            Poke => { self.men[i].go(Act::Poke); self.say(Tell::Poke, 1.0, i); let at = reach(&self.men[i]); if let Some(h) = self.holder && self.men[h].team != self.men[i].team && (self.puck.flat() - at).len() < 1.3 { let dir = (self.puck.flat() - self.men[i].p).unit(); self.loose(h, dir * 3.5); } }
            Hook => self.men[i].go(Act::Hook), Burst => { self.men[i].go(Act::Burst); self.say(Tell::Push, 2.0, i); } Stop => { let v = self.men[i].v.len(); self.men[i].go(Act::Stop); self.say(Tell::Spray, v, i); }
            Check => { let p = self.men[i].p; let team = self.men[i].team; let on = (0..MEN).filter(|k| self.men[*k].team != team && self.men[*k].standing() && (self.men[*k].p - p).len() < 2.4).min_by(|a, b| (self.men[*a].p - p).len().total_cmp(&(self.men[*b].p - p).len()));
                let Some(on) = on else { self.men[i].go(Act::Hit(0)); return; }; let dir = d.way.map_or((self.men[on].p - p).unit(), V2::turned); let hard = [4.0, 7.0, 10.0, 13.0, 16.0][d.how.min(4) as usize]; if d.how == 0 { self.stagger(on, dir); } else { self.knock(on, dir, hard); } self.follow(i, on); self.say(Tell::Check, hard, i); }
            Spin => { let m = &mut self.men[i]; m.kind = d.how & 1; m.go(Act::Spin); } Stagger => { self.men[i].kind = 0; self.men[i].go(Act::Reel); }, Joy => { let m = &mut self.men[i]; m.kind = d.how; m.go(Act::Joy); }
            Save => { let (k, _, x, h) = SAVES[d.how.min(19) as usize]; if i % 6 == 5 { let m = &mut self.men[i]; m.guard.aim_at(x, h); m.go(Act::Save(k)); } }
            Fall | Trip | Heels | Boards | Over | Hurt => {
                let (dir, hard) = self.throw(i, d); if has { self.loose(i, dir * 3.0); } let m = &mut self.men[i]; let (gap, inw) = wall(m.p); let back = dir.dot(V2::turned(m.face)) < 0.0; m.blow = dir * hard; m.low = d.what == Trip; m.push = 0.0; let f = V2::turned(m.face); let into = -dir.dot(inw);
                let mid = bench(if m.p.x > 0.0 { 0 } else { 1 }); let mid = (mid.0 + mid.1) * 0.5; let by = m.p.y < 0.0 && inw.y > 0.9 && (m.p.x - mid).abs() < 3.9;
                if d.what == Over && by && gap < 2.4 { m.kind = if f.dot(inw) < 0.0 { 0 } else { 2 }; m.from = m.p; m.spot = v2((m.p.x + dir.x * 0.8 - mid).clamp(-0.8, 0.8) + mid, -(WIDE + 1.05)); m.v = v2(0.0, 0.0); m.go(Act::Over); self.say(Tell::Over, hard, i); }
                else if matches!(d.what, Over | Boards) && gap < 2.2 && into > 0.2 { m.kind = if f.dot(inw) > 0.0 { 2 } else { 0 }; m.v = m.v * 0.3; m.go(Act::Boards); self.say(Tell::Puck(Touch::Board), hard * 1.6, i); }
                else if d.what == Hurt { m.v += dir * (hard * 0.25); m.go(Act::Hurt { out: false }); } else if d.what == Heels { m.go(Act::Heels); } else { m.v += dir * (hard * 0.25); m.go(Act::Down { back }); }
                self.say(Tell::Fall, hard, i); }
        }
    }
    /// one frame of the scene
    pub fn staged(&mut self) {
        let mut q = self.play.take().unwrap(); let s = q.scene.clone(); let f = q.f; self.tick += 1; self.puck_was = self.puck.p; self.turn_was = self.puck.turn; self.you = 0; self.aim = None;
        for m in self.men.iter_mut() { m.was = (m.p, m.face); m.before = 0; m.pad = Pad::default(); m.breath = 1.0; m.flash = 0.0; m.rest = if m.role == 0 { m.rest } else { m.rest.saturating_sub(1) }; m.armed = m.armed.saturating_sub(1); }
        self.play = Some(q.clone()); for i in 0..MEN { for d in s.men[i].deeds.iter().filter(|d| d.f == f) { self.deed(i, d); } }
        for i in 0..MEN {
            if s.men[i].path.is_empty() { continue; } if s.himself(i) { keeper::tend(self, i); continue; } let (now, then) = (s.at(i, f as f32).unwrap(), s.at(i, f as f32 + 1.0).unwrap());
            if self.men[i].act == Act::Wind { let hard = s.men[i].deeds.iter().rev().find(|d| d.f <= f).is_some_and(|d| d.what == Slap); let m = &mut self.men[i]; if m.wind < if hard { 20 } else { 9 } { m.wind += 1; } else { m.letgo = true; } if m.letgo && m.t >= m.release() { if self.holder == Some(i) { self.shoot(i); } else { m.go(Act::Shot); } } }
            let m = &mut self.men[i]; let on = m.standing() && !m.limp && !matches!(m.act, Act::Spin | Act::Reel | Act::Block) && !m.outside(); if !on { q.off[i] = true; self.skate(i); continue; }
            // on his path exactly; from beside it he skates there as fast as one can
            let to = then - m.p; let want = to * (1.0 / TICK); let along = (then - now) * (1.0 / TICK); let mut v = want; if q.off[i] { let gap = (now - m.p).len(); v = along + (now - m.p).unit() * (gap * 2.4).min(7.5); if v.len() > 12.0 { v = v.unit() * 12.0; } let d = v - m.v; let most = 16.0 * TICK; if d.len() > most { v = m.v + d.unit() * most; } if gap < 0.10 && (m.v - along).len() < 0.8 { q.off[i] = false; } }
            let was = m.v; let old = m.face; let stop = m.act == Act::Stop; let t = m.t; m.v = v * (1.0 / (1.0 - FADE * TICK)); if m.v.len() < 0.25 { m.p += v * TICK; } self.skate(i); let m = &mut self.men[i]; if !m.standing() { continue; } if !q.off[i] { m.p = then; } let pace = v.len(); m.v = v; if stop && m.act == Act::Free && t < 24 { m.act = Act::Stop; m.t = t + 1; } if let Act::Save(k) = m.act && m.t >= keeper::lasts(k) { m.go(Act::Free); }
            let sharp = (v - was) * (1.0 / TICK); let lead = s.at(i, f as f32 + 7.0).unwrap() - now; let told = s.told(i, f as f32 + 1.0).filter(|_| !q.off[i]); let to = told.unwrap_or(if pace > 0.6 { if lead.len() > 0.15 && !q.off[i] { lead.angle() } else { v.angle() } } else if i % 6 == 5 { (self.puck.flat() - m.p).angle() } else { old });
            let most = if told.is_some() && s.men[i].path.len() == 1 { PI } else { 0.13 }; let a = wrap(to - old); let mut a = a.clamp(-most, most);
            // told to look somewhere at his next place: he begins to turn in time to be there
            if told.is_none() && !q.off[i] && let Some(n) = s.men[i].path.iter().find(|n| n.f > f) && let Some(b) = n.face && n.f - f <= 24 { a = wrap(b - old) / (n.f - f) as f32; } if m.act != Act::Reverse { m.face = wrap(old + a); } m.drive = m.face; m.turning = mix(m.turning, wrap(m.face - old) / TICK, 0.25); m.back = pace > 0.6 && wrap(v.angle() - m.face).abs() > 1.9;
            let push = if pace > 0.8 && sharp.dot(v.unit()) > -3.0 && !stop { 1.0 } else { 0.0 }; if push > 0.0 && m.role != 0 { let b = m.beat; m.push = 1.0; m.beat += (0.95 + 0.040 * pace) * TICK * if m.back { 0.8 } else { 1.0 }; if (b * 2.0) as i64 != (m.beat * 2.0) as i64 && !m.back { self.told.push((Tell::Push, 1.0, i)); } }
        }
        // the puck: carried by hand from its first place to its last, else as always
        let (a, b) = (s.puck[0].0, s.puck[s.puck.len() - 1].0); let hand = s.holder.is_none() && (f < b || f == 0 && self.holder.is_none()) || s.holder.is_some() && s.puck.len() > 1 && f >= a.max(1) && f < b;
        if hand && b > 0 { let (p, n) = (s.puck_at(f as f32), s.puck_at(f as f32 + 1.0)); if self.holder.is_some() { let h = self.holder.unwrap(); self.gone(h); } self.puck.p = n; self.puck.v = (n - p) * (1.0 / TICK); self.puck.settle(0.2); self.puck.flat = n.y <= 0.0; }
        else {
            let was = self.pause; self.pause = 0; self.puck_moves(); let scored = self.pause > 0; self.pause = was; if scored { q.goal = true; }
            if self.holder.is_none() && self.puck.netted == 0 && !q.goal && self.puck.p.y < 1.0 { let at = self.puck.flat(); let mut best = None; let mut near = f32::MAX;
                for (i, m) in self.men.iter().enumerate() { if !m.takes() || s.men[i].path.is_empty() || net_between(m.p, at) { continue; } let d = (at - reach(m)).len().min((at - m.p).len() * 0.8); let mine = self.to == Some(i); let pace = (self.puck.pace() - m.v).len(); if !mine && pace > HARD { continue; } if d < if mine { 1.5 } else { 1.05 } && d < near { near = d; best = Some(i); } }
                if let Some(i) = best { self.catch(i); } }
            self.high_puck();
        }
        self.pause = 0; self.dives(); self.stuck = 0; self.law.call = None; self.law.wait = None; self.law.dump = None; self.law.grudge = None; self.law.fight = None; self.time.out = 0; q.f = (f + 1).min(LONGEST * 2); self.play = Some(q);
    }
    /// the scene is over: from here on it is a match again; whoever was not in it takes his place in the line-up
    pub fn play_on(&mut self, from: &Game) {
        for i in 0..self.men.len().min(from.men.len()) { let o = &from.men[i]; if o.p.y < -50.0 { continue; } let (card, line, known, own, role) = (self.men[i].card, self.men[i].line, self.men[i].known, self.men[i].own, self.men[i].role); let way = self.men[i].way; self.men[i] = Skater { card, line, known, own, role, way, ..o.clone() }; }
        for m in self.men.iter_mut() { if m.act == Act::Draw { m.act = Act::Free; } } self.puck = from.puck.clone(); self.puck_was = from.puck_was; self.turn_was = from.turn_was; self.holder = from.holder; self.to = from.to; self.last = from.last; self.limbs = from.limbs.clone(); self.draw = 0; self.drop = 0; self.pause = 0; self.walk = 0; self.law.call = None; self.law.wait = None; self.law.dump = None; self.aim = None; self.play = None; self.left = 0.0;
        if let Some(h) = self.holder.filter(|h| self.men[*h].team == 0 && self.men[*h].role != 0) { self.you = h; } self.puck.netted = 0; if self.puck.p.x.abs() > GOAL && self.puck.p.z.abs() < 0.95 { self.puck.p = v3(0.0, 0.0, 0.0); self.puck.v = v3(0.0, 0.0, 0.0); self.puck_was = self.puck.p; }
    }
}

// ---------------------------------------------------------------- as text
pub fn write(all: &[Scene]) -> String {
    let mut o = String::new(); let look = |a: Option<f32>| a.map_or(String::new(), |a| format!(" ; {:.1}", a.to_degrees()));
    for s in all { o += &format!("scene = {}\nlength = {}\n", s.name, s.len); if let Some(h) = s.holder { o += &format!("puck = {}\n", NAMES[h]); } if s.holder.is_none() || s.puck.len() > 1 { for (f, p) in &s.puck { o += &format!("puck = {f} ; {:.2} ; {:.2} ; {:.2}\n", p.x, p.z, p.y); } }
        for (i, a) in s.men.iter().enumerate() { if a.path.is_empty() { continue; } o += &format!("man = {}\n", NAMES[i]); for q in &a.path { o += &format!("at = {} ; {:.2} ; {:.2}{}\n", q.f, q.p.x, q.p.y, look(q.face)); } for d in &a.deeds { let w = WHATS.iter().find(|w| w.0 == d.what).unwrap(); o += &format!("do = {} ; {} ; {}{}\n", d.f, w.1, if w.2 > 1 { how(d.what, d.how) } else { "-" }, look(d.way)); } } } o
}
pub fn read(t: &str) -> Vec<Scene> {
    let mut o: Vec<Scene> = vec![]; let mut man: Option<usize> = None; let num = |w: Option<&&str>| w.and_then(|w| w.parse::<f32>().ok()).filter(|v| v.is_finite());
    for l in t.lines() { let l = l.split('#').next().unwrap(); let Some((a, b)) = l.split_once('=') else { continue; }; let b = b.trim(); let w: Vec<&str> = b.split(';').map(|w| w.trim()).collect(); let a = a.trim().to_lowercase();
        if a == "scene" { if o.len() < 60 { let mut s = Scene::new(b); s.puck.clear(); o.push(s); man = None; } continue; } let Some(s) = o.last_mut() else { continue; }; let one = |n: &str| NAMES.iter().position(|q| q.eq_ignore_ascii_case(n));
        match a.as_str() {
            "length" => if let Ok(n) = b.parse() { s.len = n; }, "man" => man = one(b),
            "puck" => if w.len() == 1 { s.holder = one(b); } else if let (Ok(f), Some(x), Some(y)) = (w[0].parse(), num(w.get(1)), num(w.get(2))) { s.puck.push((f, v3(x, num(w.get(3)).unwrap_or(0.0), y))); },
            "at" => if let (Some(i), Ok(f), Some(x), Some(y)) = (man, w[0].parse(), num(w.get(1)), num(w.get(2))) { s.men[i].path.push(Spot { f, p: v2(x, y), face: num(w.get(3)).map(f32::to_radians) }); },
            "do" => if let (Some(i), Ok(f), Some(q)) = (man, w[0].parse(), w.get(1).and_then(|n| WHATS.iter().find(|q| q.1.eq_ignore_ascii_case(n)))) { let n = w.get(2).copied().unwrap_or("-"); let k = (0..q.2).find(|k| how(q.0, *k).eq_ignore_ascii_case(n)).unwrap_or(0); s.men[i].deeds.push(Deed { f, what: q.0, how: k, way: num(w.get(3)).map(f32::to_radians) }); },
            _ => {} } }
    for s in o.iter_mut() { s.tidy(); } o
}
