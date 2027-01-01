//! Still level after the extra time: one man against the goalkeeper, three each, and then pair by pair until one side is ahead. What a
//! single attempt looks like is the penalty shot (law.rs); here is who is next, what it counts, and when it is decided.
use crate::{extra::*, game::*, law::Solo, math::*};
/// what becomes of a match that is level after three periods and five minutes more: nothing, a shoot-out, or on until somebody scores
pub const DRAW: u8 = 0; pub const SHOTS: u8 = 1; pub const ON: u8 = 2;
/// so many each before it goes on pair by pair
pub const EACH: usize = 3;
/// the centre first, the wings, then the defenders
const ORDER: [u8; 5] = [4, 3, 5, 1, 2];
#[derive(Clone, Debug, Default)]
pub struct Duel { pub shots: [Vec<bool>; 2], pub turn: u8, /// this attempt has been counted
    pub told: bool, pub won: Option<u8>, /// who shot, one after the other: role and line
    pub by: [Vec<(u8, u8)>; 2] }
impl Duel {
    pub fn hits(&self, t: usize) -> usize { self.shots[t].iter().filter(|q| **q).count() }
    /// who has won by now
    pub fn decided(&self) -> Option<u8> {
        let (a, b) = (self.hits(0), self.hits(1)); let (x, y) = (self.shots[0].len(), self.shots[1].len());
        if x <= EACH && y <= EACH { return if a > b + (EACH - y) { Some(0) } else if b > a + (EACH - x) { Some(1) } else { None }; } if x == y && a != b { Some((b > a) as u8) } else { None }
    }
}
impl Game {
    /// straight into it, for practice
    pub fn duel_now(&mut self) { let d = self.time.decide; self.time.period = 5; self.time.stage = Stage::Play; self.time.decide = SHOTS; self.begin_duel(); self.time.decide = if d == DRAW { SHOTS } else { d }; }
    pub(crate) fn begin_duel(&mut self) { self.all_out(); self.time.duel = Some(Duel::default()); self.time.clock = 0; for m in self.men.iter_mut() { m.leaving = false; } self.next_shot(); }
    /// the next one, or the end of it
    pub(crate) fn next_shot(&mut self) {
        let Some(mut d) = self.time.duel.take() else { return; }; if let Some(w) = d.won { self.score[w as usize] += 1; self.time.duel = Some(d); self.law.solo = None; self.drop_puck(); self.finish(); return; }
        let first = d.shots[0].len() + d.shots[1].len() == 0 && d.by[0].is_empty(); if !first { d.turn ^= 1; } let t = d.turn; let n = d.shots[t as usize].len(); if n > 0 && n % ORDER.len() == 0 { for m in self.men.iter_mut().filter(|m| m.team == t && m.role != 0) { m.relieve(); } }
        let who = self.men.iter().position(|m| m.team == t && m.role == ORDER[n % ORDER.len()]); d.told = false; if let Some(k) = who { d.by[t as usize].push((self.men[k].own, self.men[k].line)); } self.time.duel = Some(d); let Some(who) = who else { return; };
        self.law.solo = Some(Solo::of(who)); self.spot = v2(0.0, 0.0); self.drop_puck(); self.say(Tell::Next, t as f32, who); self.say(Tell::Whistle, 1.0, 0);
    }
    /// in, or not
    pub(crate) fn duel_shot(&mut self, hit: bool) {
        let who = self.law.solo.map_or(self.last, |q| q.who); let Some(d) = self.time.duel.as_mut() else { return; }; if d.told { return; } d.told = true; let t = self.men[who].team as usize; d.shots[t].push(hit); d.won = d.decided(); let won = d.won.is_some(); self.say(Tell::Tried, hit as u8 as f32, who);
        self.pause = if won { 260 } else if hit { 150 } else { 110 }; self.walk = 0; self.aim = None; self.holder = None; if !hit { return; }
        let m = &mut self.men[who]; m.kind = 2; m.wind = 0; m.go(Act::Joy); for m in self.men.iter_mut().filter(|m| m.team as usize == t && m.role != 0 && m.standing()) { if m.act != Act::Joy { m.kind = m.role % 2; m.go(Act::Joy); } } if won { self.revel_as(crate::party::PLAIN, who, None); self.pause = 260; }
    }
}
