//! The rink with everything round it: ice that keeps the marks of the skates, people who follow the game, the board of lights.
use crate::art::{chapter, luck};
use crate::men::tones;
#[allow(unused_imports)] use crate::prelude::*;

pub const WIDE: i32 = 840;
pub const TALL: i32 = 290;
struct Seat { x: i32, y: i32, hair: usize, skin: usize, cloth: usize, kind: u8, cap: bool }
/// one place to look at
pub struct Place { pub w: i32, pub h: i32, pub ground: Vec<u8>,
    /// what a dot is: 1 stands, 2 stairs, 3 lights, 4 bench; 16 open ice
    pub what: Vec<u8>, over: Vec<u8>, seats: Vec<Seat>, near: bool }
pub struct Rink {
    pub colours: Vec<u32>,
    pub places: Vec<Place>,
    map: Vec<u8>,
    sure: Vec<u8>,
    marks: Vec<u8>,
    people: Vec<u8>,
    close: Vec<u8>,
    hair: Vec<u32>, skin: Vec<u32>, cloth: Vec<u32>,
}
/// how the people feel
#[derive(Clone, Copy, Default)]
pub struct Mood { pub home: u32, pub away: u32, /// 0..256: how many are on their feet, for each side
    pub joy: [i32; 2], pub now: i32 }
