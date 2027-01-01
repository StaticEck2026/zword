//! How the players think since 0.25. The old way (bot.rs) is still there and plays exactly as before when `Game::wits` is nought; each of the
//! ten things here has its own bit, so that they can be tried one by one. Every team has a plan: in which part of the game it is, what shape it
//! takes there and who fills which place in it. Every man has a mind: what he has noticed, how quick he is about it, how heavy his legs are.
//! Places are written as the team sees them: `u` along the ice towards the goal it attacks (-27 its own goal, 27 the other), `v` across, the
//! side where the puck is being more than nought.
use crate::{body::climb, extra::{seat, Stage, SEAT}, game::*, law::*, math::*, rink::*, roster::player};
/// shapes for every part of the game; free ice, the cycle and the way to the goal; passes; what kind of player he is; tired legs and changes
pub const SYSTEMS: u16 = 1; pub const MOVES: u16 = 2; pub const PASSES: u16 = 4; pub const ROLES: u16 = 8; pub const LEGS: u16 = 16;
/// goalkeepers; mistakes; the rules and playing with a man more or less; battles; what the score and the clock ask for
pub const KEEPERS: u16 = 32; pub const HUMAN: u16 = 64; pub const RULES: u16 = 128; pub const BATTLES: u16 = 256; pub const TACTICS: u16 = 512; pub const ALL: u16 = 1023;
pub const NAMES: [&str; 10] = ["TEAM SYSTEMS", "OFF-PUCK MOVEMENT", "SMARTER PASSING", "PLAYER ROLES", "TIRED LEGS, LINE CHANGES", "GOALKEEPERS READ PLAY", "HUMAN MISTAKES", "RULES AND SPECIAL TEAMS", "PUCK BATTLES", "SCORE AND CLOCK TACTICS"];

#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub enum Kind { #[default] Allround, Sniper, Playmaker, Grinder, Enforcer, /// at the back: goes along, stays at home
    Rover, Anchor }
impl Kind {
    pub fn of(place: u8, q: &[u8; 12]) -> Kind {
        let [_, speed, off, def, shot, check, hands, aim, _, rough, pass, aggr] = q.map(|v| v as i32);
        if place == 0 { return Kind::Allround; } if rough + aggr + check >= 14 { return Kind::Enforcer; }
        if place < 3 { return if off + pass + speed >= 9 && off >= 3 { Kind::Rover } else if def >= off { Kind::Anchor } else { Kind::Allround }; }
        if pass + hands >= 8 && pass >= aim { Kind::Playmaker } else if shot + aim >= 8 { Kind::Sniper } else if check + rough + def >= 9 { Kind::Grinder } else if aim + shot > pass + hands { Kind::Sniper } else if pass + hands >= 7 { Kind::Playmaker } else { Kind::Allround }
    }
    pub fn name(self, place: u8) -> &'static str { match self { Kind::Allround => if place == 0 { "GOALKEEPER" } else if place < 3 { "TWO-WAY DEFENDER" } else { "TWO-WAY FORWARD" }, Kind::Sniper => "SNIPER", Kind::Playmaker => "PLAYMAKER", Kind::Grinder => "GRINDER", Kind::Enforcer => "ENFORCER", Kind::Rover => "ATTACKING DEFENDER", Kind::Anchor => "STAY-AT-HOME DEFENDER" } }
}
/// what he is there for just now
#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub enum Job { #[default] Place, /// at the puck; the second one there; before the goal; the one who stays back
    Chase, Help, Net, Point, Lane }
#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub enum Phase { #[default] Loose, Breakout, Rush, Attack, Forecheck, Middle, Defend }
#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub enum Shape { /// one goes, two behind him; two go; one goes, the rest close the middle
    #[default] OneTwoTwo, TwoOneTwo, Trap }
