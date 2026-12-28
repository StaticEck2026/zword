//! What the players do when the game itself does not need them: they come through the gate, warm up over the whole rink,
//! line up, talk to their coach after a goal against them, change over the boards and leave again. Only what is seen:
//! the match goes on as the game wants it, and before the puck drops everybody stands where the game has him.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{chapter, luck};
use crate::body::Told;
use crate::doll::Dolls;
use crate::men::{Paint, Sheet};

/// where the gates are: left edge, how wide; the boards from `TOP` to the ice
pub const GATES: [i32; 2] = [390, 421];
pub const GATE: i32 = 22;
const TOP: i32 = 48; const FOOT: i32 = 64;
/// places on the bench of the home team, from the gate outwards; the guests' bench is the mirror of it
const SEATS: [f32; 9] = [378.0, 365.0, 352.0, 339.0, 326.0, 313.0, 300.0, 287.0, 274.0];
const DEEP: f32 = 58.0;
fn side(t: usize, x: f32) -> f32 { if t == 0 { x } else { 832.0 - x } }
#[derive(Clone, Copy, PartialEq, Debug)]
enum At { /** the tunnel, this long still */ Inside(i32), Out, Ice, /** over the boards: since when, from, to, down to which place */ In(i32, f32, f32, usize), Sits(i32), Over(i32, f32), Leaves, Gone }
#[derive(Clone, Copy)]
struct Man { at: At, x: f32, y: f32, vx: f32, vy: f32, face: f32, lift: f32, /** how far from the game's place, while the game leads */ off: Option<(f32, f32)> }
#[derive(Clone, Copy, PartialEq, Debug)]
enum Act { Free, Enter, Line, Post, Huddle, Leave }
/// what the view needs to know about one man
#[derive(Clone, Copy)]
pub struct Spot { pub at: (f32, f32), pub way: f32, pub push: bool, pub hops: bool, /** the boards cover him */ pub behind: bool, /** 0 in the dark of the tunnel, 1 in the light */ pub light: f32, pub lift: f32 }
#[derive(Clone, Copy, Default)]
struct Bench { full: [bool; 9], rise: [f32; 9], turn: [f32; 9] }
pub struct Show { men: [Man; 10], act: [Act; 2], since: [i32; 2], pub gate: [f32; 2], wish: [bool; 2], bench: [Bench; 2], coach: [f32; 2], sheets: Vec<(i32, Sheet)>, last: (u8, u8), t: i32, changes: i32, pub on: bool, /** they have changed ends */ turned: bool,
    machine: Vec<Machine>, tones: Vec<u32>, pub drive: Option<Drive> }
