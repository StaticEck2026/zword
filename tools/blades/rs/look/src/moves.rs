//! Twenty new movements. The game itself knows nothing of them: here one watches what happens on the ice
//! and shows a man in the fitting movement for a moment. Where he is and what he can do stays the game's business.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::chapter;
use crate::doll::{mix, turned, Pose, N};

pub const STOP: usize = 0; pub const TURN: usize = 1; pub const BACK: usize = 2; pub const SPIN: usize = 3; pub const DEKE: usize = 4;
pub const BACKHAND: usize = 5; pub const ONCE: usize = 6; pub const WRIST: usize = 7; pub const DROP: usize = 8; pub const POKE: usize = 9;
pub const CHECK: usize = 10; pub const STUMBLE: usize = 11; pub const FLAT: usize = 12; pub const RISE: usize = 13; pub const BLOCK: usize = 14;
pub const PUMP: usize = 15; pub const ROOF: usize = 16; pub const SLIDE: usize = 17; pub const SMASH: usize = 18; pub const PUFF: usize = 19;
/// and those the game showed with two or three pictures of its own
pub const PASS: usize = 20; pub const SLAP: usize = 21; pub const ARMS: usize = 22;
const NONE: usize = 99;
/// what the game itself lets a man do: its numbers
const PASSES: u8 = 1; const SHOOTS: u8 = 2; const LIES: u8 = 3;

