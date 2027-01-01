//! After a goal: what the scorer does and how the others join him. All of it is seen in real hockey; the showy ones stay rare.
use crate::{extra::bench, game::*, math::*, rink::*};
use std::f32::consts::PI;
/// both arms up, each for himself
pub const PLAIN: u8 = 0; /// on one knee, the fist; all of them at the glass; along the bench, glove on glove; into the glass
pub const KNEE: u8 = 1; pub const HUG: u8 = 2; pub const BENCH: u8 = 3; pub const GLASS: u8 = 4; /// the showy ones: riding the stick, back into its sheath, bow and arrow
pub const RIDE: u8 = 5; pub const SHEATH: u8 = 6; pub const BOW: u8 = 7; /// louder!; to the man who gave it to him; flat out down the ice, only for the last goal of an overtime
pub const EAR: u8 = 8; pub const POINT: u8 = 9; pub const BELLY: u8 = 10;
/// everybody his own (`Game::cheers`): the stick raised to the stands; one knee up, the fist drawn down; the arm like a windmill
pub const SALUTE: u8 = 11; pub const PUMP: u8 = 12; pub const MILL: u8 = 13;
/// whose is which: by team, line and place (both defenders, left wing, centre, right wing)
const OWN: [[[u8; 5]; 2]; 2] = [[[SALUTE, POINT, PUMP, KNEE, MILL], [HUG, GLASS, EAR, RIDE, BENCH]], [[PUMP, SALUTE, GLASS, MILL, KNEE], [POINT, HUG, SHEATH, PUMP, BOW]]];
pub fn own(team: u8, place: u8, line: u8) -> u8 { OWN[team as usize & 1][line as usize & 1][(place.clamp(1, 5) - 1) as usize] }
pub const NAMES: [&str; 14] = ["BOTH ARMS UP", "ON ONE KNEE", "HUG AT THE GLASS", "GLOVES ALONG THE BENCH", "INTO THE GLASS", "ONE ARM UP, GLIDING", "WHO, ME?", "ON ONE KNEE, FIST", "ASKING THE CROWD", "POINT TO THE PASSER", "BELLY SLIDE", "SALUTE TO THE STANDS", "FIST PUMP", "ARMS UP, TURNING"];
/// how long the clock stands for each
const LONG: [u16; 14] = [250, 280, 300, 400, 290, 310, 270, 280, 320, 300, 330, 300, 280, 285];
// what one man does (`kind` of Act::Joy): 0 both arms, 1 one arm, 2 waves his stick, then these
pub const K_KNEE: u8 = 3; pub const K_HUG: u8 = 4; pub const K_BUMP: u8 = 5; pub const K_LEAP: u8 = 6; pub const K_RIDE: u8 = 7; pub const K_SHEATH: u8 = 8; pub const K_BOW: u8 = 9; pub const K_EAR: u8 = 10; pub const K_POINT: u8 = 11; pub const K_BELLY: u8 = 12; pub const K_SALUTE: u8 = 13; pub const K_PUMP: u8 = 14; pub const K_MILL: u8 = 15;
pub fn lasts(kind: u8) -> u16 { match kind { K_KNEE => 150, K_HUG => 170, K_BUMP => 150, K_LEAP => 44, K_RIDE => 170, K_SHEATH => 130, K_BOW => 130, K_EAR => 170, K_POINT => 70, K_BELLY => 170, K_SALUTE => 160, K_PUMP => 120, K_MILL => 130, _ => 170 } }
/// arms round each other
pub fn close(m: &Skater) -> bool { m.act == Act::Joy && m.kind == K_HUG }
#[derive(Clone, Copy, Debug)]
pub struct Party { pub what: u8, pub by: usize, pub help: Option<usize>, pub t: u16, pub at: V2, pub team: u8, /// so big that they come flying in
    pub big: bool }
