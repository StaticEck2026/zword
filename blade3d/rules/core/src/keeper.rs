//! The goalkeepers. Nobody steers them. Measured in the classic: they stand almost two metres before the line, stay in the
//! middle until the puck is some fifteen metres away, then keep on the line from it to the goal, and hug the post when it is behind.
//! A save lasts half a second. What they stop is what the body covers at that moment: they can be beaten by being late or out of place.
use crate::{game::*, math::*, puck::*, rink::*};
use Kind::*;
/// the kinds of save; the number is the side: 1 his left (the catching glove), -1 his right (the blocker)
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Kind { Fly, Kick(i8), Stack(i8), Glove, Block, Body, Stick(i8), Dive }
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Part { Body, Pads, Glove, Blocker, Stick }
/// hands: to his left, and high
#[derive(Clone, Debug)]
pub struct Guard { pub glove: V2, pub block: V2, to: V2, seen: u32, age: u16, late: u16, off: V2, past: u32, pub held: u16, lead: f32, pub good: f32, pub far: f32 }
impl Guard { pub fn aim_at(&mut self, x: f32, h: f32) { self.to = v2(x, h); } }
impl Default for Guard { fn default() -> Guard { Guard { glove: GLOVE, block: BLOCK, to: GLOVE, seen: 0, age: 0, late: 0, off: v2(0.0, 0.0), past: 0, held: 0, lead: 0.1, good: 0.5, far: 0.0 } } }
pub const GLOVE: V2 = v2(0.50, 0.74);
pub const BLOCK: V2 = v2(-0.46, 0.60);
pub fn lasts(k: Kind) -> u16 { match k { Fly => 34, Kick(_) => 34, Stack(_) => 46, Glove => 26, Block => 30, Body => 26, Stick(_) => 34, Dive => 64 } }
/// how far one tick of the move is on its way, 0 to 1
pub fn grown(k: Kind, t: f32) -> f32 { let up = match k { Stack(_) => 13.0, Dive => 10.0, Stick(_) => 7.0, _ => 7.0 }; let n = lasts(k) as f32; ease(t / up) * (1.0 - ease((t - (n - 10.0)) / 10.0)) }
/// the place before the goal: how far out, how far to the side; for a puck so far out and so far to the side
pub fn stand(d: f32, y: f32) -> V2 {
    if d < 0.15 { return v2(0.48, 0.80 * if y.abs() > 0.5 { y.signum() } else { y / 0.5 }); }
    let far = d.hypot(y); let out = along(&[(1.5, 0.9), (4.0, 1.55), (9.0, 1.95), (30.0, 1.85)], far); let on = along(&[(15.0, 1.0), (27.0, 0.0)], far); let (a, b) = (out * d / far, out * y / far * on); let deep = (out * out - b * b).max(0.0).sqrt() * (1.0 - on) + a * on; let deep = deep.max(0.48); v2(deep, b.clamp(-0.80 - 0.35 * (deep - 0.5).clamp(0.0, 1.0), 0.80 + 0.35 * (deep - 0.5).clamp(0.0, 1.0)))
}
/// what is behind him there? across to his left, and high
pub fn cover(m: &Skater, x: f32, h: f32) -> Option<Part> {
    let g = &m.guard; let (kind, r) = if let Act::Save(k) = m.act { (Some(k), grown(k, m.t as f32)) } else { (None, 0.0) }; let q = x.abs(); let pad = SIZE;
    let near = |p: V2, r: f32| (v2(x, h) - p).len() < r + pad;
    if matches!(kind, Some(Dive)) { return if q < mix(0.36, 0.62, r) && h < mix(0.9, 0.42, r) { Some(Part::Body) } else { None }; }
    if let Some(Stack(s)) = kind { let y = x * s as f32; return if r > 0.25 && y > -0.35 && y < 0.35 + 1.05 * r && h < 0.52 { Some(Part::Pads) } else if q < 0.30 && h < mix(1.25, 0.75, r) { Some(Part::Body) } else if near(g.glove, 0.17) { Some(Part::Glove) } else { None }; }
    if near(g.glove, 0.175) { return Some(Part::Glove); } if (x - g.block.x).abs() < 0.17 + pad && (h - g.block.y).abs() < 0.21 + pad { return Some(Part::Blocker); }
    let sx = match kind { Some(Stick(s)) => 0.75 * r * s as f32, _ => 0.0 }; if (x - sx).abs() < 0.26 + pad && h < 0.14 && !matches!(kind, Some(Glove | Block | Body)) { return Some(Part::Stick); }
    let (left, right) = match kind { Some(Fly) => (mix(0.35, 0.74, r), mix(0.35, 0.74, r)), Some(Kick(s)) => { let (a, b) = (mix(0.35, 1.02, r), mix(0.35, 0.42, r)); if s > 0 { (a, b) } else { (b, a) } } _ => (0.35, 0.35) };
    let low = match kind { Some(Fly) => mix(0.62, 0.36, r), Some(Kick(_)) => mix(0.62, 0.40, r), _ => 0.62 }; let hole = if matches!(kind, Some(Fly)) { 0.07 * (1.0 - r) } else { 0.07 };
    if h < low + pad && x < left + pad && x > -right - pad && (q > hole || h > 0.45) { return Some(Part::Pads); }
    let top = match kind { Some(Fly) => mix(1.24, 1.06, r), Some(Body) => 1.36, _ => 1.24 }; if q < 0.29 + pad && h > 0.40 && h < top { return Some(Part::Body); } None
}
/// one tick of goalkeeping
pub fn tend(g: &mut Game, i: usize) {
    let s = g.men[i].attack(); let home = -s * GOAL; let puck = g.puck.flat(); let mine = g.holder == Some(i); let loose = g.holder.is_none(); let pace = match g.holder { Some(h) if h != i => g.men[h].v, None => g.puck.pace(), _ => v2(0.0, 0.0) }; let still = g.pause > 0 || g.draw > 0;
    { let m = &mut g.men[i]; m.t = m.t.saturating_add(1); m.rest = m.rest.saturating_sub(1); m.guard.age = m.guard.age.saturating_add(1); let over = match m.act { Act::Save(k) => m.t >= lasts(k) && !mine, Act::Pass => m.t >= 24, Act::Limber(_) => m.t >= 49, _ => false }; if over { m.act = Act::Free; m.t = 0; } if (g.tick + i as u64 * 9) % 24 == 0 { m.guard.lead = 0.06 + 0.10 * g.dice.next(); } }
    let (d, y) = ((puck.x - home) * s, puck.y); let foes = |g: &Game, p: V2| g.men.iter().filter(|o| o.team != g.men[i].team && o.role != 0 && o.standing()).map(|o| (o.p - p).len()).fold(99.0, f32::min);
    if mine && !still { hold(g, i); }
    let at = g.men[i].p; let kd = (at.x - home) * s; let act = g.men[i].act; let calm = matches!(act, Act::Free);
    // ---- nothing to do: he stands up, and now and then stretches
    { let (a, b, c) = (g.dice.next(), g.dice.next(), g.tick); let _ = c; let m = &mut g.men[i]; let to = if d > 34.0 { 1.0 } else if d < 24.0 { 0.0 } else { (d - 24.0) / 10.0 }; m.guard.far += (to - m.guard.far) * 0.04; if calm && !mine && (m.guard.far > 0.8 && a < 1.0 / 2000.0 || g.draw == 10 && g.spot.x == 0.0 && a < 0.4) { m.go(Act::Limber((b * 2.0) as u8)); } if matches!(m.act, Act::Limber(_)) && d < 24.0 { m.go(Act::Free); } }
    // ---- a shot
    let toward = -pace.x * s;
    if loose && !still && g.puck.netted == 0 && toward > 3.0 && d > kd - 0.1 {
        if g.men[i].guard.seen != g.shot {
            // seen a little late, and not quite where it goes
            let nerve = if g.law.solo.is_some() { 1.5 } else { 1.0 }; let quick = g.quick; let eyes = g.men.iter().enumerate().filter(|(k, o)| *k != i && *k != g.last && { let a = puck - at; let b = o.p - at; let t = b.dot(a) / a.dot(a).max(0.1); (0.1..0.9).contains(&t) && (b - a * t).len() < 0.5 }).count() as f32; let (a, b, c) = (g.dice.next(), g.dice.both() + g.dice.both(), g.dice.both() + g.dice.both()); let t = d / toward; let (y1, h1) = ((y + pace.y * t) * -s, g.puck.p.y + g.puck.v.y * t - 0.5 * GRAVITY * t * t); let best = g.men[i].card.sides[if h1 > 0.6 { 0 } else { 2 } + if y1 > 0.0 { 1 } else { 0 }]; let gd = &mut g.men[i].guard; let k = (1.25 - 0.5 * (gd.good + best)) * nerve;
            gd.seen = g.shot; gd.age = 0; gd.late = ((5.0 + 8.0 * a + if quick { 6.0 } else { 0.0 } + 3.0 * eyes.min(2.0)) * k) as u16; let wild = if quick { 0.21 } else { 0.14 } * k; gd.off = v2(b * wild, c * wild);
        }
        let tt = ((d - kd - 0.25) / toward).max(0.0); let tg = d / toward; let fall = |t: f32| (g.puck.p.y + g.puck.v.y * t - 0.5 * GRAVITY * t * t).max(0.0); let (yg, hg) = (y + pace.y * tg, fall(tg)); let gd = &g.men[i].guard;
        if calm && yg.abs() < 1.15 && hg < 1.45 && tt < 0.75 && gd.age >= gd.late {
            let left = V2::turned(g.men[i].face).left(); let hit = v2(puck.x + pace.x * tt, puck.y + pace.y * tt); let x = (hit - at).dot(left) + gd.off.x; let h = (fall(tt) + gd.off.y).max(0.0); let e = if x > 0.0 { 1 } else { -1 }; let slow = pace.len() < 9.0;
            let k = if h > 0.60 { if x > 0.24 { Glove } else if x < -0.24 { Block } else { Body } } else if x.abs() < 0.50 { if slow && h < 0.15 { Stick(e) } else { Fly } } else if x.abs() < 1.0 { Kick(e) } else if tt > 0.12 { Stack(e) } else { Kick(e) };
            let m = &mut g.men[i]; m.guard.to = v2(x, h); m.act = Act::Save(k); m.t = 0; m.v = m.v * 0.6 + left * match k { Stack(q) => 4.6 * q as f32, Kick(q) => 1.5 * q as f32, _ => x.clamp(-0.4, 0.4) * 2.0 };
        }
    }
    // ---- a puck that lies there
    if loose && !still && g.puck.p.y < 0.5 && g.puck.netted == 0 {
        let q = puck - at; let l = q.len(); let foe = foes(g, puck); let slow = pace.len() < 8.0; let awake = calm || matches!(act, Act::Save(_)) && g.men[i].t > 16 && !matches!(act, Act::Save(Dive));
        if awake && slow && l < 1.75 && d > -0.05 && foe < 3.2 && g.dice.next() < 0.16 { let m = &mut g.men[i]; m.act = Act::Save(Dive); m.t = 0; m.v = q.unit() * (l * 3.0).min(4.5); m.face = q.angle(); }
        else if l < 0.95 && pace.len() < 14.0 && (calm && foe >= 3.2 || matches!(act, Act::Save(Dive)) && g.men[i].t > 5) && g.men[i].rest == 0 { g.keep(i); }
    }
    // ---- the stick at a puck that comes too near
    if let Some(h) = g.holder && h != i && g.men[h].team != g.men[i].team && !still {
        let q = puck - at; let front = wrap(q.angle() - g.men[i].face).abs() < 1.1;
        if calm && q.len() < 1.9 && front && g.dice.next() < 0.035 { let left = V2::turned(g.men[i].face).left(); let m = &mut g.men[i]; m.act = Act::Save(Stick(if q.dot(left) > 0.0 { 1 } else { -1 })); m.t = 0; }
        if let Act::Save(Stick(_)) = g.men[i].act && (4..14).contains(&g.men[i].t) && q.len() < 1.55 && front && g.dice.next() < 0.085 { let away = v2(q.unit().x, q.unit().y + 0.6 * y.signum()).unit(); g.loose(h, away * 5.0); g.shot += 1; g.say(Tell::Save, 8.0, i); }
    }
    // ---- where to be
    let after = calm && loose && !still && pace.len() < 7.0 && d > -0.2 && d < 6.0 && y.abs() < 5.0 && (puck - at).len() < foes(g, puck) - 0.6 && (puck - at).len() < 3.4;
    let m = &mut g.men[i]; let lead = m.guard.lead; let (ld, ly) = (d + pace.x * s * lead, y + pace.y * lead); let mut to = stand(ld, ly); if mine { to = v2(kd.clamp(0.9, 2.6), at.y.clamp(-1.4, 1.4)); }
    if g.draw > 0 { to = stand(d, y); } let mut to = v2(home + s * to.x, to.y); if after { to = puck; }
    let q = to - at; let (top, push) = match m.act { Act::Free | Act::Hold => (if after || q.len() > 1.6 { 6.4 } else { 3.5 }, 24.0), Act::Pass => (0.5, 10.0), Act::Save(Glove | Block | Body | Stick(_)) => (1.6, 9.0), _ => (0.0, 0.0) };
    if top > 0.0 { let w = q * 6.5; let w = if w.len() > top { w.unit() * top } else { w }; let c = w - m.v; let l = c.len(); m.v = if l > push * TICK { m.v + c * (push * TICK / l) } else { w }; } else { let l = m.v.len(); if l > 0.0 { m.v = m.v * ((l - 7.5 * TICK).max(0.0) / l); } }
    m.p += m.v * TICK; if (m.p.x - home) * s < -0.25 { m.p.x = home - s * 0.25; m.v.x = 0.0; } let fwd = if s > 0.0 { 0.0 } else { std::f32::consts::PI }; let see = puck - m.p; let look = if mine || see.len() < 0.4 { 0.0 } else { wrap(see.angle() - fwd).clamp(-1.45, 1.45) }; let look = if d < 0.0 { look.clamp(-1.15, 1.15) } else { look }; let old = m.face;
    if !matches!(m.act, Act::Save(_)) || matches!(m.act, Act::Save(Stick(_))) { let want = fwd + look; m.face += wrap(want - m.face).clamp(-6.5 * TICK, 6.5 * TICK); } m.face = wrap(m.face); m.turning = mix(m.turning, wrap(m.face - old) / TICK, 0.25);
    let q = m.v.len(); m.push = (q / 3.0).min(1.0); if q > 0.3 { m.beat += (0.7 + 0.28 * q) * TICK; } m.back = false; m.drive = m.face;
    // hands on their way
    let (a, b) = match m.act { Act::Save(Glove) => (v2(m.guard.to.x.clamp(-0.1, 1.02), m.guard.to.y.clamp(0.25, 1.42)), v2(-0.50, 0.70)), Act::Save(Block) => (v2(0.44, 0.86), v2(m.guard.to.x.clamp(-0.98, 0.1), m.guard.to.y.clamp(0.3, 1.38))), Act::Save(Body) => (v2(0.24, 0.92), v2(-0.34, 0.84)), Act::Save(Fly) => (v2(0.52, 0.56 + 0.3 * (m.guard.to.y - 0.2).clamp(0.0, 0.5)), v2(-0.52, 0.52)), Act::Save(Kick(_)) => (v2(0.60, 0.55), v2(-0.56, 0.50)), Act::Save(Stack(e)) => (v2(0.62 * e as f32 + 0.1, 0.72), v2(-0.45, 0.40)), Act::Save(Dive) => (v2(0.16, 0.12), v2(-0.34, 0.14)), Act::Hold => (v2(0.15, 0.98), v2(-0.44, 0.66)), _ => (GLOVE, BLOCK) };
    let gd = &mut m.guard; for (h, to, v) in [(&mut gd.glove, a, 4.6), (&mut gd.block, b, 4.1)] { let q = to - *h; let l = q.len(); let by = v * TICK * if matches!(m.act, Act::Save(_)) { 1.0 } else { 0.5 }; *h = if l <= by { to } else { *h + q * (by / l) }; }
}
/// the puck passes from `was` to where it is now: does he stop it?
pub fn stop(g: &mut Game, i: usize, was: V3) {
    if g.puck.netted != 0 || g.men[i].rest > 0 || g.men[i].guard.past == g.shot + 1 { return; } let m = &g.men[i]; let f = V2::turned(m.face); let l = f.left(); let q = |p: V3| { let d = v2(p.x, p.z) - m.p; (d.dot(f), d.dot(l), p.y) }; let (a, b) = (q(was), q(g.puck.p)); let pace = g.puck.v.len(); let front = 0.24;
    if a.0 > front && b.0 <= front {
        let k = (a.0 - front) / (a.0 - b.0); let (x, h) = (mix(a.1, b.1, k), mix(a.2, b.2, k)); if x.abs() > 1.6 { return; }
        let part = cover(m, x, h); // between the legs: open, but he closes them more often than not
        let part = if part.is_none() && x.abs() < 0.08 && h < 0.46 && g.dice.next() < 0.68 { Some(Part::Pads) } else { part }; // not seen in time, it slips past an arm or a skate now and then; never through the middle of him
        let blind = m.guard.age < m.guard.late; let leak = 0.03 + if blind && (x.abs() > 0.17 || h < 0.4) { if g.quick { 0.34 } else { 0.13 } } else { 0.0 };
        if let Some(p) = part && g.dice.next() > leak { let to = m.p + f * (front + 0.04) + l * x; g.puck.p = v3(to.x, h, to.y); saved(g, i, p, x, pace); } else { g.men[i].guard.past = g.shot + 1; } return;
    }
    if b.0.hypot(b.1) < 0.36 && b.2 < 1.15 { let d = v2(b.0, b.1).unit(); let n = f * d.x + l * d.y; let to = m.p + n * 0.37; g.puck.p.x = to.x; g.puck.p.z = to.y; let v = g.puck.pace() - m.v; let into = -v.dot(n); if into > 0.0 { let v = g.puck.pace() + n * (into * 1.25); g.puck.v.x = v.x * 0.7; g.puck.v.z = v.y * 0.7; if into > 5.0 { g.say(Tell::Save, into, i); g.shot += 1; } } }
}
fn saved(g: &mut Game, i: usize, part: Part, x: f32, pace: f32) {
    let m = &g.men[i]; let f = V2::turned(m.face); let l = f.left(); let e = if x.abs() < 0.12 { g.dice.both().signum() } else { x.signum() }; let r = g.dice.next(); let sure = 0.75 + 0.25 * m.guard.good; let v0 = g.men[i].v; g.saves[g.men[i].team as usize] += 1; let (r1, r2) = (g.dice.next(), g.dice.both());
    if matches!(part, Part::Glove) && r < sure * if pace < 34.0 { 0.95 } else { 0.75 } || matches!(part, Part::Body) && r < sure * if pace < 25.0 { 0.75 } else { 0.35 } || pace < 7.0 && r < 0.6 { g.keep(i); return; }
    // back into play: the pads send it aside, the blocker into the corner, the chest drops it before him
    let (out, side, up) = match part { Part::Glove => (1.0, 0.8 * r2, 0.5), Part::Body => (1.2 + 1.5 * r1, 1.4 * r2, 0.0), Part::Pads => (2.2 + 0.10 * pace * r1, e * (1.0 + 0.16 * pace * r1), 0.0), Part::Blocker => (2.0, -(2.5 + 0.22 * pace * (0.5 + 0.5 * r1)), 1.5), Part::Stick => (1.0 + 0.05 * pace, e * (3.0 + 0.2 * pace * r1), 0.4) };
    let v = f * out + l * side + v0 * 0.5; g.puck.v = v3(v.x, up, v.y); g.puck.spin = 12.0; g.to = None; g.shot += 1; g.quick = false; g.say(Tell::Save, pace, i); let gd = &mut g.men[i].guard; gd.past = 0;
    if !matches!(g.men[i].act, Act::Save(_)) { let m = &mut g.men[i]; m.act = Act::Save(match part { Part::Pads => Fly, Part::Glove => Glove, Part::Blocker => Block, Part::Stick => Stick(e as i8), Part::Body => Body }); m.t = 4; } g.men[i].rest = 8;
}
/// he has it: wait for a free man, or keep it until the whistle
fn hold(g: &mut Game, i: usize) {
    let m = &mut g.men[i]; m.guard.held += 1; let held = m.guard.held; let down = matches!(m.act, Act::Save(Dive | Stack(_) | Fly)); if !down && m.act != Act::Hold && m.t > 14 { m.act = Act::Hold; m.t = 0; } let (at, team) = (m.p, m.team);
    let gap = |p: V2| g.men.iter().filter(|o| o.team != team && o.role != 0).map(|o| (o.p - p).len()).fold(99.0, f32::min); let foe = gap(at);
    if held > 34 && (foe < 2.6 || down) || held > 170 { g.frozen(i); return; } if held < 48 { return; }
    let s = g.men[i].attack(); let mut best = None; let mut most = 2.6;
    for (k, o) in g.men.iter().enumerate() { if k == i || o.team != team || !o.standing() || o.role == 0 { continue; } let d = o.p - at; let l = d.len(); if !(3.5..24.0).contains(&l) { continue; } let u = d.unit(); let lane = g.men.iter().filter(|q| q.team != team && q.role != 0).map(|q| { let e = q.p - at; let t = e.dot(u); if t < 0.5 || t > l + 1.0 { 9.0 } else { (e - u * t).len() } }).fold(9.0, f32::min); if lane < 1.3 || d.x * s < 0.5 { continue; } let v = gap(o.p).min(7.0) + lane.min(3.0) * 0.4 - l * 0.08; if v > most { most = v; best = Some(k); } }
    if let Some(k) = best { let d = (g.men[k].p - at).unit(); g.men[i].face = d.angle(); let p = at + d * 1.0; g.puck.p = v3(p.x, 0.0, p.y); g.men[i].guard.held = 0; g.send(i, Some(k), d); g.men[i].rest = 40; }
}
impl Game {
    /// the puck is his
    pub fn keep(&mut self, i: usize) { self.holder = Some(i); self.to = None; self.puck.v = v3(0.0, 0.0, 0.0); self.puck.spin = 0.0; self.shot += 1; let m = &mut self.men[i]; m.guard.held = 0; if m.act == Act::Free { m.act = Act::Hold; m.t = 0; } self.say(Tell::Caught, 1.0, i); }
    /// where he holds it
    pub fn in_glove(&self, i: usize) -> V3 { let m = &self.men[i]; let f = V2::turned(m.face); let l = f.left(); if matches!(m.act, Act::Save(Dive)) { let p = m.p + f * 0.72 + l * 0.10; return v3(p.x, 0.0, p.y); } let p = m.p + f * 0.40 + l * m.guard.glove.x; v3(p.x, m.guard.glove.y, p.y) }
}
