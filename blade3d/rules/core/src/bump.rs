//! Two men meet: weight times speed decides. The one thing that passes between them is a push, the same for both; what it does to each
//! depends on how heavy he is, whether he saw it coming, how he stands and how much breath he has left. From that it follows who only
//! feels it, who is turned round, who goes down, and that a light man who runs into a heavy one comes off worse himself.
use crate::{game::*, math::*};
/// metres a second of a push that a man just bears before he sways, stumbles, falls
pub const SWAY: f32 = 4.3;
pub const STUMBLE: f32 = 5.1;
pub const FALL: f32 = 6.3;
/// a push still on its way into his body: how fast it makes him, how high up it met him, how far to his left
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Jolt { pub v: V2, pub high: f32, pub side: f32, pub n: u32 }
/// a knock on his stick, as a speed in the rink (y up)
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Rap { pub v: V3, pub n: u32 }
impl Skater {
    pub(crate) fn jolted(&mut self, v: V2, high: f32, at: V2) { let side = at.dot(V2::turned(self.face).left()); self.jolt = Jolt { v, high, side, n: self.jolt.n.wrapping_add(1) }; }
    /// how well he bears a push that comes along `dir`; 1 is a good stance, seen from in front
    pub fn firm(&self, dir: V2) -> f32 {
        let see = -dir.dot(V2::turned(self.face)); let front = if see > 0.0 { mix(0.90, 1.05, see) } else { mix(0.90, 0.68, -see) };
        let stance = match self.act { Act::Burst => 1.35, Act::Shield => 1.50, Act::Stop => 1.08, Act::Hip => 1.3, Act::Wind | Act::Shot | Act::Pass | Act::Flip => 0.76, Act::Drag | Act::Saucer | Act::Reverse | Act::Leave | Act::Poke | Act::Hook => 0.86, Act::Reel | Act::Recoil | Act::Spin | Act::Joy => 0.68, _ => 1.0 };
        // on a hard curve he already leans: from outside it holds him, from inside it takes him off his feet
        let lean = V2::turned(self.face).left() * (self.turning.clamp(-3.0, 3.0) * (self.v.len() / 9.0).min(1.0) / 3.0); let curve = 1.0 - 0.18 * lean.dot(dir); front * stance * curve * mix(0.84, 1.0, self.breath.clamp(0.0, 1.0)) * self.card.check.sqrt()
    }
}
impl Game {
    /// `n`: from the first to the second, `close`: how fast they come together
    pub(crate) fn clash(&mut self, i: usize, k: usize, n: V2, close: f32) {
        let (a, b) = (&self.men[i], &self.men[k]); let foe = a.team != b.team; let keeper = a.role == 0 || b.role == 0; let (wa, wb) = (a.card.weight, b.card.weight); let hard = |m: &Skater, to: V2| m.act == Act::Burst && m.v.dot(to) > 4.0; let (ha, hb) = (foe && hard(a, n), foe && hard(b, -n));
        // the push they share: it stops them and throws them back a little; who drives with his legs puts more into it
        let drive = if ha || hb { 1.10 } else { 1.0 }; let calm = !foe && self.pause > 0; let j = close * 1.25 * drive * wa * wb / (wa + wb); let t = n.left(); let slide = (a.v - b.v).dot(t); let rub = slide.clamp(-0.16 * j / wa, 0.16 * j / wa) * wa.min(wb) / wa; let push = n * j + t * if calm { 0.0 } else { rub * wa };
        let (da, db) = (push * (-1.0 / wa), push * (1.0 / wb)); self.men[i].v += da; self.men[k].v += db; let high = if ha || hb { 1.15 } else { 1.05 }; let mid = self.men[i].p.mix(self.men[k].p, 0.5); let (pa, pb) = (self.men[i].p, self.men[k].p); if close > if calm { 3.0 } else { 1.2 } { self.men[i].jolted(da, high, mid - pa); self.men[k].jolted(db, high, mid - pb); }
        // mates and goalkeepers look out for each other
        if !foe || keeper { if close > 3.0 { self.say(Tell::Bump, close, if ha || !hb { i } else { k }); } return; }
        // nobody who does not mean it puts his weight behind it: both turn a shoulder away
        let luck = |d: &mut Dice| 1.0 + 0.09 * d.both(); let meant = |by: bool, m: &Skater| if by { 1.27 * m.card.check } else { 0.40 }; let (la, lb) = (luck(&mut self.dice), luck(&mut self.dice)); let (a, b) = (&self.men[i], &self.men[k]); let feel = self.weight;
        let has = |q: usize| if self.holder == Some(q) { 1.08 } else { 1.0 }; let fa = da.len() * if ha && !hb { 0.50 } else { meant(hb, b) } / (a.firm(-n) * has(i)) * la * feel; let fb = db.len() * if hb && !ha { 0.50 } else { meant(ha, a) } / (b.firm(n) * has(k)) * lb * feel;
        // who gave, who took
        let (by, on, dir, got, back) = if ha && !hb || ha == hb && fb / FALL >= fa / FALL { (i, k, n, fb, fa) } else { (k, i, -n, fa, fb) }; let check = ha || hb; let had = self.holder == Some(on) || self.to == Some(on) || self.last == on && (self.puck.flat() - self.men[on].p).len() < 3.5; let past = slide.abs() > close * 1.1;
        if got > FALL && !(past && got < FALL * 1.25) { self.knock(on, dir, close * (got / FALL).clamp(0.85, 1.25)); self.count(by, on, close, had); if back > FALL { self.knock(by, -dir, close * 0.8); } else if back > STUMBLE { self.men[by].go(Act::Recoil); } else { self.follow(by, on); } return; }
        if got > STUMBLE { self.stagger(on, dir); if back > STUMBLE && !check { self.stagger(by, -dir); } else { self.follow(by, on); } self.men[on].fresh = self.men[on].fresh.max(18); if check { self.temper(by, on, close * 0.7); } self.time.stats[self.men[by].team as usize].hits += 1; self.say(Tell::Check, close * 0.7, by); return; }
        // he stands like a wall, and it is the other one who bounces off
        if check && back > FALL * 1.15 { self.knock(by, -dir, close * 0.8); self.say(Tell::Check, close * 0.7, on); return; }
        if check && close > 3.0 { if self.men[by].free() || self.men[by].act == Act::Burst { self.men[by].go(Act::Recoil); } self.men[on].fresh = self.men[on].fresh.max(16); self.say(Tell::Bump, close, on); return; }
        // running into the man with the puck does not take it off him: that needs a check. The other one comes off worse
        for (q, f) in [(i, fa), (k, fb)] { if f > SWAY { if self.holder == Some(q) { self.men[q].fresh = self.men[q].fresh.max(24); } else if self.men[q].free() { self.men[q].kind = 0; self.men[q].go(Act::Reel); } } } if close > 3.0 { self.say(Tell::Bump, close, if self.holder == Some(k) { k } else { i }); }
    }
    fn count(&mut self, by: usize, on: usize, close: f32, had: bool) { self.fair(by, on, close, had); self.temper(by, on, close); self.time.stats[self.men[by].team as usize].hits += 1; self.say(Tell::Check, close, by); }
    /// Into the boards: they give a little and throw him back with about a quarter of it, along them he is slowed by what he rubs off. He takes
    /// it with the shoulder; headlong it makes him stagger.
    pub(crate) fn against(&mut self, i: usize, inw: V2, into: f32) {
        let m = &mut self.men[i]; let back = along(&[(0.0, 0.03), (2.5, 0.05), (5.0, 0.20), (9.0, 0.27), (14.0, 0.22)], into); let t = inw.left(); let slide = m.v.dot(t); let j = into * (1.0 + back); let rub = -slide.clamp(-0.12 * j, 0.12 * j); let dv = inw * j + t * if into > 2.5 { rub } else { 0.0 }; m.v += dv; if into < 2.5 { return; }
        let low = m.low; let face = V2::turned(m.face).dot(-inw); if m.standing() { m.jolted(dv * 0.62, 1.22, inw * -0.35); } else { let _ = low; } if into > 10.5 && face > 0.5 && m.free() && self.holder != Some(i) { self.men[i].kind = 32; self.men[i].go(Act::Reel); } self.say(Tell::Against, into, i);
    }
    // ---------------------------------------------------------------- the edges
    /// Steel holds on good ice up to a point; on a hard bend or a hard stop, on ice that is chewed up, with no breath left, now and then it lets go
    pub(crate) fn edges(&mut self) {
        if self.pause > 0 || self.draw > 0 || self.law.solo.is_some() || self.play.is_some() { return; }
        for i in 0..self.men.len() { let m = &self.men[i]; if m.role == 0 || !matches!(m.act, Act::Free | Act::Stop | Act::Burst) || m.safe > 0 { continue; } let pace = m.v.len(); if pace < 7.0 { continue; } let pull = if m.act == Act::Stop { if m.t > 12 { continue; } 15.0 } else { pace * m.turning.abs() }; if pull < 13.0 { continue; }
            let ground = self.wear.at(m.p); let mut odds = 0.000016 * ((pull - 13.0) / 8.0).min(1.5) * (0.35 + 1.9 * ground * ground) * mix(2.2, 1.0, m.breath) * (1.5 - m.card.agile).clamp(0.3, 1.4) * self.slips; if self.holder == Some(i) { odds *= 0.25; } if i == self.you { odds *= if self.watch { 1.0 } else { 0.3 }; } if self.dice.next() < odds { self.slip(i); } }
    }
    /// his edge lets go: the skates run out from under him, outwards
    pub fn slip(&mut self, i: usize) {
        let m = &self.men[i]; let s = if m.turning.abs() > 0.3 { m.turning.signum() } else if self.dice.next() < 0.5 { 1.0 } else { -1.0 }; let out = V2::turned(m.face).left() * -s; if self.holder == Some(i) { let v = self.men[i].v * 0.15; self.loose(i, v); } let m = &mut self.men[i]; m.blow = out * (m.v.len() * 0.6); m.low = true; m.slid = true; m.go(Act::Down { back: false }); m.push = 0.0; if i == self.you { self.aim = None; } self.say(Tell::Slip, self.men[i].v.len(), i);
    }
    // ---------------------------------------------------------------- the sticks
    /// wood and carbon have an end: he looks at what is left of it
    pub(crate) fn snaps(&mut self, i: usize) { let m = &mut self.men[i]; if m.kit & 1 != 0 || m.role == 0 { return; } m.kit |= 1; m.bare = 1; self.say(Tell::Snap, 1.0, i); }
    /// Shafts of two opponents that meet between one tick and the next: they ring, both are thrown apart, and very rarely one of them gives
    pub(crate) fn rattle(&mut self) {
        let n = self.men.len(); if self.rods.len() < n { self.lay.clear(); return; } let now: Vec<_> = (0..n).map(|i| { let m = &self.men[i]; if m.outside() || !m.standing() || m.kit & 1 != 0 { return None; } let (f, l) = (V2::turned(m.face), V2::turned(m.face).left()); self.rods[i].map(|(a, b)| { let g = |v: V3| { let q = m.p + l * v.x + f * v.z; v3(q.x, v.y, q.y) }; (g(a), g(b)) }) }).collect();
        let was = std::mem::replace(&mut self.lay, now.clone()); self.knock_rest = self.knock_rest.saturating_sub(1); if was.len() != n || self.knock_rest > 0 || self.pause > 0 { return; }
        for i in 0..n { for k in i + 1..n { if self.men[i].team == self.men[k].team || (self.men[i].p - self.men[k].p).len() > 3.4 { continue; } let (Some(a0), Some(b0), Some(a1), Some(b1)) = (was[i], was[k], now[i], now[k]) else { continue; };
            if (a1.1 - a0.1).len() > 0.9 || (b1.1 - b0.1).len() > 0.9 { continue; }
            // did they pass through each other? Which side one is on of the other turns over
            let side = |a: (V3, V3), b: (V3, V3)| { let (s, t, d) = nearest(a, b); let c = (a.1 - a.0).cross(b.1 - b.0); (s, t, d.len(), d.dot(c).signum()) }; let (o, p) = (side(a0, b0), side(a1, b1)); let inner = |q: f32| q > 0.02 && q < 0.98; let through = o.3 != p.3 && inner(p.0) && inner(p.1) && inner(o.0) && inner(o.1); if !through && p.2 > 0.030 { continue; }
            let at = |a: (V3, V3), s: f32| a.0.mix(a.1, s); let v = ((at(a1, p.0) - at(a0, p.0)) - (at(b1, p.1) - at(b0, p.1))) * 60.0; let close = v.len(); if close < 2.6 { continue; } self.knock_rest = 14;
            let (wa, wb) = (self.men[i].card.power, self.men[k].card.power); let w = wb / (wa + wb); let ra = &mut self.men[i].rap; ra.v = v * (-1.3 * w); ra.n = ra.n.wrapping_add(1); let rb = &mut self.men[k].rap; rb.v = v * (1.3 * (1.0 - w)); rb.n = rb.n.wrapping_add(1); self.say(Tell::Clack, close, if self.men[i].v.len() > self.men[k].v.len() { i } else { k });
            if close > 9.0 && self.law.solo.is_none() && self.play.is_none() && self.dice.next() < 0.012 * self.brittle { let q = if self.dice.next() < 0.5 { i } else { k }; self.snaps(q); } return; } }
    }
    /// without one he cannot play: to the bench, where the next man has one
    pub(crate) fn bare_hands(&mut self) {
        if self.law.fight.is_some() { return; } for i in 0..self.men.len() { let m = &mut self.men[i]; if m.bare == 0 || m.kit & 1 == 0 { m.bare = 0; continue; } m.bare = m.bare.saturating_add(1); if self.holder == Some(i) { self.loose(i, v2(0.0, 0.0)); }
            if i == self.you && self.men[i].bare == 14 { self.anybody(); } if self.men[i].bare > 16 && self.you != i && !self.men[i].outside() && !self.men[i].banned { self.men[i].leaving = true; } }
    }
}
/// two bars: how far along each they are nearest, and from the one to the other there
pub fn nearest(a: (V3, V3), b: (V3, V3)) -> (f32, f32, V3) {
    let (u, v, w) = (a.1 - a.0, b.1 - b.0, a.0 - b.0); let (uu, uv, vv, uw, vw) = (u.dot(u).max(1e-6), u.dot(v), v.dot(v).max(1e-6), u.dot(w), v.dot(w)); let d = uu * vv - uv * uv; let mut s = if d > 1e-6 { ((uv * vw - vv * uw) / d).clamp(0.0, 1.0) } else { 0.5 }; let t = ((uv * s + vw) / vv).clamp(0.0, 1.0); s = ((uv * t - uw) / uu).clamp(0.0, 1.0); (s, t, b.0 + v * t - a.0 - u * s)
}
