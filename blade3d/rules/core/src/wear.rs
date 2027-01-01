//! The ice gets chewed up: every stroke, turn and stop scratches it and leaves snow. Worn ice brakes more, and the puck hops on it.
//! The ice machine makes it new. A map of squares half a metre wide, 0 new to 1 worn out.
use crate::{game::*, math::*, rink::*};
pub const ACROSS: usize = 122;
pub const DOWN: usize = 52;
#[derive(Clone)]
pub struct Wear { pub w: Vec<f32>, /// from the debug mode: how fast it goes, 1 is usual; how worn it is from the start
    pub rate: f32, pub base: f32 }
impl Default for Wear { fn default() -> Self { Wear { w: vec![0.0; ACROSS * DOWN], rate: 1.0, base: 0.0 } } }
impl Wear {
    pub fn fresh(&mut self) { self.w.fill(0.0); }
    fn spot(p: V2) -> (f32, f32) { ((p.x + LONG) * 2.0 - 0.5, (p.y + WIDE) * 2.0 - 0.5) }
    /// between the squares it goes over smoothly
    pub fn at(&self, p: V2) -> f32 {
        let (x, y) = Self::spot(p); let (x, y) = (x.clamp(0.0, ACROSS as f32 - 1.001), y.clamp(0.0, DOWN as f32 - 1.001)); let (i, j) = (x as usize, y as usize); let (a, b) = (x - i as f32, y - j as f32); let q = |i: usize, j: usize| self.w[j * ACROSS + i];
        (mix(mix(q(i, j), q(i + 1, j), a), mix(q(i, j + 1), q(i + 1, j + 1), a), b) + self.base).clamp(0.0, 1.0)
    }
    /// so much of what is still good there goes
    pub fn scrape(&mut self, p: V2, by: f32) {
        let (x, y) = Self::spot(p); if x < 0.0 || y < 0.0 { return; } let (i, j) = (x as usize, y as usize); if i + 1 >= ACROSS || j + 1 >= DOWN { return; } let (a, b) = (x - i as f32, y - j as f32); let by = by * self.rate;
        for (k, s) in [(0, (1.0 - a) * (1.0 - b)), (1, a * (1.0 - b)), (ACROSS, (1.0 - a) * b), (ACROSS + 1, a * b)] { let w = &mut self.w[j * ACROSS + i + k]; *w += (1.0 - *w) * (by * s).min(0.5); }
    }
    pub fn mean(&self) -> f32 { self.w.iter().sum::<f32>() / self.w.len() as f32 }
}
impl Game {
    /// what they all do to it in a sixtieth of a second. A short period wears it as much as a long one
    pub(crate) fn scratch(&mut self) {
        let len = if self.time.len > 0 { self.time.len as f32 / 60.0 } else { 600.0 }; let much = 46.0 / len.max(60.0); let n = self.men.len();
        for i in 0..=n { let m = if i == n { &self.official } else { &self.men[i] }; if i == n && !self.full || m.outside() { continue; } let pace = m.v.len(); if pace < 0.3 && m.turning.abs() < 0.3 { continue; }
            let how = match m.act { Act::Stop => 4.0, Act::Block | Act::Save(_) => 2.5, _ if !m.standing() => 0.6, Act::Burst => 1.6, _ => 1.0 } + 0.5 * m.turning.abs().min(4.0); let p = m.p; self.wear.scrape(p, (pace + 0.4) * TICK * how * much); }
        self.puck.ground = self.wear.at(self.puck.flat());
    }
}
