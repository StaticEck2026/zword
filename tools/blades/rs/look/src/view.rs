//! The new picture: as wide and high as the screen, one dot for one dot of the game.
#[allow(unused_imports)] use crate::boards::puck;
use crate::prelude::*;
use crate::board::{Board, Canvas, Match, TEAMS};
use crate::men::{Men, Paint, Sheet, TV};
use crate::rink::{Mood, Rink, TALL, WIDE};
use blades_game::{Figure, Screen};
use crate::body::{Body, Told};
use crate::doll::{Dolls, Thing};
use crate::layers::{Layers, BAR, HOLE, MORE};

/// a bit of snow in the air
pub struct Grain { pub x: f32, pub y: f32, pub z: f32, pub vx: f32, pub vy: f32, pub vz: f32, pub c: u8, pub left: u8, /** breath, not snow: rises and thins out */ pub air: bool, /** a splinter: stays where it falls */ pub glass: bool }
/// The eye that follows the puck: it starts and stops softly.
#[derive(Clone, Copy, Default)]
struct Eye { x: f32, y: f32, vx: f32, vy: f32, open: bool }
impl Eye {
    fn follow(&mut self, x: f32, y: f32) {
        if !self.open || (x - self.x).abs() > 260.0 || (y - self.y).abs() > 90.0 { *self = Eye { x, y, vx: 0.0, vy: 0.0, open: true }; return }
        // a spring without any swinging
        const W: f32 = 0.135; let k = 1.0 / (1.0 + W + 0.48 * W * W + 0.235 * W * W * W);
        let one = |at: &mut f32, v: &mut f32, to: f32| { let d = *at - to; let t = *v + W * d; *v = (*v - W * t) * k; *at = to + (d + t) * k };
        one(&mut self.x, &mut self.vx, x); one(&mut self.y, &mut self.vy, y);
    }
}


