//! The goalkeepers. Nobody steers them. Measured in the classic: they stand almost two metres before the line, stay in the
//! middle until the puck is some fifteen metres away, then keep on the line from it to the goal, and hug the post when it is behind.
//! A save lasts half a second. What they stop is what the body covers at that moment: they can be beaten by being late or out of place.
use crate::{game::*, math::*, puck::*, rink::*};
use Kind::*;
/// the kinds of save; the number is the side: 1 his left (the catching glove), -1 his right (the blocker)
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Kind { Fly, Kick(i8), Stack(i8), Glove, Block, Body, Stick(i8), Dive,
    /// everything out, close up; the splits; across on his knees; thrown sideways with the arm out; the stick flat on the ice; on one knee against the post
    Spread, Split(i8), Slide(i8), Lunge(i8), Paddle, Post(i8) }
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Part { Body, Pads, Glove, Blocker, Stick }
/// hands: to his left, and high
#[derive(Clone, Debug)]
pub struct Guard { pub glove: V2, pub block: V2, to: V2, seen: u32, age: u16, late: u16, off: V2, pub past: u32, pub held: u16, lead: f32, pub good: f32, pub far: f32 }
impl Guard { pub fn aim_at(&mut self, x: f32, h: f32) { self.to = v2(x, h); } }
impl Default for Guard { fn default() -> Guard { Guard { glove: GLOVE, block: BLOCK, to: GLOVE, seen: 0, age: 0, late: 0, off: v2(0.0, 0.0), past: 0, held: 0, lead: 0.1, good: 0.5, far: 0.0 } } }
pub const GLOVE: V2 = v2(0.50, 0.74);
pub const BLOCK: V2 = v2(-0.46, 0.60);
pub fn lasts(k: Kind) -> u16 { match k { Fly => 34, Kick(_) => 34, Stack(_) => 46, Glove => 26, Block => 30, Body => 26, Stick(_) => 34, Dive => 64, Spread => 44, Split(_) => 46, Slide(_) => 40, Lunge(_) => 58, Paddle => 42, Post(_) => 24 } }
/// down, but still able to do something about the next one
fn low(k: Kind) -> bool { matches!(k, Fly | Slide(_) | Spread | Paddle | Post(_) | Stick(_)) }
/// how far one tick of the move is on its way, 0 to 1
pub fn grown(k: Kind, t: f32) -> f32 { let up = match k { Stack(_) => 13.0, Dive => 10.0, Lunge(_) => 9.0, Split(_) => 8.0, _ => 7.0 }; let n = lasts(k) as f32; ease(t / up) * (1.0 - ease((t - (n - 10.0)) / 10.0)) }
/// the place before the goal: how far out, how far to the side; for a puck so far out and so far to the side
pub fn stand(d: f32, y: f32) -> V2 {
    if d < 0.15 { return v2(0.48, 0.80 * if y.abs() > 0.5 { y.signum() } else { y / 0.5 }); }
    let far = d.hypot(y); let out = along(&[(1.5, 0.9), (4.0, 1.55), (9.0, 1.95), (30.0, 1.85)], far); let on = along(&[(15.0, 1.0), (27.0, 0.0)], far); let (a, b) = (out * d / far, out * y / far * on); let deep = (out * out - b * b).max(0.0).sqrt() * (1.0 - on) + a * on; let deep = deep.max(0.48); v2(deep, b.clamp(-0.80 - 0.35 * (deep - 0.5).clamp(0.0, 1.0), 0.80 + 0.35 * (deep - 0.5).clamp(0.0, 1.0)))
}
/// how he reads it (mind::KEEPERS): out to meet a shot from far when nobody is free beside it, deep when it can go across; `free`: the most
/// dangerous one without the puck, as distance and side
pub fn read(d: f32, y: f32, free: Option<(f32, f32)>, good: f32) -> V2 {
    if d < 0.15 { return stand(d, y); } let far = d.hypot(y).max(0.1); let risk = free.map_or(0.0, |q| { let l = q.0.hypot(q.1); ((11.0 - l) / 7.0).clamp(0.0, 1.0) * ((q.1 - y).abs() / 4.0 - 0.25).clamp(0.0, 1.0) }); let out = along(&[(1.5, 0.85), (4.0, 1.55), (8.0, 2.25), (14.0, 2.45), (22.0, 1.95), (30.0, 1.85)], far) * mix(0.94, 1.06, good) * (1.0 - 0.42 * risk); let on = along(&[(17.0, 1.0), (28.0, 0.0)], far); let (a, b) = (out * d / far, out * y / far * on); let b = b + free.map_or(0.0, |q| (q.1 - y).clamp(-1.0, 1.0) * 0.10 * risk); let deep = ((out * out - b * b).max(0.0).sqrt() * (1.0 - on) + a * on).max(0.48); let w = 0.80 + 0.40 * (deep - 0.5).clamp(0.0, 1.4); v2(deep, b.clamp(-w, w))
}
/// how many stand between him and the puck
fn before(g: &Game, i: usize) -> f32 { let at = g.men[i].p; let a = g.puck.flat() - at; g.men.iter().enumerate().filter(|(k, o)| *k != i && *k != g.last && g.holder != Some(*k) && o.role != 0 && { let b = o.p - at; let t = b.dot(a) / a.dot(a).max(0.1); (0.1..0.9).contains(&t) && (b - a * t).len() < 0.55 }).count() as f32 }
/// what is behind him there? across to his left, and high
pub fn cover(m: &Skater, x: f32, h: f32) -> Option<Part> {
    let g = &m.guard; let (kind, r) = if let Act::Save(k) = m.act { (Some(k), grown(k, m.t as f32)) } else { (None, 0.0) }; let q = x.abs(); let pad = SIZE;
    let near = |p: V2, r: f32| (v2(x, h) - p).len() < r + pad; let arm = |a: V2, b: V2, r: f32| { let w = b - a; let t = ((v2(x, h) - a).dot(w) / w.dot(w).max(1e-4)).clamp(0.0, 1.0); (v2(x, h) - a - w * t).len() < r + pad }; let hand = |s: f32| if s > 0.0 { (g.glove, Part::Glove) } else { (g.block, Part::Blocker) };
    match kind {
        Some(Lunge(s)) => { let y = x * s as f32; let (p, w) = hand(s as f32); return if near(p, 0.20) { Some(w) } else if y > -0.55 && y < 0.45 + 0.85 * r && h < mix(0.60, 0.46, r) { Some(Part::Body) } else if q < 0.28 && h < mix(1.2, 0.6, r) { Some(Part::Body) } else { None }; }
        Some(Split(s)) => { let y = x * s as f32; let (p, w) = hand(s as f32); return if near(p, 0.18) { Some(w) } else if near(hand(-s as f32).0, 0.17) { Some(hand(-s as f32).1) } else if y > -mix(0.35, 0.62, r) && y < mix(0.35, 1.28, r) && h < mix(0.60, 0.33, r) { Some(Part::Pads) } else if (x - 0.12 * r * s as f32).abs() < 0.29 + pad && h < mix(1.24, 0.98, r) { Some(Part::Body) } else { None }; }
        Some(Spread) => { for s in [1.0f32, -1.0] { let (p, w) = hand(s); if near(p, 0.18) { return Some(w); } if arm(v2(0.22 * s, 0.86), p, 0.09) { return Some(w); } } return if q < mix(0.35, 1.02, r) + pad && h < mix(0.62, 0.32, r) + pad && q > 0.05 * (1.0 - r) { Some(Part::Pads) } else if q < 0.31 + pad && h < mix(1.24, 1.08, r) { Some(Part::Body) } else { None }; }
        Some(Paddle) => { return if q < 0.98 && h < 0.17 { Some(Part::Stick) } else if near(g.glove, 0.175) { Some(Part::Glove) } else if q < 0.60 && h < 0.40 { Some(Part::Pads) } else if q < 0.32 && h < 0.92 { Some(Part::Body) } else { None }; }
        Some(Post(s)) => { let y = x * s as f32; return if near(g.glove, 0.175) { Some(Part::Glove) } else if near(g.block, 0.19) { Some(Part::Blocker) } else if y > -0.30 && y < 0.46 && h < 1.16 { Some(Part::Body) } else if y > mix(-0.35, -0.85, r) && y <= 0.0 && h < 0.33 { Some(Part::Pads) } else { None }; }
        _ => {}
    }
    if matches!(kind, Some(Dive)) { return if q < mix(0.36, 0.62, r) && h < mix(0.9, 0.42, r) { Some(Part::Body) } else { None }; }
    if let Some(Stack(s)) = kind { let y = x * s as f32; return if r > 0.25 && y > -0.35 && y < 0.35 + 1.05 * r && h < 0.52 { Some(Part::Pads) } else if q < 0.30 && h < mix(1.25, 0.75, r) { Some(Part::Body) } else if near(g.glove, 0.17) { Some(Part::Glove) } else { None }; }
    if near(g.glove, 0.175) { return Some(Part::Glove); } if (x - g.block.x).abs() < 0.17 + pad && (h - g.block.y).abs() < 0.21 + pad { return Some(Part::Blocker); }
    let sx = match kind { Some(Stick(s)) => 0.75 * r * s as f32, _ => 0.0 }; if (x - sx).abs() < 0.26 + pad && h < 0.14 && !matches!(kind, Some(Glove | Block | Body)) { return Some(Part::Stick); }
    let (left, right) = match kind { Some(Fly) => (mix(0.35, 0.76, r), mix(0.35, 0.76, r)), Some(Slide(s)) => { let (a, b) = (mix(0.35, 0.94, r), mix(0.35, 0.68, r)); if s > 0 { (a, b) } else { (b, a) } } Some(Kick(s)) => { let (a, b) = (mix(0.35, 1.02, r), mix(0.35, 0.42, r)); if s > 0 { (a, b) } else { (b, a) } } _ => (0.35, 0.35) };
    let low = match kind { Some(Fly | Slide(_)) => mix(0.62, 0.36, r), Some(Kick(_)) => mix(0.62, 0.40, r), _ => 0.62 }; let hole = if matches!(kind, Some(Fly | Slide(_))) { 0.07 * (1.0 - r) } else { 0.07 };
    if h < low + pad && x < left + pad && x > -right - pad && (q > hole || h > 0.45) { return Some(Part::Pads); }
    let top = match kind { Some(Fly | Slide(_)) => mix(1.24, 1.06, r), Some(Body) => 1.36, _ => 1.24 }; if q < 0.29 + pad && h > 0.40 && h < top { return Some(Part::Body); } None
}
/// How much quicker and surer than usual, from the slider: (how long he takes to see it and how far he is out, how fast he moves, what slips
/// through him besides). One is as he always was
fn level(keen: f32) -> (f32, f32, f32) { (3f32.powf(1.0 - keen), 1.3f32.powf(keen - 1.0), 0.30 * (1.0 - keen).max(0.0)) }
/// one tick of goalkeeping
pub fn tend(g: &mut Game, i: usize) {
    let (slow, fast, _) = level(g.keen);
    let s = g.men[i].attack(); let home = -s * GOAL; let puck = g.puck.flat(); let mine = g.holder == Some(i); let loose = g.holder.is_none(); let pace = match g.holder { Some(h) if h != i => g.men[h].v, None => g.puck.pace(), _ => v2(0.0, 0.0) }; let still = g.pause > 0 || g.draw > 0;
    { let m = &mut g.men[i]; m.t = m.t.saturating_add(1); m.rest = m.rest.saturating_sub(1); m.guard.age = m.guard.age.saturating_add(1); let over = match m.act { Act::Save(k) => m.t >= lasts(k) && !mine, Act::Pass => m.t >= 24, Act::Limber(_) => m.t >= 49, _ => false }; if over { m.act = Act::Free; m.t = 0; } if (g.tick + i as u64 * 9) % 24 == 0 { m.guard.lead = 0.06 + 0.10 * g.dice.next(); } }
    // somebody whips it round the goal: he cannot see it back there, he hears it, and he is late now and then
    let blind = g.holder.map_or(0.0, |h| { let o = &g.men[h]; if o.act != Act::Wrap || o.team == g.men[i].team || (puck.x - home) * s > 0.5 { 0.0 } else { let n = (g.tick - o.t as u64 + g.mood as u64 * 7919).wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 40; let luck = (n & 0xffff) as f32 / 65536.0; 0.66 * luck * (1.35 - 0.7 * g.men[i].guard.good).clamp(0.3, 1.2) } }); let hears = |at: f32| if blind > 0.0 { let v = g.holder.map_or(0.0, |h| g.men[h].v.len() * if g.men[h].kind == 0 { 1.0 } else { -1.0 }); at - v * blind } else { at };
    let (d, y) = ((puck.x - home) * s, hears(puck.y)); let foes = |g: &Game, p: V2| g.men.iter().filter(|o| o.team != g.men[i].team && o.role != 0 && o.standing()).map(|o| (o.p - p).len()).fold(99.0, f32::min);
    if mine && !still { hold(g, i); }
    let at = g.men[i].p; let kd = (at.x - home) * s; let act = g.men[i].act; let calm = matches!(act, Act::Free);
    // ---- nothing to do: he stands up, and now and then stretches
    { let (a, b, c) = (g.dice.next(), g.dice.next(), g.tick); let _ = c; let m = &mut g.men[i]; let to = if d > 34.0 { 1.0 } else if d < 24.0 { 0.0 } else { (d - 24.0) / 10.0 }; m.guard.far += (to - m.guard.far) * 0.04; if calm && !mine && (m.guard.far > 0.8 && a < 1.0 / 2000.0 || g.draw == 10 && g.spot.x == 0.0 && a < 0.4) { m.go(Act::Limber((b * 2.0) as u8)); } if matches!(m.act, Act::Limber(_)) && d < 24.0 { m.go(Act::Free); } }
    // ---- a shot
    let toward = -pace.x * s;
    if loose && !still && g.puck.netted == 0 && toward > 3.0 && d > kd - 0.1 {
        if g.men[i].guard.seen != g.shot {
            // seen a little late, and not quite where it goes
            let nerve = if g.law.solo.is_some() { 2.4 } else { 1.0 }; let quick = g.quick; let eyes = g.men.iter().enumerate().filter(|(k, o)| *k != i && *k != g.last && { let a = puck - at; let b = o.p - at; let t = b.dot(a) / a.dot(a).max(0.1); (0.1..0.9).contains(&t) && (b - a * t).len() < 0.5 }).count() as f32; let (a, b, c) = (g.dice.next(), g.dice.both() + g.dice.both(), g.dice.both() + g.dice.both()); let t = d / toward; let (y1, h1) = ((y + pace.y * t) * -s, g.puck.p.y + g.puck.v.y * t - 0.5 * GRAVITY * t * t); let best = g.men[i].card.sides[if h1 > 0.6 { 0 } else { 2 } + if y1 > 0.0 { 1 } else { 0 }]; 
            // the wrong way: he is still going to one side as it comes back to the other
            let wrong = { let l = V2::turned(g.men[i].face).left(); let w = g.men[i].v.dot(l); let x = (v2(home, y + pace.y * t) - at).dot(l); w.abs() > 1.4 && w * x < 0.0 }; let smart = g.has(crate::mind::KEEPERS); let gd = &mut g.men[i].guard; let k = (1.12 - 0.5 * (gd.good + best)) * nerve;
            gd.seen = g.shot; gd.age = 0; gd.late = ((3.0 + 6.0 * a + if quick && smart { 1.0 } else if quick { 5.0 } else { 0.0 } + if wrong { 10.0 } else { 0.0 } + if smart { 6.5 * eyes.min(2.0) - 1.5 } else { 3.0 * eyes.min(2.0) }).max(1.0) * k * slow) as u16; let wild = if quick && smart { 0.12 } else if quick { 0.16 } else if smart { 0.085 + 0.06 * eyes.min(2.0) } else { 0.11 } * k; gd.off = v2(b * wild * slow, c * wild * slow);
        }
        let tt = ((d - kd - 0.25) / toward).max(0.0); let tg = d / toward; let fall = |t: f32| (g.puck.p.y + g.puck.v.y * t - 0.5 * GRAVITY * t * t).max(0.0); let (yg, hg) = (y + pace.y * tg, fall(tg)); let gd = &g.men[i].guard;
        if (calm || matches!(act, Act::Save(k) if low(k)) && g.men[i].t > 7) && yg.abs() < 1.15 && hg < 1.45 && tt < 0.75 && gd.age >= gd.late {
            let left = V2::turned(g.men[i].face).left(); let hit = v2(puck.x + pace.x * tt, puck.y + pace.y * tt); let x = (hit - at).dot(left) + gd.off.x; let h = (fall(tt) + gd.off.y).max(0.0); let e = if x > 0.0 { 1 } else { -1 }; let slow = pace.len() < 9.0;
            // on his feet for a high one, down and wide for a low one, and everything he has for one that is nearly past him
            let far = x.abs(); let near = d - kd < 2.6; let r = g.dice.next(); let was = act; let down = !calm;
            // he throws himself only when it is nearly there; until then he goes on moving across on his feet
            let throws = far > 0.80 && tt > 0.30;
            let k = if far > 1.02 { if h > 0.42 || r < 0.35 { Lunge(e) } else if r < 0.70 || tt < 0.12 { Split(e) } else { Stack(e) } }
                else if h > 0.60 && !down { if near && far < 0.8 && h < 1.0 && r < 0.6 { Spread } else if x > 0.24 { if far > 0.80 { Lunge(e) } else { Glove } } else if x < -0.24 { if far > 0.80 { Lunge(e) } else { Block } } else { Body } }
                else if near && far < 0.92 { if r < 0.75 { Spread } else { Fly } } else if far < 0.55 { if slow && h < 0.15 && !down { Stick(e) } else { Fly } } else if far > 0.74 || r < 0.5 { Split(e) } else { Kick(e) };
            // a low one that his pads reach from his knees: the butterfly, and only what is too far for that with the splits
            let k = if g.has(crate::mind::KEEPERS) && h <= 0.60 && far <= 0.80 && !(slow && h < 0.15 && far < 0.5) && !matches!(k, Spread) { Fly } else { k };
            if !throws { let m = &mut g.men[i]; m.guard.to = v2(x, h); m.act = Act::Save(k); m.t = if down && was == m.act { 6 } else if down { 3 } else { 0 }; let need = (x / tt.max(0.10)).clamp(-5.5, 5.5); m.v = m.v * 0.6 + left * match k { Stack(q) => 4.6 * q as f32, Lunge(q) => q as f32 * (far - 0.75).max(0.0).mul_add(5.0, 2.2).min(5.5), Split(q) => q as f32 * (far - 0.70).max(0.0).mul_add(5.0, 1.2).min(4.5), Kick(q) => 1.5 * q as f32, _ => need.clamp(-2.4, 2.4) * 0.7 }; }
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
        if calm && q.len() < 1.9 && front && g.dice.next() < 0.045 { let left = V2::turned(g.men[i].face).left(); let m = &mut g.men[i]; m.act = Act::Save(Stick(if q.dot(left) > 0.0 { 1 } else { -1 })); m.t = 0; }
        // close up he comes out with everything spread, mostly as the other one draws back; or throws himself on it
        let near = q.len(); let draws = g.men[h].act == Act::Wind; let r = g.dice.next(); let deep = (puck.x - home) * s; let alone = if g.law.solo.is_some() { 0.25 } else { 1.0 };
        if calm && front && deep > 0.4 && near < 2.5 { let k = if r < if draws { 0.10 } else { 0.014 } * alone { Some(Spread) } else if near < 1.25 && r > 0.992 && alone == 1.0 { Some(Dive) } else if deep < 1.4 && y.abs() < 2.0 && r > 0.93 { Some(Paddle) } else { None }; if let Some(k) = k { let m = &mut g.men[i]; m.guard.to = v2(0.0, 0.0); m.act = Act::Save(k); m.t = 0; if k == Dive { m.v = q.unit() * 3.4; m.face = q.angle(); } } }
        if let Act::Save(Dive) = g.men[i].act && (5..15).contains(&g.men[i].t) && near < 1.3 && g.dice.next() < 0.20 { g.loose(h, q.unit() * 1.5); g.shot += 1; g.say(Tell::Save, 6.0, i); }
        if let Act::Save(Stick(_)) = g.men[i].act && (4..14).contains(&g.men[i].t) && q.len() < 1.55 && front && g.dice.next() < 0.085 { let away = v2(q.unit().x, q.unit().y + 0.6 * y.signum()).unit(); g.loose(h, away * 5.0); g.shot += 1; g.say(Tell::Save, 8.0, i); }
    }
    // ---- behind the goal or beside it: on one knee at the post until it comes out again
    let beside = !still && !mine && d < 0.7 && (0.9..5.5).contains(&y.abs()) && (loose || g.holder.is_some_and(|h| g.men[h].team != g.men[i].team));
    { let m = &mut g.men[i]; let e = if V2::turned(if s > 0.0 { 0.0 } else { std::f32::consts::PI }).left().y * y > 0.0 { 1 } else { -1 }; if calm && beside && (at.y - 0.8 * y.signum()).abs() < 0.5 && kd < 0.9 { m.guard.to = v2(0.0, 0.0); m.go(Act::Save(Post(e))); } else if let Act::Save(Post(q)) = m.act { if beside && q == e { m.t = m.t.min(10); } else { m.t = m.t.max(16); } } }
    // ---- a pass to somebody before the goal: he goes with it, not after it
    let other = if loose && !still { g.to.filter(|k| g.men[*k].team != g.men[i].team && g.men[*k].role != 0).map(|k| { let o = &g.men[k]; o.p + V2::turned(o.face) * 0.9 + o.v * 0.25 }).filter(|p| (p.x - home) * s > 0.5 && (p.x - home) * s < 13.0) } else { None };
    // ---- where to be
    let after = calm && loose && !still && pace.len() < 7.0 && d > -0.2 && d < 6.0 && y.abs() < 5.0 && (puck - at).len() < foes(g, puck) - 0.6 && (puck - at).len() < 3.4;
    let smart = g.has(crate::mind::KEEPERS); let free = if smart && !still { g.men.iter().enumerate().filter(|(k, o)| o.team != g.men[i].team && o.role != 0 && o.standing() && g.holder != Some(*k) && o.act != Act::Lean).map(|(_, o)| { let p = o.p + o.v * 0.3; ((p.x - home) * s, p.y) }).filter(|q| q.0 > 0.5).min_by(|a, b| a.0.hypot(a.1).total_cmp(&b.0.hypot(b.1))) } else { None }; let blocked = if smart && !still && !mine && d > 5.0 && d < 20.0 { before(g, i) } else { 0.0 };
    let chance_now = g.dice.next(); let m = &mut g.men[i]; let lead = m.guard.lead; let (ld, ly) = (d + pace.x * s * lead, y + pace.y * lead); let good = m.guard.good; let place = |d: f32, y: f32| if smart { read(d, y, free, good) } else { stand(d, y) }; let mut to = place(ld, ly); if let Some(p) = other { to = to.mix(stand((p.x - home) * s, p.y), if smart { 0.74 + 0.22 * good } else { 0.62 }); }
    // he cannot see it: his head round whoever stands there
    if blocked > 0.0 { to.y += 0.20 * (g.tick as f32 * 0.045 + i as f32).sin().signum() * (1.0 - 0.3 * good); } if mine { to = v2(kd.clamp(0.9, 2.6), at.y.clamp(-1.4, 1.4)); }
    if g.draw > 0 { to = stand(d, y); } let mut to = v2(home + s * to.x, to.y); if after { to = puck; }
    let q = to - at; let near = d < 11.0 || other.is_some(); let good = 0.9 + 0.2 * m.guard.good;
    let now = chance_now < (0.13 + 0.10 * m.guard.good) * fast;
    // too far to step: he drops and pushes himself across
    { let left = V2::turned(m.face).left(); let w = q.dot(left); if !still && !mine && (matches!(m.act, Act::Free) || matches!(m.act, Act::Save(Slide(e)) if (e as f32) * w < 0.0 && m.t > 16)) && w.abs() > 0.62 && now && d > 0.3 && (d < 7.0 || other.is_some()) && !after && !(smart && other.is_some_and(|p| (p.x - home) * s < 4.5) && w.abs() < 1.0) { m.guard.to = v2(0.0, 0.0); let e = w.signum(); m.act = Act::Save(Slide(e as i8)); m.t = 0; m.v = m.v * 0.5 + left * (e * 2.2); } }
    let (top, push) = match m.act { Act::Save(Slide(_)) => (4.3 * good, 22.0 * good), Act::Save(Fly | Spread | Paddle) => (2.2, 10.0), Act::Save(Post(_)) => (3.0, 20.0), Act::Free | Act::Hold => (if after || q.len() > 1.6 { 6.4 } else if near { (if smart && other.is_some() { 5.6 } else { 4.6 }) * good } else { 3.5 }, if near { 32.0 } else { 24.0 }), Act::Pass => (0.5, 10.0), Act::Save(Glove | Block | Body | Stick(_)) => (1.6, 9.0), _ => (0.0, 0.0) };
    let (top, push) = (top * fast, push * fast); if top > 0.0 { let w = q * 6.5; let w = if w.len() > top { w.unit() * top } else { w }; let c = w - m.v; let l = c.len(); m.v = if l > push * TICK { m.v + c * (push * TICK / l) } else { w }; } else { let l = m.v.len(); if l > 0.0 { m.v = m.v * ((l - if matches!(m.act, Act::Save(Lunge(_) | Split(_))) { 11.0 } else { 7.5 } * TICK).max(0.0) / l); } }
    m.p += m.v * TICK; if (m.p.x - home) * s < -0.25 { m.p.x = home - s * 0.25; m.v.x = 0.0; } let fwd = if s > 0.0 { 0.0 } else { std::f32::consts::PI }; let see = puck - m.p; let look = if mine || see.len() < 0.4 { 0.0 } else { wrap(see.angle() - fwd).clamp(-1.45, 1.45) }; let look = if d < 0.0 { look.clamp(-1.15, 1.15) } else { look }; let old = m.face;
    if !matches!(m.act, Act::Save(k) if !low(k)) { let want = fwd + look; let most = if matches!(m.act, Act::Save(Fly | Slide(_) | Spread | Paddle)) { 3.2 } else { 6.5 } * TICK; m.face += wrap(want - m.face).clamp(-most, most); } m.face = wrap(m.face); m.turning = mix(m.turning, wrap(m.face - old) / TICK, 0.25);
    let q = m.v.len(); m.push = (q / 3.0).min(1.0); if q > 0.3 { m.beat += (0.7 + 0.28 * q) * TICK; } m.back = false; m.drive = m.face;
    // hands on their way
    let (a, b) = match m.act { Act::Save(Glove) => (v2(m.guard.to.x.clamp(-0.1, 1.02), m.guard.to.y.clamp(0.25, 1.42)), v2(-0.50, 0.70)), Act::Save(Block) => (v2(0.44, 0.86), v2(m.guard.to.x.clamp(-0.98, 0.1), m.guard.to.y.clamp(0.3, 1.38))), Act::Save(Body) => (v2(0.24, 0.92), v2(-0.34, 0.84)), Act::Save(Fly | Slide(_)) => { let t = m.guard.to; let up = t.y > 0.45; (if up && t.x > 0.22 { v2(t.x.min(1.0), t.y.min(1.3)) } else { v2(0.56, 0.56) }, if up && t.x < -0.22 { v2(t.x.max(-0.96), t.y.min(1.3)) } else { v2(-0.55, 0.52) }) }
        Act::Save(Spread) => { let t = m.guard.to; (v2(0.90, if t.x > 0.2 { t.y.clamp(0.42, 1.15) } else { 0.66 }), v2(-0.88, if t.x < -0.2 { t.y.clamp(0.42, 1.15) } else { 0.62 })) }
        Act::Save(Split(e)) => { let t = m.guard.to; if e > 0 { (v2(t.x.clamp(0.6, 1.15), t.y.clamp(0.40, 0.85)), v2(-0.62, 0.62)) } else { (v2(0.62, 0.66), v2(t.x.clamp(-1.12, -0.6), t.y.clamp(0.40, 0.85))) } }
        Act::Save(Lunge(e)) => { let t = m.guard.to; if e > 0 { (v2(t.x.clamp(0.95, 1.50), t.y.clamp(0.14, 1.05)), v2(0.30, 0.42)) } else { (v2(-0.30, 0.42), v2(t.x.clamp(-1.46, -0.95), t.y.clamp(0.16, 1.05))) } }
        Act::Save(Paddle) => (v2(0.56, 0.36), v2(-0.40, 0.24)), Act::Save(Post(e)) => if e > 0 { (v2(0.40, 0.98), v2(-0.34, 0.42)) } else { (v2(0.36, 0.46), v2(-0.38, 0.92)) }, Act::Save(Kick(_)) => (v2(0.60, 0.55), v2(-0.56, 0.50)), Act::Save(Stack(e)) => (v2(0.62 * e as f32 + 0.1, 0.72), v2(-0.45, 0.40)), Act::Save(Dive) => (v2(0.16, 0.12), v2(-0.34, 0.14)), Act::Hold => (v2(0.15, 0.98), v2(-0.44, 0.66)), _ => (GLOVE, BLOCK) };
    let gd = &mut m.guard; for (h, to, v) in [(&mut gd.glove, a, 6.0), (&mut gd.block, b, 5.6)] { let q = to - *h; let l = q.len(); let by = v * fast * TICK * if matches!(m.act, Act::Save(_)) { 1.0 } else { 0.5 }; *h = if l <= by { to } else { *h + q * (by / l) }; }
}
/// a puck on somebody's stick runs into what he has spread out
pub fn in_the_way(m: &Skater, at: V2) -> bool { if !matches!(m.act, Act::Save(_) | Act::Free) { return false; } let q = at - m.p; let f = V2::turned(m.face); let deep = if GOAL - m.p.x.abs() < 1.0 { -0.62 } else { -0.30 }; if q.len() < if matches!(m.act, Act::Save(_)) { 0.60 } else { 0.50 } { return true; } (deep..0.42).contains(&q.dot(f)) && cover(m, q.dot(f.left()), 0.02).is_some() }
/// the puck passes from `was` to where it is now: does he stop it?
pub fn stop(g: &mut Game, i: usize, was: V3) {
    if g.puck.netted != 0 || g.men[i].rest > 0 || g.men[i].guard.past == g.shot + 1 { return; } let m = &g.men[i]; let f = V2::turned(m.face); let l = f.left(); let q = |p: V3| { let d = v2(p.x, p.z) - m.p; (d.dot(f), d.dot(l), p.y) }; let (a, b) = (q(was), q(g.puck.p)); let pace = g.puck.v.len(); let front = 0.24;
    if a.0 > front && b.0 <= front { let (_, fast, slips) = level(g.keen);
        let k = (a.0 - front) / (a.0 - b.0); let (x, h) = (mix(a.1, b.1, k), mix(a.2, b.2, k)); if x.abs() > 1.6 { return; }
        let part = cover(m, x, h); // between the legs: open, but he closes them more often than not
        let part = if part.is_none() && x.abs() < 0.08 && h < 0.46 && g.dice.next() < (0.46 * fast * fast).min(0.95) { Some(Part::Pads) } else { part }; // not seen in time, it slips past an arm or a skate now and then; never through the middle of him
        let blind = m.guard.age < m.guard.late; let leak = if g.law.solo.is_some() { if g.has(crate::mind::KEEPERS) { 0.24 } else { 0.15 } } else if g.has(crate::mind::KEEPERS) { 0.030 } else { 0.045 } + if blind && (x.abs() > 0.17 || h < 0.4) { if g.quick && !g.has(crate::mind::KEEPERS) { 0.26 } else { 0.13 } } else { 0.0 }; let leak = leak / (fast * fast) + slips;
        if let Some(p) = part && g.dice.next() > leak { let to = m.p + f * (front + 0.04) + l * x; g.puck.p = v3(to.x, h, to.y); saved(g, i, p, x, pace); } else { g.men[i].guard.past = g.shot + 1;
            // mostly it only brushes him; now and then it squeezes through under him and trickles on: somebody may still get there first
            if part.is_some() { let r = g.puck.luck.next(); let k = if g.puck.luck.next() < 0.24 { (4.0 + 5.0 * r) / pace.max(9.0) } else { 0.75 + 0.2 * r }; let turn = g.puck.luck.both() * if k < 0.7 { 0.28 } else { 0.05 }; let v = g.puck.pace(); let (s, c) = turn.sin_cos(); let up = g.puck.v.y * k; g.puck.v = v3((v.x * c - v.y * s) * k, up, (v.x * s + v.y * c) * k); if k < 0.7 { g.puck.hop(0.4 * r, 9.0 * r); } g.say(Tell::Save, pace * 0.35, i); } } return;
    }
    if b.0.hypot(b.1) < 0.36 && b.2 < 1.15 { let d = v2(b.0, b.1).unit(); let n = f * d.x + l * d.y; let to = m.p + n * 0.37; g.puck.p.x = to.x; g.puck.p.z = to.y; let v = g.puck.pace() - m.v; let into = -v.dot(n); if into > 0.0 { let v = g.puck.pace() + n * (into * 1.25); g.puck.v.x = v.x * 0.7; g.puck.v.z = v.y * 0.7; if into > 5.0 { g.say(Tell::Save, into, i); g.shot += 1; } } }
}
pub(crate) fn saved(g: &mut Game, i: usize, part: Part, x: f32, pace: f32) {
    let m = &g.men[i]; let f = V2::turned(m.face); let l = f.left(); let e = if x.abs() < 0.12 { g.dice.both().signum() } else { x.signum() }; let r = g.dice.next(); let sure = 0.75 + 0.25 * m.guard.good; let v0 = g.men[i].v; g.saves[g.men[i].team as usize] += 1; let (r1, r2, r3) = (g.dice.next(), g.dice.both(), g.dice.next());
    if matches!(part, Part::Glove) && r < sure * if pace < 34.0 { 0.95 } else { 0.75 } || matches!(part, Part::Body) && r < sure * if pace < 25.0 { 0.75 } else { 0.35 } || pace < 7.0 && r < 0.6 || matches!(m.act, Act::Save(Fly | Spread | Slide(_) | Dive | Paddle)) && pace < 22.0 && r < 0.30 { g.keep(i); return; }
    if g.has(crate::mind::KEEPERS) && matches!(part, Part::Body | Part::Pads) && pace < 27.0 && g.men.iter().any(|o| o.team != g.men[i].team && o.role != 0 && (o.p - g.men[i].p).len() < 4.0) && g.dice.next() < 0.10 + 0.25 * g.men[i].guard.good { g.keep(i); return; }
    // back into play: it comes off the face of whatever stopped it. Pads turn it aside, the blocker is held slanted to the corner, the chest swallows it, the glove lets it drop
    let (turn, up, e, mu, hop) = match part { Part::Pads => (e * (0.16 + 0.34 * r1 + 0.30 * x.abs().min(0.8)), 0.05 + 0.20 * r2, 0.17 + 0.10 * r3, 0.35, 0.35), Part::Blocker => (-(0.40 + 0.35 * r1), 0.10 + 0.25 * r2.abs(), 0.24, 0.30, 0.5), Part::Stick => (e * (0.45 + 0.35 * r1), 0.10 * r2.abs(), 0.18, 0.25, 0.25), Part::Body => (0.5 * r2, -0.15, 0.02, 0.55, 0.3), Part::Glove => (0.7 * r2, 0.15, 0.04, 0.60, 0.8) };
    // who is good at it steers it away to the side instead of back before him
    let g_smart = g.has(crate::mind::KEEPERS); let (turn, e) = if g_smart && matches!(part, Part::Pads | Part::Stick | Part::Blocker) { let way = if turn == 0.0 { 1.0 } else { turn.signum() }; (way * (turn.abs() + (0.35 + 0.45 * g.men[i].guard.good) * if r2 > -0.5 { 1.0 } else { 0.0 }).min(1.25), e * 1.15) } else if g_smart && part == Part::Body { (turn, 0.0) } else { (turn, e) };
    let n = f * turn.cos() + l * turn.sin(); let n = v3(n.x, up, n.y).unit(); let vk = v3(v0.x, 0.0, v0.y); let p = &mut g.puck; let was = p.v - vk; let into = (-was.dot(n)).max(0.0); let slip = was + n * into; let lively = e * p.temper.rebound;
    let smart = g_smart; let v = n * (into * lively) + slip * (1.0 - mu) + vk * 0.6 + v3(f.x, 0.0, f.y) * if smart { 0.5 + 0.4 * r1 } else { 0.9 + 0.8 * r1 }; let fast = v.len(); let v = if fast > 15.0 { v * (15.0 / fast) } else { v };
    let ahead = v.x * f.x + v.z * f.y; let v = if ahead < 0.8 { v + v3(f.x, 0.0, f.y) * (0.8 - ahead) } else { v }; p.send(v3(v.x, v.y.clamp(0.0, 4.2), v.z), 12.0 * r2); let b = p.luck.next(); if b < hop * p.temper.wild { p.hop(0.3 + 1.6 * r3 * p.temper.wild, 3.0 + 16.0 * r1 * r1); }
    g.to = None; g.shot += 1; g.quick = false; g.say(Tell::Save, pace, i); let gd = &mut g.men[i].guard; gd.past = 0;
    if !matches!(g.men[i].act, Act::Save(_)) { let m = &mut g.men[i]; m.act = Act::Save(match part { Part::Pads => Fly, Part::Glove => Glove, Part::Blocker => Block, Part::Stick => Stick(e as i8), Part::Body => Body }); m.t = 4; } g.men[i].rest = 8;
}
/// it had slipped past his front, but something of him was in its way after all
pub(crate) fn brushed(g: &mut Game, i: usize, s: Struck) {
    let m = &g.men[i]; if m.rest > 0 { g.shot += 1; return; } let on = g.puck.p.x.abs() < GOAL && (s.was.x * m.p.x) > 0.0; if on && s.was.len() > 6.0 { g.saves[m.team as usize] += 1; } g.to = None; g.shot += 1; g.quick = false; g.men[i].guard.past = 0; g.men[i].rest = 2; g.say(Tell::Save, s.hard, i);
}
/// he has it: wait for a free man, or keep it until the whistle
fn hold(g: &mut Game, i: usize) {
    let m = &mut g.men[i]; m.guard.held += 1; let held = m.guard.held; let down = matches!(m.act, Act::Save(Dive | Stack(_) | Fly | Spread | Split(_) | Slide(_) | Lunge(_) | Paddle)); if !down && m.act != Act::Hold && m.t > 14 { m.act = Act::Hold; m.t = 0; } let (at, team) = (m.p, m.team);
    let gap = |p: V2| g.men.iter().filter(|o| o.team != team && o.role != 0).map(|o| (o.p - p).len()).fold(99.0, f32::min); let foe = gap(at);
    if held > 34 && (foe < 2.6 || down) || held > 170 { g.frozen(i); return; } if held < 48 { return; }
    let s = g.men[i].attack(); let mut best = None; let mut most = 2.6;
    for (k, o) in g.men.iter().enumerate() { if k == i || o.team != team || !o.standing() || o.role == 0 { continue; } let d = o.p - at; let l = d.len(); if !(3.5..24.0).contains(&l) { continue; } let u = d.unit(); let lane = g.men.iter().filter(|q| q.team != team && q.role != 0).map(|q| { let e = q.p - at; let t = e.dot(u); if t < 0.5 || t > l + 1.0 { 9.0 } else { (e - u * t).len() } }).fold(9.0, f32::min); if lane < 1.3 || d.x * s < 0.5 { continue; } let v = gap(o.p).min(7.0) + lane.min(3.0) * 0.4 - l * 0.08; if v > most { most = v; best = Some(k); } }
    if let Some(k) = best { let d = (g.men[k].p - at).unit(); g.men[i].face = d.angle(); let p = at + d * 1.0; g.puck.p = v3(p.x, 0.0, p.y); g.men[i].guard.held = 0; g.send(i, Some(k), d); g.men[i].rest = 40; }
}
impl Game {
    /// the puck is his
    pub fn keep(&mut self, i: usize) { self.holder = Some(i); self.to = None; self.puck.v = v3(0.0, 0.0, 0.0); self.puck.w = v3(0.0, 0.0, 0.0); self.shot += 1; let m = &mut self.men[i]; m.guard.held = 0; if m.act == Act::Free { m.act = Act::Hold; m.t = 0; } self.say(Tell::Caught, 1.0, i); }
    /// where he holds it
    pub fn in_glove(&self, i: usize) -> V3 { let m = &self.men[i]; let f = V2::turned(m.face); let l = f.left(); if matches!(m.act, Act::Save(Dive)) { let p = m.p + f * 0.72 + l * 0.10; return v3(p.x, 0.0, p.y); } let p = m.p + f * 0.40 + l * m.guard.glove.x; v3(p.x, m.guard.glove.y, p.y) }
}