struct Machine { w: i32, h: i32, dots: Vec<u8> }
/// the ice machine on its way
#[derive(Clone, Copy)]
pub struct Drive { pub x: f32, pub y: f32, pub left: bool, turn: i32, lane: usize }
fn gate(t: usize) -> f32 { GATES[t] as f32 + GATE as f32 / 2.0 - 0.5 }
fn wrap(a: f32) -> f32 { let q = a.rem_euclid(core::f32::consts::TAU); if q > core::f32::consts::PI { q - core::f32::consts::TAU } else { q } }
impl Show {
    pub fn load() -> Show {
        let mut r = chapter(16).unwrap(); let tones = r.colours(); let machine = (0..2).map(|_| { let (w, h) = (r.u16(), r.u16()); Machine { w: w as i32, h: h as i32, dots: r.take(w * h) } }).collect();
        let mut bench = [Bench::default(); 2]; for (k, b) in bench.iter_mut().enumerate() { b.full = [true; 9]; b.full[2 + k * 3] = false; b.turn = [1.57; 9] }
        Show { men: [Man { at: At::Ice, x: 0.0, y: 0.0, vx: 0.0, vy: 0.0, face: 0.0, lift: 0.0, off: None }; 10], act: [Act::Free; 2], since: [0; 2], gate: [0.0; 2], wish: [false; 2], bench, coach: [0.0; 2], sheets: Vec::new(), last: (0, 0), t: 0, changes: 0, on: false, turned: false, machine, tones, drive: None }
    }
    /// One picture. `r` the game's memory, `lost` who has let one in; gives where everybody is, or none where the game knows best.
    pub fn step(&mut self, r: &[u8; 0x800], lost: Option<usize>, now: i32) -> [Option<Spot>; 10] {
        self.t = now; let (p, q) = (r[0x30], r[0x31]); let fresh = (p, q) != self.last; let was = self.last; self.last = (p, q);
        let of = |i: usize| ((r[0x3a8 + i] as i32 | (r[0x3b5 + i] as i32) << 8) as f32 + r[0x39b + i] as f32 / 256.0, r[0x3cf + i] as f32 + r[0x3c2 + i] as f32 / 256.0);
        if !matches!(r[0x18], 2 | 5) || matches!(p, 0 | 1) { for t in 0..2 { self.act[t] = Act::Enter; self.since[t] = now; self.gate[t] = 0.0; self.wish[t] = false } for (i, m) in self.men.iter_mut().enumerate() { m.at = At::Inside(40 + (i as i32 / 2) * 27); (m.x, m.y) = (gate(i & 1), 42.0) } self.on = false; self.drive = None; return [None; 10] }
        self.on = true; if matches!(p, 2..=5 | 0x0c) { self.turned = of(10).0 > 416.0 }
        for t in 0..2 {
            let act = match (p, q) {
                (2, _) => Act::Enter, (3 | 4, _) => Act::Line, (5 | 6, _) => Act::Post,
                (8, _) => if Some(t) == lost { Act::Huddle } else { Act::Free },
                (9, _) => if Some(t) == lost { Act::Huddle } else { Act::Post },
                (0x0a | 0x0b, _) => Act::Leave, (0x0c, _) => Act::Enter, (0x13, 2..) => Act::Post,
                _ => Act::Free,
            };
            if act != self.act[t] {
                // the first moments after a goal nobody believes it
                if act == Act::Huddle && was.0 == 7 { self.since[t] = now + 50 } else { self.since[t] = now }
                if act == Act::Enter { for i in (t..10).step_by(2) { let m = &mut self.men[i]; m.at = At::Inside(24 + (i as i32 / 2) * 27); (m.x, m.y, m.vx, m.vy) = (gate(t), 42.0, 0.0, 0.0) } }
                if self.act[t] == Act::Free { for i in (t..10).step_by(2) { self.settle(i) } }
                self.act[t] = act;
            }
        }
        // somebody changes when the play has stopped for longer
        if fresh && (p == 0x13 && q == 2 || p == 9 && q == 1) { for t in 0..2 { for n in 0..2 { let i = ((self.changes + n) as usize % 5) * 2 + t; if self.men[i].at == At::Ice && self.act[t] == Act::Post { self.change(i, t, n) } } } self.changes += 2 }
        for t in 0..2 { if self.act[t] == Act::Huddle && now - self.since[t] == 330 { for n in 0..2 { let i = ((self.changes + n) as usize % 5) * 2 + t; if self.men[i].at == At::Ice { self.change(i, t, n) } } self.changes += 2 } }
        let mut out = [None; 10];
        for i in 0..10 { out[i] = self.man(i, of(i), p, now) }
        // they keep a little distance
        for i in 0..10 { for j in 0..i {
            let (a, b) = (self.men[i], self.men[j]); if a.at != At::Ice || b.at != At::Ice || self.act[i & 1] == Act::Free || self.act[j & 1] == Act::Free || p == 6 { continue }
            let (dx, dy) = (a.x - b.x, (a.y - b.y) * 1.5); let d = (dx * dx + dy * dy).sqrt(); if d < 22.0 { let f = 0.10 * (22.0 - d) / 22.0 / d.max(1.0); let (fx, fy) = if d < 1.0 { (0.1, 0.0) } else { (dx * f, dy * f * 0.6) }; self.men[i].vx += fx; self.men[i].vy += fy; self.men[j].vx -= fx; self.men[j].vy -= fy }
        } }
        for t in 0..2 {
            let through = (t..10).step_by(2).any(|i| match self.men[i].at { At::Inside(n) => n < 30, At::Out | At::Leaves => true, _ => false }); self.wish[t] = through || self.act[t] == Act::Leave && now - self.since[t] < 40 || p == 2 && q >= 1 && now - self.since[t] < 60;
            self.gate[t] = (self.gate[t] + if self.wish[t] { 0.05 } else { -0.035 }).clamp(0.0, 1.0);
        }
        // the ice machine in the break
        if p == 0x0b { if was.0 != 0x0b { self.drive = Some(Drive { x: 118.0, y: 218.0, left: false, turn: 0, lane: 9 }) } } else if p != 0x0c { self.drive = None }
        if let Some(d) = &mut self.drive { d.x += 1.75; if d.x > 740.0 { self.drive = None } }
        // the coaches come to the boards when their men do
        for t in 0..2 { let w = if self.act[t] == Act::Huddle && now - self.since[t] > 40 { 1.0 } else { 0.0 }; self.coach[t] += (w - self.coach[t]) * 0.06 }
        out
    }
    /// from the game's hands into ours
    fn settle(&mut self, i: usize) { let m = &mut self.men[i]; if !matches!(m.at, At::Ice) { m.at = At::Ice } }
    fn change(&mut self, i: usize, t: usize, n: i32) {
        let b = &self.bench[t]; let free: Vec<usize> = (0..9).filter(|k| !b.full[*k]).collect(); let k = if free.is_empty() { return } else { free[n as usize % free.len()] };
        if n as usize >= free.len() { return }
        let x = side(t, SEATS[k]); let m = &mut self.men[i]; m.at = At::In(-1, 0.0, x, k);
    }
    fn man(&mut self, i: usize, game: (f32, f32), p: u8, now: i32) -> Option<Spot> {
        let t = i & 1; let act = self.act[t]; let n = i / 2; let age = now - self.since[t]; let mut m = self.men[i];
        let spot = |m: &Man, push: bool| Spot { at: (m.x, m.y - m.lift), way: m.face.rem_euclid(core::f32::consts::TAU) / core::f32::consts::TAU * 8.0, push, hops: m.lift > 0.5, behind: m.y < FOOT as f32, light: ((m.y - 42.0) / 14.0).clamp(0.0, 1.0), lift: m.lift };
        if act == Act::Free || act == Act::Huddle && age < 0 {
            // the game leads; what is left of the difference melts away
            let (dx, dy) = m.off.unwrap_or(if m.at == At::Ice { (m.x - game.0, m.y - game.1) } else { (0.0, 0.0) });
            let (dx, dy) = if dx.abs() + dy.abs() > 60.0 || dx.abs() + dy.abs() < 0.3 { (0.0, 0.0) } else { (dx * 0.9, dy * 0.9) };
            // he keeps his way when we take over from the game
            if (game.0 + dx - m.x).abs() + (game.1 + dy - m.y).abs() < 8.0 { m.vx += (game.0 + dx - m.x - m.vx) * 0.3; m.vy += (game.1 + dy - m.y - m.vy) * 0.3; let v = (m.vx * m.vx + m.vy * m.vy).sqrt(); if v > 0.5 { m.face = m.vy.atan2(m.vx) } } else { m.vx = 0.0; m.vy = 0.0 }
            m.at = At::Ice; m.lift = 0.0; m.off = Some((dx, dy)); m.x = game.0 + dx; m.y = game.1 + dy; self.men[i] = m; return None
        }
        m.off = None; self.men[i].off = None;
        // where to, how fast, which way to look there
        let (mut to, mut fast, mut look, mut exact) = (game, 2.7f32, if t == 0 { 0.0 } else { core::f32::consts::PI }, false);
        match act {
            Act::Enter => {
                let t = if self.turned { 1 - t } else { t };
                // round and round, each on his own track: the length of his half, up to the goal and to the boards
                let a = 0.95 * luck(i as i32, 91); let (rx, ry) = (112.0 + 26.0 * a, 47.0 + 24.0 * luck(i as i32, 92));
                let (cx, cy) = (252.0, 152.0); let (x, y) = (side(t, m.x), m.y); let u = ((y - cy) / ry).atan2((x - cx) / rx) + if n & 1 == 0 { 0.55 } else { 0.62 }; to = (side(t, cx + rx * u.cos()), cy + ry * u.sin()); fast = 2.0 + 0.7 * luck(i as i32, 93) + 0.55 * ((now as f32 + i as f32 * 71.0) / 83.0).sin();
            }
            Act::Line => { let t = if self.turned { 1 - t } else { t }; to = (side(t, 286.0 - n as f32 * 1.5), 104.0 + n as f32 * 27.0); exact = true }
            Act::Post => { exact = true; if p == 6 { fast = 3.6 } if p == 9 { let u = age as f32 - n as f32 * 26.0; let row = if u < 0.0 { 330.0 } else { 372.0 - u * 1.0 }; if u < 95.0 { to = (side(t, row.max(262.0)), 78.0); look = -1.57; exact = false; fast = 1.9 } } }
            Act::Huddle => { let q = [(290.0, 74.0), (268.0, 76.0), (312.0, 76.0), (279.0, 88.0), (301.0, 88.0)][n]; to = (side(t, q.0), q.1); look = -1.57 + ((now as f32 / 47.0 + i as f32 * 1.9).sin() * 0.45); exact = true; fast = 2.3 }
            Act::Leave => { let q = n as f32; if age < 20 + n as i32 * 24 { to = (side(t, 330.0 - q * 14.0), 92.0 + q * 7.0) } else { to = (gate(t), 70.0) } look = -1.57 }
            Act::Free => {}
        }
        let mut push = false;
        match m.at {
            At::Inside(k) => { if act != Act::Enter { m.at = At::Out } else if k > 0 { m.at = At::Inside(k - 1); self.men[i] = m; return Some(Spot { light: -1.0, ..spot(&m, false) }) } else { m.at = At::Out } m.face = 1.57; (m.x, m.y) = (gate(t), 42.0) }
            At::Out => { m.vy = (m.vy + 0.05).min(1.15); m.vx = 0.0; m.y += m.vy; m.x = gate(t); m.face = 1.57; push = true; if m.y > 74.0 { m.at = At::Ice } }
            At::Leaves => { m.vx = 0.0; m.vy = (m.vy - 0.05).max(-1.1); m.x += (gate(t) - m.x) * 0.2; m.y += m.vy; m.face += wrap(-1.57 - m.face) * 0.2; push = true; if m.y < 43.0 { m.at = At::Gone } }
            At::Gone => { if act == Act::Leave { self.men[i] = m; return Some(Spot { light: -1.0, ..spot(&m, false) }) } m.at = At::Out }
            At::In(since, from, x, k) => {
                if since < 0 { // to the boards first
                    let goal = (x, 71.0); self.men[i] = m; self.skate(i, goal, 2.4, -1.57, true); m = self.men[i]; push = true;
                    if (m.x - x).abs() < 3.0 && (m.y - 71.0).abs() < 3.0 { m.at = At::In(now, m.x, x, k) } else if now - self.since[t] > 700 { m.at = At::Ice }
                } else { let u = (now - since) as f32 / 26.0; m.x = from + (x - from) * u; m.y = 71.0 + (DEEP - 71.0) * u; m.lift = 19.0 * (u * core::f32::consts::PI).sin(); m.face = -1.57; if u >= 1.0 { m.at = At::Sits(now); m.lift = 0.0; self.bench[t].full[k] = true; self.bench[t].rise[k] = 1.0; self.bench[t].turn[k] = -1.57 } }
            }
            At::Sits(since) => { if now - since > 14 { // another one takes his place
                    let b = &mut self.bench[t]; let k = (0..9).map(|k| (k * 4 + self.changes as usize + i) % 9).find(|k| b.full[*k] && b.turn[*k] > 0.0).unwrap_or(4); b.full[k] = false; m.x = side(t, SEATS[k]); m.y = DEEP; m.face = 1.57; m.vx = 0.0; m.vy = 0.0; m.at = At::Over(now, m.x) }
                else { self.men[i] = m; return Some(Spot { light: -1.0, ..spot(&m, false) }) } }
            At::Over(since, x) => { let u = (now - since) as f32 / 26.0; m.x = x; m.y = DEEP + (72.0 - DEEP) * u; m.lift = 19.0 * (u * core::f32::consts::PI).sin(); m.face = 1.57; if u >= 1.0 { m.at = At::Ice; m.lift = 0.0; m.vy = 0.8 } }
            At::Ice => { self.men[i] = m; push = self.skate(i, to, fast, look, exact); m = self.men[i];
                if act == Act::Leave && age >= 20 + n as i32 * 24 && (m.x - gate(t)).abs() < 8.0 && m.y < 78.0 { m.at = At::Leaves; m.vy = m.vy.min(-0.3) } }
        }
        self.men[i] = m; Some(spot(&m, push))
    }
    /// one picture on the ice towards a place; true while he pushes
    fn skate(&mut self, i: usize, to: (f32, f32), fast: f32, look: f32, exact: bool) -> bool {
        let m = &mut self.men[i]; let (dx, dy) = (to.0 - m.x, to.1 - m.y); let d = (dx * dx + dy * dy * 2.0).sqrt();
        let v = if exact { fast.min(d * 0.055) } else { fast }; let (wx, wy) = if d > 0.05 { (dx / d * v, dy / d * v) } else { (0.0, 0.0) };
        let (ax, ay) = (wx - m.vx, wy - m.vy); let a = (ax * ax + ay * ay).sqrt(); let most = if exact && d < 26.0 { 0.16 } else { 0.075 }; let k = if a > most { most / a } else { 1.0 }; m.vx += ax * k; m.vy += ay * k;
        m.x += m.vx; m.y += m.vy; if m.y < 70.0 && m.vy < 0.0 { m.y -= m.vy; m.vy *= 0.5 }
        let s = (m.vx * m.vx + m.vy * m.vy).sqrt();
        if s > 0.45 { let w = m.vy.atan2(m.vx); m.face = wrap(m.face + wrap(w - m.face).clamp(-0.16, 0.16)) } else if exact { m.face = wrap(m.face + wrap(look - m.face).clamp(-0.07, 0.07)) }
        s > 0.5 && a > 0.02
    }
    /// so that the view may skate them with the bodies of the game
    pub fn told(s: &Spot) -> Told { Told { at: s.at, dir: s.way.round() as i32 & 7, way: s.way, want: -1.0, keys: s.push, brake: false, sprint: false, puck: false, hops: s.hops, plain: true } }
    /// does the game's picture of him differ from ours by this much (when the game leads)
    pub fn rest(&self, i: usize, game: (f32, f32)) -> (f32, f32) { let m = &self.men[i]; let _ = game; m.off.filter(|_| self.on).unwrap_or((0.0, 0.0)) }
    /// where he is, if he can be seen (for the checks)
    pub fn place(&self, i: usize) -> Option<(f32, f32)> { let m = &self.men[i]; if !self.on || matches!(m.at, At::Inside(_) | At::Sits(_) | At::Gone) { None } else { Some((m.x, m.y - m.lift)) } }
    /// the boards hide this dot of somebody behind them
    pub fn wall(&self, x: i32, y: i32) -> bool {
        if !(TOP..FOOT).contains(&y) { return y >= FOOT } let open = |t: usize| self.gate[t] > 0.35 && x > GATES[t] + 1 && x < GATES[t] + GATE - 1; !(open(0) || open(1))
    }
    /// gates, benches and those who sit there: over the hall, under the glass
    pub fn benches(&mut self, dolls: &mut Dolls, o: &mut [u32], (w, h): (i32, i32), (vx, vy): (i32, i32), paints: [&Paint; 2], puck: (f32, f32), joy: [i32; 2], now: i32) {
        if vy >= TOP + 16 { return }
        if self.sheets.is_empty() { // the men of the bench: nine ways to look, leaning on the boards
            for k in 0..9 { let mut p = crate::doll::BASE; p[crate::doll::LEAN] = 0.35; let s = dolls.draw(&p, (0.17 + k as f64 * 0.35).min(2.97), &[]); self.sheets.push((k, s)) }
            for k in 0..2 { let s = dolls.draw(&crate::doll::BASE, if k == 0 { -1.57 } else { 1.57 }, &[]); self.sheets.push((9 + k, s)) }
        }
        let mut dot = |x: i32, y: i32, c: u32| { let (a, b) = (x - vx, y - vy); if a >= 0 && b >= 0 && a < w && b < h { o[(b * w + a) as usize] = c } };
        for t in 0..2 { let g = self.gate[t]; if g > 0.02 {
            // the leaf swings to the bench; behind it the mats of the tunnel
            let x0 = GATES[t]; let leaf = 3 + ((1.0 - g) * (GATE - 5) as f32) as i32; let c = [0x2c5cd4, 0xd82838][t];
            for y in 50..63 { for i in 1..GATE - 1 { dot(x0 + i, y, if y == 62 { 0xa8b4cc } else if y > 58 && (i + y) & 1 == 0 { 0x4a5474 } else if (i + y) % 4 == 0 { 0x3c4460 } else { 0x2a3048 }) } }
            for y in 48..50 { for i in 2..GATE - 2 { dot(x0 + i, y, if g > 0.35 { 0x2a3048 } else { 0xd83848 }) } }
            for y in 50 - (g * 3.0) as i32..61 - (g * 2.0) as i32 { for i in 0..leaf { dot(x0 + 1 + i, y, if i == leaf - 1 { 0xe8ecf4 } else if i == 0 { 0x545c7a } else { c }) } }
        } }
        for t in 0..2 {
            let p = paints[t]; let home = joy[t] as f32 / 256.0;
            // the coach walks behind his men, or comes to the boards
            let c = self.coach[t]; let stroll = 325.0 + 44.0 * (now as f32 / 310.0 + t as f32 * 2.0).sin(); let x = side(t, stroll + (290.0 - stroll) * c); let y = 47.0 + 5.0 * c; let talk = c > 0.6 && now / 11 % 3 != 0;
            let rows: [&str; 20] = if talk { TALKS } else { STANDS };
            let mut man = |s: &Sheet, x: f32, y: f32| { let (gx, gy) = (x.round() as i32 + s.ox, y.round() as i32 + s.oy); for j in 0..s.h { if gy + j >= TOP { break } for i in 0..s.w { let v = s.dots[(j * s.w + i) as usize]; if v != 0 { dot(gx + i, gy + j, p[v as usize]) } } } };
            if c < 0.5 { coach(&mut man, rows, x, y, t) }
            for k in 0..9 {
                let b = &mut self.bench[t]; if !b.full[k] { continue } let x = side(t, SEATS[k]); let n = (t * 9 + k) as i32;
                // up when their team scores or somebody comes near; else each has a moment now and then
                let own = luck(n, now / 160 + n * 7) < 0.05; let up = if home > 0.35 && luck(n, now / 70) < 0.9 { 1.0 } else if c > 0.5 && k % 2 == 0 || own { 0.55 } else { 0.0 };
                b.rise[k] += (up - b.rise[k]) * 0.09; let jump = if home > 0.35 { ((now as f32 / 5.5 + n as f32 * 1.7).sin().max(0.0) * 2.6 * b.rise[k]).round() } else { 0.0 };
                let look = ((puck.1 - 40.0).max(14.0) * 1.3).atan2(puck.0 - x + 40.0 * ((now as f32 / 97.0 + n as f32).sin())); let d = wrap(look - b.turn[k]); b.turn[k] += d.clamp(-0.07, 0.07);
                let q = b.turn[k]; let s = if q < -0.8 { &self.sheets[9].1 } else { &self.sheets[((q - 0.17) / 0.35).round().clamp(0.0, 8.0) as usize].1 };
                man(s, x, DEEP + 4.0 - 9.0 * b.rise[k] - jump);
            }
            if c >= 0.5 { coach(&mut man, rows, x, y, t) }
        }
    }
    /// the ice machine over a finished picture or a layer; `may`: dots it must not cover
    pub fn machine(&self, o: &mut [u32], (w, h): (i32, i32), (vx, vy): (i32, i32), now: i32, dim: u32) {
        let Some(d) = self.drive else { return }; let s = &self.machine[(now / 6 & 1) as usize]; let (gx, gy) = (d.x.round() as i32 - s.w / 2 - vx, d.y.round() as i32 - s.h + 1 - vy);
        for j in 0..s.h { for i in 0..s.w { let v = s.dots[(j * s.w + if d.left { s.w - 1 - i } else { i }) as usize]; let (x, y) = (gx + i, gy + j); if v != 0 && x >= 0 && y >= 0 && x < w && y < h { let c = self.tones[v as usize - 1]; let f = |s: u32| ((c >> s & 255) * dim >> 8) << s; o[(y * w + x) as usize] = f(16) | f(8) | f(0) } } }
    }
    /// wet ice behind the machine shines
    pub fn wet(&self, o: &mut [u32], (w, h): (i32, i32), (vx, vy): (i32, i32), dim: u32) {
        let Some(d) = self.drive else { return }; let s = &self.machine[0]; let (gx, gy) = (d.x.round() as i32 - s.w / 2 - vx, d.y.round() as i32 - s.h + 1 - vy);
        for j in 0..7 { for i in 0..150 { let x = if d.left { gx + s.w - 12 + i } else { gx + 11 - i }; let y = gy + s.h - 5 + j; if x < 0 || y < 0 || x >= w || y >= h || (i * 3 + j * 5) % 7 > 6 - i / 22 { continue } let c = &mut o[(y * w + x) as usize]; let f = |s: u32| ((*c >> s & 255) + (255 * dim / 256 - (*c >> s & 255).min(255 * dim / 256)) / 3) << s; *c = f(16) | f(8) | f(0) } }
    }
    /// in the menus: lane after lane over the whole rink, in from outside the picture
    pub fn rounds(&mut self) {
        const LANES: [f32; 5] = [88.0, 120.0, 152.0, 186.0, 222.0];
        let d = self.drive.get_or_insert(Drive { x: 112.0, y: LANES[0], left: false, turn: 0, lane: 0 });
        // how far the rink goes here: the bends are nearer
        let inset = |y: f32| if y < 100.0 { 52.0 } else if y > 200.0 { 40.0 } else { 6.0 }; let (a, e) = (96.0 - 0.36 * (d.y - 135.0) + inset(d.y), 736.0 + 0.36 * (d.y - 135.0) - inset(d.y));
        if d.turn > 0 { d.turn -= 1; let to = LANES[d.lane % 5]; d.y += (to - d.y) / (d.turn + 1) as f32; if d.turn == 24 { d.left = !d.left } }
        else { d.x += if d.left { -1.15 } else { 1.15 }; if !d.left && d.x > e || d.left && d.x < a { d.turn = 48; d.lane += 1 } }
    }
}
/// the coach: hair, skin, suit, shirt, tie
const STANDS: [&str; 20] = ["...hhhh...", "..hhhhhh..", "..hsssss..", "..hsksks..", "..ssssss..", "...smms...", "....ss....", "..ddwwdd..", ".dddwtwddd", ".dddwtwddd", ".dddwtwddd", ".dd.dtd.dd", ".dd.ddd.dd", ".dd.ddd.dd", ".sddddddds", "...ddddd..", "...dd.dd..", "...dd.dd..", "...dd.dd..", "...dd.dd.."];
const TALKS: [&str; 20] = ["...hhhh...", "..hhhhhh..", "..hsssss..", "..hsksks..", "..ssssss..", "...smms..s", "....mm..ds", "..ddwwddd.", ".dddwtwdd.", ".dddwtwd..", ".dddwtwd..", ".dd.dtdd..", "bbbbddd...", "bwwbddd...", "bwwbddd...", "bbbbdd.d..", "...dd.dd..", "...dd.dd..", "...dd.dd..", "...dd.dd.."];
fn coach(man: &mut dyn FnMut(&Sheet, f32, f32), rows: [&str; 20], x: f32, y: f32, t: usize) {
    // numbers of the players' paint: 12 wood, 10 skin, 22 black, 1 line, 8 white, 2 the team's colour
    let dots = rows.iter().flat_map(|r| r.bytes()).map(|c| match c { b'h' => if t == 0 { 16 } else { 13 }, b's' => 10, b'k' => 1, b'm' => 11, b'd' => 3, b'w' => 8, b't' => 2, b'b' => 12, _ => 0 }).collect();
    man(&Sheet { w: 10, h: 20, ox: -5, oy: -19, foot: 20, dots }, x, y)
}
