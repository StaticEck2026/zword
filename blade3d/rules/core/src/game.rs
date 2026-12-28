//! Skaters, their buttons and the puck, sixty times a second.
//! Buttons as in the classic. With the puck: A flips it high, B passes, C shoots (hold for a slap shot, the stick picks one of
//! nine places in the goal). Without: A hooks, B takes the skater nearest to the puck (or pokes, if that is you), C is a burst to check with.
use crate::{math::*, puck::*, rink::*};
use std::f32::consts::{FRAC_PI_4, PI};
pub const TICK: f32 = 1.0 / 60.0;
pub const A: u8 = 1;
pub const B: u8 = 2;
pub const C: u8 = 4;
// ---- measured: metres and seconds
const FADE: f32 = 0.9375;          // of the speed lost every second while gliding
const BRAKE: f32 = 14.4;           // a hockey stop, besides the fading
const BURST: f32 = 9.6;            // what the burst adds at once
const FAST: f32 = 8.0;             // above this pace turns are twice as wide
const TURN: f32 = 8.84;            // how fast one turns at a crawl; half of it at full speed
const PIVOT: f32 = 11.0;
const PASS: f32 = 23.7;
const WRIST: [(f32, f32); 6] = [(3.0, 17.0), (6.0, 22.4), (10.0, 27.0), (14.0, 31.6), (18.0, 34.4), (22.0, 36.5)]; // held so many ticks: pace of the shot
const DOWN: u16 = 112;             // ticks on the ice after a check
const UP: u16 = 28;
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Act { Free, Stop, Wind, Shot, Pass, Flip, Burst, Poke, Hook, Reel, Down { back: bool }, Rise { back: bool }, Joy }
#[derive(Clone, Copy, Default, Debug, PartialEq)]
pub struct Pad { pub stick: V2, pub held: u8 }
#[derive(Clone, Copy, Debug)]
pub struct Card { pub speed: f32, pub agile: f32, pub aim: f32, pub hands: f32, pub weight: f32 } // each 0 to 1, but the weight in kg
#[derive(Clone)]
pub struct Skater {
    pub team: u8, pub card: Card, pub p: V2, pub v: V2, pub face: f32, pub was: (V2, f32), pub act: Act, pub t: u16, pub back: bool, pub push: f32, pub turning: f32,
    pub wind: u16, pub letgo: bool, pub spot: V2, pub breath: f32, pub rest: u8, pub armed: u8, pub pad: Pad, pub before: u8, pub beat: f32, pub side: f32, pub flash: f32, pub drive: f32,
}
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Tell { Puck(Touch), Shot, Slap, Pass, Flip, Pick, Check, Bump, Fall, Spray, Push, Poke, Miss, Goal(i8), Whistle, Switch, Fake }
#[derive(Clone)]
pub struct Game {
    pub men: Vec<Skater>, pub puck: Puck, pub puck_was: V3, pub holder: Option<usize>, pub you: usize, pub to: Option<usize>, pub last: usize, pub score: [u32; 2], pub told: Vec<(Tell, f32, usize)>, pub dice: Dice, pub pause: u16, pub left: f32, pub tick: u64, touch: Vec<(Touch, f32)>, pub aim: Option<V3>, pub stuck: u16,
}
pub fn reach(s: &Skater) -> V2 { s.p + V2::turned(s.face) * 1.34 + V2::turned(s.face).left() * (0.26 * s.side) }
impl Skater {
    pub fn new(team: u8, p: V2, face: f32, card: Card) -> Skater {
        Skater { team, card, p, v: v2(0.0, 0.0), face, was: (p, face), act: Act::Free, t: 0, back: false, push: 0.0, turning: 0.0, wind: 0, letgo: false, spot: v2(0.0, 0.0), breath: 1.0, rest: 0, armed: 0, pad: Pad::default(), before: 0, beat: 0.0, side: 1.0, flash: 0.0, drive: face }
    }
    pub fn top(&self) -> f32 { 8.8 + 6.6 * self.card.speed * (0.8 + 0.2 * self.breath) }
    pub fn standing(&self) -> bool { !matches!(self.act, Act::Down { .. } | Act::Rise { .. }) }
    fn free(&self) -> bool { matches!(self.act, Act::Free | Act::Stop) }
    pub fn attack(&self) -> f32 { if self.team == 0 { 1.0 } else { -1.0 } }
    fn go(&mut self, a: Act) { self.act = a; self.t = 0; }
}
impl Game {
    pub fn new(mates: usize, foes: usize) -> Game {
        let good = Card { speed: 0.76, agile: 0.70, aim: 0.75, hands: 0.75, weight: 92.0 }; let slow = Card { speed: 0.34, agile: 0.45, aim: 0.5, hands: 0.4, weight: 88.0 };
        let mut men = vec![Skater::new(0, v2(0.0, 0.0), 0.0, good)];
        for i in 0..mates { men.push(Skater::new(0, v2(0.0, 0.0), 0.0, Card { speed: 0.62 - 0.05 * i as f32, ..good })); }
        for _ in 0..foes { men.push(Skater::new(1, v2(0.0, 0.0), PI, slow)); }
        let mut g = Game { men, puck: Puck::default(), puck_was: v3(0.0, 0.0, 0.0), holder: None, you: 0, to: None, last: 0, score: [0, 0], told: vec![], dice: Dice(0x2f6e2b1), pause: 0, left: 0.0, tick: 0, touch: vec![], aim: None, stuck: 0 };
        g.drop_puck(); g
    }
    /// everybody to his place, the puck in the middle
    pub fn drop_puck(&mut self) {
        let mut n = [0, 0];
        for m in self.men.iter_mut() {
            let k = n[m.team as usize]; n[m.team as usize] += 1; let s = m.attack();
            m.p = if m.team == 0 { [v2(-4.0, 0.0), v2(-3.5, -7.5), v2(-3.5, 7.5), v2(-12.0, 0.0)][k.min(3)] } else { [v2(13.0, 1.5), v2(6.0, -7.0), v2(6.0, 7.0)][k.min(2)] };
            m.v = v2(0.0, 0.0); m.face = if s > 0.0 { 0.0 } else { PI }; m.was = (m.p, m.face); m.drive = m.face; m.go(Act::Free); m.rest = 0; m.armed = 0; m.wind = 0; m.breath = 1.0; m.back = false; m.push = 0.0;
        }
        self.puck = Puck::default(); self.puck_was = self.puck.p; self.holder = None; self.to = None; self.you = 0; self.pause = 0; self.aim = None; self.stuck = 0;
    }
    fn say(&mut self, t: Tell, how: f32, who: usize) { self.told.push((t, how, who)); }
    /// time passes; the picture is drawn `left` ticks after the last whole one
    pub fn run(&mut self, dt: f32, pad: Pad) {
        self.left += (dt / TICK).min(6.0); while self.left >= 1.0 { self.left -= 1.0; self.step(pad); }
    }
    pub fn step(&mut self, pad: Pad) {
        self.tick += 1; self.puck_was = self.puck.p;
        for m in self.men.iter_mut() { m.was = (m.p, m.face); m.before = m.pad.held; m.pad = Pad::default(); }
        let you = self.you; self.men[you].pad = pad;
        for i in 0..self.men.len() { if i != you { self.men[i].pad = crate::bot::think(self, i); } }
        if self.pause > 0 { self.pause -= 1; for m in self.men.iter_mut() { m.pad.held = 0; } if self.pause == 0 { self.drop_puck(); self.say(Tell::Whistle, 1.0, 0); return; } }
        for i in 0..self.men.len() { self.buttons(i); self.skate(i); }
        self.meet(); self.puck_moves(); self.sticks();
    }
    // ---------------------------------------------------------------- buttons
    fn buttons(&mut self, i: usize) {
        let (now, was) = (self.men[i].pad.held, self.men[i].before); let hit = now & !was; let has = self.holder == Some(i); let stick = self.men[i].pad.stick; let m = &mut self.men[i];
        m.rest = m.rest.saturating_sub(1); m.armed = m.armed.saturating_sub(1); m.breath = (m.breath + 0.02 * TICK).min(1.0); m.flash = (m.flash - TICK * 4.0).max(0.0);
        if m.act == Act::Wind {
            if stick.len() > 0.3 { m.spot = stick; } else if m.t < 3 { m.spot = v2(0.0, 0.0); }
            if hit & B != 0 && m.t < m.release() { m.go(Act::Free); self.aim = None; self.say(Tell::Fake, 1.0, i); self.pass(i); return; } // a fake shot becomes a pass
            if !m.letgo { if now & C != 0 { m.wind += 1; } else { m.letgo = true; } }
            if m.wind >= 22 { m.letgo = true; }
            let (t, rel) = (m.t, m.release()); if self.men[i].letgo && t >= rel { self.shoot(i); } else if i == self.you && has { self.aim = Some(self.target(i)); }
            return;
        }
        if !self.men[i].free() { return; }
        if has {
            if hit & C != 0 { let m = &mut self.men[i]; m.go(Act::Wind); m.wind = 1; m.letgo = false; m.spot = if stick.len() > 0.3 { stick } else { v2(0.0, 0.0) }; }
            else if hit & B != 0 { self.pass(i); }
            else if hit & A != 0 { self.men[i].go(Act::Flip); }
            return;
        }
        if hit & C != 0 {
            if self.to == Some(i) && self.holder.is_none() { let m = &mut self.men[i]; m.armed = 90; m.spot = stick; return; } // a one-timer
            let m = &mut self.men[i]; if m.breath < 0.12 { return; }
            m.v += V2::turned(m.face) * (BURST * (0.4 + 0.6 * m.breath)); m.breath -= 0.05; m.go(Act::Burst); m.back = false; self.say(Tell::Push, 2.0, i);
        } else if hit & B != 0 && i == self.you {
            let p = self.puck.flat(); let team = self.men[i].team; let mut best = i; let mut d = f32::MAX;
            for (k, m) in self.men.iter().enumerate() { if m.team == team && m.standing() { let q = (m.p - p).len(); if q < d { d = q; best = k; } } }
            if best != i { self.take(best); } else { self.men[i].go(Act::Poke); self.say(Tell::Poke, 1.0, i); }
        } else if hit & B != 0 { self.men[i].go(Act::Poke); self.say(Tell::Poke, 1.0, i); }
        else if hit & A != 0 { self.men[i].go(Act::Hook); }
    }
    fn take(&mut self, i: usize) { if self.you != i { let b = self.men[self.you].pad.held; self.men[self.you].pad.held = 0; self.you = i; self.men[i].before = b; self.men[i].pad.held = b; self.men[i].flash = 1.0; self.say(Tell::Switch, 1.0, i); } }
    /// where the shot goes: up is high, down along the ice, left and right the posts, nothing the middle
    pub fn target(&self, i: usize) -> V3 {
        let m = &self.men[i]; let s = m.attack(); let q = m.spot; let third = |v: f32| if v > 0.38 { 1.0 } else if v < -0.38 { -1.0 } else { 0.0 };
        v3(s * GOAL, 0.56 + 0.44 * third(q.x * s), 0.70 * third(q.y))
    }
    fn shoot(&mut self, i: usize) {
        self.aim = None; if self.holder != Some(i) { self.men[i].go(Act::Free); return; }
        let to = self.target(i); let m = &self.men[i]; let pace = along(&WRIST, m.wind as f32) * (0.94 + 0.08 * m.card.aim); let from = self.puck.p; self.let_fly(i, from, to, pace); let slap = self.men[i].wind > 8;
        self.men[i].go(Act::Shot); self.say(if slap { Tell::Slap } else { Tell::Shot }, pace, i);
    }
    fn let_fly(&mut self, i: usize, from: V3, to: V3, pace: f32) {
        let m = &self.men[i]; let away = v2(to.x - from.x, to.z - from.z); let mut d = away.len().max(0.5); let aim = m.card.aim;
        // from behind the goal line it goes where he looks
        let dir = if (to.x - from.x) * m.attack() < 0.3 { d = 12.0; V2::turned(m.face) } else { away * (1.0 / away.len().max(1e-4)) };
        let off = (0.026 + 0.032 * (1.0 - aim)) * (0.7 + 0.3 * pace / 36.0) * if d < 7.0 { 0.55 } else { 1.0 } * d.min(26.0); let (a, b) = (self.dice.both(), self.dice.both()); let side = dir.left() * (off * a);
        let goal = v2(from.x, from.z) + dir * d + side; let flat = goal - v2(from.x, from.z); let t = flat.len() / pace; let high = (to.y + off * 0.6 * b).max(0.0);
        let up = (high - from.y) / t + 0.5 * GRAVITY * t; let low = high < 0.2 && to.y < 0.2;
        self.puck.v = v3(flat.x / t, if low { 0.0 } else { up.clamp(0.0, 9.5) }, flat.y / t); self.puck.spin = 25.0; self.gone(i);
    }
    fn gone(&mut self, i: usize) { self.holder = None; self.last = i; self.to = None; self.men[i].rest = 16; self.stuck = 0; }
    fn pass(&mut self, i: usize) {
        let m = &self.men[i]; let want = if m.pad.stick.len() > 0.3 { m.pad.stick.unit() } else { V2::turned(m.face) }; let (team, from) = (m.team, self.puck.flat()); let own = m.v; let mut best = None; let mut cost = f32::MAX;
        for (k, o) in self.men.iter().enumerate() { if k != i && o.team == team && o.standing() { let d = o.p - from; let turn = wrap(d.angle() - want.angle()).abs(); if turn > 1.0 { continue; } let c = (turn * 14.0).powi(2) + d.dot(d); if c < cost { cost = c; best = Some(k); } } }
        let v = if let Some(k) = best {
            // to where he will be
            let o = &self.men[k]; let mut t = 0.0; let mut d = o.p - from; for _ in 0..4 { d = o.p + V2::turned(o.face) * 0.9 + o.v * (t * 0.92) - from; t = (d.len() / PASS).min(2.6); } d.unit() * PASS
        } else { want * PASS + own * 0.8 };
        self.puck.v = v3(v.x, 0.12, v.y); self.gone(i); self.to = best; if i == self.you && let Some(k) = best { self.take(k); }
        self.men[i].go(Act::Pass); self.say(Tell::Pass, 1.0, i);
    }
    // ---------------------------------------------------------------- skating
    fn skate(&mut self, i: usize) {
        let has = self.holder == Some(i); let puck = self.puck.flat(); let m = &mut self.men[i]; m.t = m.t.saturating_add(1); let old = m.face; let stick = m.pad.stick; let mut brake = 0.0; m.push = 0.0;
        match m.act {
            Act::Free | Act::Stop | Act::Flip | Act::Poke | Act::Hook | Act::Joy | Act::Burst => {
                let slow = match m.act { Act::Burst => 0.0, Act::Flip | Act::Poke | Act::Hook => 0.35, _ => 1.0 };
                if stick.len() < 0.3 { if m.act == Act::Stop { m.go(Act::Free); } if m.v.len() < 0.25 { m.v = v2(0.0, 0.0); } }
                else {
                    let want = stick.angle(); let s = m.attack(); let sight = puck - m.p; let home = wrap(want - if s > 0.0 { PI } else { 0.0 }).abs(); let ahead = wrap(sight.angle() - if s > 0.0 { 0.0 } else { PI }).abs();
                    // going home with the puck in front of him he skates backwards
                    m.back = !has && m.act != Act::Burst && if m.back { home < 1.18 && ahead < 1.97 } else { m.p.x * s < 0.0 && home < 0.4 && ahead < 1.18 && (m.v.len() < 0.3 || wrap(m.v.angle() - want).abs() < 1.18) };
                    let want = if m.back { want + PI } else { want }; let off = wrap(want - m.face); let pace = m.v.len(); let along_face = m.v.dot(V2::turned(m.face)) * if m.back { -1.0 } else { 1.0 };
                    let about = off.abs() > 2.65 || (m.act == Act::Stop && off.abs() > 1.9);
                    if about && along_face > pace * 0.38 && pace > 0.4 && slow > 0.9 { if m.act != Act::Stop { m.go(Act::Stop); if pace > 5.0 { self.told.push((Tell::Spray, pace, i)); } } brake = BRAKE; }
                    else {
                        let m = &mut self.men[i]; if m.act == Act::Stop { m.go(Act::Free); }
                        let rate = if pace < 1.6 && off.abs() > 1.0 { PIVOT } else { TURN * (1.0 - 0.5 * (pace / FAST).powi(2).min(1.0)) } * (0.85 + 0.2 * m.card.agile) * if slow < 0.3 { 0.3 } else { 1.0 };
                        m.face += off.clamp(-rate * TICK, rate * TICK); let left = wrap(want - m.face).abs();
                        // the push follows a turn an eighth of a circle at a time: that is what makes it glide out of bends
                        if left < 0.03 || wrap(m.face - m.drive).abs() >= FRAC_PI_4 - 0.01 { m.drive = m.face; }
                        if slow > 0.0 && !(pace < 1.6 && left > 0.9) {
                            let a = (13.4 + 9.8 * m.card.agile) * slow * if stick.len() > 0.75 { 1.0 } else { stick.len() / 0.75 }; let push = V2::turned(m.drive) * if m.back { -1.0 } else { 1.0 }; let n = m.v + push * (a * TICK); let top = m.top() * if m.back { 0.72 } else { 1.0 };
                            if n.len() <= top || n.len() < pace { m.v = n; } else if pace <= top { m.v = n.unit() * top.min(n.len()); }
                            m.push = slow;
                        }
                    }
                }
            }
            Act::Down { .. } => { brake = 5.0; }
            _ => { if m.act == Act::Reel { brake = 2.0; } }
        }
        let m = &mut self.men[i]; let q = m.v.len(); if q > 0.0 { m.v = m.v * ((q - brake * TICK).max(0.0) / q); }
        m.v = m.v * (1.0 - FADE * TICK); m.p += m.v * TICK; if m.push == 0.0 { m.drive = m.face; } m.face = wrap(m.face); m.turning = mix(m.turning, wrap(m.face - old) / TICK, 0.25);
        if has { let t = m.turning; if t.abs() > 1.6 { m.side = mix(m.side, -t.signum(), 0.16); } else if t.abs() < 0.5 && m.side < 0.2 { m.side = mix(m.side, 1.0, 0.02); } } else { m.side = mix(m.side, 1.0, 0.05); }
        let quick = m.v.len(); let b = m.beat; if m.push > 0.0 { m.beat += (0.95 + 0.040 * quick) * TICK * if m.back { 0.8 } else { 1.0 }; } if (b * 2.0) as i64 != (m.beat * 2.0) as i64 && !m.back { self.told.push((Tell::Push, 1.0, i)); }
        let m = &mut self.men[i];
        let (over, next) = match m.act { Act::Shot => (22, Act::Free), Act::Pass => (24, Act::Free), Act::Burst => (26, Act::Free), Act::Poke => (22, Act::Free), Act::Hook => (30, Act::Free), Act::Reel => (24, Act::Free), Act::Down { back } => (DOWN, Act::Rise { back }), Act::Rise { .. } => (UP, Act::Free), Act::Flip => (26, Act::Free), Act::Joy => (170, Act::Free), _ => (u16::MAX, Act::Free) };
        if m.t == 5 && m.act == Act::Flip && has { let d = V2::turned(m.face); let v = d * 9.0 + m.v * 0.5; self.puck.v = v3(v.x, 8.4, v.y); self.puck.spin = 14.0; self.puck.tilt = 0.7; self.gone(i); self.say(Tell::Flip, 1.0, i); }
        let m = &mut self.men[i]; if m.t >= over { m.go(next); }
        // walls and goals
        let (d, inw) = wall(m.p); let fat = 0.52; if d < fat { m.p += inw * (fat - d); let into = -m.v.dot(inw); if into > 0.0 { m.v += inw * (into * 1.05); if into > 4.5 { self.told.push((Tell::Puck(Touch::Board), into, i)); } } }
        for s in [-1.0f32, 1.0] { let q = m.p - v2(s * (GOAL + 0.42), 0.0); let e = v2(q.x / 1.02, q.y / 1.42); let l = e.len(); if l < 1.0 && l > 1e-4 { let n = v2(q.x / 1.04, q.y / 2.0).unit(); m.p += q * (1.0 / l - 1.0); let into = -m.v.dot(n); if into > 0.0 { m.v += n * into; } } }
    }
    // ---------------------------------------------------------------- bodies
    fn meet(&mut self) {
        for i in 0..self.men.len() { for k in i + 1..self.men.len() {
            let (a, b) = (&self.men[i], &self.men[k]); if !a.standing() || !b.standing() { continue; }
            let d = b.p - a.p; let l = d.len(); if l >= 1.12 || l < 1e-4 { continue; }
            let n = d * (1.0 / l); let close = (a.v - b.v).dot(n); let (wa, wb) = (a.card.weight, b.card.weight); let hard = |m: &Skater, to: V2| m.act == Act::Burst && m.v.dot(to) > 4.0; let foe = a.team != b.team; let (ha, hb) = (foe && hard(a, n), foe && hard(b, -n)); let w = wb / (wa + wb);
            self.men[i].p += n * ((l - 1.12) * w); self.men[k].p += n * ((1.12 - l) * (1.0 - w)); if close <= 0.0 { continue; }
            let j = n * (close * 1.25); self.men[i].v += -j * w; self.men[k].v += j * (1.0 - w);
            if ha || hb { let (by, on, dir) = if ha && (!hb || self.men[i].v.len() > self.men[k].v.len()) { (i, k, n) } else { (k, i, -n) }; if close * self.men[by].card.weight / self.men[on].card.weight > 5.0 { self.knock(on, dir, close); self.say(Tell::Check, close, by); } else { self.say(Tell::Bump, close, by); } }
            else if foe && close > 15.0 { self.men[i].go(Act::Reel); self.men[k].go(Act::Reel); for q in [i, k] { if self.holder == Some(q) { self.loose(q, n * 2.0); } } self.say(Tell::Bump, close, i); }
            else if close > 3.0 { self.say(Tell::Bump, close, i); }
        } }
        for m in self.men.iter_mut() { let (d, inw) = wall(m.p); if d < 0.52 { m.p += inw * (0.52 - d); } } // nobody is squeezed through the boards
    }
    fn knock(&mut self, i: usize, dir: V2, hard: f32) {
        if self.holder == Some(i) { self.loose(i, dir * 3.0); }
        let m = &mut self.men[i]; let back = dir.dot(V2::turned(m.face)) < 0.0; m.v += dir * (hard * 0.25); m.go(Act::Down { back }); m.push = 0.0; if i == self.you { self.aim = None; } self.say(Tell::Fall, hard, i);
    }
    fn loose(&mut self, i: usize, push: V2) { let v = self.men[i].v * 0.6 + push + v2(self.dice.both(), self.dice.both()) * 1.6; self.puck.v = v3(v.x, 0.0, v.y); self.gone(i); self.men[i].rest = 30; }
    // ---------------------------------------------------------------- the puck
    pub fn on_stick(&self, i: usize) -> V2 {
        let m = &self.men[i]; let f = V2::turned(m.face); let l = f.left(); let quick = (m.v.len() / 9.0).min(1.0);
        if m.act == Act::Wind { return m.p + f * 1.08 + l * 0.46; }
        let sway = (m.beat * 2.0 * PI).sin() * 0.13 * quick; m.p + f * (1.48 + 0.06 * quick) + l * (0.30 * m.side + sway)
    }
    fn puck_moves(&mut self) {
        if let Some(i) = self.holder {
            let to = self.on_stick(i); let at = self.puck.flat(); let n = at.mix(to, 0.45) + self.men[i].v * (TICK * 0.55); let mut n = if (n - to).len() > 0.8 { to + (n - to).unit() * 0.8 } else { n };
            let (d, inw) = wall(n); if d < SIZE { n += inw * (SIZE - d); }
            // carried over the line: that counts too
            for s in [-1.0f32, 1.0] { if (n.x * s) > GOAL && (at.x * s) <= GOAL && n.y.abs() < POST - 0.03 { self.puck.p = v3(n.x, 0.0, n.y); self.puck.v = v3(s * 2.0, 0.0, 0.0); self.puck.netted = s as i8; self.gone(i); self.goal(s as i8); return; } }
            let v = (n - at) * (1.0 / TICK); self.puck.p = v3(n.x, self.puck.p.y * 0.6, n.y); self.puck.v = v3(v.x, 0.0, v.y); self.puck.turned += (v.dot(V2::turned(self.men[i].face).left())) * 0.05; self.puck.spin = 0.0; self.puck.tilt *= 0.8;
        } else {
            let mut t = std::mem::take(&mut self.touch); self.puck.step(TICK, &mut t); for (q, hard) in t.drain(..) { if let Touch::Goal(s) = q { self.goal(s); } else { self.told.push((Tell::Puck(q), hard, 0)); } } self.touch = t;
            // nothing happens any more: once more from the middle
            let far = self.men.iter().filter(|m| m.standing()).map(|m| (m.p - self.puck.flat()).len()).fold(99.0, f32::min); if self.puck.p.x.abs() > GOAL && self.puck.v.len() < 0.4 && far > 0.6 && self.pause == 0 { self.stuck += 1; } else { self.stuck = 0; } if self.stuck > 60 * 12 { self.pause = 1; self.stuck = 0; }
        }
    }
    fn goal(&mut self, s: i8) {
        if self.pause > 0 { return; } let t = if s > 0 { 0 } else { 1 }; self.score[t] += 1; self.pause = 200; self.aim = None; self.say(Tell::Goal(s), 1.0, self.last);
        for m in self.men.iter_mut() { if m.team == t as u8 && m.standing() { m.go(Act::Joy); } }
    }
    fn catch(&mut self, i: usize) {
        if self.men[i].armed > 0 && self.men[i].free() { // straight on into the goal
            self.holder = Some(i); let to = self.target(i); let from = self.puck.p; self.men[i].wind = 22; self.men[i].armed = 0; let f = v2(to.x, to.z) - self.men[i].p; self.men[i].face = f.angle(); self.let_fly(i, from, to, 31.0); self.men[i].go(Act::Shot); self.say(Tell::Slap, 31.0, i); return;
        }
        self.holder = Some(i); self.to = None; self.last = i; self.men[i].back = false; self.puck.v = v3(0.0, 0.0, 0.0); if self.men[i].act == Act::Stop { self.men[i].go(Act::Free); } self.say(Tell::Pick, 1.0, i); if self.men[i].team == 0 { self.take(i); }
    }
    fn sticks(&mut self) {
        if self.pause > 0 { return; } let at = self.puck.flat();
        if self.holder.is_none() {
            if self.puck.netted != 0 || self.puck.p.y > 1.0 { return; } let mut best = None; let mut near = f32::MAX;
            for (i, m) in self.men.iter().enumerate() {
                if m.rest > 0 || !m.standing() || matches!(m.act, Act::Wind | Act::Shot | Act::Pass | Act::Reel | Act::Joy) { continue; }
                let d = (at - reach(m)).len().min((at - m.p).len() * 0.8); let mine = self.to == Some(i); let pace = (self.puck.pace() - m.v).len(); let r = if mine { 1.5 } else if m.act == Act::Poke { 1.45 } else if pace > 24.0 { 0.45 } else { 1.05 }; if d < r && d < near { near = d; best = Some(i); }
            }
            if let Some(i) = best { self.catch(i); } return;
        }
        let h = self.holder.unwrap(); let (team, hands) = (self.men[h].team, self.men[h].card.hands);
        for i in 0..self.men.len() {
            let m = &self.men[i]; if m.team == team || !m.standing() || m.rest > 0 { continue; } let d = (at - reach(m)).len(); let body = (self.men[h].p - m.p).len(); let front = wrap((at - m.p).angle() - m.face).abs() < 1.2; let act = m.act; let t = m.t; let skill = m.card.hands;
            match act {
                Act::Poke if (3..14).contains(&t) && d < 1.35 && front => { if self.dice.next() < 0.13 + 0.1 * skill { let dir = (at - self.men[i].p).unit(); self.loose(h, dir * 3.5); self.men[i].rest = 0; self.say(Tell::Pick, 1.0, i); return; } }
                Act::Hook if body < 1.9 && front => { let m = &mut self.men[h]; m.v = m.v * (1.0 - 3.4 * TICK); if t > 6 && self.dice.next() < 0.012 { self.loose(h, v2(0.0, 0.0)); return; } }
                Act::Free if d < 0.75 && front && self.men[h].act != Act::Wind => { if self.dice.next() < 0.020 * (1.2 - hands) * (0.6 + skill) { self.loose(h, v2(0.0, 0.0)); return; } }
                _ => {}
            }
        }
    }
    // ---------------------------------------------------------------- for the picture
    pub fn place(&self, i: usize) -> (V2, f32) { let m = &self.men[i]; let k = self.left; (m.was.0.mix(m.p, k), m.was.1 + wrap(m.face - m.was.1) * k) }
    pub fn puck_at(&self) -> V3 { if (self.puck.p - self.puck_was).len() > 3.0 { self.puck.p } else { self.puck_was.mix(self.puck.p, self.left) } }
    pub fn quarter(a: f32) -> f32 { (a / FRAC_PI_4).round() * FRAC_PI_4 }
}
impl Skater { pub fn release(&self) -> u16 { if self.wind <= 5 { 4 } else if self.wind <= 11 { 11 } else { (2 * self.wind).saturating_sub(7).min(36) } } }
