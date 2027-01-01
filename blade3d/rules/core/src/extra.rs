//! What surrounds the play: the clock and the periods, who scored, changes on the fly, and what becomes of a check:
//! a shoulder, a spin, into the boards, over them onto the bench, head over heels, now and then hurt.
use crate::{game::*, law::*, math::*, rink::*};
use crate::body::climb;
#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub enum Stage { #[default] Play, Break, Done }
#[derive(Clone, Copy, Debug, Default)]
pub struct Stats { pub shots: u32, pub draws: u32, pub hits: u32, pub passes: u32, pub made: u32, pub zone: u32 }
/// a goal: whose, in which period, how much time was left, by whom and with whose help (role, line)
#[derive(Clone, Copy, Debug)]
pub struct Scored { pub team: u8, pub period: u8, pub clock: u32, pub more: bool, pub by: (u8, u8), pub help: [Option<(u8, u8)>; 2] }
#[derive(Clone, Debug)]
pub struct Time { pub len: u32, pub clock: u32, pub period: u8, pub stage: Stage, pub sudden: bool, pub goals: Vec<Scored>, pub stats: [Stats; 2], pub chain: Vec<usize>, pub changes: bool,
    /// the sides change ends after every period
    pub ends: bool, /// what happens when nobody has won after the extra time (duel.rs), and how that stands
    pub decide: u8, pub duel: Option<crate::duel::Duel>, hurt: u8, pub out: u16, pub broken: bool }