fn dim(c: u32, f: u32) -> u32 { ((c & 0xff00ff) * f >> 8) & 0xff00ff | ((c & 0xff00) * f >> 8) & 0xff00 }
impl Rink {
    pub fn load() -> Rink {
        let mut r = chapter(0).unwrap();
        let n = r.u16() * r.u16();
        let colours = r.colours().iter().map(|c| c & 0xffffff).collect();
        let (ground, what, over, map, sure) = (r.take(n), r.take(n), r.take(n), r.take(105 * 30), r.take(105 * 30));
        let seats = |s: &mut crate::art::Reader| (0..s.u16()).map(|_| { let (x, y, hair, skin, cloth, k) = (s.i16(), s.i16(), s.u8(), s.u8(), s.u8(), s.u8()); Seat { x, y, hair, skin, cloth, kind: k as u8 & 3, cap: k >> 4 != 0 } }).collect::<Vec<Seat>>();
        let mut places = vec![Place { w: WIDE, h: TALL, ground, what, over, seats: seats(&mut chapter(1).unwrap()), near: false }];
        for (c, near) in [(6, false), (7, true)] {
            let mut r = chapter(c).unwrap();
            let (w, h) = (r.i16(), r.i16());
            let n = (w * h) as usize;
            places.push(Place { w, h, ground: r.take(n), what: r.take(n), over: Vec::new(), seats: seats(&mut r), near })
        }
        let close = chapter(9).unwrap().take(5 * 208);
        let mut p = chapter(2).unwrap();
        let people = p.take(630);
        let mut row = |n| (0..n).map(|_| (p.u8() << 16 | p.u8() << 8 | p.u8()) as u32).collect::<Vec<u32>>();
        let (hair, skin, cloth) = (row(6), row(4), row(9));
        Rink { colours, places, map, sure, marks: vec![0; n], people, close, hair, skin, cloth }
    }
    /// Is this the rink that the game shows now? How much of the middle is covered by the big screen, 0..=20 rows
    pub fn shown(&self, map: &[u8; 0x800], x: i32) -> (bool, i32) {
        let tile = |c: i32, r: i32| map[((c >> 5 & 1) * 0x400 + r * 32 + (c & 31)) as usize];
        let (mut same, mut all, mut rows) = (0, 0, 0);
        for r in 4..29 {
            let mut other = 0;
            for c in x / 8 + 1..(x / 8 + 31).min(102) {
                let i = (r * 105 + c) as usize;
                if self.sure[i] == 0 { continue }
                let e = tile(c, r) == self.map[i];
                if (40..64).contains(&c) && (8..28).contains(&r) { if !e { other += 1 } } else { all += 1; same += e as i32 }
            }
            if other > 14 { rows += 1 }
        }
        (all > 60 && same * 10 > all * 8, rows)
    }
    /// is this tile of the map the rink's own?
    pub fn own(&self, map: &[u8; 0x800], c: i32, r: i32) -> bool {
        if !(0..105).contains(&c) || !(0..30).contains(&r) { return false }
        map[((c >> 5 & 1) * 0x400 + r * 32 + (c & 31)) as usize] == self.map[(r * 105 + c) as usize]
    }
    /// old marks freeze over, a few dots at a time
    pub fn freeze(&mut self, now: i32) { let mut i = (now as usize * 701) % 1999; while i < self.marks.len() { self.marks[i] = 0; i += 1999 } }
    pub fn fresh(&mut self) { self.marks.fill(0) }
    pub fn mark(&mut self, x: i32, y: i32) { if (0..WIDE).contains(&x) && (0..TALL).contains(&y) { self.marks[(y * WIDE + x) as usize] = 1 } }
    /// the ground of a view with its corner at vx, vy; and the people
    pub fn ground(&self, k: usize, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32) {
        let p = &self.places[k];
        for y in 0..h {
            let q = ((vy + y).clamp(0, p.h - 1) * p.w) as usize;
            for x in 0..w {
                let i = q + (vx + x).clamp(0, p.w - 1) as usize;
                let mut c = p.ground[i];
                if k == 0 && self.marks[i] != 0 && (c == 1 || c == 2) { c = 3 }
                out[(y * w + x) as usize] = self.colours[c as usize];
            }
        }
    }
    pub fn people(&self, k: usize, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32, m: &Mood) {
        let pl = &self.places[k];
        let (pw, ph) = if pl.near { (13, 16) } else { (7, 9) };
        let (home, away) = (tones(m.home), tones(m.away));
        for (n, s) in pl.seats.iter().enumerate() {
            let (x, y) = (s.x - vx, s.y - vy);
            if x <= -pw || x >= w || y <= -ph || y >= h { continue }
            let n = n as i32;
            // everybody has a pace of his own
            let step = (m.now + n * 37) / (13 + n % 9);
            let q = luck(n, step);
            let joy = (m.joy[(s.x > pl.w / 2) as usize] as f32) / 256.0;
            let mut up = 0;
            let kind = match s.kind {
                _ if pl.near => if q < joy * 0.7 + 0.05 { up = -((m.now / 7 + n) & 1); 1 } else if q < joy + 0.16 { 2 } else if q < joy + 0.24 { 3 } else if s.cap { 4 } else { 0 },
                1 => { if joy > 0.3 && q < joy * 0.5 { up = -((m.now / 6 + n) & 1) } 8 }
                2 => if q < joy { up = -((m.now / 7 + n) & 1); 7 } else { 6 },
                _ => {
                    if q < joy * 0.8 + 0.012 { up = -((m.now / 7 + n) & 1); if luck(n, 3) < 0.12 { 9 } else { 2 } }
                    else if q < joy + 0.04 { 3 } else if s.cap { 5 } else if q > 0.8 { 1 } else if q < 0.12 + joy { 4 } else { 0 }
                }
            };
            let c = match s.cloth { 9 => home, 10 => away, c => tones(self.cloth[c]) };
            // back rows sit in the dark
            let f = if pl.near { (150 + s.y).min(256) as u32 } else if k == 1 { if s.y < 7 { 200 } else { 256 } } else if s.kind == 2 { 158 } else if s.y < 30 || s.x < 20 || s.x > 812 { 200 } else if s.y < 40 { 232 } else { 256 };
            let skin = self.skin[s.skin];
            let hair = if s.kind == 1 { c[1] } else { self.hair[s.hair] };
            let p = [0, hair, skin, c[0], c[0], c[1], 0x302018, 0x802020, 0xf0f0f8, c[0], 0xe8e8f0].map(|v| dim(v, f));
            for j in 0..ph {
                let yy = y + j + up;
                if yy < 0 || yy >= h { continue }
                for i in 0..pw {
                    let v = if pl.near { self.close[(kind * 208 + j * 13 + i) as usize] } else { self.people[(kind * 63 + j * 7 + i) as usize] };
                    let xx = x + i;
                    if v == 0 || xx < 0 || xx >= w { continue }
                    let (gx, gy) = (vx + xx, vy + yy);
                    if gx < 0 || gx >= pl.w || gy < 0 || gy >= pl.h { continue }
                    if matches!(pl.what[(gy * pl.w + gx) as usize], 1 | 4) { out[(yy * w + xx) as usize] = p[v as usize] }
                }
            }
        }
        // a camera now and then, many after a goal
        let joy = m.joy[0].max(m.joy[1]);
        for k in 0..if joy > 60 { 5 } else { 1 } {
            let t = m.now / 5;
            if luck(t, k + 500) > if joy > 60 { 0.6 } else { 0.05 } { continue }
            let s = &pl.seats[(luck(t, k + 900) * pl.seats.len() as f32) as usize % pl.seats.len()];
            if s.kind != 0 || m.now % 5 > 2 { continue }
            for (a, b) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)] {
                let (x, y) = (s.x + pw / 2 + a, s.y + ph / 2 + b);
                if (0..pl.w).contains(&x) && (0..pl.h).contains(&y) && pl.what[(y * pl.w + x) as usize] == 1 && (0..w).contains(&(x - vx)) && (0..h).contains(&(y - vy)) { out[((y - vy) * w + x - vx) as usize] = 0xffffff }
            }
        }
    }
    /// glass before the players
    /// `ice`: the edges of the glass over the ice, which lie under the players; else what stands in front of them
    pub fn over(&self, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32, ice: bool) {
        for y in 0..h { for x in 0..w {
            let (gx, gy) = (vx + x, vy + y);
            if gx < 0 || gx >= WIDE || gy < 0 || gy >= TALL { continue }
            let c = self.places[0].over[(gy * WIDE + gx) as usize];
            if c != 0 && (self.places[0].what[(gy * WIDE + gx) as usize] & 16 != 0) == ice { out[(y * w + x) as usize] = self.colours[c as usize] }
        } }
    }
}