impl Shape { pub fn name(self) -> &'static str { match self { Shape::OneTwoTwo => "1-2-2", Shape::TwoOneTwo => "2-1-2", Shape::Trap => "TRAP" } } }
#[derive(Clone, Copy, Debug)]
pub struct Mind { pub kind: Kind, pub iq: f32, /// where he should be, how near is near enough, how much of a hurry
    pub to: V2, pub near: f32, pub hurry: f32, pub job: Job, slot: u8, /// ticks until he has taken in what happened; taken in by a feint, and which way
    pub wait: u16, pub fooled: u16, wrong: f32, was: V2, /// 1 fresh, 0 finished
    line: u8, /// ticks he has had somebody on him at the boards; who holds him or is held by him before the goal
    pub pinned: u16, pub idle: u16 }
impl Default for Mind { fn default() -> Mind { Mind { kind: Kind::Allround, iq: 0.6, to: v2(0.0, 0.0), near: 1.0, hurry: 1.0, job: Job::Place, slot: 9, wait: 0, fooled: 0, wrong: 0.0, was: v2(0.0, 0.0), line: 0, pinned: 0, idle: 0 } } }
#[derive(Clone, Copy, Debug, Default)]
pub struct Plan { pub phase: Phase, pub shape: Shape, /// -1 sits on a lead, 1 throws everything forward
    pub push: f32, side: f32, pub chase: Option<usize>, pub help: Option<usize>, /// the goalkeeper: 0 in, 1 on his way off, 2 a sixth skater for him, 3 back in at the next whistle
    pub pulled: u8, since: u32, /// whose puck it is as far as he goes by it, and how long the other way
    ours: bool, other: u16 }
#[derive(Clone, Copy, Debug)]
struct Slot { u: f32, v: f32, /// 1 a defender, 2 a forward, 3 the centre, 0 anybody
    who: u8, job: Job }
const fn at(u: f32, v: f32, who: u8, job: Job) -> Slot { Slot { u, v, who, job } }
/// what those on the bench have left, and when they sat down
pub type Bank = [[[(f32, u64); 6]; 2]; 2];
pub const RESTED: Bank = [[[(1.0, 0); 6]; 2]; 2];

/// what a new game starts with: the old way, unless the surroundings say otherwise (the tests are run both ways)
pub fn usual() -> u16 { static W: std::sync::OnceLock<u16> = std::sync::OnceLock::new(); *W.get_or_init(|| std::env::var("WITS").ok().and_then(|v| v.parse().ok()).unwrap_or(0)) }
/// a number between 0 and 1 that stays the same for `every` ticks
fn chance(g: &Game, i: usize, every: u64, salt: u32) -> f32 { let mut d = Dice(((g.tick / every) as u32).wrapping_mul(2654435761) ^ (i as u32 + 1).wrapping_mul(40503) ^ salt.wrapping_mul(69069) ^ g.mood.wrapping_mul(747796405) | 1); d.next(); d.next(); d.next() }
/// seconds until he is there, as he moves now
fn eta(m: &Skater, p: V2) -> f32 { let q = p - m.p; let l = q.len(); if l < 0.01 { return 0.0; } let go = m.v.dot(q) / l; let top = 11.5; let t0 = ((top - go) / 15.0).max(0.0); let d0 = go * t0 + 7.5 * t0 * t0; if l < d0 { ((go * go + 30.0 * l).sqrt() - go) / 15.0 } else { t0 + (l - d0) / top } }

impl Game {
    pub fn has(&self, what: u16) -> bool { self.wits & what != 0 }
    /// how they think: 0 as before 0.25, ALL with everything
    pub fn think_with(&mut self, bits: u16) {
        // whatever the other way has begun is over: nobody stays pinned, leaning or on his way to the bench for a sixth man
        self.part(); for m in self.men.iter_mut() { if m.act == Act::Lift { m.go(Act::Free); } } if self.plans.iter().any(|p| p.pulled > 0) { self.keeper_in(true); for m in self.men.iter_mut().filter(|m| m.role == 0) { let s = m.attack(); m.p = v2(-s * (GOAL - 1.42), 0.0); m.v = v2(0.0, 0.0); m.face = if s > 0.0 { 0.0 } else { std::f32::consts::PI }; m.drive = m.face; m.was = (m.p, m.face); m.go(Act::Free); } }
        self.wits = bits; self.minds.clear(); self.bank = RESTED; self.plans = Default::default(); self.scrum = None; for m in self.men.iter_mut() { m.legs = 1.0; m.tie = None; } }
    fn learn(&mut self) {
        let old = std::mem::take(&mut self.minds); self.minds = self.men.iter().enumerate().map(|(i, m)| { let mut q = old.get(i).copied().unwrap_or_default(); if m.known { let p = player(m.team, m.own, m.line); q.kind = Kind::of(m.own, &p.is); q.iq = if m.own == 0 { 0.7 } else { (0.24 + 0.055 * (p.is[2] + p.is[3]) as f32 + 0.05 * p.is[10] as f32).min(0.98) }; } q.line = m.line; q }).collect();
    }
    /// once a tick, before anybody thinks
    pub(crate) fn plan(&mut self) {
        self.aims.resize(self.men.len(), v2(0.0, 0.0)); self.way_to.resize(self.men.len(), v2(0.0, 0.0));
        if self.minds.len() != self.men.len() { self.learn(); self.bank = RESTED; for i in 0..self.men.len() { self.aims[i] = self.men[i].p; self.way_to[i] = self.men[i].p; self.minds[i].to = self.men[i].p; } }
        for i in 0..self.men.len() { if self.minds[i].line != self.men[i].line { // another man in his place
            if self.has(LEGS) { let (t, r, l) = (self.men[i].team as usize, self.men[i].own as usize % 6, self.men[i].line as usize % 2); self.bank[t][1 - l][r] = (self.men[i].legs, self.tick); let (w, s) = self.bank[t][l][r]; self.men[i].legs = (w + (self.tick - s) as f32 / (62.0 * 60.0)).min(1.0); } self.learn(); } }
        self.tiring(); self.noticing(); if !self.full { return; } for t in 0..2 { self.coach(t); self.shape(t); } self.keeper_off();
    }
    // ---------------------------------------------------------------- legs
    fn tiring(&mut self) {
        if !self.has(LEGS) { return; } let rest = self.pause > 0 || self.draw > 0;
        for m in self.men.iter_mut().filter(|m| m.role != 0 && m.team < 2) { if rest { m.legs = (m.legs + 1.0 / (150.0 * 60.0)).min(1.0); continue; } if m.outside() { continue; } let work = 0.25 + 0.60 * m.push.abs().min(1.0) + if matches!(m.act, Act::Burst | Act::Shield | Act::Scrum | Act::Lean) { 0.9 } else { 0.0 }; m.legs = (m.legs - work * (1.45 - 0.80 * m.card.stay) / (92.0 * 60.0)).max(0.0); }
    }
    // ---------------------------------------------------------------- what he takes in, and when
    fn noticing(&mut self) {
        let now = (self.holder, self.to, self.shot); let was = std::mem::replace(&mut self.seen, now); let turned = now.0 != was.0 || now.1 != was.1 || now.2 != was.2; let team = self.holder.or(self.to).map(|k| self.men[k].team); let puck = self.puck.flat();
        for i in 0..self.men.len() { let m = &self.men[i]; let q = &mut self.minds[i]; q.wait = q.wait.saturating_sub(1); q.fooled = q.fooled.saturating_sub(1); q.idle = if i == self.you && m.before == 0 && m.pad.stick.len() < 0.2 { q.idle.saturating_add(1) } else { 0 };
            if self.wits & HUMAN == 0 || m.role == 0 || !turned || self.to == Some(i) || self.holder == Some(i) { continue; }
            // what goes on behind his back or far away takes longer; who has to turn from one thing to the other takes longest
            let d = puck - m.p; let back = wrap(d.angle() - m.face).abs() > 1.9; let swap = team.is_some_and(|t| (t == m.team) != (self.team_had == m.team)); let base = 3.0 + 13.0 * (1.0 - q.iq) + if back { 5.0 } else { 0.0 } + if swap { 4.0 } else { 0.0 } + (d.len() - 8.0).clamp(0.0, 16.0) * 0.25 + 5.0 * (1.0 - m.legs); let luck = { let mut d = Dice((self.tick as u32).wrapping_mul(2654435761) ^ (i as u32 + 3).wrapping_mul(40503) | 1); d.next(); d.next(); d.next() };
            q.wait = q.wait.max((base * (0.5 + luck)) as u16).min(30); }
        if let Some(t) = team { self.team_had = t; }
        // a feint: who is right before him looks at the puck and not at the man
        if self.has(HUMAN) && let Some(h) = self.holder { let o = &self.men[h]; let feint = match o.act { Act::Drag | Act::Reverse => o.t == 4, Act::Pass => false, _ => false } || self.told.iter().any(|q| q.0 == Tell::Fake); if feint { let (p, f, t) = (o.p, V2::turned(o.face), o.team); let e = if o.kind & 1 == 0 { -1.0 } else { 1.0 };
            for i in 0..self.men.len() { let m = &self.men[i]; if m.team == t || m.role == 0 || i == self.you && !self.watch || !m.standing() || (m.p - p).len() > 4.2 || (m.p - p).dot(f) < -0.5 { continue; } let odds = 0.62 - 0.45 * (self.minds[i].iq - 0.3); if self.dice.next() < odds { let n = 12 + (16.0 * self.dice.next()) as u16; let q = &mut self.minds[i]; q.fooled = n; q.wrong = e; } } } }
    }
    /// what his hands and feet do before his head has caught up
    pub(crate) fn human(&mut self, i: usize) {
        if !self.has(HUMAN) { self.minds[i].was = self.men[i].pad.stick; return; } let l = V2::turned(self.men[i].face).left(); let q = &mut self.minds[i]; let m = &mut self.men[i];
        if q.fooled > 0 { m.pad.held = 0; m.pad.stick = (l * q.wrong + m.v.unit() * 0.4).unit() * 0.8; q.was = m.pad.stick; } else if q.wait > 0 && self.holder != Some(i) && m.act != Act::Wind { m.pad.stick = q.was; m.pad.held = 0; } else { q.was = m.pad.stick; }
    }
    // ---------------------------------------------------------------- the bench: what the score and the clock ask for
    /// how much is left of the match, in parts of a period; nothing without a clock
    fn left_over(&self) -> Option<f32> { if self.time.len == 0 { None } else if self.time.period >= 3 { Some(self.time.clock as f32 / self.time.len as f32) } else { Some(3.0 - self.time.period as f32 + self.time.clock as f32 / self.time.len as f32) } }
    fn coach(&mut self, t: usize) {
        let s = self.way(t as u8); let u = self.puck.p.x * s; let lead = self.score[t] as i32 - self.score[1 - t] as i32; let mut push = 0.0;
        if self.has(TACTICS) && let Some(left) = self.left_over() && self.time.period <= 3 { let late = (1.0 - left).clamp(0.0, 1.0); push = match lead { 0 => 0.15 * late, 1 => -0.85 * late * late, 2.. => -0.35 - 0.65 * late, -1 => 0.15 + 0.85 * late, _ => 0.35 + 0.65 * late.sqrt() }; if left > 1.0 { push *= 0.5; } }
        let ours = self.holder.map(|h| self.men[h].team as usize == t).or(self.to.map(|k| self.men[k].team as usize == t)); let p = &mut self.plans[t]; p.push = push; p.shape = if push > 0.45 { Shape::TwoOneTwo } else if push < -0.45 { Shape::Trap } else { Shape::OneTwoTwo };
        let y = self.puck.p.z; if p.side == 0.0 || y * p.side < -0.8 { p.side = if y < 0.0 { -1.0 } else { 1.0 }; }
        // a loose puck: as the ones who had it last, until somebody has it
        let ours = { let now = ours.unwrap_or(p.ours); p.other = if now == p.ours { 0 } else { p.other + 1 }; if p.other > 14 { p.ours = now; p.other = 0; } p.ours }; let was = p.phase; let edge = |line: f32, above: bool| if above { line - 1.0 } else { line + 0.4 };
        p.phase = if ours { if u < edge(-BLUE, was != Phase::Breakout) { Phase::Breakout } else if u < edge(BLUE, was == Phase::Attack) { Phase::Rush } else { Phase::Attack } } else if u > edge(BLUE, was == Phase::Forecheck) { Phase::Forecheck } else if u > edge(-BLUE, was != Phase::Defend) { Phase::Middle } else { Phase::Defend };
        p.since = if p.phase == was { p.since.saturating_add(1) } else { 0 };
    }
    /// the places of this moment, without the one who has the puck or goes to it
    fn slots(&self, t: usize, n: usize) -> Vec<Slot> {
        use Job::*; let p = &self.plans[t]; let s = self.way(t as u8); let u = self.puck.p.x * s; let w = (self.puck.p.z * p.side).max(0.0); let (more, less) = (self.has(RULES) && self.short(1 - t as u8), self.has(RULES) && self.short(t as u8)); let six = self.plans[t].pulled == 2 || more && self.on_ice(t as u8) > 4;
        let mut o = match p.phase {
            // out of the own end: one on the wall, one comes through the middle from below, one stretches them, the other defender behind it
            Phase::Breakout | Phase::Loose => vec![at(if u < -23.0 { -24.0 } else { (u - 3.5).max(-24.0) }, if w < 2.5 { 7.5 } else { -3.8 }, 1, Point), at((u + 9.0).clamp(-15.5, -9.5), 10.4, 2, Lane), at((u + 6.5).clamp(-19.0, -9.0), (w * 0.25).min(2.0) - 0.5, 3, Lane), at((u + 17.0).clamp(-9.0, 6.5), -7.6, 2, Lane), at(-8.0, 2.0, 0, Lane)],
            // three lanes, the one in the middle a little behind; the defenders follow, one of them closer
            Phase::Rush => { let wall_ = w > 4.5; vec![at(u + 5.0, -8.3, 2, Lane), if wall_ { at(u + 2.5, -0.8, 3, Lane) } else { at(u + 5.0, 8.3, 2, Lane) }, at(u - 5.0, if wall_ { 4.5 } else { -2.5 }, 0, Lane), at(u - 9.0, -3.5, 1, Point), at(u - 11.0, 4.0, 1, Point)] }
            Phase::Attack if more && p.since > 90 => vec![at(24.9, 0.9, 2, Net), if w > 5.0 { at(19.3, 0.2, 3, Lane) } else { at(18.0, 8.2, 2, Lane) }, at(18.0, -8.2, 2, Lane), at(BLUE + 3.0, if u < 13.0 { -4.5 } else { 0.8 }, 1, Point), at(21.5, -3.6, 0, Lane)],
            Phase::Attack => { let mut o = if u > 20.0 { // low: one before the goal, one in the slot, two at the line
                    vec![at(24.5, if w < 2.0 { -0.8 } else { 0.9 }, 2, Net), at(18.6, -2.4, 3, Lane), at(BLUE + 2.6, 7.2, 1, Point), at(BLUE + 3.4, -3.2, 1, Point)]
                } else if u > 13.0 && w > 4.5 { vec![at(24.7, 0.9, 2, Net), at(24.2, 9.2, 2, Lane), at(BLUE + 2.2, 6.4, 1, Point), at(BLUE + 3.2, -3.8, 1, Point)] }
                else if u > 13.0 { vec![at(24.6, -1.2, 2, Net), at(20.5, -6.2, 2, Lane), at(BLUE + 2.6, 6.5, 1, Point), at(BLUE + 2.6, -5.5, 1, Point)] }
                else { vec![at(24.9, w * 0.10, 2, Net), at(18.2, 8.0, 2, Lane), at(19.8, -3.6, 3, Lane), at(BLUE + 2.4, if w > 1.5 { -5.2 } else { -6.5 }, 1, Point)] }; o.push(at(21.2, 4.4, 0, Lane)); o }
            Phase::Forecheck => match p.shape {
                Shape::TwoOneTwo => vec![at((u + 1.0).min(25.5), if u > 24.0 { -6.0 } else { w - 5.5 }, 2, Help), at(16.5, 0.6, 3, Lane), at(BLUE + 1.8, 7.4, 1, Point), at(BLUE + 0.6, -4.6, 1, Point)],
                Shape::OneTwoTwo => vec![at((u - 7.5).max(BLUE + 1.0), 8.6, 2, Lane), at((u - 9.5).max(BLUE), -2.8, 3, Lane), at(BLUE - 0.6, 6.4, 1, Point), at(BLUE - 3.0, -4.0, 1, Point)],
                Shape::Trap => vec![at(3.5, 6.8, 2, Lane), at(3.5, -5.4, 2, Lane), at(-4.5, 4.2, 1, Point), at(-5.5, -4.2, 1, Point)] },
            Phase::Middle => { let gap = if p.shape == Shape::Trap { 7.5 } else { 5.6 }; if less { vec![at(u - 5.0, -1.0, 2, Lane), at(u - 8.0, 3.2, 1, Point), at(u - 8.5, -3.2, 1, Point), at(u - 4.0, 5.0, 0, Lane)] } else { vec![at(u - 2.6, if w > 4.0 { 1.5 } else { 6.8 }, 3, Lane), at(u - 3.6, -6.2, 2, Lane), at(u - gap, w * 0.45 + 2.4, 1, Point), at(u - gap - 1.2, w * 0.30 - 3.4, 1, Point)] } }
            // a man short: a box that leans towards the puck; three: a triangle
            Phase::Defend if less => { let k = w * 0.22; if n <= 2 { vec![at(-24.0, 1.6 + k, 1, Net), at(-23.0, -1.9 + k, 1, Net)] } else if u > -16.5 { vec![at(-17.2, -2.6 + k, 2, Lane), at(-23.6, 2.3 + k, 1, Net), at(-23.8, -2.1 + k, 1, Net), at(-17.5, 2.6 + k, 2, Lane)] } else { vec![at(-18.2, 2.9 + k, 2, Lane), at(-18.6, -1.6, 2, Lane), at(-24.6, -0.9, 1, Net), at(-23.0, 2.4 + k, 1, Net)] } }
            Phase::Defend => if u < -18.5 { // it is low: one on it, one helps him, one before the goal, one in the slot, one at the near point
                    vec![at(-25.0, if w < 2.0 { -1.4 } else { -0.5 }, 1, Net), at((u + 2.2).max(-25.0), (w - 3.4).max(1.6), 3, Help), at(-16.6, 6.2, 2, Lane), at(-18.6, -2.6, 2, Lane)]
                } else { vec![at(-24.6, 1.5 + w * 0.10, 1, Net), at(-24.3, -1.9 + w * 0.10, 1, Net), at(-19.0, w * 0.30, 3, Lane), at(-16.2, -4.4, 2, Lane)] },
        };
        // everything forward: the defenders step in; a lead: they stay back
        if matches!(p.phase, Phase::Attack | Phase::Forecheck | Phase::Rush) { for q in o.iter_mut().filter(|q| q.job == Job::Point) { q.u += if p.push > 0.0 { 2.2 } else { 3.0 } * p.push * if p.phase == Phase::Attack { 0.8 } else { 1.0 }; } }
        if !six || n < 5 { while o.len() > n.max(1) && o.len() > 1 { o.pop(); } } if p.phase == Phase::Attack { for q in o.iter_mut() { q.u = q.u.max(BLUE + 1.0); } } o.truncate(n); o
    }
    fn shape(&mut self, t: usize) {
        let s = self.way(t as u8); let puck = self.puck.flat(); let team = t as u8; let e = self.plans[t].side; let has = self.holder.filter(|h| self.men[*h].team == team && self.men[*h].role != 0);
        let able = |m: &Skater| m.team == team && m.role != 0 && !m.banned && !m.outside();
        // who goes to it
        let meet = { let v = self.puck.pace(); move |m: &Skater| -> f32 { let mut best = 9.0f32; for k in 0..9 { let tt = k as f32 * 0.25; let p = puck + v * (tt * (1.0 - 0.06 * tt)); let (d, inw) = wall(p); let p = if d < 0.5 { p + inw * (0.5 - d) } else { p }; best = best.min(eta(m, p).max(tt)); } best } };
        let hunted = self.holder.filter(|h| self.men[*h].team != team); let keeps = hunted.is_some_and(|h| self.men[h].role == 0);
        let cost = |g: &Game, k: usize| -> f32 { let m = &g.men[k]; let c = if let Some(h) = hunted { let o = &g.men[h]; eta(m, o.p + o.v * 0.35) + if (o.p.x - m.p.x) * s > 0.5 { 0.0 } else { 0.35 } } else { meet(m) }; c + if !m.standing() { 1.5 } else { 0.0 } + if m.leaving { 1.5 } else { 0.0 } + g.minds[k].wait as f32 * 0.008 - if g.plans[t].chase == Some(k) { 0.16 } else { 0.0 } };
        let mut l: Vec<(usize, f32)> = (0..self.men.len()).filter(|k| able(&self.men[*k])).map(|k| (k, cost(self, k))).collect(); l.sort_by(|a, b| a.1.total_cmp(&b.1));
        // it is on its way to one of them: he goes
        let mut first = if has.is_some() || keeps { has } else if let Some(k) = self.to.filter(|k| self.men[*k].team == team) { Some(k) } else { l.first().map(|q| q.0) };
        // you are the nearest but you only look: somebody else too
        let mut help = None; if first == Some(self.you) && !self.watch && self.minds[self.you].idle > 40 && has.is_none() { help = l.iter().map(|q| q.0).find(|k| Some(*k) != first); }
        let p = &self.plans[t]; if has.is_none() && hunted.is_none() && self.to.is_none() && help.is_none() && l.len() > 1 && wall(puck).0 < 2.0 && puck.x * s > -14.0 && p.push > -0.4 && l[1].1 < 1.4 { help = Some(l[1].0); } // two for a loose one at the boards
        if self.has(RULES) && self.short(team) && hunted.is_some() && p.phase == Phase::Defend && !keeps { let h = &self.men[hunted.unwrap()]; let still = h.v.len() > 2.0 && wall(h.p).0 > 2.0 && h.act != Act::Wind; if still && l.first().is_some_and(|q| q.1 > 0.45) { first = None; } } // the box does not run after it
        self.plans[t].chase = first; self.plans[t].help = help;
        let rest: Vec<usize> = (0..self.men.len()).filter(|k| able(&self.men[*k]) && Some(*k) != first && Some(*k) != help).collect(); let slots = self.slots(t, rest.len().min(5)); if rest.is_empty() || slots.is_empty() { return; }
        // who fills which: the shortest ways altogether, everybody rather in his own trade, and nobody changes his mind for nothing
        let n = rest.len().min(slots.len()).min(5); let price = |k: usize, j: usize| -> f32 { let (m, q) = (&self.men[k], &slots[j]); let p = v2(q.u * s, q.v * e); let d = (p - (m.p + m.v * 0.3)).len(); let back = matches!(m.role, 1 | 2); let kind = self.minds[k].kind; let c = match q.who { 1 => if back { 0.0 } else { 7.0 }, 2 => if back { 8.0 } else { 0.0 }, 3 => if back { 7.0 } else if m.role == 4 { 0.0 } else { 2.0 }, _ => if back && kind == Kind::Rover { -1.0 } else if back { 3.0 } else { 0.0 } };
            let likes = if self.has(ROLES) { match (kind, q.job) { (Kind::Grinder | Kind::Enforcer, Job::Net | Job::Help) => -2.5, (Kind::Sniper, Job::Lane) => -1.5, (Kind::Sniper, Job::Net) => 1.5, (Kind::Playmaker, Job::Net) => 2.0, _ => 0.0 } } else { 0.0 }; let lane = if matches!(m.role, 3 | 5) && q.v * e * m.lane() < -3.0 { 2.0 } else { 0.0 }; d + c + likes + lane - if self.minds[k].slot == j as u8 { 2.2 } else { 0.0 } };
        let mut best = (f32::MAX, [9u8; 6]); let table: Vec<Vec<f32>> = rest.iter().take(5).map(|k| (0..slots.len()).map(|j| price(*k, j)).collect()).collect(); fill(&table, 0, 0, 0.0, &mut [9; 6], &mut best); let _ = n;
        for (a, k) in rest.iter().enumerate().take(5) { let j = best.1[a]; let q = &mut self.minds[*k]; q.slot = j; let Some(w) = slots.get(j as usize) else { continue; }; q.job = w.job; q.to = v2(w.u * s, w.v * e); q.near = match w.job { Job::Net | Job::Help => 0.5, _ => 1.1 }; q.hurry = 1.0; }
        if let Some(k) = first { self.minds[k].job = Job::Chase; self.minds[k].slot = 9; } if let Some(k) = help { self.minds[k].job = Job::Help; self.minds[k].slot = 9; }
        for k in rest.iter() { self.stand_off(*k); }
        // two never want to be in the same place, and nobody's mind jumps across the ice from one moment to the next
        let all: Vec<usize> = rest.iter().copied().chain(help).collect(); for a in 0..all.len() { for b in a + 1..all.len() { let (x, y) = (all[a], all[b]); let d = self.minds[y].to - self.minds[x].to; let l = d.len(); if l < 4.2 { let u = if l > 0.05 { d * (1.0 / l) } else { V2::turned(x as f32) }; let w = (4.2 - l) * 0.5; self.minds[x].to += u * -w; self.minds[y].to += u * w; } } }
        for k in all { let was = self.way_to[k]; let d = self.minds[k].to - was; let l = d.len(); let step = (0.10 * l).clamp(0.05, 0.9); let n = if l <= step { self.minds[k].to } else { was + d * (step / l) }; self.way_to[k] = n; self.minds[k].to = n; } if let Some(k) = first { self.way_to[k] = self.men[k].p; }
    }
    /// from the place in the plan to the one where it is worth standing: free of them and open to a pass, or on the man who is free there
    fn stand_off(&mut self, i: usize) {
        if (self.tick + i as u64 * 5) % 10 != 0 { let q = self.minds[i]; self.minds[i].to = if (q.to - self.aims[i]).len() < 4.5 { self.aims[i] } else { q.to }; return; }
        let m = &self.men[i]; let s = m.attack(); let base = self.minds[i].to; let t = m.team as usize; let plan = self.plans[t]; let puck = self.puck.flat(); let mut to = base; let job = self.minds[i].job;
        if matches!(plan.phase, Phase::Breakout | Phase::Rush | Phase::Attack) {
            if self.has(MOVES) && job != Job::Net { let mut best = f32::MIN; let wide = if job == Job::Point { 2.0 } else { 3.2 };
                for k in 0..13 { let p = if k == 0 { base } else { base + V2::turned(k as f32 * 0.5236 * if k > 6 { 1.0 } else { 2.0 }) * (wide * if k > 6 { 1.0 } else { 0.5 }) }; let (d, _) = wall(p); if d < 1.1 || p.x.abs() > GOAL - 0.5 && p.y.abs() < 2.2 { continue; } if plan.phase == Phase::Attack && p.x * s < BLUE + 0.8 { continue; }
                    let gap = self.men.iter().filter(|o| o.team != m.team && o.role != 0 && !o.outside()).map(|o| (o.p + o.v * 0.3 - p).len()).fold(7.0, f32::min); let lane = self.open(puck, p, m.team, None); let danger = if plan.phase == Phase::Attack { threat(p, s) * 3.0 } else { 0.0 };
                    let v = gap.min(5.0) * 0.55 + lane.min(1.6) * 1.6 + danger - (p - base).len() * 0.34 - (p - m.p).len() * 0.05; if v > best { best = v; to = p; } } }
        } else if job != Job::Net || plan.phase == Phase::Defend { // the man who is free there, from the side of the own goal
            let home = v2(-s * GOAL, 0.0); let mut best = if job == Job::Net { 3.2 } else { 5.2 }; for (k, o) in self.men.iter().enumerate() { if o.team == m.team || o.role == 0 || !o.standing() || self.holder == Some(k) { continue; } let q = o.p + o.v * 0.25 + (home - o.p).unit() * if job == Job::Net { 0.75 } else { 1.5 }; let l = (q - base).len(); if l < best && !self.men.iter().enumerate().any(|(a, b)| a != i && b.team == m.team && b.role != 0 && self.plans[t].chase != Some(a) && (self.aims[a] - q).len() < l.min(1.6)) { best = l; to = base.mix(q, if plan.phase == Phase::Defend { 0.78 } else { 0.55 }); } } }
        self.aims[i] = to; self.minds[i].to = to;
    }
    /// how much room a pass from a to b has before one of the others gets to it, in metres: less than nought and he has it
    pub(crate) fn open(&self, a: V2, b: V2, team: u8, seen_by: Option<usize>) -> f32 {
        let d = b - a; let l = d.len().max(0.1); let u = d * (1.0 / l); let mut room = 3.0f32;
        for (k, o) in self.men.iter().enumerate() { if o.team == team || o.role == 0 || !o.standing() || o.act == Act::Lean || self.holder == Some(k) { continue; }
            // one he has not seen: behind him, or hidden; the better he reads the game, the more he sees
            if let Some(i) = seen_by && self.has(HUMAN) { let m = &self.men[i]; if wrap((o.p - m.p).angle() - m.face).abs() > 1.75 && chance(self, i * 16 + k, 40, 77) > self.minds[i].iq { continue; } }
            for n in 1..=6 { let r = l * n as f32 / 6.0; let p = a + u * r; let t = r / 23.0; let q = o.p + o.v * (t * 0.8); let can = 1.05 + 5.0 * (t - 0.12).max(0.0).powi(2) * 2.0; let gap = (p - q).len() - can; if gap < room { room = gap; } } } room
    }
    // ---------------------------------------------------------------- the sixth skater
    /// two goals behind at most and the end near: the goalkeeper comes off for one more; also while the arm is up against the others
    fn keeper_off(&mut self) {
        for t in 0..2usize { let team = t as u8; let s = self.way(team); let u = self.puck.p.x * s; let p = self.plans[t].pulled; let (ours, theirs) = (self.holder.is_some_and(|h| self.men[h].team == team && self.men[h].role != 0), self.holder.is_some_and(|h| self.men[h].team != team));
            let Some(i) = self.men.iter().position(|m| m.team == team && (m.role == 0 || m.extra)) else { continue; }; let live = self.pause == 0 && self.draw == 0 && self.law.solo.is_none() && self.law.fight.is_none();
            let down = self.score[1 - t] as i32 - self.score[t] as i32; let late = self.has(TACTICS) && self.time.len > 0 && self.time.period == 3 && self.time.stage == Stage::Play && (self.time.clock as f32) < (if down == 2 { 0.15 } else { 0.10 } * self.time.len as f32).clamp(900.0, 90.0 * 60.0) && self.time.clock > 180 && (1..3).contains(&down); let arm = self.has(RULES) && self.law.wait.is_some_and(|w| self.men[w.0].team != team && w.2 > 20);
            match p {
                0 if live && (late || arm) && ours && u > if late { -2.0 } else { -8.0 } && self.men[i].act == Act::Free && self.seats[t][0] < 6 => { self.plans[t].pulled = 1; self.say(Tell::Pulled, if late { 1.0 } else { 0.0 }, i); }
                // they have it again before he is off: back with him
                1 if live && self.men[i].act == Act::Free && (theirs && u < 12.0 || !(late || arm)) => self.plans[t].pulled = 4,
                // at the whistle it depends on where they go on and whether it is still worth it
                2 if !live && self.draw == 0 && !(late && self.spot.x * s > -3.0) => self.plans[t].pulled = 3, _ => {} } }
    }
    /// a goalkeeper on his way to the bench or back from it, and the man who plays for him: true while he goes by himself
    pub(crate) fn walks_off(&mut self, i: usize) -> bool {
        let t = self.men[i].team as usize; if t > 1 { return false; } let p = self.plans[t].pulled; if p == 0 || p == 2 || !(self.men[i].role == 0 || self.men[i].extra) { return false; } let keeper = !self.men[i].extra;
        if let Act::Vault { out } = self.men[i].act { let m = &mut self.men[i]; m.t = m.t.saturating_add(1); m.v = v2(0.0, 0.0); m.push = 0.0; let now = m.t as f32; climb::walk(m, out, now); if out { if m.t >= climb::OUT { m.v = v2(0.0, 2.5); m.drive = m.face; m.go(Act::Free); } return true; }
            if m.t >= climb::OVER { // the other one is over at once
                let x = seat(t as u8, self.seats[t][0]); let line = self.men.iter().find(|o| o.team as usize == t && o.own == 4 && !o.extra).map_or(0, |o| o.line); let good = self.men[i].guard.good; let m = &mut self.men[i];
                if keeper { m.extra = true; m.role = 6; m.own = 4; m.line = 1 - line; m.card = player(t as u8, 4, m.line).card(false); } else { m.extra = false; m.role = 0; m.own = 0; m.line = 0; m.card = player(t as u8, 0, 0).card(true); }
                m.side = m.card.hand(); m.guard = Default::default(); m.guard.good = good; m.kit = 0; m.breath = 1.0; m.legs = 1.0; m.shift = 0; m.from = v2(x, -SEAT); m.spot = v2(x, -(WIDE - 0.95)); m.go(Act::Vault { out: true }); m.t = climb::UP; let now = m.t as f32; climb::walk(m, true, now); m.was = (m.p, m.face); self.plans[t].pulled = if keeper { 2 } else { 4 }; self.learn(); self.say(Tell::Change, 1.0, i); }
            return true; }
        // on the ice: there, or back to the goal
        let back = p == 4; let s = self.men[i].attack(); let to = if back { v2(-s * (GOAL - 1.5), 0.0) } else { self.gate(i) }; let m = &mut self.men[i]; if matches!(m.act, Act::Limber(_) | Act::Hold) { m.go(Act::Free); } if !matches!(m.act, Act::Free) { return false; } m.t = m.t.saturating_add(1); let d = to - m.p; let l = d.len();
        if back && l < 2.2 { self.plans[t].pulled = 0; return false; } if !back && l < 0.7 { m.from = m.p; m.spot = v2(m.p.x, -SEAT); m.v = v2(0.0, 0.0); m.go(Act::Vault { out: false }); return true; }
        let c = v2(-s * (GOAL + 0.42), 0.0); let u = d * (1.0 / l); let k = (c - m.p).dot(u); let d = if k > 0.0 && k < l && (m.p + u * k - c).len() < 1.5 { c + (m.p + u * k - c).unit() * 2.3 - m.p } else { d }; let want = d.unit() * (l * 2.2).min(7.4); let c = want - m.v; let n = c.len(); m.v = if n > 9.0 * TICK { m.v + c * (9.0 * TICK / n) } else { want }; m.p += m.v * TICK; let old = m.face; if m.v.len() > 0.5 { m.face = wrap(m.face + wrap(m.v.angle() - m.face).clamp(-0.06, 0.06)); } m.turning = mix(m.turning, wrap(m.face - old) / TICK, 0.25); m.drive = m.face; m.push = 1.0; m.back = false; m.beat += (0.75 + 0.07 * m.v.len()) * TICK; true
    }
    /// a new face-off: whoever should be between the posts is there
    pub(crate) fn keeper_in(&mut self, all: bool) {
        for t in 0..2usize { let p = self.plans[t].pulled; if p == 2 && !all { continue; } self.plans[t].pulled = 0; if let Some(m) = self.men.iter_mut().find(|m| m.team as usize == t && m.extra) { let good = m.guard.good; m.extra = false; m.role = 0; m.own = 0; m.line = 0; m.card = player(t as u8, 0, 0).card(true); m.guard = Default::default(); m.guard.good = good; m.kit = 0; m.go(Act::Free); self.learn(); } }
    }
    /// how long it is still worth waiting for a goalkeeper on his way back
    pub(crate) fn keeper_comes(&self) -> bool { self.plans.iter().any(|p| p.pulled > 2) }
    pub fn no_keeper(&self, team: u8) -> bool { !self.men.iter().any(|m| m.team == team && m.role == 0) || self.plans[team as usize % 2].pulled == 1 }
    // ---------------------------------------------------------------- changes on the fly
    /// whole lines, when it costs least: the puck far up, or safe with one of their own. The tired ones first, the rest of the line goes with them
    pub(crate) fn lines(&mut self) {
        let at = self.puck.flat(); let had = self.holder.map(|h| self.men[h].team);
        for t in 0..2u8 { let s = self.way(t); let u = at.x * s; let safe = had == Some(t) && u > 2.0 || had != Some(1 - t) && u > 12.0 || had == Some(1 - t) && u > GOAL - 5.0; if self.scrum.is_some() { continue; }
            // one who can hardly stand goes as soon as it is out of their own end
            if u > -BLUE && had != Some(1 - t) || safe { for i in 0..self.men.len() { let m = &self.men[i]; if m.team == t && m.role != 0 && !m.extra && !m.banned && m.legs < 0.24 && !m.leaving && (i != self.you || self.watch) && self.holder != Some(i) && self.to != Some(i) && m.free() && (at - m.p).len() > 5.0 && self.men.iter().filter(|o| o.team == t && o.leaving).count() < 3 { self.men[i].leaving = true; } } }
            if !safe { continue; }
            for back in [false, true] { let group = |m: &Skater| m.team == t && m.role != 0 && !m.extra && !m.banned && matches!(m.own, 1 | 2) == back; let tired = |m: &Skater| m.legs < 0.52 && m.shift > 900 || m.shift > 80 * 60; if !self.men.iter().any(|m| group(m) && tired(m)) || self.men.iter().filter(|m| m.team == t && (m.leaving || m.outside() && !m.banned)).count() > if back { 0 } else { 1 } { continue; }
                for i in 0..self.men.len() { let m = &self.men[i]; if group(m) && !m.leaving && (i != self.you || self.watch) && self.holder != Some(i) && self.to != Some(i) && m.free() && (at - m.p).len() > 8.0 && (tired(m) || !back && m.legs < 0.74 && m.shift > 900) && m.p.x * s < 17.0 && self.plans[t as usize].chase != Some(i) { self.men[i].leaving = true; if back { break; } } } } }
    }
    /// at a whistle there is time for all of them: whoever has less left than the man who waits for him
    pub(crate) fn rested(&mut self) {
        for t in 0..2u8 { for back in [false, true] { let l: Vec<usize> = (0..self.men.len()).filter(|k| { let m = &self.men[*k]; m.team == t && m.role != 0 && !m.extra && !m.banned && matches!(m.own, 1 | 2) == back }).collect(); if l.is_empty() { continue; } let worn = l.iter().map(|k| self.men[*k].legs).sum::<f32>() / l.len() as f32; let wait = l.iter().map(|k| { let m = &self.men[*k]; let (w, s) = self.bank[t as usize][1 - m.line as usize % 2][m.own as usize % 6]; (w + (self.tick - s.min(self.tick)) as f32 / (62.0 * 60.0)).min(1.0) }).sum::<f32>() / l.len() as f32; for k in l { if self.time.changes && worn < 0.78 && wait > worn + 0.08 || matches!(self.men[k].act, Act::Hurt { .. }) { self.men[k].relieve(); } } } }
    }
    /// over the boards one after the other
    pub(crate) fn may_climb(&self, i: usize) -> bool { let t = self.men[i].team; self.wits & LEGS == 0 || !self.men.iter().enumerate().any(|(k, o)| k != i && o.team == t && o.act == (Act::Vault { out: false }) && !o.banned) }
}
/// all ways of giving five men five places
fn fill(t: &[Vec<f32>], a: usize, used: u32, sum: f32, now: &mut [u8; 6], best: &mut (f32, [u8; 6])) { if sum >= best.0 + 50.0 { return; } if a == t.len() { if sum < best.0 { *best = (sum, *now); } return; } let mut any = false; for j in 0..t[a].len() { if used & 1 << j == 0 { any = true; now[a] = j as u8; fill(t, a + 1, used | 1 << j, sum + t[a][j], now, best); } } if !any { now[a] = 9; fill(t, a + 1, used, sum, now, best); } now[a] = 9; }
/// how dangerous it is to have the puck there: 1 right before the goal
pub fn threat(p: V2, s: f32) -> f32 { let d = v2(GOAL - p.x * s, p.y); if d.x < 0.3 { return 0.04; } let l = d.len(); (1.0 - (l - 2.0) / 17.0).clamp(0.0, 1.0).powi(2) * (1.0 - (d.y.abs().atan2(d.x) / 1.5).powi(2)).max(0.05) }