impl Default for Time { fn default() -> Time { Time { len: 0, clock: 0, period: 1, stage: Stage::Play, sudden: false, goals: vec![], stats: Default::default(), chain: vec![], changes: true, ends: true, decide: 0, duel: None, hurt: 0, out: 0, broken: false } } }
pub const OVERTIME: u32 = 5 * 3600;
const SHIFT: u32 = 60 * 60;
/// where they sit: six places on a bench, one of them empty
pub const SEAT: f32 = WIDE + 1.34;
pub fn seat(team: u8, n: u8) -> f32 { bench(team).0 + [0.75, 1.85, 2.85, 4.2, 6.55, 7.65][n as usize % 6] }
/// team benches (blade3d/arena.py): on the side where y is less than nought, the blue one towards the red goal
pub fn bench(team: u8) -> (f32, f32) { if team == 0 { (1.9, 10.3) } else { (-10.3, -1.9) } }
impl Game {
    /// a match with a clock: so many ticks a period
    pub fn match_of(&mut self, len: u32) { self.time = Time { len, clock: len, changes: self.time.changes, ends: self.time.ends, decide: self.time.decide, ..Time::default() }; self.change_ends(); self.score = [0, 0]; self.saves = [0, 0]; self.spot = v2(0.0, 0.0); self.drop_puck(); }
    /// true when the period ends with this tick
    pub(crate) fn run_clock(&mut self) -> bool {
        let at = self.puck.p.x; for t in 0..2 { if at * self.way(t as u8) > 7.62 { self.time.stats[t].zone += 1; } }
        if self.time.len == 0 { return false; } self.time.clock = self.time.clock.saturating_sub(1); if self.time.clock > 0 { return false; } self.finish(); true
    }
    pub(crate) fn finish(&mut self) {
        let level = self.score[0] == self.score[1]; self.time.stage = if self.time.period < 3 || level && (self.time.period == 3 || self.time.decide > 0) { Stage::Break } else { Stage::Done };
        self.aim = None; self.party = None; self.all_out(); if self.wits != 0 { self.part(); self.keeper_in(true); } self.say(Tell::Siren, 1.0, 0); let won = if self.score[0] > self.score[1] { 0 } else { 1 };
        if self.time.stage == Stage::Done && !level { for m in self.men.iter_mut().filter(|m| m.team == won && m.role != 0 && m.standing()) { m.kind = (m.role + 1) % 3; m.go(Act::Joy); } }
    }
    /// while the clock stands between periods: everybody runs out, the winners cheer
    pub(crate) fn between(&mut self) {
        let won = if self.score[0] > self.score[1] { 0 } else { 1 }; let party = self.time.stage == Stage::Done && self.score[0] != self.score[1]; self.pause = 2;
        for i in 0..self.men.len() { let m = &mut self.men[i]; if m.act == Act::Cup { m.t = m.t.saturating_add(1); continue; } if m.outside() { self.skate(i); continue; } if m.role == 0 { crate::keeper::tend(self, i); continue; } if m.act == Act::Wind { m.go(Act::Free); } if party && m.team == won && m.act == Act::Free { m.go(Act::Joy); } self.skate(i); self.men[i].v = self.men[i].v * (1.0 - 0.8 * TICK); }
        self.meet(); if self.holder.is_none() { let mut t = vec![]; self.puck.step(TICK, &mut t); } else { let i = self.holder.unwrap(); if self.men[i].role != 0 && !self.men[i].standing() { self.holder = None; } else if self.men[i].role != 0 { let p = self.on_stick(i); self.puck.p = v3(p.x, 0.0, p.y); } } self.pause = 0;
    }
    /// everybody learns which goal is his now; benches and penalty boxes stay where they are
    fn change_ends(&mut self) { for i in 0..self.men.len() { let w = self.way(self.men[i].team); self.men[i].way = w; } }
    /// on with the next period
    pub fn go_on(&mut self) { if self.time.stage != Stage::Break { return; } self.time.period += 1; self.law.fought = 0; self.time.clock = if self.time.period > 3 { self.time.len.min(OVERTIME) } else { self.time.len }; self.change_ends(); self.time.stage = Stage::Play; self.time.broken = false; self.wear.fresh(); self.spot = v2(0.0, 0.0); self.pause = 0; for m in self.men.iter_mut() { m.shift = m.shift.max(1200); } if self.time.decide == crate::duel::SHOTS && self.time.period == 5 { self.begin_duel(); return; } self.drop_puck(); }
    /// the winners round their captain, who lifts the cup; `way`: which way he looks, 1 or -1
    pub fn trophy(&mut self, way: f32) -> Option<usize> {
        if self.time.stage != Stage::Done || self.score[0] == self.score[1] { return None; } let won = if self.score[0] > self.score[1] { 0 } else { 1 }; let mut n = 0; let mut k = 0; let mut who = None; self.holder = None; self.puck.p = v3(0.0, 0.0, 9.0); self.puck.v = v3(0.0, 0.0, 0.0); self.puck_was = self.puck.p;
        self.official.p = v2(way * 21.0, 9.0); self.official.v = v2(0.0, 0.0); self.official.go(Act::Free);
        for (i, m) in self.men.iter_mut().enumerate() {
            m.v = v2(0.0, 0.0); let face = if way > 0.0 { 0.0 } else { std::f32::consts::PI };
            if m.team as usize == won { if m.role == 4 { m.p = v2(way * 1.2, 0.0); m.face = face; m.go(Act::Cup); who = Some(i); } else { let y: f32 = [-2.4, 2.4, -4.6, 4.6, -6.8, 6.8][n]; n += 1; m.p = v2(way * (0.2 - y.abs() * 0.30), y); m.face = wrap(face - y * 0.11 * way); m.kind = (n % 3) as u8; if m.role != 0 { m.go(Act::Joy); m.t = (n * 13) as u16; } else { m.go(Act::Limber(0)); } } }
            else { m.p = v2(-way * 9.0, -7.0 + 2.6 * k as f32); k += 1; m.face = face; m.go(Act::Free); }
            m.was = (m.p, m.face); m.drive = m.face;
        } who
    }
    // ---------------------------------------------------------------- who had it
    pub(crate) fn had(&mut self, i: usize) {
        let team = self.men[i].team; if self.to == Some(i) && self.men[self.last].team == team && self.last != i { self.time.stats[team as usize].made += 1; }
        if self.time.chain.last().is_some_and(|k| self.men[*k].team != team) { self.time.chain.clear(); } if self.time.chain.last() != Some(&i) { self.time.chain.push(i); if self.time.chain.len() > 8 { self.time.chain.remove(0); } }
    }
    pub(crate) fn log_goal(&mut self, t: usize, more: bool) {
        let ours: Vec<usize> = self.time.chain.iter().copied().filter(|k| self.men[*k].team as usize == t && self.men[*k].role != 0).collect(); let by = if self.men[self.last].team as usize == t && self.men[self.last].role != 0 { self.last } else { ours.last().copied().or_else(|| self.men.iter().position(|m| m.team as usize == t && m.role == 4)).unwrap_or(self.last) };
        let name = |k: usize| (self.men[k].own, self.men[k].line); let mut help = [None; 2]; let mut n = 0; for k in ours.iter().rev() { if *k != by && n < 2 && help[0] != Some(name(*k)) { help[n] = Some(name(*k)); n += 1; } }
        let g = Scored { team: t as u8, period: self.time.period, clock: self.time.clock, more, by: name(by), help }; self.time.goals.push(g); if self.time.period > 3 { self.time.sudden = true; }
    }
    /// the scorer waves his stick or throws up both arms, the rest raise one, not all at the same moment
    pub(crate) fn cheer(&mut self, t: usize) { let by = self.last; for i in 0..self.men.len() { let r = self.dice.next(); let m = &mut self.men[i]; if m.act == Act::Joy && m.team as usize == t { m.kind = if i == by { if r < 0.6 { 2 } else { 0 } } else if r < 0.6 { 1 } else { 0 }; m.t = 0; } else if m.role == 0 && m.team as usize == t && m.act == Act::Free { m.go(Act::Limber(0)); } } }
    // ---------------------------------------------------------------- checks and what comes of them
    /// how the checker goes through with it: stick up in front, low, or with the shoulder on that side
    pub(crate) fn follow(&mut self, by: usize, on: usize) {
        let d = self.men[on].p - self.men[by].p; let a = wrap(d.angle() - self.men[by].face); let r = self.dice.next(); let slammed = self.men[on].act == Act::Boards; let m = &mut self.men[by]; if m.role == 0 { return; } m.kind = (r * 100.0) as u8;
        if slammed && r < 0.5 { m.v = m.v * 0.3; } m.go(if slammed && r < 0.5 { Act::Recoil } else if a.abs() < 0.30 { Act::Hit(if r < 0.5 { 0 } else { 1 }) } else { Act::Hit(if a < 0.0 { 2 } else { 3 }) });
    }
    /// not enough to put him down: it turns him round
    pub(crate) fn stagger(&mut self, i: usize, dir: V2) { let r = self.dice.next(); if self.holder == Some(i) && r < 0.2 { self.loose(i, dir * 2.0); } let m = &mut self.men[i]; let side = dir.dot(V2::turned(m.face).left()); m.kind = if side > 0.0 { 0 } else { 1 }; m.go(Act::Spin); m.wobble = false; }
    pub(crate) fn how_he_falls(&mut self, i: usize, dir: V2, hard: f32) {
        let (r, side) = (self.dice.next(), self.dice.next()); let hurt = self.time.hurt; let m = &mut self.men[i]; let (d, inw) = wall(m.p); let into = -dir.dot(inw); let f = V2::turned(m.face); let mid = bench(if m.p.x > 0.0 { 0 } else { 1 }); let mid = (mid.0 + mid.1) * 0.5;
        let by_bench = m.p.y < 0.0 && inw.y > 0.9 && (m.p.x - mid).abs() < 3.3;
        if by_bench && d < if self.dolls { 2.4 } else { 3.6 } && into > 0.12 && hard > 3.0 && r < 0.95 { m.kind = if f.dot(inw) < 0.0 { 0 } else { 2 }; m.from = m.p; m.spot = v2((m.p.x + dir.x * 0.8 - mid).clamp(-0.8, 0.8) + mid, -(WIDE + 1.05)); m.v = v2(0.0, 0.0); m.go(Act::Over); self.say(Tell::Over, hard, i); return; }
        if d < 1.6 && into > 0.45 { m.kind = if side < 0.5 { 0 } else { 1 } + if f.dot(inw) > 0.0 { 2 } else { 0 }; m.v = m.v * 0.3; m.go(Act::Boards); self.say(Tell::Puck(crate::puck::Touch::Board), hard * 1.6, i); if hard > 10.0 && r < 0.12 && !by_bench { self.break_glass(i); } return; }
        if hard > 9.0 && f.dot(dir).abs() > 0.80 && r < 0.35 { m.go(Act::Heels); return; }
        if m.act == (Act::Down { back: true }) && hurt < 2 && side < 0.015 + 0.06 * (1.0 - m.breath) { let out = r < 0.4; m.go(Act::Hurt { out }); self.time.hurt += 1; self.time.out = if out { 420 } else { 0 }; }
    }
    /// caught hold of him, by the arm or with the stick: both lose their speed
    pub(crate) fn tangle(&mut self, i: usize, h: usize, stick: bool) { let v = (self.men[i].v + self.men[h].v) * 0.5; for (k, a) in [(i, Act::Tug { stick }), (h, Act::Held)] { let m = &mut self.men[k]; m.v = v * 0.75; m.safe = 160; m.go(a); } self.aim = None; if self.dice.next() < 0.35 { self.loose(h, v2(0.0, 0.0)); } self.last = h; self.temper(i, h, 5.0); self.say(Tell::Hold, 1.0, i); self.foul(i, h, if stick { HOOKING } else { HOLDING }, 0.32); }
    /// a loose puck in the air within reach of a hand
    pub(crate) fn high_puck(&mut self) {
        if self.holder.is_some() || self.pause > 0 || !(0.9..1.9).contains(&self.puck.p.y) || self.puck.v.len() > 15.0 { return; } let at = self.puck.flat();
        for i in 0..self.men.len() { let m = &self.men[i]; if m.role == 0 || m.rest > 0 || !m.free() || !m.standing() || i == self.last && self.puck.v.y > 0.0 { continue; } let q = at - m.p; let f = V2::turned(m.face); if q.len() > 0.75 || q.dot(f) < -0.1 { continue; }
            let v = m.v * 0.8 + f * 1.5; self.men[i].go(Act::Swat); self.men[i].rest = 10; self.puck.v = v3(v.x, -1.0, v.y); self.puck.w = self.puck.w * 0.3; self.puck.hop(-1.0, 5.0); self.shot += 1; self.last = i; self.to = None; self.say(Tell::Block, 5.0, i); return; }
    }
    pub(crate) fn crack(&mut self, hard: f32) { if hard > 15.0 && self.dice.next() < 0.30 { self.break_glass(usize::MAX); } }
    /// a pane bursts: whistle, and on from the nearest dot. Once a period is enough
    fn break_glass(&mut self, i: usize) {
        if self.time.broken || self.pause > 0 { return; } self.time.broken = true; let p = if i == usize::MAX { self.puck.flat() } else { self.men[i].p }; let (_, inw) = wall(p); let _ = inw; self.say(Tell::Shatter, 1.0, if i == usize::MAX { 0 } else { i });
        let x = if p.x.abs() > 7.62 { p.x.signum() * (GOAL - 6.096) } else { 0.0 }; self.again(if x == 0.0 { v2(0.0, 0.0) } else { v2(x, if p.y < 0.0 { -6.706 } else { 6.706 }) }, 170);
    }
    // ---------------------------------------------------------------- the bench
    /// where he leaves the ice
    pub fn gate(&self, i: usize) -> V2 { let t = self.men[i].team; v2(seat(t, self.seats[t as usize][0]), -(WIDE - 0.62)) }
    pub(crate) fn shifts(&mut self) {
        if self.time.out > 0 { self.time.out -= 1; if self.time.out == 0 && self.pause == 0 { let at = self.puck.flat(); if at.x.abs() > 14.0 && self.holder.is_some() { self.time.out = 40; } else { let x = if at.x.abs() < 7.62 { 0.0 } else { at.x.signum() * 6.0 }; self.again(v2(x, if x == 0.0 { 0.0 } else if at.y < 0.0 { -6.706 } else { 6.706 }), 90); } } }
        if !self.full || self.pause > 0 { return; } let at = self.puck.flat(); let had = self.holder.map(|h| self.men[h].team);
        for m in self.men.iter_mut() { m.shift += 1; } if !self.time.changes && !self.men.iter().any(|m| m.bare > 0) { return; } let fly = self.time.changes && self.has(crate::mind::LEGS); if fly { self.lines(); }
        for i in 0..self.men.len() {
            let m = &self.men[i]; if m.role == 0 || m.extra { continue; } let s = m.attack(); let far = (at - m.p).len();
            if m.leaving { if self.holder == Some(i) || self.to == Some(i) || self.you == i && !(self.watch && self.has(crate::mind::LEGS)) || !m.standing() { self.men[i].leaving = false; } else if (self.gate(i) - m.p).len() < 0.6 && m.free() && self.may_climb(i) { let m = &mut self.men[i]; m.leaving = false; m.from = m.p; m.spot = v2(m.p.x, -SEAT); m.v = v2(0.0, 0.0); m.go(Act::Vault { out: false }); } continue; }
            let team = m.team; if !fly && self.time.changes && m.shift > SHIFT && i != self.you && self.holder != Some(i) && self.to != Some(i) && m.free() && far > 9.0 && (had == Some(team) && at.x * s > -4.0 || at.x * s > 9.0) && !self.men.iter().any(|o| o.team == team && (o.leaving || !o.standing())) { self.men[i].leaving = true; }
        }
    }
    /// at a whistle the tired ones stay off, and whoever is hurt
    pub(crate) fn whistle_change(&mut self) { if !self.full { return; } if self.has(crate::mind::LEGS) { self.rested(); self.time.out = 0; return; } for m in self.men.iter_mut().filter(|m| m.role != 0 && !m.banned) { if self.time.changes && m.shift > SHIFT / 2 || matches!(m.act, Act::Hurt { .. }) { m.relieve(); } } self.time.out = 0; }
    /// over the boards, one way or the other
    pub(crate) fn across(&mut self, i: usize) {
        let m = &mut self.men[i]; m.t = m.t.saturating_add(1); m.v = v2(0.0, 0.0); m.push = 0.0; if m.act == Act::Boxed { self.seat(i); return; } let side = if m.p.y < 0.0 { 1.0 } else { -1.0 }; m.turning = 0.0; let t = m.t as f32;
        match m.act {
            Act::Over => { if m.kind & 8 != 0 && !m.limp { m.face = wrap(m.face + wrap(1.5708 - m.face).clamp(-0.085, 0.085)); } if !m.limp { m.p = m.from.mix(m.spot, ease((t / 40.0).min(1.0))); } if m.t >= 134 { m.from = m.p; m.spot = v2(m.p.x, -(WIDE - 0.95)); m.go(Act::Vault { out: true }); } }
            Act::Vault { out } => { climb::walk(m, out, t);
                if out { if m.t >= climb::OUT { m.v = v2(0.0, 2.5 * side); m.drive = m.face; m.go(Act::Free); } }
                else if m.banned && m.spot.y > 0.0 { if m.t >= climb::IN { m.go(Act::Boxed); } }
                // his feet are down: the next one, who has got up meanwhile, comes over from his own place
                else if m.t >= climb::OVER { let (t, r) = (m.team as usize, m.own as usize % 6); let to = self.seats[t][r]; self.seats[t][r] = self.seats[t][0]; self.seats[t][0] = to; m.relieve(); m.from = v2(seat(m.team, to), -SEAT); m.spot = v2(m.from.x, -(WIDE - 0.95)); m.go(Act::Vault { out: true }); m.t = climb::UP; climb::walk(m, true, m.t as f32); m.was = (m.p, m.face); self.say(Tell::Change, 1.0, i); } }
            _ => {}
        }
    }
}
