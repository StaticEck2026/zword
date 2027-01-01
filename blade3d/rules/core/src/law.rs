//! The rules and the man who keeps them: offside, icing, fouls with the arm up until the other side loses the puck, two boxes,
//! goals that let a man out early, the penalty shot. The referee skates along, keeps out of the way, drops the puck and gives the signs.
use crate::{extra::*, game::*, math::*, rink::*};
pub const BLUE: f32 = 7.62;
pub const DOT: f32 = 6.706;
/// what he shows: the number of the sign
pub const OFFSIDE: u8 = 0; pub const ICING: u8 = 1; pub const WASH: u8 = 2; pub const GOAL_: u8 = 3; pub const ARM: u8 = 4;
pub const HOOKING: u8 = 5; pub const HOLDING: u8 = 6; pub const TRIPPING: u8 = 7; pub const SLASHING: u8 = 8; pub const CROSS: u8 = 9; pub const ELBOW: u8 = 10; pub const HIGH: u8 = 11; pub const BOARDING: u8 = 12; pub const CHARGING: u8 = 13; pub const INTERFERENCE: u8 = 14; pub const ROUGHING: u8 = 15; pub const PENALTY_SHOT: u8 = 16;
/// the whistle, one arm straight up: play is stopped
pub const STOP: u8 = 17;
pub const FIGHTING: u8 = 18;
/// a man in the box, for what, and how much longer
#[derive(Clone, Copy, Debug)]
pub struct Serve { pub who: usize, pub foul: u8, pub left: u32 }
/// one man against the goalkeeper
#[derive(Clone, Copy, Debug)]
pub struct Solo { pub who: usize, pub t: u16, gone: u16 }
impl Solo { pub fn of(who: usize) -> Solo { Solo { who, t: 0, gone: 0 } } }
#[derive(Clone, Debug, Default)]
pub struct Law {
    pub offside: bool, pub icing: bool, pub fouls: bool,
    /// a foul he has seen: who, what, for how long his arm has been up, on whom
    pub wait: Option<(usize, u8, u16, usize)>, pub serving: Vec<Serve>, pub solo: Option<Solo>,
    /// two who have it out; who has a bone to pick with whom, and is he about to; how often so far, who won them
    pub fights: bool, pub fight: Option<crate::fight::Fight>, pub grudge: Option<(usize, usize, u16)>, pub hot: bool, pub fought: u32, pub bouts: [u32; 2], shot_for: Option<usize>,
    /// what the last whistle was for, and whose fault
    pub call: Option<(u8, usize)>, pub(crate) dump: Option<(u32, u8)>, pub(crate) iced: bool, /// it came off one of the others behind the line
    pub(crate) felt: bool, was: f32, side: f32, /// this side was over the line too early but has not touched it: it may still get out (mind::RULES)
    pub late: Option<u8>,
    /// fouls of each side, goals with a man more
    pub count: [u32; 2], pub power: [u32; 2],
}
pub fn box_of(team: u8) -> f32 { if team == 0 { 5.0 } else { -5.0 } }
/// the nearest place for a face-off
pub fn dot(p: V2) -> V2 { let y = if p.y < 0.0 { -DOT } else { DOT }; let x = p.x.abs(); if x < 3.2 && p.y.abs() < 5.0 { v2(0.0, 0.0) } else if x < 13.0 { v2(6.1 * p.x.signum(), y) } else { v2((GOAL - 6.096) * p.x.signum(), y) } }
impl Game {
    pub fn laws(&mut self, offside: bool, icing: bool, fouls: bool) { self.law.offside = offside; self.law.icing = icing; self.law.fouls = fouls; }
    /// how long a foul costs: two minutes of a real match, less when the periods are short
    pub fn minor(&self) -> u32 { if self.time.len == 0 { 3600 } else { (along(&[(2.0, 30.0), (5.0, 60.0), (10.0, 90.0), (20.0, 120.0)], self.time.len as f32 / 3600.0) * 60.0) as u32 } }
    /// skaters on the ice
    pub fn on_ice(&self, team: u8) -> usize { self.men.iter().filter(|m| m.team == team && m.role != 0 && !m.banned && !m.extra).count() }
    pub fn short(&self, team: u8) -> bool { self.on_ice(team) < self.on_ice(1 - team) }
    /// who plays where while somebody is missing: a centre and two at the back first
    pub(crate) fn places(&mut self, team: u8) {
        let first = [4u8, 2, 1, 3, 5]; let own: Vec<u8> = first.iter().copied().filter(|r| self.men.iter().any(|m| m.team == team && m.own == *r)).collect(); let want = &own[..self.on_ice(team).min(own.len())];
        for m in self.men.iter_mut().filter(|m| m.team == team && m.own != 0 && !m.extra) { m.role = if m.banned || !want.contains(&m.own) { 9 } else { m.own }; }
        for r in want { if !self.men.iter().any(|m| m.team == team && m.role == *r) && let Some(m) = self.men.iter_mut().find(|m| m.team == team && m.role == 9 && !m.banned) { m.role = *r; } }
    }
    // ---------------------------------------------------------------- fouls
    /// he did it; does the referee see it? so often
    pub(crate) fn foul(&mut self, by: usize, on: usize, what: u8, often: f32) {
        if !self.law.fouls || !self.full || self.pause > 0 || self.draw > 0 || self.law.wait.is_some() || self.law.solo.is_some() || self.men[by].role == 0 || self.men[by].banned { return; } let team = self.men[by].team;
        if self.dice.next() >= often * self.men[by].card.rough || self.law.serving.iter().filter(|s| self.men[s.who].team == team).count() >= 2 || self.on_ice(team) < 2 { return; }
        self.law.wait = Some((by, what, 0, on)); self.law.shot_for = None; let s = -self.men[by].attack(); let o = &self.men[on];
        // through on his own and brought down from behind
        if matches!(what, HOOKING | HOLDING | TRIPPING | SLASHING) && self.last == on && o.p.x * s > 3.0 && !self.men.iter().enumerate().any(|(k, m)| k != by && m.team == team && m.role != 0 && !m.banned && m.p.x * s > o.p.x * s - 0.5) { self.law.shot_for = Some(on); }
        self.official.go(Act::Sign(ARM)); self.say(Tell::Arm, what as f32, by);
    }
    /// after a check: was it a fair one?
    pub(crate) fn fair(&mut self, by: usize, on: usize, hard: f32, had: bool) {
        let r = self.dice.next(); let (what, often) = if !had { (INTERFERENCE, 0.10) } else if self.men[on].act == Act::Boards && hard > 7.5 { (BOARDING, 0.22) } else if hard > 14.0 && self.men[by].act != Act::Hip { (CHARGING, 0.07) } else { match self.men[by].act { Act::Hit(0) => if r < 0.6 { (CROSS, 0.13) } else { (HIGH, 0.13) }, Act::Hit(1) => (ROUGHING, 0.08), Act::Hit(_) => (ELBOW, 0.08), _ => return } }; self.foul(by, on, what, often);
    }
    /// the stick between his feet
    pub(crate) fn trip(&mut self, by: usize, on: usize) { if !self.law.fouls || self.dice.next() > 0.14 { return; } if self.holder == Some(on) { self.loose(on, v2(0.0, 0.0)); } let m = &mut self.men[on]; m.blow = v2(0.0, 0.0); m.low = true; m.slid = false; m.go(Act::Down { back: false }); m.push = 0.0; self.say(Tell::Fall, 5.0, on); self.last = on; self.temper(by, on, 6.0); self.foul(by, on, TRIPPING, 1.0); }
    pub(crate) fn whistle(&mut self, sign: u8, who: usize, spot: V2, wait: u16) { self.law.call = Some((sign, who)); self.law.dump = None; self.law.iced = false; let at = self.puck.flat(); self.official.go(Act::Sign(sign)); self.official.v = self.official.v * 0.4; if sign == OFFSIDE { self.official.face = if self.official.p.y < 0.0 { 1.57 } else { -1.57 }; } let _ = at; self.again(spot, wait); }
    /// after every tick of play
    pub(crate) fn judge(&mut self) {
        let at = self.puck.flat(); let was = self.law.was; self.law.was = at.x; if self.pause > 0 || !self.full { self.law.late = None; return; }
        if self.law.solo.is_some() { self.alone(); return; }
        // the time in the box runs with the clock
        let mut free = None; for s in self.law.serving.iter_mut() { if self.men[s.who].act == Act::Boxed || self.men[s.who].banned { s.left = s.left.saturating_sub(1); if s.left == 0 { free = Some(s.who); } } }
        if let Some(i) = free { self.law.serving.retain(|s| s.who != i); let m = &mut self.men[i]; m.banned = false; m.from = m.p; m.spot = v2(m.p.x, WIDE - 0.95); m.go(Act::Vault { out: true }); m.shift = 0; m.breath = 1.0; let t = m.team; self.places(t); self.say(Tell::Back, 1.0, i); }
        let by = self.holder.unwrap_or(self.last); let team = self.men[by].team;
        // ---- a foul: he waits until the guilty side has the puck
        if let Some((who, what, t, on)) = self.law.wait { self.law.wait = Some((who, what, t + 1, on)); let guilty = self.men[who].team; let theirs = self.holder.is_some_and(|h| self.men[h].team == guilty);
            if t > 14 && (theirs || t > 60 * 14) {
                self.punish(who, what, None); return;
            }
        }
        // ---- offside: one of them was over the line before the puck
        let rules = self.has(crate::mind::RULES); if let Some(t) = self.law.late { let s = self.way(t); let over = |m: &Skater| m.team == t && m.role != 0 && !m.outside() && !m.banned && m.p.x * s > BLUE - 0.2; let touched = self.holder.is_some_and(|h| self.men[h].team == t && self.men[h].role != 0) || self.scrum.is_some_and(|_| at.x * s > BLUE);
            if at.x * s < BLUE || !self.men.iter().any(over) { self.law.late = None; self.wash(); } else if touched { let k = self.men.iter().position(over).unwrap_or(by); self.law.late = None; self.say(Tell::Offside, 1.0, k); self.whistle(OFFSIDE, k, v2(6.1 * s, if at.y < 0.0 { -DOT } else { DOT }), 130); return; } }
        if self.law.offside { for s in [-1.0f32, 1.0] { if at.x * s > BLUE && was * s <= BLUE && (at.x - was).abs() < 3.0 && self.men[by].attack() == s && self.men[by].role != 0 {
            let early = self.men.iter().enumerate().position(|(k, m)| m.team == team && m.role != 0 && self.holder != Some(k) && !m.outside() && !m.banned && m.p.x * s > BLUE + if m.v.x * s < -2.0 { 2.0 } else { 0.7 }); if let Some(k) = early { if rules && self.holder.is_none() { if self.law.late.is_none() { self.law.late = Some(team); if self.law.wait.is_none() { self.official.go(Act::Sign(ARM)); } } continue; } self.say(Tell::Offside, 1.0, k); self.whistle(OFFSIDE, k, v2(6.1 * s, if at.y < 0.0 { -DOT } else { DOT }), 130); return; } } } }
        // ---- icing: from the own half over the far goal line, and one of the others is first there
        if self.law.icing && let Some((shot, t)) = self.law.dump {
            let s = self.way(t); let felt = std::mem::take(&mut self.law.felt); let touched = self.shot != shot || self.holder.is_some();
            if touched { self.law.dump = None; if self.law.iced { self.law.iced = false; let good = felt || self.holder.is_some_and(|h| self.men[h].team != t && self.men[h].role != 0); if good { let who = self.men.iter().position(|m| m.team == t && m.role == 4).unwrap_or(0); self.say(Tell::Icing, 1.0, who); self.whistle(ICING, who, v2(-s * (GOAL - 6.096), if at.y < 0.0 { -DOT } else { DOT }), 130); return; } self.wash(); } }
            else if rules && self.law.iced { // not who touches it but who is first at the dots: nobody has to race into the boards
                let near = |mine: bool| self.men.iter().filter(|m| (m.team == t) == mine && m.role != 0 && m.standing()).map(|m| (at - m.p).len() - m.v.len() * 0.25).fold(99.0, f32::min); let first = self.men.iter().any(|m| m.role != 0 && m.standing() && m.p.x * s > GOAL - 6.3); if first { self.law.dump = None; self.law.iced = false; if near(false) < near(true) + 0.3 { let who = self.men.iter().position(|m| m.team == t && m.role == 4).unwrap_or(0); self.say(Tell::Icing, 1.0, who); self.whistle(ICING, who, v2(-s * (GOAL - 6.096), if at.y < 0.0 { -DOT } else { DOT }), 130); return; } self.wash(); } }
            else if !self.law.iced && at.x * s > GOAL && self.puck.netted == 0 { if self.short(t) { self.law.dump = None; } else { self.law.iced = true; self.official.go(Act::Sign(ARM)); } }
        }
    }
    pub(crate) fn punish(&mut self, who: usize, what: u8, spot: Option<V2>) {
        let guilty = self.men[who].team; self.law.wait = None; self.law.count[guilty as usize] += 1;
        if let Some(k) = self.law.shot_for.take() { self.law.solo = Some(Solo { who: k, t: 0, gone: 0 }); self.say(Tell::Penalty, PENALTY_SHOT as f32, who); self.whistle(PENALTY_SHOT, who, v2(0.0, 0.0), 230); return; }
        let mut d = spot.unwrap_or(dot(self.puck.flat())); let s = self.way(guilty); if d.x * s > 0.5 { d = v2(6.1 * s, if d.y < 0.0 { -DOT } else { DOT }); } let left = self.minor(); if self.holder == Some(who) { self.loose(who, v2(0.0, 0.0)); }
        self.men[who].banned = true; self.men[who].leaving = false; self.law.serving.push(Serve { who, foul: what, left }); self.places(guilty); if self.you == who { self.anybody(); }
        self.say(Tell::Penalty, what as f32, who); self.whistle(what, who, d, 230);
    }
    pub fn lone(&mut self, who: usize) { self.law.shot_for = Some(who); }
    fn wash(&mut self) { if self.law.wait.is_none() { self.official.go(Act::Sign(WASH)); self.say(Tell::Wash, 1.0, self.last); } }
    /// for tests
    pub fn law_sent(&mut self, i: usize) { self.sent(i); }
    /// the puck leaves a stick (or a body)
    pub(crate) fn sent(&mut self, i: usize) { let m = &self.men[i]; if self.law.iced && self.law.wait.is_none() { self.law.iced = false; } self.law.dump = if self.puck.p.x * m.attack() < -0.2 && self.full { Some((self.shot, m.team)) } else { None }; }
    /// you steer the nearest who is left
    pub(crate) fn anybody(&mut self) { let p = self.puck.flat(); let mut near = f32::MAX; let mut best = self.you; for (k, m) in self.men.iter().enumerate() { if m.team == 0 && m.role != 0 && !m.banned && m.standing() && m.kit & 1 == 0 { let d = (m.p - p).len(); if d < near { near = d; best = k; } } } self.you = best; }
    /// a goal with a man more lets one out again
    pub(crate) fn let_out(&mut self, t: usize) -> bool {
        self.law.wait = None; self.law.dump = None; self.law.iced = false; let other = 1 - t as u8; self.official.go(Act::Sign(GOAL_)); if !self.short(other) { return false; } self.law.power[t] += 1;
        if let Some(s) = self.law.serving.iter().filter(|s| self.men[s.who].team == other && s.foul != FIGHTING).min_by_key(|s| s.left).copied() { self.law.serving.retain(|q| q.who != s.who); self.men[s.who].banned = false; self.places(other); } true
    }
    /// everybody back: the match or a period is over
    pub(crate) fn all_out(&mut self) { self.law.wait = None; self.law.solo = None; self.law.fight = None; self.law.grudge = None; self.law.hot = false; self.law.dump = None; self.law.iced = false; self.law.call = None; if self.time.stage != Stage::Break { self.law.serving.clear(); for m in self.men.iter_mut() { if m.banned || m.act == Act::Boxed { m.banned = false; m.go(Act::Free); let (d, inw) = wall(m.p); if d < 0.6 { m.p += inw * (0.6 - d); } } } for t in 0..2 { self.places(t); } } }
    // ---------------------------------------------------------------- the box
    /// on his way there while the clock stands
    pub(crate) fn sent_off(&mut self, i: usize) -> V2 {
        let m = &self.men[i]; let to = v2(box_of(m.team) + (m.p.x - box_of(m.team)).clamp(-0.6, 0.6), WIDE - 0.6); let d = to - m.p;
        if d.len() < 0.8 && m.free() { let m = &mut self.men[i]; m.from = m.p; m.spot = v2(m.p.x, WIDE + 1.12); m.v = v2(0.0, 0.0); m.go(Act::Vault { out: false }); v2(0.0, 0.0) } else { d.unit() * (d.len() / 3.0).clamp(0.45, 1.0) }
    }
    pub(crate) fn seat(&mut self, i: usize) { let n = self.law.serving.iter().take_while(|s| s.who != i).filter(|s| self.men[s.who].team == self.men[i].team).count(); let puck = self.puck.flat(); let m = &mut self.men[i]; m.p = v2(box_of(m.team) + if n == 0 { 0.5 } else { -0.7 }, WIDE + 1.12); m.was = (m.p, -1.571); m.face = -1.571; m.v = v2(0.0, 0.0); m.breath = 0.0; m.push = 0.0; m.turning = -wrap((puck - m.p).angle() - m.face).clamp(-0.9, 0.9); }
    // ---------------------------------------------------------------- the penalty shot
    pub(crate) fn line_up_alone(&mut self) {
        let who = self.law.solo.unwrap().who; let s = self.men[who].attack(); let mut n = [0.0f32; 2];
        for (i, m) in self.men.iter_mut().enumerate() { if m.banned || m.role == 0 { continue; } if i == who { m.p = v2(-1.4 * s, 0.0); } else { let (a, b) = bench(m.team); let t = m.team as usize; m.p = v2(a + 1.2 + n[t] * (b - a - 2.4) / 3.0, -(WIDE - 1.0)); n[t] += 1.0; m.face = 1.571; m.drive = m.face; } m.was = (m.p, m.face); m.go(Act::Free); }
        self.draw = 0; self.holder = Some(who); let p = self.on_stick(who); self.puck.p = v3(p.x, 0.0, p.y); self.puck_was = self.puck.p; self.last = who; if self.men[who].team == 0 { self.you = who; }
    }
    fn alone(&mut self) {
        let mut q = self.law.solo.unwrap(); q.t += 1; let s = self.men[q.who].attack(); let at = self.puck.flat(); if self.holder != Some(q.who) { q.gone += 1; } self.law.solo = Some(q);
        for (i, m) in self.men.iter_mut().enumerate() { if i != q.who && m.role != 0 { m.rest = 60; } }
        let over = q.gone > 6 && (self.puck.v.x * s < 1.0 || at.x * s > GOAL + 0.3 && self.puck.netted == 0 || self.holder.is_some()) || q.t > 60 * 20; if over && self.puck.netted == 0 && self.time.duel.is_some() { self.wash(); self.again(v2(0.0, 0.0), 110); self.duel_shot(false); return; } if over && self.puck.netted == 0 { let y = if at.y < 0.0 { -DOT } else { DOT }; self.wash(); self.again(v2(s * (GOAL - 6.096), y), 110); }
    }
    // ---------------------------------------------------------------- the referee
    /// where he would like to be: some way from the puck, on the other side of it
    pub(crate) fn referee(&mut self) {
        if !self.full { return; } let puck = self.puck.flat(); let mut o = std::mem::replace(&mut self.official, Skater::new(2, v2(0.0, 0.0), 0.0, REFEREE)); o.was = (o.p, o.face); o.before = 0; o.pad = Pad::default(); if self.law.side == 0.0 { self.law.side = 1.0; }
        if self.draw > 0 { let y = if self.spot.y > 0.0 { 1.0 } else { -1.0 }; let to = self.spot + v2(0.0, 0.86 * y); o.face = if y > 0.0 { -1.571 } else { 1.571 }; o.drive = o.face; if o.act != Act::Give || (o.p - to).len() > 0.3 { o.p = to; o.was = (o.p, o.face); o.v = v2(0.0, 0.0); o.go(Act::Give); } o.wind = if self.draw > self.drop { self.draw - self.drop } else { 0 }; o.t = o.t.saturating_add(1); self.official = o; return; }
        if o.act == Act::Give { o.go(Act::Free); self.law.side = if o.p.y > 0.0 { 1.0 } else { -1.0 }; }
        if puck.y * self.law.side > 3.5 { self.law.side = -self.law.side; } let far = if self.law.solo.is_some() { v2(puck.x - 5.0 * puck.x.signum(), 6.0) } else { v2((puck.x * 0.86).clamp(-GOAL + 3.0, GOAL - 3.0), self.law.side * 7.6) };
        let sign = matches!(o.act, Act::Sign(_)); let stay = sign && !matches!(o.act, Act::Sign(ARM | WASH)); let mut to = far - o.p; if stay || self.pause > 0 { to = v2(0.0, 0.0); }
        // a goal is off its pegs: first that
        if self.pause > 0 && !(stay && o.t < 50) && let Some(k) = self.astray() {
            if sign { o.go(Act::Free); } let (at, has) = self.put_back(k, &o); let to = at - o.p; let l = to.len(); let s = if k == 1 { 1.0 } else { -1.0 }; let mid = crate::cage::Cage::mid(s) + self.cage[k].p; let look = (mid - o.p).angle(); self.hands_on = has; o.kind = if has { if self.pulls { 66 } else { 65 } } else { 0 };
            if has { o.v = self.cage[k].v; o.p = at; o.face = wrap(o.face + wrap(look - o.face).clamp(-0.09, 0.09)); o.drive = o.face; o.t = o.t.saturating_add(1); self.official = o; return; }
            if l > 3.2 { o.pad.stick = to * ((l / 5.0 + 0.45).min(1.0) / l); } else { let want = to * ((l * 2.6).min(4.4) / l.max(0.01)); o.v = o.v + (want - o.v) * 0.14; if l > 1.2 { let a = o.v.angle(); o.face = wrap(o.face + wrap(a - o.face).clamp(-0.09, 0.09)); o.drive = o.face; } if l < 1.2 { o.p += to * 0.04; o.face = wrap(o.face + wrap(look - o.face).clamp(-0.09, 0.09)); o.drive = o.face; } }
            let n = self.told.len(); self.men.push(o); let k = self.men.len() - 1; self.skate(k); let o = self.men.pop().unwrap(); self.told.truncate(n); self.official = o; return;
        } if self.hands_on { self.hands_on = false; o.kind = 0; }
        // to the dot, on the way he picks up the puck
        if self.coming() && !(stay && o.t < 62) {
            if stay { o.go(Act::Free); } let there = self.dot_side(); let d = (puck - o.p).len(); let fetch = !self.carry && d < 9.0 && self.walk < 60 && puck.x.abs() < GOAL - 1.0 && self.puck.p.y < 0.3; to = if fetch { puck - o.p } else { there - o.p }; let l = to.len();
            if !self.carry && (d < 1.0 || l < 0.5) { self.carry = true; self.holder = None; }
            o.pad = Pad::default(); if l > 0.7 && o.v.len() * 0.55 < l { o.pad.stick = to * ((l / 5.0 + 0.45).min(1.0) / l); } if !fetch && l < 3.0 { o.pad.stick = v2(0.0, 0.0); let want = to * ((l * 2.4).min(6.5) / l.max(0.01)); o.v = o.v + (want - o.v) * 0.12; } if !fetch && l < 1.0 { o.p += to * 0.05; let a = if self.spot.y > 0.0 { -1.571 } else { 1.571 }; o.face = wrap(o.face + wrap(a - o.face).clamp(-0.09, 0.09)); o.drive = o.face; }
            let n = self.told.len(); self.men.push(o); let k = self.men.len() - 1; self.skate(k); let mut o = self.men.pop().unwrap(); self.told.truncate(n);
            if self.carry { let h = o.p + V2::turned(o.face) * 0.42; self.puck.v = v3(0.0, 0.0, 0.0); self.puck.p = v3(h.x, 1.05, h.y); self.puck.netted = 0; } if o.t > 4000 { o.t = 0; } self.official = o; return;
        }
        for m in self.men.iter().filter(|m| !m.outside() && !m.banned) { let d = o.p - m.p; let l = d.len(); if l < 2.2 && l > 0.01 { to += d * ((2.2 - l) * 1.6 / l); } if l < 0.95 && l > 0.01 { o.p += d * ((0.95 - l) * 0.5 / l); } }
        // nobody celebrates into the referee's arms
        let away = self.party.filter(|q| q.t > 5).map(|q| o.p - self.men[q.by].p).filter(|d| d.len() < 4.2).map(|d| { let u = d.unit(); let mut a = u.left(); if a.dot(o.p) > 0.0 { a = a * -1.0; } u + a * 0.5 }); if let Some(d) = away { to = d * 3.5; }
        { let d = o.p - puck; let l = d.len(); if l < 2.6 && l > 0.01 && self.pause == 0 { to += d * ((2.6 - l) * 1.5 / l); } } let l = to.len(); if l > if o.v.len() > 1.0 { 0.7 } else { 2.2 } { o.pad.stick = to * ((l / 4.0).clamp(0.35, 0.9) / l); }
        let act = o.act; let t = o.t; if sign { o.act = Act::Free; } let n = self.told.len(); self.men.push(o); let k = self.men.len() - 1; self.skate(k); let mut o = self.men.pop().unwrap(); self.told.truncate(n);
        if sign { o.act = act; o.t = t.saturating_add(1); let over = match act { Act::Sign(ARM) => self.law.wait.is_none() && !self.law.iced && self.law.late.is_none(), Act::Sign(WASH) => o.t > 75, _ => self.pause == 0 }; if over { o.go(Act::Free); } }
        if (stay || self.pause > 0) && away.is_none() { o.v = o.v * 0.93; } let turn = if let Act::Sign(GOAL_) = act { Some((v2(GOAL * puck.x.signum(), 0.0) - o.p).angle()) } else if stay { None } else if o.v.len() < 1.6 { Some((puck - o.p).angle()) } else { None }; if let Some(a) = turn { o.face = wrap(o.face + wrap(a - o.face).clamp(-0.07, 0.07)); o.drive = o.face; } self.official = o;
    }
}
pub const REFEREE: Card = Card { speed: 0.45, agile: 0.55, aim: 0.0, hands: 0.0, weight: 80.0, ..Card::PLAIN };