impl Game {
    /// which one it is this time
    pub(crate) fn celebrate(&mut self, t: usize) {
        let Some(g) = self.time.goals.last().copied() else { return; }; let find = |q: (u8, u8)| self.men.iter().position(|m| m.team as usize == t && m.own == q.0 && m.line == q.1 && m.role != 0 && m.standing() && !m.banned); let Some(by) = find(g.by) else { return; }; let help = g.help[0].and_then(find).filter(|k| *k != by);
        let three = self.time.goals.iter().filter(|q| q.team as usize == t && q.by == g.by).count(); let last = self.time.len > 0 && self.time.period == 3 && self.time.clock < 7200 && (0..2).contains(&(self.score[t] as i32 - self.score[1 - t] as i32)); let big = three == 3 || last;
        let s = self.way(t as u8); let b = bench(t as u8); let near = s * (b.0 + b.1) > 0.0; let (a, r) = (self.dice.next(), self.dice.next());
        let what = if self.time.sudden { BELLY } else if a < if big { 0.70 } else { 0.05 } { [RIDE, SHEATH, BOW][(r * 3.0) as usize % 3] } else {
            // the everyday ones first
            let w = [(PLAIN, 0.16), (HUG, 0.27), (BENCH, if near { 0.22 } else { 0.0 }), (POINT, if help.is_some() { 0.24 } else { 0.0 }), (KNEE, 0.11), (GLASS, 0.09), (EAR, 0.08)]; let mut x = r * w.iter().map(|q| q.1).sum::<f32>(); w.iter().find(|q| { x -= q.1; x < 0.0 }).map_or(HUG, |q| q.0) };
        let what = if self.cheers && what != BELLY && three != 3 && self.dice.next() < 0.75 { let m = &self.men[by]; match own(m.team, m.own, m.line) { BENCH if !near => HUG, k => k } } else { what };
        self.revel_as(what, by, help); if self.cheers && (big || self.time.sudden) && let Some(q) = self.party.as_mut() { q.big = true; }
    }
    /// back from the pictures: they are at their bench already, one behind the other, a glove for everybody
    pub fn taps(&mut self) {
        self.party = None; let Some(q) = self.time.goals.last().copied() else { return; }; let t = q.team; let fit = |m: &Skater| m.team == t && m.role != 0 && !m.outside() && !m.banned && m.act != Act::Boxed; let Some(by) = self.men.iter().position(|m| fit(m) && (m.own, m.line) == q.by).or_else(|| self.men.iter().position(fit)) else { return; }; let s = self.way(t); let (a, b) = bench(t); let from = if s > 0.0 { b + 1.2 } else { a - 1.2 }; let face = if s > 0.0 { PI } else { 0.0 }; let mut n = 0;
        let l: Vec<usize> = std::iter::once(by).chain((0..self.men.len()).filter(|k| *k != by && self.men[*k].team == t && self.men[*k].role != 0 && !self.men[*k].outside() && !self.men[*k].banned && self.men[*k].act != Act::Boxed)).collect();
        for k in l { let m = &mut self.men[k]; if !m.standing() { m.go(Act::Free); } m.p = v2(from + s * 1.75 * n as f32, -(WIDE - 0.95) + 0.10 * n as f32); m.v = v2(-s * 4.4, 0.0); m.face = face; m.drive = face; m.turning = 0.0; m.was = (m.p, m.face); m.wind = 0; m.hand = false; m.wobble = false; m.kind = 0; m.pad = Pad::default(); m.go(Act::Joy); m.t = 20; n += 1; }
        // the others wait in their own half
        let w = self.way(1 - t); n = 0; for m in self.men.iter_mut().filter(|m| m.team != t && m.role != 0 && !m.outside() && !m.banned && m.act != Act::Boxed) { if !m.standing() { m.go(Act::Free); } m.p = v2(-w * (3.0 + 1.4 * n as f32), 3.0 - 1.1 * n as f32); m.v = v2(0.0, 0.0); m.face = V2::angle(v2(w, 0.3)); m.drive = m.face; m.turning = 0.0; m.was = (m.p, m.face); m.wind = 0; n += 1; }
        self.party = Some(Party { what: BENCH, by, help: None, t: 0, at: self.men[by].p, team: t, big: false }); self.pause = 49 + 235;
    }
    /// a goal for this team, for the tests
    pub fn goal_now(&mut self, t: usize) { let s = self.way(t as u8); self.goal(if s > 0.0 { 1 } else { -1 }); }
    /// this one, by him
    pub fn revel_as(&mut self, what: u8, by: usize, help: Option<usize>) {
        let m = &self.men[by]; let s = m.attack(); let e = if m.p.y.abs() < 0.3 { if self.dice.next() < 0.5 { 1.0 } else { -1.0 } } else { m.p.y.signum() }; let what = if what == POINT && help.is_none() { HUG } else { what };
        let at = match what { HUG => v2(s * (GOAL - 6.5), e * (WIDE - 0.74)), GLASS => v2(s * (GOAL - 7.5), e * (WIDE - 0.5)), EAR => v2(s * (GOAL - 5.0), e * (WIDE - 2.3)), KNEE | SHEATH | BOW => v2(s * (GOAL - 11.0), e * 5.5), RIDE => v2(s * (GOAL - 9.0), e * 3.5), PUMP | MILL => v2(s * (GOAL - 13.0), e * 4.5), SALUTE => v2(s * (GOAL - 12.0), e * (WIDE - 3.4)), BELLY => v2(s * 6.0, e * 2.0), _ => m.p };
        self.party = Some(Party { what, by, help, t: 0, at, team: m.team, big: false }); self.pause = LONG[what as usize]; let m = &mut self.men[by]; m.kind = if what == PLAIN { m.kind } else { 0 }; m.wind = 0; m.hand = false; m.go(Act::Joy); for m in self.men.iter_mut() { m.wind = 0; }
    }
    /// on his way there with his arms up; how far it still is
    fn head(&mut self, i: usize, to: V2, fast: f32) -> f32 {
        let me = &self.men[i]; let clear = self.men.iter().enumerate().filter(|(k, o)| *k != i && o.team == me.team && !o.standing() && !o.outside()).map(|q| q.1.p).min_by(|a, b| (*a - me.p).len().total_cmp(&(*b - me.p).len()));
        let m = &mut self.men[i]; if m.act != Act::Joy { if !m.free() && m.act != Act::Shot && m.act != Act::Tuck { return 99.0; } m.go(Act::Joy); m.kind = (i % 3) as u8; } if m.kind > 2 { m.kind = 0; m.t = 14; } if m.kind == 1 { m.kind = 0; }
        let mut d = to - m.p; let l = d.len(); let c = v2((GOAL + 0.42) * m.p.x.signum(), 0.0); if l > 1.0 { let u = d * (1.0 / l); let t = (c - m.p).dot(u); if t > 0.0 && t < l { let off = m.p + u * t - c; if off.len() < 1.7 { d = c + (if off.len() > 0.05 { off.unit() } else { u.left() }) * 2.5 - m.p; } } }
        // whoever lies on the ice or kneels there: past him
        if l > 0.9 && let Some(q) = clear { let o = q - m.p; if o.len() < 1.9 && o.dot(d) > 0.0 { let l = o.left() * -(o.left().dot(d)).signum(); d = (d.unit() * 0.6 - l.unit() * 1.0).unit() * d.len(); } }
        if l > 2.4 { m.pad.stick = d.unit(); if m.v.len() > fast { m.v = m.v * 0.96; } } else { m.pad.stick = v2(0.0, 0.0); let want = d * ((l * 2.6).min(fast) / l.max(0.01)); m.v = m.v + (want - m.v) * 0.13; if l > 0.7 { let a = wrap(d.angle() - m.face); m.face = wrap(m.face + a.clamp(-0.10, 0.10)); m.drive = m.face; } } l
    }
    fn look(&mut self, i: usize, at: V2, quick: f32) { let m = &mut self.men[i]; let a = wrap((at - m.p).angle() - m.face); m.face = wrap(m.face + a.clamp(-quick, quick)); m.drive = m.face; }
    fn coast(&mut self, i: usize, k: f32) { let m = &mut self.men[i]; m.pad.stick = v2(0.0, 0.0); m.v = m.v * k; }
    /// round him, arms over shoulders; `open`: which way there is room, none if from all sides
    fn gather(&mut self, by: usize, open: Option<V2>, skip: Option<usize>) {
        let c = self.men[by].p; let team = self.men[by].team; let mut l: Vec<usize> = (0..self.men.len()).filter(|k| { let m = &self.men[*k]; *k != by && Some(*k) != skip && m.team == team && m.role != 0 && m.standing() && !m.banned }).collect(); let base = open.map_or(self.men[by].face, |o| o.angle());
        // each to the place that lies on his way
        let n = l.len() + skip.is_some() as usize; let wide = if open.is_some() { 2.7 } else { 4.6 }; let mut place: Vec<f32> = (0..n).map(|k| base + if n < 2 { 0.0 } else { wide * (k as f32 / (n - 1) as f32 - 0.5) }).collect(); if let Some(q) = skip { let a = (self.men[q].p - c).angle(); let k = (0..n).min_by(|x, y| wrap(place[*x] - a).abs().total_cmp(&wrap(place[*y] - a).abs())).unwrap(); place.remove(k); }
        l.sort_by(|x, y| wrap((self.men[*x].p - c).angle() - base).total_cmp(&wrap((self.men[*y].p - c).angle() - base)));
        let big = self.party.is_some_and(|q| q.big); let mut flying = self.men.iter().filter(|m| m.act == Act::Joy && m.kind == K_LEAP && m.team == team).count();
        for (k, a) in l.into_iter().zip(place) { if big && k != by { let m = &mut self.men[k]; let d = c - m.p; if m.act == Act::Joy && m.kind == K_LEAP && m.t < 30 { m.v = m.v.mix(d.unit() * 2.0, 0.05); continue; } if flying < 1 && m.act == Act::Joy && m.kind == 0 && (1.3..2.1).contains(&d.len()) && m.v.dot(d.unit()) > 2.6 { flying += 1; m.kind = K_LEAP; m.go(Act::Joy); self.say(Tell::Push, 2.0, k); continue; } } let to = c + V2::turned(a) * 0.80; let gap = (to - self.men[k].p).len(); if close(&self.men[k]) && gap < 0.8 { let v = (to - self.men[k].p) * 3.0; self.men[k].v = self.men[k].v.mix(v, 0.15); self.coast(k, 1.0); self.look(k, c, 0.12); if self.men[k].t > 120 { self.men[k].t = 60; } } else if { let lead = self.men[by].v * 0.36; self.head(k, to + lead, 9.0) < 9.0 && gap < 0.66 } { let m = &mut self.men[k]; if m.act == Act::Joy { m.kind = K_HUG; m.t = 0; } } }
    }
    /// they come along behind him, not too close yet
    fn trail(&mut self, by: usize, skip: Option<usize>) {
        let c = self.men[by].p + self.men[by].v * 0.3; let team = self.men[by].team; let mut n = 0;
        for k in 0..self.men.len() { let m = &self.men[k]; if k == by || Some(k) == skip || m.team != team || m.role == 0 || !m.standing() || m.banned { continue; } n += 1; let d = m.p - c; let u = (d.unit() - V2::turned(self.men[by].face) * 0.5).unit(); let to = c + V2::turned(u.angle() + 0.25 * (n as f32 - 2.5)) * (2.3 + 0.2 * (n % 3) as f32); if self.head(k, to, 9.0) < 1.2 { self.look(k, c, 0.08); } }
    }
    /// enough of it: here they are
    fn enough(&mut self, i: usize) { let me = &self.men[i]; let k = me.kind; if me.act == Act::Joy && k > 4 && self.men.iter().enumerate().any(|(n, o)| n != i && o.team == me.team && o.role != 0 && o.standing() && !o.banned && (o.p - me.p).len() < 1.7) { let m = &mut self.men[i]; m.t = m.t.max(lasts(k) - 24); } self.coast(i, 0.955); }
    fn embrace(&mut self, i: usize) { let m = &mut self.men[i]; if !close(m) && (m.free() || m.act == Act::Joy) { m.kind = K_HUG; m.go(Act::Joy); } if m.t > 120 { m.t = 60; } }
    fn mates_near(&self, by: usize, far: f32) -> bool { let m = &self.men[by]; self.men.iter().enumerate().any(|(k, o)| k != by && o.team == m.team && o.role != 0 && close(o) && (o.p - m.p).len() < far) }
    /// the beaten ones clear off: away from him who scored and from where he is going, along the boards if they stand against them
    pub(crate) fn give_room(&mut self) {
        let Some(mut q) = self.party else { return; };
        // one of them stands where he wants to go: a little further along the glass there is room
        if matches!(q.what, HUG | GLASS) && (q.at - self.men[q.by].p).len() > 2.5 && self.men.iter().any(|m| m.team != q.team && m.role != 0 && !m.outside() && (m.p + m.v * 0.3 - q.at).len() < 2.2) { let s = self.men[q.by].attack(); if q.at.x * s > GOAL - 16.0 { q.at.x -= s * 0.16; self.party = Some(q); } }
        let (by, going) = (self.men[q.by].p, self.men[q.by].v); let goes = (q.at - by).len() > 1.0 && matches!(q.what, HUG | GLASS | BENCH);
        for m in self.men.iter_mut().filter(|m| m.team != q.team && m.role != 0 && m.standing() && !m.outside() && !m.banned) {
            let (a, b) = ((m.p - by).len(), if goes { (m.p - q.at).len() } else { 99.0 }); if a.min(b) > 3.8 { continue; } let c = if a < b { by } else { q.at };
            let u = (m.p - c).unit(); let (d, inw) = crate::rink::wall(m.p); let along = inw.left(); let w = (1.0 - (d - 0.8) / 2.0).clamp(0.0, 1.0);
            // against the boards there is no way back: the side he is on already, else the one the other does not come along
            let side = u.dot(along) - 0.12 * going.dot(along) * (a < 5.0) as u8 as f32; let past = along * if side < 0.0 { -1.0 } else { 1.0 }; let to = u * (1.0 - w) + past * (1.4 * w) + inw * (0.25 * w * (u.dot(inw) > -0.3) as u8 as f32); m.pad.stick = to.unit();
        }
    }
    /// one tick of it, instead of their buttons
    pub(crate) fn revel(&mut self) {
        let Some(mut q) = self.party else { return; }; q.t += 1; let t = q.t; let i = q.by; let s = self.men[i].attack(); let team = q.team;
        if self.pause <= 48 { for m in self.men.iter_mut().filter(|m| m.team == team && m.role != 0 && m.act == Act::Joy) { m.wind = 0; match m.kind { K_BELLY => m.go(Act::Rise { back: false }), // whoever is in the middle of it brings it to its end
            K_KNEE | K_RIDE | K_SHEATH | K_BOW | K_LEAP | K_SALUTE | K_PUMP | K_MILL => { let l = lasts(m.kind) - if m.kind == K_LEAP { 14 } else { 24 }; if m.t < 12 && m.kind != K_LEAP { m.go(Act::Free); } else if m.kind != K_LEAP || m.t > 27 { m.t = m.t.max(l); } } _ => { m.hand = false; m.go(Act::Free); } } } self.party = None; return; }
        for m in self.men.iter_mut().filter(|m| m.team == team && m.role != 0) { m.pad.stick = v2(0.0, 0.0); if m.act == Act::Free && !m.banned { m.kind = 0; m.go(Act::Joy); } }
        // round whoever of his own is only just getting up
        for k in 0..self.men.len() { let o = &self.men[k]; if k == i || o.team != team || o.standing() || o.outside() { continue; } let at = o.p; for (j, m) in self.men.iter_mut().enumerate() { if j == k || m.team != team || m.role == 0 || !m.standing() || m.outside() { continue; } let d = at - m.p; let l = d.len(); if (0.05..2.3).contains(&l) { let n = d * (1.0 / l); let to = m.v.dot(n); if to > 0.0 { let a = n.left(); m.v += n * (-to * 0.25) + a * (if a.dot(m.v) < 0.0 { -to } else { to } * 0.10); } } } }
        // the others have no business there: out of the way, round the outside of it
        let c = self.men[i].p; for k in 0..self.men.len() { let m = &self.men[k]; if m.team == team || m.role == 0 || !m.standing() || m.banned || m.outside() { continue; } let o = m.p - c; let l = o.len(); if l >= 5.0 && (m.p - q.at).len() >= 3.4 { continue; }
            // where there is room: away from them, past whoever stands in the way, not into the corner
            let p = m.p; let was = m.pad.stick; let u = if l > 0.05 { o * (1.0 / l) } else { v2(-s, 0.0) }; let mid = (v2(0.0, 0.0) - p).unit(); let mut best = (-9.0f32, u); for n in 0..16 { let d = V2::turned(n as f32 * PI / 8.0); let mut v = 0.55 * d.dot(u) + 0.35 * d.dot(mid) + 0.25 * d.dot(was); for far in [0.9f32, 1.9] { let at = p + d * far; v -= (0.75 - wall(at).0).max(0.0) * 3.0; for (x, b) in self.men.iter().enumerate() { if x != k && !b.outside() { v -= (1.15 - (b.p - at).len()).max(0.0) * 1.3; } } } if v > best.0 { best = (v, d); } } self.men[k].pad.stick = best.1; }
        if !self.men[i].standing() { self.party = Some(q); return; } let e = if q.at.y < 0.0 { -1.0 } else { 1.0 }; let begin = |m: &mut Skater, k: u8| { m.kind = k; m.go(Act::Joy); };
        match q.what {
            KNEE => { if t < 38 { self.head(i, q.at, 9.0); if t == 37 { let m = &mut self.men[i]; let f = V2::turned(m.face); m.v = f * m.v.len().clamp(5.5, 7.5); begin(m, K_KNEE); } } else if self.men[i].kind == K_KNEE { let m = &mut self.men[i]; m.v = m.v * if t > 100 { 0.96 } else { 0.993 }; } if t > 108 { self.gather(i, None, None); } else if t > 14 { self.trail(i, None); } if self.mates_near(i, 1.2) && self.men[i].kind != K_KNEE { self.embrace(i); } }
            HUG => { let l = (q.at - self.men[i].p).len(); if self.men[i].wind == 0 { self.head(i, q.at, 9.0); if l < 0.55 || t > 170 { self.men[i].wind = 1; self.men[i].kind = 0; self.men[i].t = 14; self.say(Tell::Against, 5.0, i); } } else { self.coast(i, 0.90); let p = self.men[i].p; self.look(i, p + v2(-s * 0.35, -e), 0.13); if self.mates_near(i, 1.25) { self.embrace(i); } } if t > 14 { let was = self.men[i].p; if self.men[i].wind == 0 { self.men[i].p = q.at; } self.gather(i, Some(v2(-s * 0.35, -e)), None); self.men[i].p = was; } }
            BENCH => self.along_the_bench(i, team, s),
            GLASS => { let (d, inw) = wall(self.men[i].p); if self.men[i].wind == 0 { self.head(i, v2(q.at.x, q.at.y + e), 9.5); if d < 1.75 && self.men[i].v.dot(-inw) > 3.0 || t > 170 { self.men[i].wind = 1; let m = &mut self.men[i]; begin(m, K_LEAP); self.say(Tell::Push, 2.0, i); } }
                else if self.men[i].kind == K_LEAP { self.coast(i, 0.995); if self.men[i].t == 15 { let v = self.men[i].v; self.men[i].v = v * 0.25; self.say(Tell::Against, 11.0, i); } } else { self.coast(i, 0.93); if self.mates_near(i, 1.25) { self.embrace(i); } else if !close(&self.men[i]) { let p = self.men[i].p; self.look(i, p - inw, 0.10); } } if t > 105 { self.gather(i, Some(inw), None); } else if t > 24 { self.trail(i, None); } }
            RIDE | SHEATH | BOW => { let k = match q.what { RIDE => K_RIDE, SHEATH => K_SHEATH, _ => K_BOW }; if t < 34 { self.head(i, q.at, 7.5); if t == 33 { let m = &mut self.men[i]; begin(m, k); if q.what == BOW { m.v = m.v * 0.8; } } } else if self.men[i].kind == k { if q.what == RIDE { let m = &mut self.men[i]; if m.v.len() < 4.5 { m.v = V2::turned(m.face) * 4.5; } let a = 0.012 * (m.t as f32 * 0.05).sin() - e * s * 0.006; m.v = { let (sn, c) = a.sin_cos(); v2(m.v.x * c - m.v.y * sn, m.v.x * sn + m.v.y * c) }; m.face = wrap(m.face + a); m.drive = m.face; } else { self.coast(i, 0.985); } } else { self.coast(i, 0.97); if self.mates_near(i, 1.25) { self.embrace(i); } } if t > if q.what == RIDE { 160 } else { 135 } { self.enough(i); self.gather(i, None, None); } else if t > 40 { self.trail(i, None); } }
            PUMP | MILL => { let k = if q.what == PUMP { K_PUMP } else { K_MILL }; if t < 30 { self.head(i, q.at, 8.5); if t == 29 { let m = &mut self.men[i]; if m.v.len() < 5.0 { m.v = V2::turned(m.face) * 5.0; } begin(m, k); } } else if self.men[i].kind == k { let (d, inw) = wall(self.men[i].p); let m = &mut self.men[i]; let v = m.v.len().max(3.6); let u = (V2::turned(m.face) + inw * (0.05 * (1.0 - d / 5.0).max(0.0)) + v2(-s * 0.016, 0.0)).unit(); let a = wrap(u.angle() - m.face); m.face = wrap(m.face + a.clamp(-0.05, 0.05)); m.drive = m.face; m.v = V2::turned(m.face) * v; } else { self.coast(i, 0.97); if self.mates_near(i, 1.25) { self.embrace(i); } } if t > 140 { self.enough(i); self.gather(i, None, None); } else if t > 20 { self.trail(i, None); } }
            SALUTE => { if self.men[i].wind == 0 { if self.head(i, q.at, 8.5) < 1.6 || t > 130 { let m = &mut self.men[i]; m.wind = 1; begin(m, K_SALUTE); } } else if self.men[i].kind == K_SALUTE { self.coast(i, 0.955); let p = self.men[i].p; self.look(i, p + v2(-s * 0.2, e), 0.09); } else { self.coast(i, 0.97); if self.mates_near(i, 1.25) { self.embrace(i); } } if t > 165 { self.enough(i); self.gather(i, None, None); } else if t > 50 { self.trail(i, None); } }
            EAR => { if self.men[i].wind == 0 { if self.head(i, q.at, 8.5) < 1.6 || t > 150 { let m = &mut self.men[i]; m.wind = 1; begin(m, K_EAR); let left = V2::turned(if s > 0.0 { PI } else { 0.0 }).left().y * e > 0.0; m.hand = left == m.card.right; } } else if self.men[i].kind == K_EAR { let m = &mut self.men[i]; let want = v2(-s * 4.4, ((WIDE - 1.9) * e - m.p.y) * 1.2); m.v = m.v.mix(want, 0.06); let a = wrap(m.v.angle() - m.face); m.face = wrap(m.face + a.clamp(-0.08, 0.08)); m.drive = m.face; m.push = 0.0; } else { self.coast(i, 0.97); if self.mates_near(i, 1.25) { self.embrace(i); } } if t > 170 { self.enough(i); self.gather(i, None, None); } else if t > 50 { self.trail(i, None); } }
            POINT => { let k = q.help.filter(|k| self.men[*k].standing()); let Some(k) = k else { self.party = Some(Party { what: HUG, at: v2(s * (GOAL - 6.5), e * (WIDE - 0.74)), ..q }); return; }; let (a, b) = (self.men[i].p, self.men[k].p); let l = (a - b).len();
                if t < 48 { self.coast(i, 0.97); self.look(i, b, 0.14); self.look(k, a, 0.10); self.coast(k, 0.98); if t == 8 { let m = &mut self.men[i]; begin(m, K_POINT); } }
                else if l > 1.25 && !(close(&self.men[i]) && l < 1.5) { let mid = a.mix(b, 0.5); let u = (b - a) * (1.0 / l); self.head(i, mid - u * 0.35, 7.0); self.head(k, mid + u * 0.35, 8.0); }
                else { for (x, y) in [(i, b), (k, a)] { self.embrace(x); self.coast(x, 0.88); self.look(x, y, 0.14); } } if t > 95 && close(&self.men[i]) { self.gather(i, None, Some(k)); } else if t > 30 { self.trail(i, Some(k)); } }
            BELLY => { if t < 34 { self.head(i, q.at, 10.0); if t == 33 { let m = &mut self.men[i]; let f = V2::turned(m.face); m.v = f * m.v.len().clamp(7.5, 9.0); begin(m, K_BELLY); } } else if self.men[i].kind == K_BELLY { let m = &mut self.men[i]; m.v = m.v * 0.994; if m.t > 150 { m.go(Act::Rise { back: false }); } } else { self.coast(i, 0.95); if self.mates_near(i, 1.25) { self.embrace(i); } } if t > 60 { let c = self.men[i].p; let mut n = 0; for k in 0..self.men.len() { let m = &self.men[k]; if k == i || m.team != team || m.role == 0 || !m.standing() || m.banned { continue; } n += 1; let f = V2::turned(self.men[i].face); let q = self.men[k].p - c; let (a, b) = (q.dot(f), q.dot(f.left())); if self.men[i].kind == K_BELLY && (-0.5..6.5).contains(&a) && b.abs() < 1.7 { let m = &mut self.men[k]; if m.act == Act::Joy && m.kind > 2 { m.kind = 0; } m.pad.stick = f.left() * if b < 0.0 { -1.0 } else { 1.0 }; continue; } if t < 190 { let to = c + V2::turned(self.men[i].face + PI + (n as f32 - 2.5) * 0.7) * 2.2; if self.head(k, to, 9.5) < 1.0 { self.look(k, c, 0.1); } } } if t >= 190 { self.gather(i, None, None); } } }
            _ => { self.coast(i, if t > 75 { 0.955 } else { 0.985 }); if t > 75 { if self.mates_near(i, 1.25) { self.embrace(i); } self.gather(i, None, None); } else if t > 25 { self.trail(i, None); } }
        }
        self.party = Some(q);
    }
    /// one behind the other past their own bench, a glove for everybody
    fn along_the_bench(&mut self, by: usize, team: u8, s: f32) {
        let (a, b) = bench(team); let (from, to) = if s > 0.0 { (b + 0.4, a + 0.2) } else { (a - 0.4, b - 0.2) }; let y = -(WIDE - 0.86); let first = self.men[by].p; let mut l: Vec<usize> = (0..self.men.len()).filter(|k| { let m = &self.men[*k]; *k != by && m.team == team && m.role != 0 && m.standing() && !m.banned }).collect(); l.sort_by(|x, y| { let g = |k: &usize| (self.men[*k].wind == 0) as i32 as f32 * 100.0 + if self.men[*k].wind == 0 { (self.men[*k].p - first).len() } else { self.men[*k].p.x * s }; g(x).total_cmp(&g(y)) }); l.insert(0, by); let mut before = f32::MIN;
        for (n, k) in l.into_iter().enumerate() {
            let left = V2::turned(if s > 0.0 { PI } else { 0.0 }).left().y < 0.0; let x = self.men[k].p.x;
            match self.men[k].wind {
                0 => { let free = n == 0 || (x - before) * s > 1.5 || before == f32::MAX; let to = v2(from + s * if free { 0.0 } else { 1.6 }, y + 0.2); if self.head(k, to, 9.0) < 1.5 && free { let m = &mut self.men[k]; m.wind = 1; m.kind = K_BUMP; m.t = 0; m.hand = left == m.card.right; } }
                1 => { let m = &mut self.men[k]; if m.kind != K_BUMP { m.kind = K_BUMP; } let want = v2(-s * 4.6, (y - m.p.y) * 3.0); m.v = m.v.mix(want, 0.10); let a = wrap(m.v.angle() - m.face); m.face = wrap(m.face + a.clamp(-0.12, 0.12)); m.drive = m.face; m.push = 0.0; if (to - m.p.x) * s > 0.0 { m.wind = 2; m.kind = 1; m.t = 0; } }
                _ => { let p = self.men[k].p; self.men[k].pad.stick = v2(-s, 0.55).unit() * 0.6; if p.y > -6.0 { self.coast(k, 0.985); } } }
            before = if self.men[k].wind == 0 { f32::MIN } else { self.men[k].p.x }; if before == f32::MIN { before = -s * 999.0; }
        }
    }
}
