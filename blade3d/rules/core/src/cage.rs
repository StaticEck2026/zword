//! A goal stands on four bendy pegs. Run into, it rocks on them and comes back; run into hard, or once too often, it comes off and
//! slides away over the ice. Then there is a whistle, nothing counts as a goal, and the referee pushes it back where it belongs.
use crate::{extra::*, game::*, math::*, rink::*};
const HOLD: f32 = 12.5; // metres a second of a man of ninety kilos that new pegs just bear
const MASS: f32 = 115.0;
const MID: f32 = 0.42; // its middle, behind the line
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Cage { /// how far it is from its place, how it is turned
    pub p: V2, pub a: f32, pub v: V2, pub w: f32, pub off: bool, pub hold: f32, /// ticks since it came off
    pub t: u16 }
impl Default for Cage { fn default() -> Self { Cage { p: v2(0.0, 0.0), a: 0.0, v: v2(0.0, 0.0), w: 0.0, off: false, hold: HOLD, t: 0 } } }
fn spun(v: V2, a: f32) -> V2 { let (s, c) = a.sin_cos(); v2(v.x * c - v.y * s, v.x * s + v.y * c) }
impl Cage {
    /// it is just where it should be
    pub fn home(&self) -> bool { !self.off && self.p.x == 0.0 && self.p.y == 0.0 && self.a == 0.0 }
    pub fn mid(s: f32) -> V2 { v2(s * (GOAL + MID), 0.0) }
    /// a place of the rink, as if the goal stood where it belongs, and back
    pub fn own(&self, s: f32, q: V2) -> V2 { let m = Self::mid(s); m + spun(q - m - self.p, -self.a) }
    pub fn rink(&self, s: f32, q: V2) -> V2 { let m = Self::mid(s); m + self.p + spun(q - m, self.a) }
    /// how fast it moves at that place
    pub fn at(&self, s: f32, q: V2) -> V2 { let r = q - Self::mid(s) - self.p; self.v + v2(-r.y, r.x) * self.w }
    /// pushed at `q` with so much (metres a second times kilos)
    pub fn push(&mut self, s: f32, q: V2, j: V2) { let r = q - Self::mid(s) - self.p; self.v += j * (1.0 / MASS); self.w += (r.x * j.y - r.y * j.x) / (MASS * 0.55); }
    pub fn step(&mut self, s: f32) {
        if !self.off { if self.home() && self.v.len() < 0.01 && self.w.abs() < 0.01 { return; }
            // on its pegs: stiff, and quiet again at once
            self.v += (self.p * -900.0 - self.v * 17.0) * TICK; self.w += (self.a * -900.0 - self.w * 17.0) * TICK; self.p += self.v * TICK; self.a += self.w * TICK; let l = self.p.len(); if l > 0.055 { self.p = self.p * (0.055 / l); } self.a = self.a.clamp(-0.05, 0.05);
            if self.p.len() < 0.0015 && self.v.len() < 0.05 && self.a.abs() < 0.001 && self.w.abs() < 0.05 { let h = self.hold; *self = Cage { hold: h, ..Cage::default() }; } return; }
        self.t = self.t.saturating_add(1); let l = self.v.len(); let brake = 3.4 * TICK; self.v = self.v * ((l - brake).max(0.0) / l.max(1e-6)); let q = 4.6 * TICK; self.w -= self.w.clamp(-q, q); self.p += self.v * TICK; self.a = wrap(self.a + self.w * TICK);
        // its corners do not go through the boards
        for c in [v2(-MID, 0.95), v2(-MID, -0.95), v2(0.62, 0.62), v2(0.62, -0.62)] { let o = Self::mid(s) + self.p + spun(v2(c.x * s, c.y), self.a); let (d, inw) = wall(o); if d < 0.05 { self.p += inw * (0.05 - d); let into = -self.at(s, o).dot(inw); if into > 0.0 { self.push(s, o, inw * (into * MASS * 0.8)); } } }
    }
}
impl Game {
    /// so much of him meets the goal of that end, at `q`, its face there is `n`
    pub(crate) fn crash(&mut self, i: usize, s: f32, q: V2, n: V2, into: f32) {
        let k = (s > 0.0) as usize; let m = &self.men[i]; let heavy = m.card.weight; let hard = into * heavy / 90.0; let w = 0.72 * heavy * MASS / (heavy + MASS); let c = &mut self.cage[k];
        if c.off { if into > 1.6 || self.pause == 0 { c.push(s, q, n * (-into * w)); } return; } if into < 1.2 { return; } c.push(s, q, n * (-into * w * 0.45)); if hard < 2.5 { return; } { let m = &mut self.men[i]; if m.standing() { m.jolted(n * (into * 0.55), 0.80, n * -0.35); } }
        let free = self.law.solo.is_none() && self.play.is_none() && self.pause == 0; let give = self.pegs; if free && hard * give > c.hold { c.off = true; c.t = 0; c.push(s, q, n * (-into * w * 0.45)); self.say(Tell::Goalpost(s as i8), hard, i); if self.men[i].standing() { self.stagger(i, n); } } else { c.hold -= 0.16 * (hard - 6.0).max(0.0); self.say(Tell::Frame(s as i8), hard, i); }
    }
    /// every sixtieth of a second: they rock, they slide, and play is stopped for one that is off
    pub(crate) fn cages(&mut self) {
        self.aside();
        for k in 0..2 { let s = if k == 1 { 1.0 } else { -1.0 }; if self.time.stage != Stage::Play && self.cage[k].off { let c = &mut self.cage[k]; c.v = c.p * -2.0; c.w = c.a * -2.0; if c.p.len() < 0.03 { *c = Cage::default(); } } self.cage[k].step(s); self.puck.cage[k] = self.cage[k]; if self.cage[k].off && self.cage[k].t == 22 && self.pause == 0 && self.draw == 0 && self.time.stage == Stage::Play { let x = if self.puck.p.x.abs() > 7.62 { self.puck.p.x.signum() * (GOAL - 6.096) } else { 0.0 }; self.again(if x == 0.0 { v2(0.0, 0.0) } else { v2(x, if self.puck.p.z < 0.0 { -6.706 } else { 6.706 }) }, 150); } }
    }
    /// the one that has to be put back, if any
    pub fn astray(&self) -> Option<usize> { (0..2).find(|k| self.cage[*k].off) }
    /// nobody stands where a post is
    fn aside(&mut self) { if self.pause > 0 && self.full && self.astray().is_some() { let o = self.official.p; for m in self.men.iter_mut().filter(|m| m.standing()) { let q = m.p - o; let l = q.len(); if l < 1.25 && l > 1e-4 { m.p += q * (((1.25 - l) / l).min(0.06 / l)); } } } for k in 0..2 { let c = self.cage[k]; if !c.off { continue; } let s = if k == 1 { 1.0 } else { -1.0 }; for m in self.men.iter_mut().filter(|m| m.role == 0) { for y in [-POST, POST] { let q = m.p - c.rink(s, v2(s * GOAL, y)); let l = q.len(); if l < 0.42 && l > 1e-4 { m.p += q * ((0.42 - l) / l); } } } } }
    pub(crate) fn peg(&mut self) { self.round = 0.0; self.cage = [Cage::default(); 2]; self.puck.cage = self.cage; }
    /// the referee fetches it: to the side it has to be pushed from, then back with it. Where he wants to go; `true`: he has it in his hands
    pub(crate) fn put_back(&mut self, k: usize, o: &Skater) -> (V2, bool) {
        let s = if k == 1 { 1.0 } else { -1.0 }; let c = self.cage[k]; let mid = Cage::mid(s) + c.p; let far = c.p.len(); let way = if far > 0.05 { c.p * (1.0 / far) } else { v2(-s, 0.0) };
        // from in front he takes it by the bar, from behind by the top, from the side by a post
        let place = |way: V2| { let local = spun(way, -c.a); mid + way * (1.0 / ((local.x / if local.x * s < 0.0 { MID + 0.66 } else { 1.20 }).powi(2) + (local.y / 1.50).powi(2)).sqrt()) }; if !self.hands_on { self.pulls = wall(place(way)).0 < 0.60; } let at = place(if self.pulls { -way } else { way }); // no room behind it: he pulls
         let near = o.p - mid; if far < 0.12 && near.len() < 2.4 { let c = &mut self.cage[k]; c.p = c.p * 0.86; c.a *= 0.86; c.v = c.p * -0.14; c.w = 0.0; if c.p.len() < 0.008 && c.a.abs() < 0.012 { *c = Cage::default(); self.say(Tell::Frame(s as i8), 3.0, 0); } return (o.p, true); } let has = (o.p - at).len() < 0.34 && o.v.len() < 2.6;
        if !has { // round it, not through it: the shorter way, unless the boards are in it
            let (a, b) = (near.angle(), (at - mid).angle()); let d = wrap(b - a); if d.abs() < 0.45 || near.len() > 3.4 && (at - o.p).dot(near) < 0.0 && d.abs() < 1.2 { self.round = 0.0; return (at, false); }
            let shut = |way: f32, far: f32| (1..12).any(|i| { let q = i as f32 * 0.25; q < far && wall(mid + V2::turned(a + way * q) * 1.55).0 < 0.50 }); let way = d.signum(); let way = if self.round != 0.0 { self.round } else if shut(way, d.abs()) && !shut(-way, std::f32::consts::TAU - d.abs()) { -way } else { way }; self.round = if self.fix % 170 == 169 { -way } else { way };
            let mut go = mid + V2::turned(a + way * 0.75) * 2.05; let (d, inw) = wall(go); if d < 0.56 { go += inw * (0.56 - d); } return (go, false); }
        let c = &mut self.cage[k]; let go = (far * 2.2).clamp(0.12, 1.25); c.v = way * -go; c.w = (-c.a * 3.4).clamp(-1.5, 1.5); (at - way * (go * TICK), true)
    }
}