pub struct Moment<'a> { pub ram: &'a [u8; 0x800], pub screen: &'a Screen, pub placed: &'a [Figure] }
#[derive(Clone, Copy, Default)]
struct Away { f: Figure, age: u8 }
pub struct View {
    /// 256 to 640 dots wide, 240 to 280 high
    pub wide: i32,
    pub high: i32,
    pub picture: Vec<u32>,
    pub rink: Rink,
    fight: crate::brawl::Fight,
    room: crate::room::Room,
    brawled: u32,
    /// how far the picture has gone along with the two who fight
    pan: f32,
    pub men: Men,
    pub moves: crate::moves::Moves,
    board: Board,
    scenes: crate::scene::Scenes,
    away: [Away; 32],
    feet: [(i32, i32); 32],
    /// the parts of the rink's picture, for screens that move them by less than a dot
    pub parts: Layers,
    /// put together at once, one dot for one dot
    pub whole: bool,
    bodies: [Body; 10],
    keepers: [crate::keeper::Body; 2], painter: crate::keeper::Painter,
    pub dolls: Dolls,
    pub grains: Vec<Grain>, idle: [i32; 2], pub trouble: crate::boards::Trouble, led: crate::led::Led, last_goal: usize, pub show: crate::show::Show, nets: crate::net::Nets, sky: crate::sky::Sky, scored: bool, flew: f32, last: (f32, f32), held_air: f32,
    eye: Eye,
    was: [(f32, f32, i32); 32],
    held: (f32, f32), grip: f32,
    dice: i32,
    joy: [i32; 2],
    game: Match,
    pub now: i32,
    /// the corner of the rink that is shown
    pub corner: (i32, i32),
    screen: i32,
    dark: i32,
}
fn blend(a: u32, b: u32, k: u32) -> u32 { let f = |s: u32| ((a >> s & 255) * (256 - k) + (b >> s & 255) * k) >> 8 << s; f(16) | f(8) | f(0) }
/// the colour that stands for a team: that of the shirts, if it is not too pale
fn shirt(a: u8, b: u8) -> u8 { let v = TV[b as usize & 63]; if (v >> 16) + (v >> 8 & 255) + (v & 255) > 560 || v == 0 { a } else { b } }
/// 1 the shot at the goal, 2 the fight
fn close(m: &Moment) -> usize { if !matches!(m.ram[0x18], 2 | 5 | 7) { return 0 } match m.ram[0x30] { 0x10 => 2, 0x0d | 0x11 | 0x12 => 1, _ => 0 } }
impl View {
    pub fn new() -> View {
        View { wide: 400, high: 240, picture: Vec::new(), fight: crate::brawl::Fight::load(), room: crate::room::Room::load(), brawled: 0, pan: 0.0, rink: Rink::load(), men: Men::load(), moves: crate::moves::Moves::load(), board: Board::load(), scenes: crate::scene::Scenes::load(), away: [Away::default(); 32], feet: [(0, 0); 32], parts: Layers::default(), whole: true, bodies: [Body::default(); 10], dolls: Dolls::load(), grains: Vec::new(), idle: [0; 2], trouble: Default::default(), led: crate::led::Led::load(), last_goal: 0, show: crate::show::Show::load(), nets: Default::default(), sky: Default::default(), scored: false, flew: 0.0, last: (0.0, 0.0), held_air: 0.0, keepers: [Default::default(); 2], painter: crate::keeper::Painter::new(), eye: Eye::default(), was: [(0.0, 0.0, -9); 32], held: (0.0, 0.0), grip: 0.24, dice: 0, joy: [0; 2], game: Match::default(), now: 0, corner: (0, 0), screen: 0, dark: 0 }
    }
    pub fn show(&mut self, m: &Moment) {
        self.now += 1;
        self.picture.resize((self.wide * self.high) as usize, 0);
        let r = m.ram;
        let cam = r[0x40] as i32 | (r[0x41] as i32) << 8;
        let light = m.screen.shown & 0x18 != 0;
        let (rink, rows) = if matches!(r[0x18], 0 | 2 | 5 | 6 | 7) { self.rink.shown(&m.screen.map, cam) } else { (false, 0) };
        let rink_now = rink;
        // how bright the game shows its picture: the light grey of the ice goes 10, 00, 0f
        let ring = !rink_now && close(m) == 2 && r[0x32] != 0;
        let bright = if !light { 0 } else if ring { match m.screen.colours[1] { 0x20 | 0x30 => 256, 0x10 => 170, 0 => 90, _ => 0 } } else { match m.screen.colours[0] { 0x10 => 256, 0x20 | 0x30 => 256, 0 => 120, _ => 0 } };
        self.dark = bright;
        // the scenes seen close: the tiles of the penalty shot and of the fight lie in the map
        let close = if rink || r[0x32] == 0 { 0 } else { close(m) };
        if !rink { self.moves.forget(); self.eye.open = false; self.grains.clear(); for b in &mut self.bodies { b.forget() } }
        self.parts.on = false;
        if rink { self.rink_scene(m, cam, r[0x42] as i32, rows) } else if close > 0 { self.close(m, close) } else { self.old(m, bright) }
        let grey = m.screen.shown & 1 != 0;
        if rink {
            let f = |c: u32| { let c = if bright < 256 { blend(0, c, bright as u32) } else { c }; if grey { let v = ((c >> 16 & 255) * 5 + (c >> 8 & 255) * 9 + (c & 255) * 2) >> 4; v << 16 | v << 8 | v } else { c } };
            self.parts.finish(if bright < 256 || grey { Some(&f) } else { None });
            if self.whole { self.parts.flat(&mut self.picture, self.wide, self.high, 1, 1.0) }
            return
        }
        if close > 0 && bright < 256 { for c in &mut self.picture { *c = blend(0, *c, bright as u32) } }
        if grey { for c in &mut self.picture { let v = ((*c >> 16 & 255) * 5 + (*c >> 8 & 255) * 9 + (*c & 255) * 2) >> 4; *c = v << 16 | v << 8 | v } }
        for c in &mut self.picture { *c |= 0xff00_0000 }
    }
    fn follow(&mut self, m: &Moment) {
        let (r, c) = (m.ram, &m.screen.colours);
        let g = &mut self.game;
        g.now = self.now;
        g.teams = [r[0x2a], r[0x2b]];
        if c[0] == 0x10 && r[0x32] == 0 { g.colours = [shirt(c[17], c[18]), shirt(c[21], c[22])] }
        let new = [r[0x7e5], r[0x7e9]];
        g.scored = if r[0x30] == 8 { Some(r[0x6c] as usize & 1) } else { None };
        g.score = new;
        g.time = [r[0xc0], r[0xc1], r[0xc2], r[0xc3]];
        g.period = r[0x34] + 1;
        for s in 0..2 {
            let to = if g.scored == Some(s) { 256 } else if r[0x30] == 0x0f || r[0x30] == 0x0e { 150 } else { 0 };
            self.joy[s] += ((to - self.joy[s]) / if to > 0 { 6 } else { 40 }) + (to - self.joy[s]).signum();
        }
    }
    fn rink_scene(&mut self, m: &Moment, cam: i32, vy: i32, rows: i32) {
        self.follow(m);
        let (w, h, r) = (self.wide, self.high, m.ram);
        let cy = vy; // where the game's own picture has its corner
        if matches!(r[0x30], 1 | 2 | 0) { self.rink.fresh() }
        // who is where: from the game's list, and those it left out because they were outside the old picture
        for a in &mut self.away { a.age = a.age.saturating_add(1) }
        let mut all: Vec<(Figure, f32, f32)> = Vec::new();
        for f in m.placed {
            match f.kind {
                0 => all.push((*f, (f.x as i32 + cam) as f32, (f.y as i32 + cy) as f32)),
                2 => { let k = f.slot as usize & 31; let id = if f.id != 0 { f.id } else { self.away[k].f.id }; self.away[k] = Away { f: Figure { id, x: (f.x as i32 + cam) as i16, y: (f.y as i32 + cy) as i16, ..*f }, age: 0 } }
                _ => {}
            }
        }
        for a in &self.away { if a.age < 4 && a.f.id != 0 && !all.iter().any(|q| q.0.slot == a.f.slot) { all.push((a.f, a.f.x as f32, a.f.y as f32)) } }
        // the game knows places finer than a dot
        let fine = |x: usize, y: usize, fx: usize, fy: usize, high: usize| ((r[x] as i32 | (r[high] as i32) << 8) as f32 + r[fx] as f32 / 256.0, r[y] as f32 + r[fy] as f32 / 256.0);
        for q in &mut all {
            let k = q.0.slot as usize;
            let p = match k { 0 => fine(0x96, 0x99, 0x95, 0x98, 0x97), 1..=12 => { let i = k - 1; fine(0x3a8 + i, 0x3cf + i, 0x39b + i, 0x3c2 + i, 0x3b5 + i) } _ => continue };
            if (p.0 - q.1).abs() < 2.0 && (p.1 - q.2).abs() < 2.0 { q.1 = p.0; q.2 = p.1 }
        }
        // where our own play puts them: through the gate, warming up, at the bench
        if let Some(s) = self.game.scored { self.last_goal = s }
        if self.game.scored.is_some() && !self.scored { let v = self.flew; self.nets.hit(r[0x96] as f32 + r[0x97] as f32 * 256.0, r[0x99] as f32, (v * 1.1).clamp(3.0, 6.5)) }
        self.scored = self.game.scored.is_some(); self.nets.step();
        let spots = self.show.step(r, if matches!(r[0x30], 8 | 9) { Some(1 - self.last_goal) } else { None }, self.now);
        for i in 0..10 { if let Some(s) = &spots[i] { all.retain(|q| q.0.slot as usize != i + 1); if s.light >= 0.0 { all.push((Figure { kind: 0, slot: i as u8 + 1, id: 4, look: (i & 1) as u8, ..Figure::default() }, s.at.0, s.at.1)) } }
            else if let Some(q) = all.iter_mut().find(|q| q.0.slot as usize == i + 1) { let d = self.show.rest(i, (q.1, q.2)); q.1 += d.0; q.2 += d.1 } }
        // what the new movements make of it
        let puck = all.iter().find(|q| q.0.slot == 0).map(|q| (q.1 as i32, q.2 as i32));
        let play = r[0x30] == 7;
        if let (Some(q), true) = (all.iter().find(|q| q.0.slot == 0), play) { let p = self.was[0]; if p.2 == self.now - 1 { let v = (q.1 - p.0).abs() + (q.2 - p.1).abs(); self.flew = v.max(self.flew * 0.9) } }
        let steers = |t: usize| (6..=7).contains(&r[0x30]) && r[0x1c] == 0 && (t == 0 || r[0x1d] != 0);
        let own = |i: usize| steers(i & 1) && r[0x602 + (i & 1)] as usize == i;
        let lit = (0..10).filter(|i| own(*i)).fold(0, |v, i| v | 1 << i);
        self.moves.watch(r, puck, lit, &m.screen.skaters, &m.screen.wind);
        let holds = r[0xac] as usize;
        for i in 0..10 {
            let Some(q) = all.iter().find(|q| q.0.slot as usize == i + 1) else { self.bodies[i].forget(); continue };
            let s = m.screen.skaters[i];
            let t = Told { at: (q.1, q.2), dir: (r[0x38e + i] & 7) as i32, way: s[0], want: if s[0] >= 0.0 { s[3] } else { -1.0 }, keys: r[0x42a + i] & 15 != 0, brake: s[1] != 0.0, sprint: s[2] != 0.0, puck: holds == i, hops: matches!(q.0.id, 0x2e | 0x2f), plain: false };
            let t = match &spots[i] { Some(s) => crate::show::Show::told(s), None => t };
            self.bodies[i].step(i, &t, &self.moves, self.now);
        }
        self.snow(m);
        // the skaters in the pose of this moment, and where the blades of their sticks are
        let mut drawn: Vec<(usize, Sheet)> = Vec::new(); let mut blade = None;
        for q in &all {
            let k = q.0.slot as usize; if !(1..=10).contains(&k) { continue }
            let i = k - 1; let go = if spots[i].is_some() { None } else { self.moves.now(i) };
            if go.is_none() && !matches!(q.0.id, 0..=0x11 | 0x2b..=0x36) { continue }
            let mut things: Vec<Thing> = Vec::new();
            if let Some(g) = &go { let s = if g.flip { -1.0 } else { 1.0 };
                for t in &g.key.sticks { let mut t = *t; t[1] *= s; t[4] *= s; things.push(Thing::Stick(t)) } for t in &g.key.breath { things.push(Thing::Breath(*t)) } }
            let b = &self.bodies[i]; let s = self.dolls.draw(b.pose(), b.heading as f64, &things);
            if holds == i && b.low() && r[0x49f + i] & 0x0f == 0 && play {
                // it lies beside the blade; which of the two is nearer to us covers the other
                let e = self.dolls.blade; let (c, n) = (b.heading.cos(), b.heading.sin()); let by = b.puck;
                blade = Some((q.1 + e.0 - n * by.0, q.2 + e.1 + c * by.0 * 0.5 + by.1, q.2 + if n < -0.3 || by.0 * c < -0.6 || by.1 > 0.8 { -0.1 } else { 0.1 })) }
            drawn.push((k, s));
        }
        // the goalkeepers
        for n in 0..2 {
            use crate::keeper::*;
            let i = 10 + n; let q = all.iter().find(|q| q.0.slot as usize == i + 1 && matches!(q.0.id, 0x3a | 0x3b | 0x54)).copied(); let Some(q) = q else { self.keepers[n].forget(); continue };
            let k = &m.screen.keepers[n]; let right = r[0x444 + i] & 1 != 0; let held = holds == i && r[0x54] & 0x80 == 0; let puck = all.iter().find(|q| q.0.slot == 0).map_or((420.0, 147.0), |q| (q.1, q.2));
            let look = if held { if right { core::f32::consts::PI } else { 0.0 } } else { ((puck.1 - q.2) * 1.57).atan2(puck.0 - q.1) };
            let t = if k.on { Told { kind: if r[0x30] != 7 && k.kind == READY { LOOSEN } else { k.kind }, age: k.age, side: k.side, look, v: if right { -k.vy } else { k.vy }, right, held, hit: k.hit } }
                else { let act = r[0x49f + i] & 15; Told { kind: if act == 3 || r[0x30] == 8 && q.0.id == 0x54 { SLUMP } else if act == 1 || act == 2 { PASS } else if held { HOLD } else if r[0x30] == 8 && (0..2).any(|j| j != n && r[0x4a9 + j] & 15 == 3) { CHEER } else { READY }, age: self.idle[n].min(200) as u8, side: 0.0, look, v: 0.0, right, held, hit: 0 } };
            self.idle[n] = if k.on || !matches!(t.kind, PASS | SLUMP) { 0 } else { self.idle[n] + 1 };
            self.keepers[n].step(&t, self.now); let s = self.painter.draw(&self.dolls, &self.keepers[n], right);
            if held && r[0x49f + i] & 0x0f == 0 { // in the glove, under him, or in front of the blade
                blade = Some(match t.kind { SMOTHER | GLOVE => (q.1 + self.painter.glove.0, q.2 + self.painter.glove.1 + if t.kind == SMOTHER { 2.0 } else { 0.0 }, q.2 - 0.1), _ => (q.1 + self.painter.blade.0, q.2 + self.painter.blade.1, q.2 + 0.1) }) }
            drawn.push((i + 1, s));
        }
        if play { self.trouble.fine = m.screen.skaters.iter().any(|s| s[0] >= 0.0) }
        if let Some(i) = (0..10).find(|i| self.bodies[*i].low() && r[0x49f + i] & 15 == 0) { let p = *self.bodies[i].pose(); if self.trouble.thrown.is_none() { self.trouble.stand = Some(p) } }
        self.trouble(m); let over = self.flying(&mut all, &mut drawn);
        // the puck lies against the blade of whoever has it, and leaves it softly
        let mut depth = None;
        if let Some(q) = all.iter_mut().find(|q| q.0.slot == 0) {
            let to = blade.map_or((0.0, 0.0), |b| (b.0 - q.1, b.1 - q.2)); let far = to.0.abs() + to.1.abs() > 26.0;
            self.grip = if blade.is_some() { (self.grip + 0.05).min(1.0) } else { 0.24 }; let k = self.grip; if !far { self.held.0 += (to.0 - self.held.0) * k; self.held.1 += (to.1 - self.held.1) * k }
            q.1 += self.held.0; q.2 += self.held.1; if let (Some(b), false) = (blade, far) { depth = Some(b.2) }
        }
        let deep = |q: &(Figure, f32, f32)| match depth { _ if q.0.slot == 0 && depth.is_none() && crate::net::Nets::holds(q.1, q.2) => 133.5, Some(d) if q.0.slot == 0 => d, _ if matches!(q.0.slot, 11 | 12) => q.2.max(134.0), _ => q.2 };
        all.sort_by(|a, b| deep(a).partial_cmp(&deep(b)).unwrap_or(core::cmp::Ordering::Equal).then(a.0.slot.cmp(&b.0.slot)));
        // where everybody was one picture ago
        let now = self.now;
        let before = |was: &[(f32, f32, i32); 32], k: usize, x: f32, y: f32| { let p = was[k & 31]; if p.2 == now - 1 && (p.0 - x).abs() < 14.0 && (p.1 - y).abs() < 14.0 { (p.0, p.1) } else { (x, y) } };
        // ---- the eye
        let from = (self.eye.x, self.eye.y, self.eye.open);
        let mid = w as f32 / 2.0;
        let mut tx = (cam + 128) as f32 - mid; let ty = (cy - (h - 240) / 2).clamp(0, TALL - h) as f32;
        // the benches come into the picture when the play rests
        let ty = if matches!(r[0x30], 2..=5 | 8..=0x0c) { ty.min(6.0) } else { ty };
        if play { if let Some(q) = all.iter().find(|q| q.0.slot == 0) { let p = before(&self.was, 0, q.1, q.2); tx = q.1 + ((q.1 - p.0) * 9.0).clamp(-34.0, 34.0) - mid } }
        self.eye.follow(tx.clamp(0.0, (WIDE - w) as f32), ty);
        self.eye.x = self.eye.x.clamp(0.0, (WIDE - w) as f32); self.eye.y = self.eye.y.clamp(0.0, (TALL - h) as f32);
        let to = (self.eye.x, self.eye.y); let to = (to.0, (to.1 + self.trouble.jolt * (self.now as f32 * 2.1).sin()).clamp(0.0, (TALL - h) as f32)); let from = (self.last.0, self.last.1, from.2); self.last = to; let from = if from.2 && (from.0 - to.0).abs() < 8.0 && (from.1 - to.1).abs() < 8.0 { (from.0, from.1) } else { to };
        self.corner = (to.0.round() as i32, to.1.round() as i32);
        let (lw, lh) = ((w + 2 * MORE).min(WIDE), (h + 2 * MORE).min(TALL));
        let (vx, vy) = ((from.0.min(to.0) as i32 - 1).clamp(0, WIDE - lw), (from.1.min(to.1) as i32 - 1).clamp(0, TALL - lh));
        // marks of the skates
        self.rink.freeze(self.now);
        for &(f, x, y) in &all {
            if (1..=12).contains(&f.slot) {
                let k = f.slot as usize; let (x, y) = (x as i32, y as i32);
                let (ox, oy) = self.feet[k];
                if (ox, oy) != (x, y) && (ox - x).abs() + (oy - y).abs() < 12 && (self.now / 14 + k as i32) % 3 != 0 { let s = if self.now & 1 != 0 { -2 } else { 2 }; self.rink.mark(x + s, y - 1) }
                self.feet[k] = (x, y);
            }
        }
        let mut o = core::mem::take(&mut self.parts);
        o.begin(lw, lh, vx, vy, w); o.from = from; o.to = to;
        self.rink.ground(0, &mut o.ground, lw, lh, vx, vy);
        let of = |i: usize| TV[self.game.colours[i] as usize & 63];
        self.show.wet(&mut o.ground, (lw, lh), (vx, vy), 256);
        self.rink.cold(&mut o.ground, lw, lh, vx, vy, self.now);
        let mood = Mood { home: of(0), away: of(1), joy: self.joy, now: self.now };
        self.lights(m, 0); self.led.paint(0, &mut o.ground, lw, lh, vx, vy);
        self.rink.people(0, &mut o.ground, lw, lh, vx, vy, &mood);
        let paints = self.paints(m); let at = all.iter().find(|q| q.0.slot == 0).map_or((416.0, 150.0), |q| (q.1, q.2));
        self.show.benches(&mut self.dolls, &mut o.ground, (lw, lh), (vx, vy), [&paints[0], &paints[1]], at, self.joy, self.now);
        self.rink.shiver(&mut o.ground, lw, lh, vx, vy);
        let mut line = format!("{} {} - {} {}", TEAMS[self.game.teams[0] as usize & 7], self.game.score[0], self.game.score[1], TEAMS[self.game.teams[1] as usize & 7]);
        let mut c = 0xffb030;
        if self.game.scored.is_some() { line = "GOAL!".to_string(); if self.now / 8 % 2 == 0 { c = 0xffffff } }
        self.board.band(&mut Canvas { dots: &mut o.ground, w: lw, h: lh }, &line, vx, vy, self.now, c);
        self.rink.over(&mut o.ground, lw, lh, vx, vy, true);
        let what = &self.rink.places[0].what;
        let ice = |a: i32, b: i32| a >= 0 && a < WIDE && b >= 0 && b < TALL && what[(b * WIDE + a) as usize] & 16 != 0;
        // the puck: how high it is, its shadow
        // the camera over the ice looks at the puck, or at whoever has scored
        let hung_up = self.screen == 0 && !matches!(r[0x30], 0 | 1 | 3); if hung_up { let far = if r[0x30] == 8 { self.moves.scorer().and_then(|i| all.iter().find(|q| q.0.slot as usize == i + 1)) } else { None }; let see = far.map_or(at, |q| (q.1, q.2)); self.sky.step(see, to.1, r[0x30] == 8, self.now) } else { self.sky.forget() }
        { let c = [0, 1].map(|i| TV[self.game.colours[i] as usize & 63]); self.sky.below(&mut o, &self.rink, &self.board, &self.game, c, to.0 + mid, self.now) }
        let air = m.screen.air; let round = crate::boards::puck(air, self.now); let hidden = |a: i32, b: i32| { if a < 0 || a >= WIDE || b < 0 || b >= TALL { return false } let w = what[(b * WIDE + a) as usize]; w & 16 == 0 && (w != 0 || self.rink.pane_at(a, b) != 0) };
        if let Some(q) = all.iter().find(|q| q.0.slot == 0 && q.0.id == 2) { let p = (q.1, q.2); self.below(&mut o, p, before(&self.was, 0, p.0, p.1), air) }
        for pass in 0..2 {
            let mut hung = 0;
            for q in &all { let &(f, x, y) = q;
                if pass == 1 { while hung < 3 && deep(q) > crate::net::DEEP[hung] { self.nets.put(hung, &mut o); hung += 1 } }
                let k = f.slot as usize; if k == 0 && self.trouble.gone.is_some() || f.id == 0x2a && self.trouble.fine { continue }
                let new = drawn.iter().find(|d| d.0 == k).map(|d| &d.1);
                let new = if k == 0 && f.id == 2 { Some(&round) } else { new }; let gone = over.is_some_and(|v| v.0 == k);
                let Some((s, turned)) = new.map(|s| (s, false)).or(self.men.sheet(f.id as usize).map(|s| (s, f.look & 0x40 != 0))) else { continue };
                let man = (1..=12).contains(&k);
                let was = before(&self.was, k, x, y); let (y, was) = if k == 0 { (y - air, (was.0, was.1 - if was == (x, y) { air } else { self.held_air })) } else { (y, was) };
                let spot = if (1..=10).contains(&k) { spots[k - 1] } else { None }; let behind = spot.is_some_and(|s| s.behind); let clip = |a: i32, b: i32| !self.show.wall(a, b);
                let p = &paints[if (0x57..=0x5e).contains(&f.id) || k == 0 { 0 } else if f.look & 3 == 3 && man { k - 1 & 1 } else { f.look as usize & 3 }];
                let dim: Paint; let p = match spot { Some(s) if s.light < 1.0 => { let f = 40 + (s.light * 216.0) as u32; dim = p.map(|c| blend(0x0a0c16, c, f)); &dim } _ => p };
                if pass == 0 { if k != 0 && !gone && !behind && spot.map_or(true, |s| s.lift == 0.0) && f.id != 0x2a && f.look & 0x20 == 0 { o.mirror(s, turned, p, was, (x, y), &ice) } }
                else {
                    // the one you steer has a light edge
                    let edge = if (1..=10).contains(&k) && own(k - 1) { Some(if k & 1 != 0 { 0xffe050 } else { 0x60e8ff }) } else { None };
                    o.put(s, turned, p, edge, was, (x, y), if behind { Some(&clip) } else if f.look & 0x20 != 0 { Some(&ice) } else if gone && over.unwrap().1 { Some(&hidden) } else { None })
                }
            }
            if pass == 1 { while hung < 3 { self.nets.put(hung, &mut o); hung += 1 } }
        }
        for &(f, x, y) in &all { self.was[f.slot as usize & 31] = (x, y, now) }
        self.held_air = air; self.sky.above(&mut o, to.1, self.now); self.rink.over(&mut o.front, lw, lh, vx, vy, false); self.above(m, &mut o);
        for g in &self.grains { let (x, y) = (g.x.round() as i32 - vx, (g.y - g.z).round() as i32 - vy); for (a, b) in if g.air && g.left > 9 { &[(0, 0), (1, 0), (0, 1)][..] } else { &[(0, 0)] } { let (x, y) = (x + a, y + b); if x >= 0 && y >= 0 && x < lw && y < lh { let d = &mut o.front[(y * lw + x) as usize]; if *d == HOLE { *d = paints[0][g.c as usize] & 0xff_ffff } } } }
        self.show.machine(&mut o.front, (lw, lh), (vx, vy), self.now, 256);
        // what the referee calls
        if play { self.calm() }
        if matches!(r[0x36], 0x81 | 0x82) && r[0x1a] & 0x10 == 0 {
            let s = if r[0x36] == 0x81 { if self.odd() { self.call() } else { "ICING!" } } else { "PENALTY!" };
            let n = self.board.long(s);
            let (x, y) = (r[0x324] as i32 + cam - vx, (r[0x312] as i32).max(0x40) - 0x26 + cy - vy);
            let e = self.corner.0 - vx;
            self.board.cry(&mut Canvas { dots: &mut o.front, w: lw, h: lh }, s, (x - n / 2).clamp(e + 2, e + w - n - 2), y, 0xffd838);
        }
        self.screen = if rows > 0 { (self.screen + 8).min(rows * 8) } else { (self.screen - 12).max(0) };
        if self.screen > 0 { self.big_screen(m, &mut o.front, (lw, lh), 320 - vx, 63 - vy) }
        else if matches!(r[0x18], 2 | 5) { let g = self.game; self.board.score(&mut Canvas { dots: &mut o.bar, w, h: BAR }, &g) }
        self.parts = o;
    }
    pub fn luck(&mut self) -> f32 { self.dice += 1; crate::art::luck(self.dice, 77) }
    /// what the boards show in this moment
    fn lights(&mut self, m: &Moment, place: usize) {
        use crate::led::Now::*; let r = m.ram; if let Some(s) = self.game.scored { self.last_goal = s }
        let now = match (r[0x30], r[0x36]) { (8 | 9, _) => Goal(self.last_goal), (0x10 | 0x12, _) => Fight, (0x0d | 0x11, _) => Duel, (0x0a..=0x0c, _) => Break, (0..=4, _) => Welcome, (_, 0x82) => Penalty, (0x13, _) | (_, 0x81) => if self.odd() { if self.call().starts_with('T') { Broken } else { Out } } else { Icing }, _ => Play };
        let c = [TV[self.game.colours[0] as usize & 63], TV[self.game.colours[1] as usize & 63]];
        self.led.step(&self.board, now, self.game.teams, c, self.now, place)
    }
    /// Snow from the blades: a wall of it when somebody stops, a little at every hard turn
    fn snow(&mut self, m: &Moment) {
        for i in 0..10 {
            let b = self.bodies[i]; let (hx, hy) = (b.heading.cos(), b.heading.sin()); let at = self.was[i + 1];
            if at.2 != self.now - 1 { continue }
            let list: Vec<[f32; 5]> = match self.moves.now(i) { Some(g) if g.begins && !b.plain() => g.key.snow.iter().map(|s| { let mut s = *s; if g.flip { s[1] = -s[1] } s }).collect(), _ => Vec::new() };
            for [f, r, n, far, high] in list { for _ in 0..(n * 0.5) as i32 {
                let (p, q, u, v) = (self.luck(), self.luck(), self.luck(), self.luck()); let go = far / 15.0 * (0.4 + 0.8 * p); let side = (q - 0.5) * 0.4;
                let (a, c) = (f + 2.0 * u, r + (v - 0.5) * 6.0);
                self.grains.push(Grain { x: at.0 + a * hx - c * hy, y: at.1 + (a * hy + c * hx) * 0.42, z: u * 2.0, vx: go * hx - side * hy, vy: (go * hy + side * hx) * 0.42, vz: (0.2 * high * (0.3 + 0.7 * q)).sqrt(), c: [28, 29, 28, 30][(v * 3.99) as usize], left: 14 + (p * 12.0) as u8, air: false, glass: false }) } }
            if m.screen.skaters[i][1] != 0.0 && b.speed() > 0.9 { for _ in 0..3 {
                let (vx, vy) = (at.0 - self.feet[i + 1].0 as f32, 0.0f32); let _ = (vx, vy); let (p, q, u) = (self.luck(), self.luck(), self.luck()); let go = b.speed() * (0.5 + 0.7 * p);
                self.grains.push(Grain { x: at.0 + 5.0 * hx + (q - 0.5) * 7.0, y: at.1 + 2.0 * hy + (u - 0.5) * 3.0, z: 0.5, vx: go * hx, vy: go * hy * 0.5, vz: 0.4 + 0.9 * q, c: [28, 29, 28, 30][(u * 3.99) as usize], left: 12 + (p * 10.0) as u8, air: false, glass: false }) } }
        }
        // breath in the cold hall
        for i in 0..12 {
            let at = self.was[i + 1]; if at.2 != self.now - 1 { continue }
            let t = (self.now + i as i32 * 47) % (96 + i as i32 * 5); if t > 12 || t % 3 != 0 { continue }
            let (hx, hy, v, z) = if i < 10 { let b = self.bodies[i]; (b.heading.cos(), b.heading.sin(), b.speed(), 20.0) } else { (if m.ram[0x444 + i] & 1 != 0 { -1.0 } else { 1.0 }, 0.0, 0.0, 17.0) };
            let (p, q) = (self.luck(), self.luck()); let go = v * 0.8 + 0.35 + 0.25 * p;
            self.grains.push(Grain { x: at.0 + 7.0 * hx, y: at.1 + 2.0 * hy + 0.1, z: z + q * 1.6, vx: go * hx, vy: go * hy * 0.5, vz: 0.05 + 0.08 * q, c: if q < 0.5 { 28 } else { 30 }, left: 16 + (p * 14.0) as u8, air: true, glass: false })
        }
        for g in &mut self.grains { g.x += g.vx; g.y += g.vy; g.z = (g.z + g.vz).max(0.0); g.vz -= if g.air { 0.0 } else { 0.1 }; g.vx *= 0.94; g.vy *= 0.94; if g.z == 0.0 { g.vx *= 0.6; g.vy *= 0.6 } if !(g.glass && g.z == 0.0 && self.now & 1 != 0) { g.left -= 1 } }
        let (what, pane) = (&self.rink.places[0].what, &self.rink);
        self.grains.retain(|g| g.left > 0 && (g.z > 0.0 || g.air || { let (x, y) = (g.x as i32, g.y as i32); x >= 0 && y >= 0 && x < WIDE && y < TALL && what[(y * WIDE + x) as usize] & 16 != 0 && pane.pane_at(x, y) != 255 }));
    }
    /// The shot at the goal and the fight: the same moment, but the whole width of the hall
    fn close(&mut self, m: &Moment, k: usize) {
        self.follow(m);
        let (w, h) = (self.wide, self.high);
        let b = &m.screen.brawl; let to = if k == 2 && b.on { ((b.men[0].x + b.men[1].x) / 2.0 - 126.0).clamp(-60.0, 60.0) } else { 0.0 }; if k == 2 && b.on { self.pan += (to - self.pan) * 0.05 } else { self.pan = 0.0 }
        let pan = (self.pan as i32).clamp(w / 2 - self.rink.places[k].w / 2, self.rink.places[k].w / 2 - w / 2);
        let vx = self.rink.places[k].w / 2 - w / 2 + pan;
        let left = (w - 256) / 2 - pan;
        self.rink.ground(k, &mut self.picture, w, h, vx, 0);
        self.lights(m, k); self.led.paint(k, &mut self.picture, w, h, vx, 0);
        let c = &m.screen.colours;
        let mood = Mood { home: TV[self.game.colours[0] as usize & 63], away: TV[self.game.colours[1] as usize & 63], joy: if k == 2 { [90, 90] } else { [self.joy[0].max(30), self.joy[1].max(30)] }, now: self.now };
        self.rink.people(k, &mut self.picture, w, h, vx, 0, &mood);
        let p = |a: u8, b: u8| self.men.paint(a, b, false);
        let (man, plates) = if k == 1 { self.scenes.shooter(m) } else { (None, false) };
        let b = &m.screen.brawl; if k == 2 && b.on { let q = [p(c[17], c[18]), p(c[21], c[22])]; self.fight.paint(&mut self.picture, (w, h), left, b, &q) }
        for f in m.placed.iter().rev().filter(|f| f.kind == 1 && !(k == 2 && b.on)) {
            if man.is_some() && f.y > 150 { continue }
            let Some(s) = self.men.sheet(256 + f.id as usize) else { continue };
            let q = if k == 2 { let i = 16 + (f.look as usize & 1) * 4; p(c[i + 1], c[i + 2]) } else { p(c[17], c[18]) };
            put(&mut self.picture, (w, h), s, f.x as i32 + left, f.y as i32, f.look & 0x40 != 0, &q, None);
        }
        if k == 1 {
            if plates { let to = ((w - 256) / 4).min(left - 2).max(0); let mut o = Canvas { dots: &mut self.picture, w, h }; self.scenes.plate(&mut o, m, 1, 80, to); self.scenes.plate(&mut o, m, 177, 78, w - to - 86) }
            if let Some(mut s) = man {
                let q = p(c[5], c[6]);
                // his shadow
                for j in 0..s.h { for i in 0..s.w { let d = &mut s.dots[(j * s.w + i) as usize]; if *d == 31 { *d = 0; let (x, y) = (left + s.ox + i, s.oy + j); if x >= 0 && x < w && y < h { let g = &mut self.picture[(y * w + x) as usize]; *g = blend(*g, 0x405880, 90) } } } }
                put(&mut self.picture, (w, h), &s, left, 0, false, &q, None);
                for f in m.placed.iter().filter(|f| f.kind == 1 && f.y > 150) { if let Some(s) = self.men.sheet(256 + f.id as usize) { put(&mut self.picture, (w, h), s, f.x as i32 + left, f.y as i32, f.look & 0x40 != 0, &q, None) } }
            }
        } else { self.power(m) }
    }
    /// how much each of the two can still take
    fn power(&mut self, m: &Moment) {
        crate::scene::back(m.screen, &mut self.scenes.dots);
        let lit = |c: usize| (48..56).any(|y| (c * 8..c * 8 + 8).any(|x| self.scenes.dots[y * 256 + x] & 3 != 0));
        let n = [(6..13).filter(|c| lit(*c)).count() as i32, (19..26).filter(|c| lit(*c)).count() as i32];
        let (w, h, g, b) = (self.wide, self.high, self.game, &self.board);
        let mut o = Canvas { dots: &mut self.picture, w, h };
        let (x, y) = (w / 2 - 95, 4);
        o.plate(x, y, 190, 22, [0x262c48, 0xa8b4cc, 0x10121e]);
        o.fill(x + 2, y + 2, 186, 18, 0x0c0e1a);
        for s in 0..2 {
            let c = crate::men::tones(TV[g.colours[s] as usize & 63]);
            let name = TEAMS[g.teams[s] as usize & 7];
            let a = if s == 0 { x + 4 } else { x + 190 - 4 - 76 };
            o.fill(a, y + 3, 76, 7, c[1]);
            b.text(&mut o, name, if s == 0 { a + 3 } else { a + 73 - b.long(name) }, y + 4, 0xf4f6fa);
            for k in 0..5 {
                let q = if s == 0 { a + 62 - k * 15 + 1 } else { a + k * 15 };
                let on = k < n[s];
                o.fill(q, y + 12, 13, 6, if !on { 0x241418 } else if n[s] < 3 { 0xff4038 } else { 0xffb030 });
                if on { o.fill(q, y + 12, 13, 1, 0xffe890) }
            }
        }
        b.text(&mut o, "VS", w / 2 - b.long("VS") / 2, y + 8, 0xffd838);
        // holding each other: whose shirt goes up
        let f = &m.screen.brawl; if !f.on { self.brawled = 0; return }
        // for the first moments, and while they hold each other: what the buttons do
        self.brawled += 1; let own = m.ram[0x1c] == 0; let held = f.men.iter().any(|m| m.act == blades_game::brawl::HOLD);
        if own && (held || self.brawled < 260) && f.men.iter().all(|m| m.life > 0) {
            let q: [(&str, &str); 3] = if held { [("A", "TAP TO PULL HIS SHIRT"), ("B", "PUNCH"), ("BACK AND B", "SHOVE")] } else { [("B", "PUNCH"), ("A", "BLOCK"), ("A AND B", "GRAB HIM")] };
            let n: i32 = q.iter().map(|q| b.long(q.0) + b.long(q.1) + 4).sum::<i32>() + 24; let (mut x, y) = (w / 2 - n / 2, h - 24); crate::room::tape(&mut o, x - 9, y - 4, n + 18, 14, if held { 3 } else { 17 }, false);
            for (k, d) in q { b.text(&mut o, k, x, y, 0xb01c28); x += b.long(k) + 4; b.text(&mut o, d, x, y, 0x1c2c60); x += b.long(d) + 12 }
        }
        let mid = (w - 256) / 2 - self.pan as i32 + ((f.men[0].x + f.men[1].x) / 2.0) as i32; use blades_game::brawl as z;
        if f.men.iter().any(|m| matches!(m.act, z::HOLD | z::SHORT)) {
            let (x, y) = (mid - 34, 100); o.plate(x, y, 68, 9, [0x262c48, 0xa8b4cc, 0x10121e]); o.fill(x + 2, y + 2, 64, 5, 0x0c0e1a);
            let n = (f.tug.abs() * 32.0) as i32; let s = if f.tug > 0.0 { 0 } else { 1 }; let c = crate::men::tones(TV[g.colours[s] as usize & 63]); if n > 0 { let a = if s == 0 { x + 34 } else { x + 34 - n }; o.fill(a, y + 2, n, 5, c[0]); o.fill(a, y + 2, n, 1, c[2]) }
            o.fill(x + 33, y + 1, 2, 7, 0xffd838); let t = "PULL!"; if self.now / 12 & 1 == 0 { b.text(&mut o, t, mid - b.long(t) / 2, y - 8, 0xffd838) }
        }
    }
    fn paints(&self, m: &Moment) -> [Paint; 4] {
        let c = &m.screen.colours;
        let p = |k: usize| self.men.paint(c[16 + k * 4 + 1], c[16 + k * 4 + 2], false);
        [p(0), p(1), p(2), self.men.paint(self.game.colours[0], c[18], true)]
    }
    /// The big screen comes down on its ropes and shows what the game shows there.
    fn big_screen(&mut self, m: &Moment, dots: &mut [u32], (w, h): (i32, i32), x: i32, y: i32) {
        let down = self.screen >= 152;
        let y = y - if down { 0 } else { 160 - self.screen };
        let now = self.now;
        let mut o = Canvas { dots, w, h };
        let (a, b, lw, lh) = (x + 10, y + 4, 172, 126);
        for k in [30, lw - 32] { for j in 0..b { o.fill(a + k, j, 2, 1, if (j - b) & 3 < 2 { 0x8c96b0 } else { 0x545c7a }) } }
        // its shadow on the ice
        for j in 0..lh { for i in 0..lw { let (p, q) = (a + i + 6, b + j + 7); if (p + q) & 1 == 0 && (i > lw - 8 || j > lh - 9) && p < w && p >= 0 { let c = o.at(p, q); o.dot(p, q, if c == HOLE { 150 << 24 | (0x5a * 150 / 255) << 16 | (0x70 * 150 / 255) << 8 | 0x98 * 150 / 255 } else { blend(c, 0x5a7098, 150) }) } } }
        o.plate(a, b, lw, lh, [0x3c4460, 0xa8b4cc, 0x10121e]);
        o.plate(a + 3, b + 3, lw - 6, lh - 6, [0x1a1e34, 0x10121e, 0x6c7896]);
        o.fill(a + 6, b + 6, lw - 12, lh - 12, 0x080a12);
        for (p, q) in [(1, 1), (lw - 2, 1), (1, lh - 2), (lw - 2, lh - 2)] { o.dot(a + p, b + q, 0xdfe7f2) }
        // lamps running round
        for k in 0..42 { let lit = (k + now / 6) % 4 == 0; o.fill(a + 2 + k * 4, b + 1, 2, 1, if lit { 0xffe890 } else { 0x7c5c20 }); o.fill(a + 2 + k * 4, b + lh - 2, 2, 1, if lit { 0xffe890 } else { 0x7c5c20 }) }
        let Some(old) = &m.screen.old else { return };
        for j in 0..112 { for i in 0..158 {
            let (p, q) = (a + 7 + i, b + 7 + j);
            let c = if down && (5..153).contains(&i) && (5..97).contains(&j) { match TV[old[((49 + j) * 256 + 49 + i) as usize] as usize & 63] { 0xffffff => 0xffd060, 0xababab => 0xffb030, c => c } } else { 0 };
            if c != 0 { o.dot(p, q, c) } else if (i & 1) + (j & 1) == 0 { o.dot(p, q, 0x141828) }
        } }
    }
    /// The hall in the evening: rink and people, but dark, behind titles and menus
    fn hall(&mut self, dark: u32) {
        let (w, h) = (self.wide, self.high);
        let vx = (420 - w / 2 + ((self.now as f32 / 260.0).sin() * 60.0) as i32).clamp(0, WIDE - w);
        self.rink.ground(0, &mut self.picture, w, h, vx, 0);
        self.nets.flat(&mut self.picture, (w, h), (vx, 0));
        self.led.step(&self.board, crate::led::Now::Title, self.game.teams, [0x2848a8, 0xc02838], self.now, 0); self.led.paint(0, &mut self.picture, w, h, vx, 0);
        self.rink.people(0, &mut self.picture, w, h, vx, 0, &Mood { home: 0x2848a8, away: 0xc02838, joy: [20, 20], now: self.now });
        self.board.band(&mut Canvas { dots: &mut self.picture, w, h }, "BLADES OF STEEL", vx, 0, self.now, 0xffb030);
        // two lamps wander over the ice
        let t = self.now as f32 / 90.0;
        let lamps = [(w as f32 * (0.5 + 0.38 * t.sin()), 150.0 + 40.0 * (t * 0.7).cos()), (w as f32 * (0.5 + 0.38 * (t * 0.8 + 2.4).sin()), 150.0 + 40.0 * (t * 0.6 + 1.0).cos())];
        for y in 0..h { for x in 0..w {
            let near = lamps.iter().map(|(a, b)| { let (p, q) = ((x as f32 - a) / 74.0, (y as f32 - b) / 34.0); p * p + q * q }).fold(9.0, f32::min);
            let k = if near < 0.8 || near < 1.0 && (x + y) & 1 == 0 { dark + 60 } else { dark };
            let c = &mut self.picture[(y * w + x) as usize];
            *c = blend(0x0a1030, *c, k.min(256));
        } }
    }
    /// everything else: titles and menus
    fn old(&mut self, m: &Moment, _bright: i32) {
        let (w, h, r) = (self.wide, self.high, m.ram);
        let top = (h - 240) / 2;
        let left = (w - 256) / 2;
        let Some(o) = &m.screen.old else { return };
        // one colour all over: the game shows nothing
        let first = o[256 * 8 + 8];
        if o.iter().all(|c| *c == first) { self.picture.fill(TV[first as usize & 63]); return }
        let dark = o.iter().filter(|c| **c == 0x0f).count();
        if r[0x18] == 4 && r[0x32] == 0 {
            self.hall(150); self.show.rounds(); let vx = (420 - w / 2 + ((self.now as f32 / 260.0).sin() * 60.0) as i32).clamp(0, WIDE - w);
            self.show.wet(&mut self.picture, (w, h), (vx, 0), 200); self.show.machine(&mut self.picture, (w, h), (vx, 0), self.now, 200);
            self.room.paint(&mut self.picture, (w, h), m, &self.board, &self.men, self.now);
            let k = match m.screen.colours[0] { 0x11 => 256, 1 => 128, 0x0f => 0, _ => 256 };
            if k < 256 { for c in &mut self.picture { *c = blend(0, *c, k) } }
            return
        }
        self.show.drive = None; self.room.leave();
        if dark > 24000 {
            self.hall(96);
            self.scenes.title(&mut Canvas { dots: &mut self.picture, w, h }, m, left, top);
            // one or two of them: written on tape, the puck lies beside the choice
            if r[0x18] < 4 && r[0x18] != 2 && (130..166).any(|y| o[y * 256..y * 256 + 256].iter().any(|c| !matches!(*c & 63, 0x0f | 0x0d | 0x0e))) {
                let mut o = Canvas { dots: &mut self.picture, w, h }; let cur = (r[0x22] != 0) as i32;
                for k in 0..2 { let on = r[0x18] > 0 && k == cur; let s = ["1 PLAYER", "2 PLAYERS"][k as usize]; let n = self.board.long(s) * 2; let (x, y) = (w / 2 - 52 + if on { 4 } else { 0 }, top + 130 + k * 19); crate::room::tape(&mut o, x, y, 108, 16, 40 + k * 7, !on && r[0x18] > 0); crate::room::big(&mut o, &self.board, s, x + (108 - n) / 2, y + 3, if on { 0x18327c } else { 0x283048 }, true); if on { crate::room::puck(&mut o, x - 20 + ((self.now as f32 * 0.12).sin() * 2.0) as i32, y + 5) } }
            }
            return
        }
        self.picture.fill(if dark > 9000 { 0 } else { TV[m.screen.colours[0] as usize & 63] });
        for y in 0..240 { for x in 0..256 { let q = x + left; if q >= 0 && q < w { self.picture[((y + top) * w + q) as usize] = TV[o[(y * 256 + x) as usize] as usize & 63] } } }
    }
}
pub fn put(out: &mut [u32], (w, h): (i32, i32), s: &Sheet, x: i32, y: i32, turned: bool, p: &Paint, behind: Option<(&Rink, i32, i32)>) {
    let x = if turned { x - s.w - s.ox } else { x + s.ox };
    let y = y + s.oy;
    for j in (-y).max(0)..s.h.min(h - y) { for i in (-x).max(0)..s.w.min(w - x) {
        let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize];
        if c == 0 { continue }
        if let Some((r, vx, vy)) = behind { let (a, b) = (x + i + vx, y + j + vy); if a < 0 || a >= WIDE || b < 0 || b >= TALL || r.places[0].what[(b * WIDE + a) as usize] & 16 == 0 { continue } }
        out[((y + j) * w + x + i) as usize] = p[c as usize]
    } }
}
