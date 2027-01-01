//! Keeps the last seconds of the match as they were seen, and shows them again: everybody's bones, the puck, the goals. While a film
//! runs the match stands still; what the picture side asks for (place, bend, puck, goal_at, ...) is answered from the film.
use super::*;
use rink_core::{cage::Cage, body::rod::Rod};
const KEEP: usize = 540; // pictures, at least nine seconds
#[derive(Clone)]
struct Shot { at: f64, men: Vec<Skater>, whistle: Skater, bones: Vec<([(M3, V3); 18], Rod)>, puck: Puck, p: V3, turn: M3, cage: [Cage; 2], holder: Option<usize> }
#[derive(Default)]
pub struct Film { reel: std::collections::VecDeque<Shot>, now: f64, on: bool, cut: Vec<Shot>, live: Option<(Game, Vec<Body>)>, /// when the last goals fell
    goal: f64 }
fn blend(a: &M3, b: &M3, k: f32) -> M3 { let m = |x: V3, y: V3| x + (y - x) * k; let u = m(a.0, b.0); let v = m(a.1, b.1); let u0 = a.0.len(); if u0 < 0.5 || b.0.len() < 0.5 { return if k < 0.5 { *a } else { *b }; } let u = u * (1.0 / u.len().max(1e-4)); let v = v - u * u.dot(v); let v = v * (1.0 / v.len().max(1e-4)); let w = v3(u.y * v.z - u.z * v.y, u.z * v.x - u.x * v.z, u.x * v.y - u.y * v.x); let c = v3(a.0.y * a.1.z - a.0.z * a.1.y, a.0.z * a.1.x - a.0.x * a.1.z, a.0.x * a.1.y - a.0.y * a.1.x); let w = if c.dot(a.2) < 0.0 { -w } else { w }; M3(u, v, w) }
impl Rules {
    pub(crate) fn film_keep(&mut self, dt: f64) {
        if !self.film.on || self.film.live.is_some() { return; } self.film.now += dt; let g = &self.g; if g.told.iter().any(|t| matches!(t.0, Tell::Goal(_) | Tell::Tried)) { self.film.goal = self.film.now; }
        let n = g.men.len(); let mut s = if self.film.reel.len() >= KEEP { self.film.reel.pop_front().unwrap() } else { Shot { at: 0.0, men: vec![], whistle: g.official.clone(), bones: vec![], puck: g.puck.clone(), p: g.puck.p, turn: g.puck.turn, cage: g.cage, holder: None } };
        s.at = self.film.now; s.men.clear(); for i in 0..n { let (p, f) = g.place(i); let mut m = g.men[i].clone(); m.p = p; m.face = f; m.was = (p, f); s.men.push(m); } let (p, f) = g.place(n); s.whistle = g.official.clone(); s.whistle.p = p; s.whistle.face = f; s.whistle.was = (p, f);
        s.bones.clear(); for b in &self.bodies { s.bones.push((b.bones, b.rod)); } let k = g.left; s.puck = g.puck.clone(); s.p = g.puck_was + (g.puck.p - g.puck_was) * k; s.turn = g.puck.turn; s.cage = g.cage; s.holder = g.holder; self.film.reel.push_back(s);
    }
}
#[godot_api(secondary)]
impl Rules {
    /// whether it keeps the last seconds at all
    #[func] fn film(&mut self, on: bool) { self.film.on = on; if !on && self.film.live.is_none() { self.film.reel.clear(); } }
    /// seconds on it; how long ago the last goal fell (or a shot of a shoot-out was over), less than nought if that is not on it
    #[func] fn film_long(&self) -> f64 { match (self.film.reel.front(), self.film.reel.back()) { (Some(a), Some(b)) => b.at - a.at, _ => 0.0 } }
    #[func] fn film_goal(&self) -> f64 { let f = &self.film; f.reel.front().map_or(-1.0, |a| if f.goal > a.at + 0.5 { f.now - f.goal } else { -1.0 }) }
    /// from `from` seconds before the last goal to `to` after it; the match stands still until `film_end`. How long the film is
    #[func] fn film_begin(&mut self, from: f64, to: f64) -> f64 {
        if self.film.live.is_some() || self.film.reel.len() < 30 { return 0.0; } let g = if self.film_goal() >= 0.0 { self.film.goal } else { self.film.now }; let cut: Vec<Shot> = self.film.reel.iter().filter(|s| s.at >= g - from && s.at <= g + to && s.men.len() == self.g.men.len()).cloned().collect(); if cut.len() < 20 { return 0.0; }
        self.film.cut = cut; self.film.live = Some((self.g.clone(), self.bodies.clone())); self.g.told.clear(); self.film_at(0.0); let c = &self.film.cut; c[c.len() - 1].at - c[0].at
    }
    /// seconds from its beginning to the goal
    #[func] fn film_mark(&self) -> f64 { self.film.cut.first().map_or(0.0, |s| self.film.goal - s.at) }
    /// so many seconds after the beginning
    #[func] fn film_at(&mut self, t: f64) {
        let c = &self.film.cut; if c.len() < 2 { return; } let at = (c[0].at + t).min(c[c.len() - 1].at); let n = c.partition_point(|s| s.at <= at).clamp(1, c.len() - 1); let (a, b) = (&c[n - 1], &c[n]); let k = ((at - a.at) / (b.at - a.at).max(1e-5)).clamp(0.0, 1.0) as f32; let g = &mut self.g;
        let go = |m: &mut Skater, x: &Skater, y: &Skater| { *m = x.clone(); if (y.p - x.p).len() < 1.5 { m.p = x.p.mix(y.p, k); m.face = wrap(x.face + wrap(y.face - x.face) * k); m.was = (m.p, m.face); } };
        for i in 0..g.men.len().min(a.men.len()) { go(&mut g.men[i], &a.men[i], &b.men[i]); } go(&mut g.official, &a.whistle, &b.whistle);
        for (i, q) in self.bodies.iter_mut().enumerate().take(a.bones.len().min(b.bones.len())) { let (x, y) = (&a.bones[i], &b.bones[i]); for j in 0..18 { q.bones[j] = (blend(&x.0[j].0, &y.0[j].0, k), x.0[j].1 + (y.0[j].1 - x.0[j].1) * k); } q.rod = x.1; }
        g.puck = a.puck.clone(); if (b.p - a.p).len() < 3.0 { g.puck.p = a.p + (b.p - a.p) * k; } else { g.puck.p = a.p; } g.puck.turn = blend(&a.turn, &b.turn, k); g.puck_was = g.puck.p; g.turn_was = g.puck.turn; g.cage = if k < 0.5 { a.cage } else { b.cage }; g.holder = a.holder; g.left = 1.0;
    }
    #[func] fn filming(&self) -> bool { self.film.live.is_some() }
    /// on with the match; `taps`: meanwhile they have got to their bench
    #[func] fn film_end(&mut self, taps: bool) { let Some((g, b)) = self.film.live.take() else { return; }; self.g = g; self.bodies = b; self.film.cut.clear(); self.film.reel.clear(); if taps { self.g.taps(); self.settle_bodies(); } }
    /// goals of their own, a shoot-out when it is a draw; all off is the game as it was
    #[func] fn gala(&mut self, cheers: bool, decide: i64) { self.g.cheers = cheers; self.g.time.decide = decide as u8; }
    // ---- the home team comes out
    #[func] fn enter(&mut self) { self.g.enter(); self.settle_bodies(); }
    /// ticks since it began (-1: it is not on), how many are out, who came last
    #[func] fn entering(&self) -> Vector3i { self.g.parade.as_ref().map_or(Vector3i::new(-1, 0, -1), |q| { let (n, k) = q.out(); Vector3i::new(q.t as i32, n as i32, k.map_or(-1, |k| k as i32)) }) }
    #[func] fn enter_done(&mut self) { self.g.enter_done(); }
    // ---- the shoot-out
    #[func] fn duel_now(&mut self) { self.g.duel_now(); self.settle_bodies(); }
    /// -1 if there is none, else whose turn it is
    #[func] fn duel(&self) -> i64 { self.g.time.duel.as_ref().map_or(-1, |d| d.turn as i64) }
    /// one number for every attempt of a team: 1 in, 0 not
    #[func] fn tries(&self, t: i64) -> PackedByteArray { self.g.time.duel.as_ref().map_or(PackedByteArray::new(), |d| d.shots[t as usize].iter().map(|q| *q as u8).collect()) }
    /// who shot for them, role and line one after the other
    #[func] fn triers(&self, t: i64) -> PackedByteArray { self.g.time.duel.as_ref().map_or(PackedByteArray::new(), |d| d.by[t as usize].iter().flat_map(|q| [q.0, q.1]).collect()) }
    #[func] fn duel_won(&self) -> i64 { self.g.time.duel.as_ref().and_then(|d| d.won).map_or(-1, |w| w as i64) }
    /// they stand where they are put: no body comes flying after
    fn settle_bodies(&mut self) { for b in self.bodies.iter_mut() { *b = Body::new(); } let Rules { g, bodies, joints, feel, thuds, .. } = self; for _ in 0..12 { follow(g, bodies, joints, feel, 1.0 / 30.0, thuds); } self.thuds.clear(); }
}