/// One pose on the way through a movement; what flies up there, what lies about
pub struct Key { long: i32, pose: Pose, pub snow: Vec<[f32; 5]>, pub sticks: Vec<[f32; 7]>, pub breath: Vec<[f32; 4]> }
struct Move { round: bool, long: i32, keys: Vec<Key> }
/// Where a man is in his movement
pub struct Now<'a> { pub n: usize, pub pose: Pose, pub key: &'a Key, pub begins: bool, pub flip: bool, /** the way he looks, if not where he skates */ pub away: Option<i32> }
#[derive(Clone, Copy)]
struct Man { n: usize, t: i32, yaw: i32, flip: bool, rest: i32, x: i32, y: i32, dir: i32, past: [(i16, i16, i8); 16], act: u8, had: i32, steered: i32, still: i32, back: i32, turn: i32, held: bool }
pub struct Moves {
    all: Vec<Move>,
    men: [Man; 10],
    pub on: bool,
    /// how often each has begun, for the checks
    pub begun: [u32; 23],
    pub who: usize,
    owner: i32,
    puck: (i32, i32),
    flies: i32,
    from: i32,
    goal: Option<(usize, usize)>,
    goals: i32,
    loser: usize,
    shots: i32,
    now: i32,
}
fn near(a: &Man, b: &Man) -> i32 { let (x, y) = (a.x - b.x, (a.y - b.y) * 5 / 4); ((x * x + y * y) as f32).sqrt() as i32 }
fn way(d: i32) -> (f32, f32) { let a = d as f32 * 0.785_398; (a.cos(), a.sin()) }
/// eighths of a turn from a to b, -4 to 3
fn bend(a: i32, b: i32) -> i32 { ((b - a + 4) & 7) - 4 }
impl Moves {
    pub fn load() -> Moves {
        let mut r = chapter(11).unwrap();
        let mut all = Vec::new();
        for _ in 0..r.u8() {
            let round = r.u8() != 0;
            let keys: Vec<Key> = (0..r.u8()).map(|_| {
                let (t, a, b, c) = (r.u8() as i32, r.u8(), r.u8(), r.u8());
                fn some<const K: usize>(r: &mut crate::art::Reader) -> [f32; K] { core::array::from_fn(|_| f32::from_le_bytes(r.take(4).try_into().unwrap())) }
                Key { long: t, pose: some::<N>(&mut r), snow: (0..a).map(|_| some(&mut r)).collect(), sticks: (0..b).map(|_| some(&mut r)).collect(), breath: (0..c).map(|_| some(&mut r)).collect() } }).collect();
            all.push(Move { round, long: keys.iter().map(|s| s.long).sum(), keys });
        }
        let man = Man { n: NONE, t: 0, yaw: 0, flip: false, rest: 0, x: 0, y: 0, dir: 0, past: [(0, 0, 0); 16], act: 0, had: 0, steered: 99, still: 0, back: 0, turn: 0, held: false };
        Moves { all, men: [man; 10], on: true, begun: [0; 23], who: 0, owner: 255, puck: (0, 0), flies: 0, from: 0, goal: None, goals: 0, loser: 0, shots: 0, now: 0 }
    }
    /// what a man does now: from each pose he goes softly to the next and stays there a moment
    pub fn now(&self, man: usize) -> Option<Now<'_>> {
        let m = self.men.get(man)?;
        if !self.on || m.n >= NONE { return None }
        let q = &self.all[m.n]; let last = q.keys.len() - 1;
        let mut t = if q.round { m.t.max(0) % q.long } else { m.t.clamp(0, q.long - 1) };
        let k = q.keys.iter().position(|s| { t -= s.long; t < 0 }).unwrap_or(last);
        let key = &q.keys[k]; let t = t + key.long;
        let from = if k > 0 { &q.keys[k - 1] } else if q.round && m.t >= q.long { &q.keys[last] } else { key };
        let u = ((t + 1) as f32 / (key.long as f32 * 0.8)).min(1.0); let u = u * u * (3.0 - 2.0 * u);
        let pose = mix(&from.pose, &key.pose, u);
        Some(Now { n: m.n, pose: if m.flip { turned(&pose) } else { pose }, key, begins: t == 0 && m.t >= 0, flip: m.flip, away: if m.yaw != m.dir { Some(m.yaw) } else { None } })
    }
    /// who has just scored
    pub fn scorer(&self) -> Option<usize> { self.goal.map(|g| g.1) }
    /// what the game lets him do: its number
    pub fn act(&self, i: usize) -> u8 { self.men[i].act }
    pub fn dir(&self, i: usize) -> i32 { self.men[i].dir }
    fn begin(&mut self, i: usize, n: usize, t: i32, yaw: i32) { let m = &mut self.men[i]; m.n = n; m.t = t; m.yaw = yaw & 7; m.flip = false; m.held = false; self.begun[n] += 1; self.who = i }
    fn free(&self, i: usize) -> bool { let m = &self.men[i]; m.n == NONE && m.rest == 0 && m.act == 0 }
    pub fn forget(&mut self) { for m in &mut self.men { m.n = NONE; m.t = 0; m.rest = 0; m.still = 0; m.past = [(m.x as i16, m.y as i16, m.dir as i8); 16] } self.flies = 0; self.goal = None }
    /// `lit`: who has just been marked as the one that is steered
    pub fn watch(&mut self, r: &[u8; 0x800], puck: Option<(i32, i32)>, lit: u16, brake: &[[f32; 4]; 10], wind: &[(f32, u8); 10]) {
        self.now += 1;
        let phase = r[0x30];
        if !matches!(phase, 5..=8 | 0xe | 0xf) { self.forget(); return }
        if phase != 8 { self.goal = None }
        let play = phase == 7;
        let old = self.puck;
        if let Some(p) = puck { self.puck = p }
        let run = (self.puck.0 - old.0, self.puck.1 - old.1);
        let owner = r[0xac] as i32;
        // ---- what each does now
        let mut fell = None; let mut passed = None;
        for i in 0..10 {
            let m = &mut self.men[i];
            let (x, y) = (r[0x3a8 + i] as i32 | (r[0x3b5 + i] as i32) << 8, r[0x3cf + i] as i32);
            if (x - m.x).abs() + (y - m.y).abs() > 24 { m.past = [(x as i16, y as i16, (r[0x38e + i] & 7) as i8); 16]; m.n = NONE; m.still = 0 }
            m.x = x; m.y = y; m.dir = (r[0x38e + i] & 7) as i32;
            m.past.copy_within(0..15, 1); m.past[0] = (x as i16, y as i16, m.dir as i8);
            m.still = if (m.past[4].0, m.past[4].1) == (x as i16, y as i16) { m.still + 1 } else { 0 };
            m.steered = if lit >> i & 1 != 0 { 0 } else { (m.steered + 1).min(99) };
            m.rest = (m.rest - 1).max(0);
            m.had = if play && owner == i as i32 { m.had + 1 } else { 0 };
            let act = r[0x49f + i] & 0x7f;
            if play && act != m.act { match act { LIES => fell = Some(i), PASSES => passed = Some(i), _ => {} } }
            if m.n != NONE { m.t += 1 }
        }
        // ---- what comes to an end
        for i in 0..10 {
            let speed = self.speed(i, 4);
            let act = r[0x49f + i] & 0x7f;
            let m = &mut self.men[i];
            let was = m.act; m.act = act;
            if m.n == NONE { continue }
            let q = &self.all[m.n];
            let over = match m.n {
                // as long as he brakes he stays across; then he is already on his way
                STOP if m.held => { if brake[i][1] == 0.0 { m.held = false; m.t = 40 } else { m.t = m.t.min(26) } false }
                STOP => m.t >= q.long || m.t > 18 && (m.t < 38 || m.t > 46) && speed > 0.7,
                TURN => m.t >= 21 && (m.past[8].2 == m.past[0].2) || m.t > 126,
                BACK => m.back == 0,
                SPIN => m.t >= q.long,
                BACKHAND | ONCE | WRIST | SLAP => m.t >= q.long || act == 0 && m.t > 38 && bend(m.yaw, m.dir).abs() > 1,
                FLAT => { if m.t >= 30 { m.n = RISE; m.t = 12; self.begun[RISE] += 1 } false }
                RISE => m.t >= q.long || act != LIES && was != LIES && m.t < 40,
                PUMP | ROOF | SLIDE | SMASH | ARMS => phase != 8 || m.n == SLIDE && m.t > q.long + 20 && m.still > 30,
                PUFF => if play || phase == 6 { m.still < 3 } else { phase != 8 && m.still < 3 },
                DEKE => m.t >= q.long || owner != i as i32,
                _ => m.t >= q.long,
            };
            if over { let n = m.n; m.n = NONE; m.rest = match n { STOP => 30, POKE | DEKE => 80, SPIN => 20, TURN => 90, BACK => 40, RISE | FLAT => 10, _ => 24 } }
            else if matches!(m.n, DEKE | POKE | STUMBLE | DROP | CHECK | BLOCK | RISE) && act != LIES { m.yaw = m.dir }
            // the game lets him do something else: that goes first
            if act != 0 && act != was && !(act == LIES && matches!(m.n, FLAT | RISE)) { m.n = NONE; m.rest = 0 }
        }
        if play { self.play(r, owner, run, fell, passed, brake, wind) } else if phase == 8 { self.goal(r) } else if matches!(phase, 5 | 6) { self.wait(r) } else { self.end(r) }
        self.owner = owner;
    }
    /// dots per picture over the last `n` pictures
    /// where a man is, for the checks
    pub fn place(&self, i: usize) -> (i32, i32, usize) { let m = &self.men[i]; (m.x, m.y, m.n) }
    fn speed(&self, i: usize, n: usize) -> f32 { let m = &self.men[i]; let p = m.past[n]; let (x, y) = ((m.x - p.0 as i32) as f32, (m.y - p.1 as i32) as f32); (x * x + y * y).sqrt() / n as f32 }
    /// does he see that place in front of him?
    fn faces(&self, i: usize, x: i32, y: i32, how: f32) -> bool {
        let m = &self.men[i]; let (a, b) = ((x - m.x) as f32, (y - m.y) as f32); let l = (a * a + b * b).sqrt().max(1.0); let (c, s) = way(m.dir);
        (a * c + b * s) / l > how
    }
    fn foes(i: usize) -> impl Iterator<Item = usize> { (0..10).filter(move |k| (k ^ i) & 1 != 0) }
    fn close(&self, i: usize, within: i32) -> Option<usize> { Self::foes(i).filter(|k| self.men[*k].act != LIES).map(|k| (near(&self.men[i], &self.men[k]), k)).filter(|q| q.0 < within).min().map(|q| q.1) }
    fn play(&mut self, r: &[u8; 0x800], owner: i32, run: (i32, i32), fell: Option<usize>, passed: Option<usize>, brake: &[[f32; 4]; 10], wind: &[(f32, u8); 10]) {
        // ---- a hit
        if let Some(i) = fell {
            self.begin(i, FLAT, 0, self.men[i].dir);
            if let Some(k) = self.close(i, 40) { if self.men[k].act == 0 { let d = self.men[k].dir; self.begin(k, CHECK, 11, d) } }
        }
        // ---- the puck taken off somebody
        let was = self.owner;
        if was != owner && (0..10).contains(&owner) && (0..10).contains(&was) && (was ^ owner) & 1 != 0 && self.flies == 0 {
            let (a, b) = (was as usize, owner as usize);
            if near(&self.men[a], &self.men[b]) < 34 && self.men[a].act == 0 && self.men[a].n != FLAT { let d = self.men[a].dir; self.begin(a, STUMBLE, 0, d) }
        }
        // ---- passes back
        if let Some(i) = passed { self.from = i as i32; self.men[i].back = -3; let d = self.men[i].dir; self.begin(i, PASS, 0, d) }
        for i in 0..10 {
            if self.men[i].back >= 0 { continue }
            self.men[i].back += 1;
            if self.men[i].back == 0 && run != (0, 0) { let (c, s) = way(self.men[i].dir); let l = ((run.0 * run.0 + run.1 * run.1) as f32).sqrt(); if (run.0 as f32 * c + run.1 as f32 * s) / l < -0.35 { let d = self.men[i].dir; self.begin(i, DROP, 11, d) } }
        }
        // ---- shots: the stick meets the puck after 24 pictures
        self.flies = (self.flies - 1).max(0);
        for i in 0..10 {
            let v = r[0x49f + i];
            if v & 0x7f == SHOOTS && self.men[i].n == NONE {
                let first = r[0x301 + i] == 0 || matches!(r[0x301 + i], 0x30 | 0x33);
                if first {
                    self.shots += 1;
                    let d = self.men[i].dir;
                    if wind[i].1 == 3 || wind[i].1 == 0 && (1..24).contains(&self.men[i].had) { self.begin(i, ONCE, 0, d) }
                    else if wind[i].1 == 1 || self.close(i, 56).is_some() || self.shots % 3 == 0 { self.begin(i, if self.shots & 1 == 0 { WRIST } else { BACKHAND }, -3, d) }
                    else { self.begin(i, SLAP, 0, d) }
                }
            }
            // the swing keeps time with the game: held on, a wrist shot becomes a slap shot
            if v & 0x7f == SHOOTS && wind[i].1 != 0 && matches!(self.men[i].n, ONCE | WRIST | BACKHAND | SLAP) {
                if wind[i].1 == 2 && matches!(self.men[i].n, WRIST | BACKHAND) { let (d, t) = (self.men[i].yaw, self.men[i].t); self.begin(i, SLAP, t, d) }
                let t = (wind[i].0 * 24.0) as i32; let m = &mut self.men[i]; if m.t < t { m.t = (m.t + 4).min(t) }
            }
            if v == 0x82 { if matches!(self.men[i].n, ONCE | WRIST | BACKHAND | SLAP) { self.men[i].t = self.men[i].t.max(24) } self.flies = 50; self.from = i as i32 }
        }
        if self.flies > 0 && (0..10).contains(&owner) && owner != self.from { self.flies = 0 }
        // ---- in the way of a shot
        if self.flies > 0 && run != (0, 0) {
            let l = ((run.0 * run.0 + run.1 * run.1) as f32).sqrt(); let (c, s) = (run.0 as f32 / l, run.1 as f32 / l);
            for k in Self::foes(self.from as usize) {
                if !self.free(k) && !matches!(self.men[k].n, BACK | STOP | TURN | POKE) || self.men[k].act != 0 { continue }
                let (a, b) = ((self.men[k].x - self.puck.0) as f32, (self.men[k].y - self.puck.1) as f32);
                let (on, off) = (a * c + b * s, (a * s - b * c).abs());
                if on > 6.0 && on < 16.0 * l && off < 13.0 { let to = ((-s).atan2(-c) / 0.785_398).round() as i32 & 7; self.begin(k, BLOCK, (14 - (on / l) as i32).max(0), to); self.men[k].dir = to; break }
            }
        }
        let carrier = if (0..10).contains(&owner) && self.flies == 0 { Some(owner as usize) } else { None };
        // which goal is his? the keepers are the 11th and 12th in the game's list
        let gate = |i: usize| r[0x3a8 + 10 + (i & 1)] as i32 | (r[0x3b5 + 10 + (i & 1)] as i32) << 8;
        for i in 0..10 {
            let speed = self.speed(i, 6);
            let before = self.speed(i, 15);
            let m = self.men[i];
            // ---- backwards in front of the one who comes
            let mut back = false;
            if let Some(c) = carrier { if (c ^ i) & 1 != 0 && m.steered >= 60 && m.act == 0 {
                let q = &self.men[c]; let g = gate(i); let to = (g - m.x).signum(); let going = (m.x - m.past[6].0 as i32) * to;
                let d = near(&m, q);
                back = going >= 2 && (g - q.x).abs() > (g - m.x).abs() + 22 && d < 150 && d > 34 && (m.y - q.y).abs() < 60;
            } }
            if self.men[i].back >= 0 { let b = &mut self.men[i].back; *b = if back { (*b + 1).min(20) } else { (*b - 2).max(0) } }
            if m.n == BACK { if (m.past[5].2 - m.past[0].2) == 0 { self.men[i].yaw = m.dir + 4 & 7 } continue }
            if self.men[i].back >= 8 && self.free(i) { self.begin(i, BACK, 0, m.dir + 4); continue }
            if m.act != 0 { continue }
            // ---- back where he came from
            if brake[i][1] != 0.0 && speed > 1.0 && (m.n == NONE || m.n == TURN) { self.begin(i, STOP, 4, m.dir); self.men[i].flip = brake[i][1] < 0.0; self.men[i].held = true; continue }
            // ---- round the corner
            let (mut turn, mut same) = (0, true);
            for k in 0..14 { let b = bend(m.past[k + 1].2 as i32, m.past[k].2 as i32); if b * turn < 0 { same = false } turn += b }
            self.men[i].turn = turn;
            let foe = self.close(i, 48);
            if m.n == TURN { self.men[i].yaw = m.dir; continue }
            if !self.free(i) { continue }
            if carrier == Some(i) {
                if turn.abs() >= 3 && foe.is_some() && speed > 0.4 { self.begin(i, SPIN, 4, m.dir); if turn < 0 { self.men[i].flip = true } continue }
                if let Some(k) = foe { if speed > 0.5 && turn == 0 && self.faces(i, self.men[k].x, self.men[k].y, 0.3) { self.begin(i, DEKE, 0, m.dir); continue } }
            }
            if turn.abs() == 3 && same && speed > 0.75 && bend(m.past[5].2 as i32, m.dir) != 0 { self.begin(i, TURN, 0, m.dir); self.men[i].flip = turn > 0; continue }
            if before > 0.7 && speed < 0.2 && m.still < 4 && m.past[15].2 as i32 == m.dir { self.begin(i, STOP, 6, m.dir); continue }
            if let Some(c) = carrier {
                let q = self.men[c];
                if (c ^ i) & 1 != 0 && near(&m, &q) < 34 && near(&m, &q) > 10 && self.faces(i, q.x, q.y, 0.6) && q.act == 0 { self.begin(i, POKE, 0, m.dir); continue }
                if m.still > 200 && near(&m, &q) > 110 && (i as i32 * 7 + self.now / 60) % 5 == 0 { self.begin(i, PUFF, 0, m.dir) }
            }
        }
    }
    fn goal(&mut self, r: &[u8; 0x800]) {
        let side = r[0x6c] as usize & 1;
        if self.goal.is_none() {
            let by = if (0..10).contains(&self.owner) && self.owner as usize & 1 == side { self.owner as usize } else if self.from as usize & 1 == side { self.from as usize } else { side };
            self.goal = Some((side, by)); self.goals += 1;
            for m in &mut self.men { m.n = NONE; m.rest = 0 }
            let p = self.puck;
            self.loser = (0..10).filter(|k| k & 1 != side).min_by_key(|k| (self.men[*k].x - p.0).abs() + (self.men[*k].y - p.1).abs()).unwrap_or(side ^ 1);
            let behind = r[if side == 0 { 0x7e5 } else { 0x7e9 }] as i32 + 1 - r[if side == 0 { 0x7e9 } else { 0x7e5 }] as i32;
            if behind >= 2 { let l = self.loser; let d = self.men[l].dir; self.begin(l, SMASH, 0, d) }
        }
        let by = self.goal.unwrap().1;
        for i in 0..10 {
            let m = self.men[i];
            let show = r[0x301 + i];
            if i & 1 != side {
                // hanging heads
                if self.free(i) && m.still > 20 && i != self.loser && (i / 2 + self.goals as usize) % 2 == 0 { self.begin(i, PUFF, i as i32 * 9, m.dir) }
                continue
            }
            let speed = self.speed(i, 6);
            if show == 0x55 || show == 0x56 {
                // the scorer where he stops: every second time his arms go up as of old
                if m.n == SLIDE && m.still < 40 { continue }
                if self.goals % 3 == 0 { if m.n != ARMS { self.begin(i, ARMS, 0, m.dir) } continue }
                if m.n != PUMP { self.begin(i, PUMP, 0, m.dir) }
            } else if i == by {
                if m.n == NONE && speed > 0.7 && r[0x31] >= 3 { self.begin(i, if self.goals % 2 == 0 { PUMP } else { SLIDE }, 0, m.dir) }
                if self.men[i].n == PUMP || self.men[i].n == SLIDE && m.t < 12 { self.men[i].yaw = m.dir }
            } else if m.still > 12 && (i / 2) % 2 == self.goals as usize % 2 {
                if m.n == NONE && r[0x31] < 4 { self.begin(i, ROOF, i as i32 * 5, m.dir) }
            }
            if self.men[i].n == ROOF && m.still < 3 { self.men[i].n = NONE }
        }
    }
    /// before the puck is dropped: whoever stands about gets his breath back
    fn wait(&mut self, r: &[u8; 0x800]) {
        for i in 0..10 {
            let m = self.men[i];
            if self.free(i) && m.still > 40 && (i * 3 + r[0x34] as usize + self.goals as usize) % 5 < 2 && i > 1 { self.begin(i, PUFF, i as i32 * 7, m.dir) }
        }
    }
    fn end(&mut self, r: &[u8; 0x800]) {
        let (a, b) = (r[0x7e5], r[0x7e9]);
        if a == b { return }
        let won = if a > b { 0 } else { 1 };
        for i in 0..10 { let m = self.men[i]; if self.free(i) && m.still > 20 && (i / 2) % 2 == 0 && i & 1 != won { self.begin(i, PUFF, i as i32 * 7, m.dir) } }
    }
}
