//! The finer things: with the puck a toe drag, a spin-o-rama, a pass left behind or lifted over a stick, and round the goal to tuck it in;
//! without it a shot blocked, a dive after it, a hip at the boards, a shot tipped in front of the goalkeeper.
use crate::{game::*, keeper::{self, Kind, Part}, law::*, math::*, puck::*, rink::*};
use std::f32::consts::{PI, TAU};
pub const DRAG: u16 = 26; pub const REVERSE: u16 = 34; pub const LEAVE: u16 = 22; pub const SAUCER: u16 = 26; pub const HIP: u16 = 36; pub const DIVE: u16 = 74; pub const TIP: u16 = 20; pub const TUCK: u16 = 26;
/// on one knee, or thrown across the lane on his side
pub fn block_lasts(kind: u8) -> u16 { if kind & 1 == 0 { 56 } else { 86 } }
/// how far round he is at this tick of a spin-o-rama
pub fn turned(t: u16) -> f32 { ease((t as f32 - 2.0) / 27.0) * TAU }
/// how far it is from a point to a stretch
fn off(a: V2, b: V2, p: V2) -> f32 { let w = b - a; let t = ((p - a).dot(w) / w.dot(w).max(1e-4)).clamp(0.0, 1.0); (a + w * t - p).len() }
impl Game {
    fn foe_near(&self, i: usize, far: f32) -> Option<usize> { let m = &self.men[i]; self.men.iter().enumerate().filter(|(_, o)| o.team != m.team && o.role != 0 && o.standing() && (o.p - m.p).len() < far).min_by(|a, b| (a.1.p - m.p).len().total_cmp(&(b.1.p - m.p).len())).map(|q| q.0) }
    /// which way he goes past the one before him: 1 to his left, -1 to his right
    fn past(&self, i: usize, far: f32) -> f32 { let m = &self.men[i]; let l = V2::turned(m.face).left(); if m.pad.stick.len() > 0.3 && m.pad.stick.dot(l).abs() > 0.35 { return m.pad.stick.dot(l).signum(); } self.foe_near(i, far).map_or(-m.side.signum(), |k| { let q = (self.men[k].p - m.p).dot(l); if q.abs() < 0.05 { -m.side.signum() } else { -q.signum() } }) }
    /// what the buttons B and C would do at this moment besides the usual: 1 dive, 2 leave it behind; 1 round the goal, 2 tip, 3 hip
    pub fn offers(&self) -> (u8, u8) {
        let i = self.you; let m = &self.men[i]; if self.pause > 0 || self.draw > 0 || self.law.solo.is_some() { return (0, 0); } let has = self.holder == Some(i); let mate = self.holder.or(Some(self.last)).is_some_and(|h| h != i && self.men[h].team == m.team);
        let b = if m.act == Act::Poke && m.t < 16 { 1 } else if has && m.v.len() > 2.5 && m.pad.stick.len() > 0.3 && wrap(m.v.angle() - m.pad.stick.angle()).abs() > 2.0 && self.follower(i).is_some() { 2 } else { 0 };
        let c = if has { self.round(i).is_some() as u8 } else if m.act == Act::Shot && self.last == i { if m.letgo && self.holder.is_none() && self.tipper(i, 2.8).is_some() { 2 } else { 0 } } else if mate && GOAL - m.p.x * m.attack() < 7.0 && m.p.y.abs() < 3.4 { 2 } else if self.hip_at(i).is_some() { 3 } else { 0 }; (b, c)
    }
    /// a tap on the button of the shield: the puck drawn in with the toe of the blade, and past him on the other side
    pub(crate) fn drag(&mut self, i: usize) { let e = self.past(i, 3.5); let m = &mut self.men[i]; m.kind = if e > 0.0 { 0 } else { 1 }; m.breath = (m.breath - 0.05).max(0.0); m.back = false; m.go(Act::Drag); }
    /// once more at once: right round with it, his back to the other one
    pub(crate) fn reverse(&mut self, i: usize) { let e = self.past(i, 3.0); let m = &mut self.men[i]; m.kind = if e > 0.0 { 0 } else { 1 }; m.breath = (m.breath - 0.10).max(0.0); m.back = false; m.go(Act::Reverse); self.say(Tell::Spray, 6.0, i); }
    /// down before the puck: on one knee, or across on his side if he comes with speed from the side
    pub(crate) fn drop_down(&mut self, i: usize) {
        let to = self.puck.flat() - self.men[i].p; let m = &mut self.men[i]; let l = V2::turned(to.angle()).left(); let across = m.v.dot(l); let slides = across.abs() > 3.2 && to.len() > 2.2; m.face = wrap(m.face + wrap(to.angle() - m.face).clamp(-1.2, 1.2)); m.drive = m.face;
        m.kind = if slides { 1 + if across > 0.0 { 0 } else { 2 } } else { 0 }; m.v = m.v * if slides { 0.95 } else { 0.7 }; m.push = 0.0; m.back = false; m.breath = (m.breath - 0.04).max(0.0); m.go(Act::Block); self.say(Tell::Spray, if slides { 9.0 } else { 5.0 }, i);
    }
    /// flat out after it, the stick as far as it goes
    pub(crate) fn dive(&mut self, i: usize) { let to = self.puck.flat() + self.puck.pace() * 0.10 - self.men[i].p; let m = &mut self.men[i]; m.face = wrap(m.face + wrap(to.angle() - m.face).clamp(-0.6, 0.6)); m.drive = m.face; let f = V2::turned(m.face); let v = m.v + f * 4.6; m.v = if v.len() > 10.0 { v.unit() * 10.0 } else { v }; m.push = 0.0; m.back = false; m.wind = 0; m.breath = (m.breath - 0.08).max(0.0); m.go(Act::Dive); self.say(Tell::Miss, 3.0, i); }
    /// the man with the puck comes along the boards and he stands on the inside: the hip
    pub(crate) fn hip_at(&self, i: usize) -> Option<usize> {
        let h = self.holder?; let (m, o) = (&self.men[i], &self.men[h]); if o.team == m.team || o.role == 0 || !o.standing() || o.v.len() < 3.0 { return None; } let ((dm, _), (dh, _)) = (wall(m.p), wall(o.p)); let q = m.p - o.p; let l = q.len();
        if dh > 1.9 || dm < dh - 0.2 || !(0.9..3.3).contains(&l) || o.v.unit().dot(q.unit()) < 0.15 { return None; } Some(h)
    }
    pub(crate) fn throw_hip(&mut self, i: usize, h: usize) { let o = &self.men[h]; let to = o.p + o.v * 0.20 - self.men[i].p; let d = to.unit(); let v = d * (to.len() / 0.24).clamp(3.0, 7.5); let m = &mut self.men[i]; m.v = v; m.push = 0.0; m.back = false; let l = V2::turned(m.face).left(); m.kind = if d.dot(l) > 0.0 { 0 } else { 1 }; m.wind = 0; m.breath = (m.breath - 0.08).max(0.0); m.go(Act::Hip); self.say(Tell::Push, 2.0, i); }
    /// he has him on the hip: over it he goes, or into the boards
    pub(crate) fn hipped(&mut self, by: usize, on: usize, dir: V2, close: f32) {
        let hard = (close + 6.0).clamp(11.0, 16.0); let had = self.holder == Some(on) || self.last == on; if self.holder == Some(on) { self.loose(on, dir * 2.0); } let r = self.dice.next(); let m = &mut self.men[on]; let (d, inw) = wall(m.p); let into = -dir.dot(inw); let f = V2::turned(m.face);
        m.blow = dir * hard; m.push = 0.0; m.wobble = false; if d < 1.5 && into > 0.35 && r < 0.6 { m.low = false; m.kind = (r * 100.0) as u8 % 2 + if f.dot(inw) > 0.0 { 2 } else { 0 }; m.v = m.v * 0.3; m.go(Act::Boards); self.say(Tell::Puck(Touch::Board), hard * 1.6, on); } else { m.low = false; m.v = m.v * 0.55; m.go(Act::Heels); }
        self.say(Tell::Fall, hard, on); self.men[by].v = self.men[by].v * 0.35; self.men[by].wind = 1; self.time.stats[self.men[by].team as usize].hits += 1; if on == self.you { self.aim = None; } self.say(Tell::Check, hard, by); self.temper(by, on, hard); self.foul(by, on, if had { TRIPPING } else { INTERFERENCE }, if had { 0.07 } else { 0.35 });
    }
    // ---------------------------------------------------------------- passes
    /// somebody comes along behind him: for whom he leaves it
    pub(crate) fn follower(&self, i: usize) -> Option<usize> {
        let m = &self.men[i]; if m.v.len() < 2.5 { return None; } let u = m.v.unit(); let from = self.puck.flat();
        self.men.iter().enumerate().filter(|(k, o)| *k != i && o.team == m.team && o.role != 0 && o.standing() && !o.leaving).filter_map(|(k, o)| { let d = o.p - from; let l = d.len(); let b = -d.dot(u); if !(1.6..13.0).contains(&l) || b < l * 0.62 || o.v.dot(u) < -1.0 { None } else { Some((k, l)) } }).min_by(|a, b| a.1.total_cmp(&b.1)).map(|q| q.0)
    }
    /// he skates on and the puck stays where it is
    pub(crate) fn leave(&mut self, i: usize, k: usize) {
        let from = self.puck.flat(); let o = &self.men[k]; let d = o.p - from; let mut v = self.men[i].v * 0.10 + d.unit() * (0.9 + 0.12 * d.len());
        // into the way of the one who comes, not to where he is now
        if o.v.len() > 2.0 { let u = o.v.unit(); let l = u.left(); let t = (-d.dot(u) / (o.v.len() + 0.6)).clamp(0.25, 1.6); v = u * -0.6 + l * ((d.dot(l) - o.side.signum() * 0.35) / t).clamp(-3.6, 3.6); } self.quick = false; self.puck.send(v3(v.x, 0.0, v.y), 3.0); self.gone(i); self.to = Some(k); self.men[i].rest = 45; if i == self.you { self.hand_over(k); }
        self.time.stats[self.men[i].team as usize].passes += 1; self.men[i].go(Act::Leave); self.say(Tell::Pass, 0.5, i);
    }
    /// a stick or a pair of legs in the way of a pass
    pub(crate) fn barred(&self, i: usize, to: V2) -> bool { let from = self.puck.flat(); let d = to - from; let l = d.len(); if l < 4.0 { return false; } let u = d * (1.0 / l); let team = self.men[i].team; self.men.iter().enumerate().any(|(k, o)| k != i && o.role != 0 && (o.p - to).len() > 0.3 && if o.team == team { let q = o.p - from; let t = q.dot(u); (0.12 * l..0.88 * l).contains(&t) && (q - u * t).len() < 0.45 } else { let q = o.p - from; let t = q.dot(u); let e = reach(o) - from; let s = e.dot(u); (0.12 * l..0.88 * l).contains(&t) && (q - u * t).len() < 0.75 || (0.12 * l..0.88 * l).contains(&s) && (e - u * s).len() < 0.85 }) }
    // ---------------------------------------------------------------- before the goal
    /// a shot is on its way: whoever stands before the goal and can get his blade to it holds it there
    pub(crate) fn tips(&mut self, by: usize, called: bool) {
        let Some((k, at, pace, high)) = self.tipper(by, if called { 2.8 } else { 4.0 }) else { return; }; let sure = if called || self.men[k].armed > 0 { 0.96 } else if k == self.you && !self.watch { 0.0 } else { 0.17 + 0.30 * self.men[k].card.hands }; if self.dice.next() > sure { return; }
        let from = self.puck.flat(); let ticks = ((at - from).len() / pace * 60.0) as u16; let m = &mut self.men[k]; m.spot = at; m.armed = 0; m.wind = ticks.max(2); m.lift = high.clamp(0.0, 1.1); m.kind = 0; m.go(Act::Tip);
    }
    /// who could get his blade to it, where, and how fast it comes
    fn tipper(&self, by: usize, near: f32) -> Option<(usize, V2, f32, f32)> {
        let s = self.men[by].attack(); let from = self.puck.flat(); let v = self.puck.pace(); let pace = v.len(); if pace < 14.0 || self.law.solo.is_some() { return None; } let u = v * (1.0 / pace); let team = self.men[by].team; let mut best: Option<(usize, f32, V2, f32)> = None;
        for (k, m) in self.men.iter().enumerate() { if k == by || m.team != team || m.role == 0 || !m.free() || m.rest > 0 { continue; } let deep = GOAL - m.p.x * s; if !(1.2..7.0).contains(&deep) || m.p.y.abs() > 3.4 { continue; }
            // where he would meet it: a stick's length before him, not behind his back
            let q = m.p - from; let t = q.dot(u) - 0.35; if t < near { continue; } let at = from + u * t; let d = at - m.p; let l = d.len(); let tick = t / pace; let high = self.puck.p.y + self.puck.v.y * tick - 0.5 * GRAVITY * tick * tick; if !(0.45..1.85).contains(&l) || high > if near < 4.0 { 1.10 } else { 0.85 } || GOAL - at.x * s < 0.9 || best.is_some_and(|b| b.1 < l) { continue; } best = Some((k, l, at, high)); }
        best.map(|(k, _, at, high)| (k, at, pace, high))
    }
    /// the blade is there: does it touch, and where does it go now?
    fn tip(&mut self, k: usize) {
        let at = self.puck.flat(); let v = self.puck.pace(); let pace = v.len(); let m = &self.men[k]; if self.holder.is_some() || self.puck.netted != 0 || m.team != self.men[self.last].team || pace < 9.0 { return; } let gap = (at - m.spot).len(); if gap > pace * TICK * 0.75 + 0.05 || self.men[k].kind == 9 { return; }
        let s = m.attack(); let hands = m.card.hands; let team = m.team; let (a, b, c) = (self.dice.next(), self.dice.both(), self.dice.next()); self.men[k].kind = 9; if a > 0.62 + 0.30 * hands { return; } // it goes through under his blade
        // to the side the goalkeeper is not going to
        let keep = self.men.iter().find(|o| o.role == 0 && o.team != team).map_or(0.0, |o| o.p.y); let there = at.y + v.y / (v.x * s).max(1.0) * (GOAL - at.x * s); let e = if (there - keep).abs() > 0.15 { -(there - keep).signum() } else { b.signum() }; let to = v2(s * GOAL, (there + e * (0.45 + 0.75 * c)).clamp(-1.7, 1.7)) + v2(0.0, b * (0.55 - 0.35 * hands)); let d = (to - at).unit(); let p = pace * (0.62 + 0.12 * c); let up = if a < 0.35 { 1.2 + 2.2 * c } else { 0.0 }; let y = self.puck.p.y;
        self.puck.send(v3(d.x * p, up, d.y * p), 18.0); self.puck.p.y = y; self.puck.flat = y <= 0.0 && up <= 0.0; self.puck.hop(up, 3.0 + 8.0 * c); self.had(k); self.gone(k); self.quick = true; self.say(Tell::Shot, p, k);
    }
    /// behind the goal or level with it, near enough: which side he can come round, or not at all
    pub(crate) fn round(&self, i: usize) -> Option<f32> {
        let m = &self.men[i]; let up = m.p.x * m.attack(); if !(GOAL - 0.25..GOAL + 3.2).contains(&up) || m.p.y.abs() > 3.6 { return None; } let y = m.pad.stick.y; Some(if y.abs() > 0.45 { y.signum() } else if m.v.y.abs() > 1.2 { m.v.y.signum() } else if m.p.y == 0.0 { 1.0 } else { m.p.y.signum() })
    }
    pub(crate) fn wrap_round(&mut self, i: usize, side: f32) { let m = &mut self.men[i]; m.kind = if side > 0.0 { 0 } else { 1 }; m.wind = 0; m.hand = V2::turned(if m.attack() > 0.0 { PI } else { 0.0 }).left().y * side * m.card.hand() > 0.0; m.back = false; m.go(Act::Wrap); }
    /// round the post, and as soon as the blade is past it he tucks it in
    fn wraps(&mut self, i: usize) {
        let m = &mut self.men[i]; let s = m.attack(); let e = if m.kind == 0 { 1.0 } else { -1.0 }; let (up, y) = (m.p.x * s, m.p.y * e); let to = if up > GOAL + 0.95 && y < 1.25 { v2(GOAL + 1.75, 1.75) } else if up > GOAL + 0.35 { v2(GOAL + 0.10, 1.95) } else { v2(GOAL - 0.75, 1.62) }; let d = v2(to.x * s, to.y * e) - m.p; let want = d.unit() * m.v.len().clamp(5.4, 7.2); m.v = m.v.mix(want, 0.20); let a = wrap(m.v.angle() - m.face); m.face = wrap(m.face + a.clamp(-0.13, 0.13)); m.drive = m.face; m.push = 0.8;
        let at = self.puck.flat(); let m = &self.men[i]; if m.t > 100 { self.men[i].go(Act::Free); return; } if m.p.x * s > GOAL + 0.80 || at.x * s > GOAL - 0.12 || (at.y * e) > 1.38 || self.holder != Some(i) { if self.holder != Some(i) { self.men[i].go(Act::Free); } return; }
        // is the goalkeeper across already?
        let keep = self.men.iter().position(|o| o.role == 0 && o.team != m.team); let hands = m.card.hands; let from = v2(s * (at.x * s).min(GOAL - 0.45), (at.y * e).max(0.98) * e); let (a, b) = (self.dice.next(), self.dice.next()); let aim = v2(s * (GOAL + 0.30), e * (0.15 + 0.40 * b)); let d = (aim - from).unit(); let pace = 12.0 + 5.0 * a; self.puck.p = v3(from.x, 0.0, from.y); self.quick = false; let up = if a < 0.3 * hands { 1.6 } else { 0.0 }; self.puck.send(v3(d.x * pace, up, d.y * pace), 12.0); self.gone(i); self.men[i].go(Act::Tuck); self.say(Tell::Shot, pace, i);
        if let Some(k) = keep { let o = &self.men[k]; let there = o.p.y * e; let near = GOAL - o.p.x * s < 1.15; let down = matches!(o.act, Act::Save(Kind::Stack(_) | Kind::Dive | Kind::Lunge(_))); let odds = if !near { 0.15 } else { along(&[(-0.35, 0.05), (0.10, 0.45), (0.38, 0.90), (0.60, 0.96)], there) } * if down { 0.7 } else { 1.0 }; if self.dice.next() < odds { let x = 0.55 * V2::turned(o.face).left().y * e; self.puck.p = v3(s * (GOAL - 0.30), 0.0, e * 0.98); keeper::saved(self, k, Part::Pads, x, pace); if self.holder.is_none() { let v = self.puck.v; self.puck.v = v3(-s * v.x.abs().max(2.0), v.y, e * v.z.abs().max(1.0)); } } }
    }
    // ----------------------------------------------------------------
    /// whoever has just stabbed at it where it no longer is stands there; `only`: the others can still follow
    fn beaten(&mut self, i: usize, far: f32, only: bool) { let (p, team) = (self.men[i].p, self.men[i].team); for o in self.men.iter_mut().filter(|o| o.team != team && o.role != 0 && o.standing() && (o.p - p).len() < far) { if matches!(o.act, Act::Poke | Act::Burst | Act::Hook) { o.rest = o.rest.max(34); o.v = o.v * 0.45; } else if !only { o.rest = o.rest.max(28); o.v = o.v * 0.50; } } }
    /// one tick of any of these; true: he does not steer
    pub(crate) fn trick(&mut self, i: usize) -> bool {
        let e = if self.men[i].kind & 1 == 0 { 1.0f32 } else { -1.0 };
        match self.men[i].act {
            Act::Drag => { let m = &mut self.men[i]; let l = V2::turned(m.face).left(); m.side = mix(m.side, if m.t < 5 { -e } else { e }, 0.22); if (4..12).contains(&m.t) { m.v += l * (e * 0.34); } if m.t == 12 { self.beaten(i, 2.7, true); } false }
            Act::Reverse => {
                let m = &mut self.men[i]; let l = V2::turned(m.face - -e * turned(m.t - 1)).left(); let a = turned(m.t) - turned(m.t - 1); m.face = wrap(m.face - e * a); m.drive = m.face; m.push = 0.0; if (3..13).contains(&m.t) { m.v += l * (e * 0.24); m.v = m.v * 0.998; } if m.t > 12 && m.pad.stick.len() > 0.3 && m.v.len() < 8.6 { m.v += m.pad.stick * 0.22; } if m.t == 13 { self.beaten(i, 2.4, false); } let m = &self.men[i];
                // risky: with somebody at him it slips away now and then
                if m.t == 22 && self.holder == Some(i) && self.foe_near(i, 1.5).is_some() && self.dice.next() < 0.20 - 0.15 * self.men[i].card.hands { self.loose(i, v2(0.0, 0.0)); } true }
            Act::Wrap => { if self.pause > 0 { self.men[i].go(Act::Free); } else { self.wraps(i); } true }
            Act::Tip => { let m = &mut self.men[i]; let to = wrap((m.spot - m.p).angle() - m.face); if to.abs() > 0.5 { m.face = wrap(m.face + to.clamp(-0.10, 0.10)); m.drive = m.face; } if m.wind > 0 && m.t + 2 >= m.wind && m.t <= m.wind + 3 { self.tip(i); } let m = &mut self.men[i]; if m.t > m.wind + 10 { m.go(Act::Free); } true }
            Act::Hip => { let m = &mut self.men[i]; if m.wind == 0 && m.t == 24 { m.v = m.v * 0.5; m.rest = 26; m.kind = 0; m.go(Act::Reel); } true }
            _ => true }
    }
    /// after the sticks: those who have thrown themselves after it
    pub(crate) fn dives(&mut self) {
        if self.pause > 0 { return; }
        for i in 0..self.men.len() {
            let m = &self.men[i]; if m.act != Act::Dive || !(4..30).contains(&m.t) || m.wind > 1 { continue; } let f = V2::turned(m.face); let (a, b) = (m.p + f * 0.5, m.p + f * (1.2 + 1.35 * ease(m.t as f32 / 9.0))); let at = self.puck.flat(); let hands = m.card.hands; let near = off(a, b, at); let turn = self.dice.both();
            match self.holder {
                Some(h) if self.men[h].team != self.men[i].team && self.men[h].role != 0 => {
                    if self.men[i].wind == 0 && near < 0.55 { if self.dice.next() < 0.18 + 0.18 * hands { let d = f * 5.0 + f.left() * (3.0 * turn); self.loose(h, d); self.men[i].wind = 1; self.say(Tell::Pick, 1.0, i); continue; } }
                    // not the puck but his feet
                    if self.men[i].wind == 0 && self.men[i].t > 6 && off(a, b, self.men[h].p) < 0.34 && self.men[h].safe == 0 { if self.dice.next() < 0.06 { self.men[i].wind = 2; self.loose(h, v2(0.0, 0.0)); let o = &mut self.men[h]; o.blow = v2(0.0, 0.0); o.low = true; o.slid = false; o.push = 0.0; o.go(Act::Down { back: false }); self.say(Tell::Fall, 5.0, h); self.last = h; self.temper(i, h, 6.0); self.foul(i, h, TRIPPING, 1.0); } } }
                None if near < 0.30 && self.puck.p.y < 0.25 && self.men[i].wind == 0 && self.puck.netted == 0 && self.last != i => { let v = f * (3.0 + self.puck.v.len() * 0.3) + f.left() * (3.0 * turn); self.puck.send(v3(v.x, 0.0, v.y), 6.0); self.had(i); self.gone(i); self.men[i].wind = 1; self.say(Tell::Puck(Touch::Blade), 5.0, i); }
                _ => {} }
        }
    }
}
/// where the puck is on his stick during these: how far ahead of him, how far to his left
pub fn carry(m: &Skater, side: f32) -> Option<V2> {
    let t = m.t as f32; let e = if m.kind & 1 == 0 { 1.0f32 } else { -1.0 };
    match m.act {
        Act::Drag => Some(v2(along(&[(0.0, 1.48), (6.0, 0.86), (13.0, 0.84), (20.0, 1.30), (26.0, 1.48)], t), along(&[(0.0, 0.30 * side), (5.0, -0.42 * e), (13.0, 0.40 * e), (20.0, 0.52 * e), (26.0, 0.32 * e)], t))),
        Act::Reverse => Some(v2(along(&[(0.0, 1.45), (6.0, 1.12), (24.0, 1.12), (34.0, 1.45)], t), 0.22 * side)),
        _ => None }
}
