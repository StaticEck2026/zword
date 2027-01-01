//! Who wins the puck where there is no room: two men pinned at the boards with it between their skates, a stick lifted from behind, two who lean
//! on each other before the goal. Strength, hands, fresh legs and a mate close by decide; whoever holds the buttons can work at it.
use crate::{game::*, law::*, math::*, mind::*, rink::*};
/// `a` had it and faces the boards, `b` leans on him; `pull`: 1 and `a` comes out with it, -1 and `b` does
#[derive(Clone, Copy, Debug)]
pub struct Scrum { pub a: usize, pub b: usize, pub t: u16, pub pull: f32, pub at: V2, inw: V2, e: f32, spin: f32 }
pub const LIFT: u16 = 26;
fn strong(m: &Skater) -> f32 { 0.55 * m.card.check + 0.45 * m.card.weight / 90.0 + 0.45 * m.card.hands + 0.25 * m.legs + 0.10 * m.breath }
/// what the computer does while it is in one of these
pub fn struggle(g: &Game, i: usize) -> Pad {
    let m = &g.men[i]; let s = m.attack(); let q = &g.minds[i]; let mut p = Pad::default(); if m.act == Act::Lean { let d = q.to - m.p; if d.len() > 0.4 { p.stick = d.unit() * 0.7; } let _ = s; } p
}
impl Game {
    fn helpers(&self, i: usize, far: f32) -> f32 { let m = &self.men[i]; self.men.iter().enumerate().filter(|(k, o)| *k != i && o.team == m.team && o.role != 0 && o.standing() && !matches!(o.act, Act::Scrum | Act::Lean) && (o.p - m.p).len() < far).count().min(2) as f32 }
    /// one tick of everything here, before the sticks; true: the puck lies between two of them
    pub(crate) fn battles(&mut self) -> bool {
        if !self.has(BATTLES) || self.pause > 0 || self.law.solo.is_some() || self.play.is_some() { if self.scrum.is_some() || self.men.iter().any(|m| m.tie.is_some()) { self.part(); } return false; } self.ties(); self.lifts(); if self.scrum.is_some() { return self.wrestle(); }
        let Some(h) = self.holder else { return false; }; let m = &self.men[h]; if m.role == 0 || !matches!(m.act, Act::Free | Act::Shield | Act::Stop) || m.safe > 0 { self.minds[h].pinned = 0; return false; } let (d, inw) = wall(m.p); let (p, team, pace) = (m.p, m.team, m.v.len());
        let foe = self.men.iter().enumerate().filter(|(_, o)| o.team != team && o.role != 0 && o.standing() && matches!(o.act, Act::Free | Act::Poke | Act::Stop | Act::Hook | Act::Hit(_)) && (o.p - p).len() < 1.55 && (o.p - p).dot(inw) > -0.3).min_by(|a, b| (a.1.p - p).len().total_cmp(&(b.1.p - p).len())).map(|q| q.0);
        let q = &mut self.minds[h].pinned; if d < 1.6 && pace < 5.6 && p.x.abs() < GOAL + 2.0 && foe.is_some() { *q += 1; } else { *q = q.saturating_sub(2); } if *q < 5 { return false; } *q = 0; let b = foe.unwrap(); self.pin(h, b); true
    }
    /// he has him at the boards
    pub fn pin(&mut self, a: usize, b: usize) {
        let (_, inw) = wall(self.men[a].p); let l = inw.left(); let e = if (self.men[b].p - self.men[a].p).dot(l) < 0.0 { -1.0 } else { 1.0 }; let (d, _) = wall(self.men[a].p); let at = self.men[a].p - inw * (d - 0.14) + l * (0.16 * e); self.holder = None; self.to = None; self.last = a; self.shot += 1; self.aim = None; self.law.dump = None;
        for (i, k) in [(a, 0u8), (b, 1)] { let m = &mut self.men[i]; m.kind = k * 2 + if e > 0.0 { 0 } else { 1 }; m.wind = 0; m.push = 0.0; m.back = false; m.go(Act::Scrum); } self.scrum = Some(Scrum { a, b, t: 0, pull: 0.0, at, inw, e, spin: 0.0 }); if !self.watch && self.you != a && self.you != b { let k = if self.men[a].team == 0 { a } else { b }; self.hand_over(k); } self.say(Tell::Against, 5.0, a);
    }
    /// everybody lets go
    pub(crate) fn part(&mut self) { self.scrum = None; for m in self.men.iter_mut() { m.tie = None; if matches!(m.act, Act::Scrum | Act::Lean) { m.go(Act::Free); } } }
    fn wrestle(&mut self) -> bool {
        let Some(mut q) = self.scrum else { return false; }; q.t += 1; let (a, b) = (q.a, q.b); if self.men[a].act != Act::Scrum || self.men[b].act != Act::Scrum { // somebody has run into them
            let on = if self.men[a].act == Act::Scrum { a } else { b }; self.part(); let v = q.inw * 2.5 + q.inw.left() * (3.0 * self.dice.both()); self.puck.send(v3(v.x, 0.0, v.y), 6.0); self.last = on; self.shot += 1; return false; }
        // where they stand: one before the boards, the other on his back, half beside him
        let l = q.inw.left(); let sway = (q.t as f32 * 0.11).sin() * 0.06 + q.pull * 0.10; let foot = q.at + q.inw * (0.60 - 0.14); let pa = foot + l * (q.e * (-0.16 + sway)); let pb = foot + q.inw * 0.62 + l * (q.e * (0.34 - sway)); let w = -q.inw; for (i, p, turn) in [(a, pa, 0.50 * q.e), (b, pb, 0.18 * q.e)] { let m = &mut self.men[i]; let d = p - m.p; let v = d * 7.0; let v = if v.len() > 2.2 { v.unit() * 2.2 } else { v }; m.v = m.v.mix(v, 0.22); let to = wrap(w.angle() + turn * if w.angle().is_finite() { 1.0 } else { 0.0 }); m.face = wrap(m.face + wrap(to - m.face).clamp(-0.09, 0.09)); m.drive = m.face; m.breath = (m.breath - 0.05 * TICK).max(0.0); }
        // the puck between their skates
        q.spin += 0.05 + 0.10 * self.dice.next(); let at = q.at + l * (0.16 * q.spin.sin()) + q.inw * (0.05 + 0.05 * (q.spin * 1.7).sin()); let was = self.puck.flat(); let n = was.mix(at, 0.25); self.puck.p = v3(n.x, 0.0, n.y); let v = (n - was) * 60.0; self.puck.v = v3(v.x, 0.0, v.y); self.puck.settle(0.3);
        // who gets it
        let more = (strong(&self.men[a]) + 0.05 - strong(&self.men[b])) * 0.011 + 0.0045 * (self.helpers(a, 3.0) - self.helpers(b, 3.0)); let wild = if q.t > 110 { 0.075 } else { 0.045 }; q.pull += more + wild * self.dice.both(); if !self.watch { for (i, e) in [(a, 1.0), (b, -1.0)] { if self.you == i { q.pull -= e * 0.0045; } // the other one works at it too
            if self.you == i && self.men[i].pad.held & !self.men[i].before & (A | B | C) != 0 { q.pull += e * 0.10; self.men[i].flash = 0.6; } } }
        self.scrum = Some(q); if q.t > 60 * 4 { self.part(); let to = dot(q.at); self.again(to, 80); return false; } if q.pull.abs() < 1.0 || q.t < 34 { self.scrum = Some(Scrum { pull: q.pull.clamp(-1.2, 1.2), ..q }); return true; }
        let (win, lose) = if q.pull > 0.0 { (a, b) } else { (b, a) }; self.part(); self.men[lose].rest = 34; self.men[lose].v = self.men[lose].v * 0.3; self.men[win].safe = 70; self.minds[win].pinned = 0; self.last = win; self.shot += 1; let team = self.men[win].team; let from = self.puck.flat();
        // a mate waits for it, or he takes it out himself
        let free = self.men.iter().enumerate().filter(|(k, o)| *k != win && o.team == team && o.role != 0 && o.standing() && o.free()).map(|(k, o)| (k, (o.p - from).len())).filter(|q| (1.6..7.0).contains(&q.1)).min_by(|a, b| a.1.total_cmp(&b.1)).filter(|k| self.open(from, self.men[k.0].p, team, None) > 0.3); let r = self.dice.next();
        if let Some((k, far)) = free && r < 0.55 { let d = (self.men[k].p + self.men[k].v * 0.3 - from).unit(); let v = d * (7.0 + 0.6 * far); self.had(win); self.puck.send(v3(v.x, 0.0, v.y), 5.0); self.gone(win); self.to = Some(k); if win == self.you { self.hand_over(k); } self.say(Tell::Pass, 0.5, win); }
        else { self.holder = None; self.men[win].rest = 0; let f = q.inw + l * (q.e * if win == a { -1.1 } else { 1.1 }); self.men[win].v = f.unit() * 2.6; self.men[win].face = wrap(f.angle()); self.men[win].drive = self.men[win].face; self.men[win].rest = 0; self.catch(win); self.men[win].fresh = 40; } true
    }
    // ---------------------------------------------------------------- the stick from below
    pub fn raise(&mut self, i: usize, k: usize) { self.lift(i, k); }
    /// the button does it: near enough, and no mate nearer to the puck whom it would call instead
    pub fn can_lift(&self, i: usize) -> bool { let p = self.puck.flat(); let m = &self.men[i]; let d = (m.p - p).len(); self.lift_at(i).is_some() && !self.men.iter().enumerate().any(|(k, o)| k != i && o.team == m.team && o.role != 0 && o.standing() && (o.p - p).len() < d) }
    pub fn lean_on(&mut self, i: usize, k: usize) { for (x, y, d) in [(i, k, 2u8), (k, i, 0)] { let m = &mut self.men[x]; m.tie = Some(y); m.kind = d + (x % 2) as u8; m.wind = 0; m.back = false; m.go(Act::Lean); } }
    /// beside him or behind him it is no poke: his own stick under the other's, and up
    pub(crate) fn lift_at(&self, i: usize) -> Option<usize> { if !self.has(BATTLES) { return None; } let h = self.holder?; let (m, o) = (&self.men[i], &self.men[h]); if o.team == m.team || o.role == 0 || !o.standing() || o.safe > 0 { return None; } let q = m.p - o.p; let side = wrap(q.angle() - o.face).abs(); if (0.7..1.9).contains(&q.len()) && side > 0.95 && (self.puck.flat() - m.p).len() < 2.35 && wrap((self.puck.flat() - m.p).angle() - m.face).abs() < 1.10 && self.clear_of(i, h) { Some(h) } else { None } }
    /// from the side his stick is on, not through his legs
    fn clear_of(&self, i: usize, h: usize) -> bool { let (m, o) = (&self.men[i], &self.men[h]); let to = self.under(i, h, 0.15); let him = o.p - m.p + (o.v - m.v) * 0.15; let t = (him.dot(to) / to.dot(to)).clamp(0.0, 1.0); to.len() < 1.92 && (to * t - him).len() > 0.50 }
    pub(crate) fn lift(&mut self, i: usize, h: usize) { let m = &mut self.men[i]; m.tie = Some(h); m.wind = 0; m.back = false; m.go(Act::Lift); let to = self.under(i, h, 0.15); self.men[i].spot = to; self.say(Tell::Poke, 1.0, i); }
    /// where his blade has to go: a hand's breadth in front of the other's blade, where the shaft is low; seen from him
    fn under(&self, i: usize, h: usize, soon: f32) -> V2 {
        let (m, o) = (&self.men[i], &self.men[h]); let (f, l) = (V2::turned(o.face), V2::turned(o.face).left()); let at = |q: V3| o.p + l * q.x + f * q.z;
        let (top, tip) = match self.rods.get(h).copied().flatten() { Some((a, b)) => (at(a), at(b)), None => (o.p + f * 0.4, self.puck.flat()) }; let e = tip.mix(top, 0.70) - m.p + (o.v - m.v) * soon; let long = e.len(); let way = wrap(e.angle() - m.face).clamp(-1.25, 1.25); V2::turned(m.face + way) * (long + 0.14).clamp(0.75, 2.1)
    }
    /// how far two sticks are from each other
    fn sticks_apart(&self, i: usize, a: (V3, V3), h: usize, b: (V3, V3)) -> f32 {
        let at = |k: usize, q: V3| { let m = &self.men[k]; let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); let p = m.p + l * q.x + f * q.z; v3(p.x, q.y, p.y) }; let (a, b) = ((at(i, a.0), at(i, a.1)), (at(h, b.0), at(h, b.1))); let mut d = 9.0f32;
        for k in 0..=12 { let p = a.0.mix(a.1, k as f32 / 12.0); let e = b.1 + b.0 * -1.0; let t = ((p + b.0 * -1.0).dot(e) / e.dot(e).max(1e-4)).clamp(0.0, 1.0); d = d.min((p + b.0.mix(b.1, t) * -1.0).len()); } d
    }
    fn lifts(&mut self) {
        for i in 0..self.men.len() { if self.men[i].act == Act::Lift && self.men[i].t < 12 && let Some(h) = self.men[i].tie { let to = self.under(i, h, (9.0 - self.men[i].t as f32).max(0.0) * TICK + 0.03); self.men[i].spot = to; } }
        for i in 0..self.men.len() { if self.men[i].act != Act::Lift { continue; } let Some(h) = self.men[i].tie else { continue; }; let t = self.men[i].t; if t != 9 { if t > 14 { self.men[i].tie = None; } continue; } let (m, o) = (&self.men[i], &self.men[h]); if (m.p - o.p).len() > 2.1 || !o.standing() { continue; } if let (Some(Some(a)), Some(Some(b))) = (self.rods.get(i), self.rods.get(h)) && self.sticks_apart(i, *a, h, *b) > 0.34 { continue; }
            let has = self.holder == Some(h); let p = (0.58 + 0.55 * (m.card.hands - o.card.hands) + 0.15 * (m.card.check - 1.0)) * if o.act == Act::Shield { 0.55 } else { 1.0 } * if o.fresh > 0 { 0.5 } else { 1.0 }; let r = self.dice.next(); { let o = &mut self.men[h]; o.rap.v = v3(0.0, if r < p { 7.5 } else { 3.5 }, 0.0); o.rap.n = o.rap.n.wrapping_add(1); } self.say(Tell::Clack, 6.0, i);
            if has && r < p { let d = (self.men[i].p + V2::turned(self.men[i].face) * 1.2 - self.puck.flat()) * 1.2; let v = self.men[h].v * 0.7 + d; self.puck.send(v3(v.x, 0.0, v.y), 3.0); self.gone(h); self.men[h].rest = 26; self.men[i].rest = 0; self.men[i].tie = None; self.say(Tell::Pick, 1.0, i); } else if r > 0.93 { self.foul(i, h, if r > 0.975 { HIGH } else { HOOKING }, 0.55); } }
    }
    // ---------------------------------------------------------------- before the goal
    /// attacker and defender lean on each other for the place before the goalkeeper
    fn ties(&mut self) {
        let puck = self.puck.flat(); for i in 0..self.men.len() { let m = &self.men[i]; if m.act != Act::Lean { if m.tie.is_some() && m.act != Act::Lift { self.men[i].tie = None; } continue; } if m.kind & 2 == 0 { continue; } // once for both, from the defender's side
            let Some(k) = m.tie else { self.men[i].go(Act::Free); continue; }; let o = &self.men[k]; let s = o.attack(); let (pi, pk) = (m.p, o.p); let you = if self.you == i && !self.watch { Some(i) } else if self.you == k && !self.watch { Some(k) } else { None }; let wants = you.is_some_and(|y| { let m = &self.men[y]; m.pad.held & !m.before != 0 || m.t > 16 && m.pad.stick.len() > 0.6 }); let close = self.holder.is_none() && (puck - pi).len().min((puck - pk).len()) < 2.4 && self.puck.pace().len() < 14.0;
            let over = o.act != Act::Lean || o.tie != Some(i) || wants || close && m.t > 14 || m.t > 150 + (i as u16 * 37) % 90 || GOAL - pk.x * s > 8.0 || self.holder == Some(i) || self.holder == Some(k) || (pi - pk).len() > 1.6; if over { let r = self.dice.next(); for x in [i, k] { let m = &mut self.men[x]; m.tie = None; m.safe = m.safe.max(110); if m.act == Act::Lean { m.go(Act::Free); } } if r < 0.03 { self.foul(i, k, if r < 0.015 { CROSS } else { HOLDING }, 1.0); } continue; }
            // the defender between him and the goal, a shoulder in his back: the stronger one moves the other
            let u = (pk - pi).unit(); let gap = (pk - pi).len(); let d = strong(&self.men[i]) - strong(&self.men[k]); let (wi, wk) = (self.men[i].pad.stick, self.men[k].pad.stick); let push = u * (0.9 * d + 0.35 * self.dice.both()) + (wi + wk) * 0.35; let v = self.men[i].v.mix(self.men[k].v, 0.5) * 0.90 + push * 0.30; let v = if v.len() > 1.5 { v.unit() * 1.5 } else { v }; let pull = u * ((gap - 0.78) * 4.0); self.men[i].v = v + pull; self.men[k].v = v - pull;
            for x in [i, k] { let m = &mut self.men[x]; let to = if x == i { (pk - pi).angle() } else { (puck - pk).angle() }; m.face = wrap(m.face + wrap(to - m.face).clamp(-0.05, 0.05)); m.drive = m.face; m.push = 0.0; } }
        if self.tick % 12 != 0 { return; }
        for i in 0..self.men.len() { let m = &self.men[i]; if m.role == 0 || !m.free() || m.safe > 0 || m.leaving || self.holder == Some(i) || self.to == Some(i) { continue; } let s = m.attack(); let (pi, team) = (m.p, m.team); if GOAL + pi.x * s > 6.5 || GOAL + pi.x * s < 0.9 || pi.y.abs() > 3.3 || (puck - pi).len() < 3.2 || self.plans[team as usize].chase == Some(i) { continue; }
            let Some(k) = self.men.iter().enumerate().position(|(k, o)| o.team != team && o.role != 0 && o.free() && o.safe == 0 && self.holder != Some(k) && self.to != Some(k) && (o.p - pi).len() < 1.30 && o.v.len() < 3.5 && (k != self.you || self.watch || o.pad.stick.len() < 0.5) && (puck - o.p).len() > 3.0) else { continue; }; if i == self.you && !self.watch && m.pad.stick.len() > 0.5 { continue; }
            self.lean_on(i, k); return; }
    }
}
