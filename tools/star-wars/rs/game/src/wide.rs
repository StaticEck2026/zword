//! Draws the game anew: 384 x 216 dots instead of 256 x 240, with new scenery in many more colours.
//! The rules run on unchanged. This only looks at what the game remembers (level, camera, figures) and paints its own picture of it.
use crate::land::{chapter, Land, Sheet};
use crate::screen::Screen;
use alloc::{boxed::Box, vec, vec::Vec};
use libm::{floorf, sinf};

pub const WIDE: usize = 384;
pub const TALL: usize = 216;
/// the first line of the old picture that is shown
pub const FIRST: i32 = 8;
/// a dot that is not there
pub const NONE: u32 = 0;
/// colours carry their distance in the top byte: 1 near (figures), 2 what they stand on, 3 the wall behind, 4 the depth
pub const NEAR: u32 = 1 << 24;

pub struct Reader { pub b: Vec<u8>, pub at: usize }
impl Reader {
    pub fn u8(&mut self) -> usize { self.at += 1; self.b[self.at - 1] as usize }
    pub fn u16(&mut self) -> usize { self.u8() | self.u8() << 8 }
    pub fn i16(&mut self) -> i32 { self.u16() as u16 as i16 as i32 }
    pub fn f32(&mut self) -> f32 { f32::from_bits((self.u16() | self.u16() << 16) as u32) }
    pub fn colours(&mut self) -> Vec<u32> { let n = self.u8(); let mut v = vec![0; 256]; for c in v.iter_mut().take(n + 1).skip(1) { *c = (self.u8() << 16 | self.u8() << 8 | self.u8()) as u32 } v }
}

/// always the same number between 0 and 1 for the same two numbers
pub fn luck(a: i32, b: i32) -> f32 {
    let mut v = (a as u32).wrapping_mul(0x9e37_79b1) ^ (b as u32).wrapping_mul(0x85eb_ca77) ^ 0x1234_5679;
    v ^= v >> 15; v = v.wrapping_mul(0x2c1b_3c6d); v ^= v >> 12; v = v.wrapping_mul(0x297a_2d39);
    (v ^ v >> 15) as f32 / 4_294_967_296.0
}
pub fn rest(v: f32, n: f32) -> f32 { v - floorf(v / n) * n }
pub fn wind(x: f32, t: f32) -> f32 { (sinf(t * 0.055 - x * 0.05) * 0.62 + sinf(t * 0.031 - x * 0.019 + 1.0) * 0.5) * (0.72 + 0.28 * sinf(t * 0.012)) + 0.12 }

/// the console's colours
pub const TV: [u32; 64] = [0x626262, 0x001fb2, 0x2404c8, 0x5200b2, 0x730076, 0x800024, 0x730b00, 0x522800, 0x244400, 0x005700, 0x005c00, 0x005324, 0x003c76, 0, 0, 0, 0xababab, 0x0d57ff, 0x4b30ff, 0x8a13ff, 0xbc08d6, 0xd21269, 0xc72e00, 0x9d5400, 0x607b00, 0x209800, 0x00a300, 0x009942, 0x007db4, 0, 0, 0,
    0xffffff, 0x53aeff, 0x9085ff, 0xd365ff, 0xff57ff, 0xff5dcf, 0xff7757, 0xfa9e00, 0xbdc700, 0x7ae700, 0x43f611, 0x26ef7e, 0x2cd5f6, 0x4e4e4e, 0, 0, 0xffffff, 0xb6e1ff, 0xced1ff, 0xe9c3ff, 0xffbcff, 0xffbdf4, 0xffc6c3, 0xffd59a, 0xe9e681, 0xcef481, 0xb6fb9a, 0xa9fac3, 0xa9f0f4, 0xb8b8b8, 0, 0];

/// One figure of the game: where its picture stands, and the dots.
#[derive(Clone)]
pub struct Figure { pub x: i32, pub y: i32, pub w: i32, pub h: i32, pub dots: Vec<u32>, pub number: usize, pub kind: u8, pub behind: bool }

/// The picture under construction.
pub struct Paper<'a> { pub dots: &'a mut [u32] }
impl Paper<'_> {
    pub fn dot(&mut self, x: i32, y: i32, c: u32) { if (0..WIDE as i32).contains(&x) && (0..TALL as i32).contains(&y) { self.dots[y as usize * WIDE + x as usize] = c } }
    pub fn get(&self, x: i32, y: i32) -> u32 { if (0..WIDE as i32).contains(&x) && (0..TALL as i32).contains(&y) { self.dots[y as usize * WIDE + x as usize] } else { 0 } }
    /// darker, as in a shadow: k of 256 stays
    pub fn dim(&mut self, x: i32, y: i32, k: u32) {
        let d = self.get(x, y);
        let f = |s: u32| ((d >> s & 255) * k >> 8) << s;
        if d != 0 { self.dot(x, y, d & 0xff00_0000 | f(16) | f(8) | f(0)) }
    }
    /// brighter by the light of a lamp, 0 to 255
    pub fn light(&mut self, x: i32, y: i32, c: u32, k: i32) {
        let d = self.get(x, y); if d == 0 { return }
        let f = |s: u32| { let (o, l) = ((d >> s & 255) as i32, (c >> s & 255) as i32); ((o + (l * k >> 8)).min(255) as u32) << s };
        self.dot(x, y, d & 0xff00_0000 | f(16) | f(8) | f(0))
    }
}

/// What the game remembers, as one picture sees it.
#[derive(Clone)]
pub struct Moment { pub ram: Box<[u8; 0x800]>, pub card: Box<[u8; 0x2000]> }
impl Moment {
    pub fn get(&self, a: usize) -> u8 { if a < 0x2000 { self.ram[a & 0x7ff] } else { self.card[a & 0x1fff] } }
    pub fn low_high(&self, a: usize, b: usize, i: usize) -> i32 { u16::from_le_bytes([self.get(a + i), self.get(b + i)]) as i16 as i32 }
    pub fn camera(&self) -> (i32, i32) { (self.low_high(0x7d32, 0x7d33, 0), self.low_high(0x7d35, 0x7d36, 0)) }
    /// what the once-per-picture work does: 0x8460 level, 0x85e0 scene, 0x8a5f loading, 0xa1c4 flight
    pub fn work(&self) -> u16 { u16::from_le_bytes([self.get(0x318), self.get(0x319)]) }
    pub fn level(&self) -> usize { self.get(0x31c) as usize }
}

pub struct Wide {
    /// red, green, blue and the distance (see `NEAR`); empty: there is no new picture, the old one is shown
    pub picture: Vec<u32>,
    pub time: i32,
    land: Option<Box<Land>>,
    pub(crate) figures: Vec<Figure>,
    /// the figures with light and shade: kind, place of the frame in the data, picture
    people: Vec<(u8, u16, Sheet)>,
    scenes: crate::scene::Scenes,
    /// status bar: plate, three portraits, energy (good, middling, low, spent), a spare shield
    bar: Vec<Sheet>,
    /// the energy as it is shown: it runs after the real one
    energy: i32,
    last: usize,
    /// the last fully lit picture of a level
    shot: Vec<u32>,
}
impl Default for Wide { fn default() -> Self { Wide::new() } }

/// where the data of a graphics part starts
fn part(b: u8) -> usize { 0x20000 + (b as usize * 1024) % 0x20000 }

/// The picture of a figure from the game's own description of it.
fn figure(m: &Moment, data: &[u8; 0x40000], s: &Screen, people: &[(u8, u16, Sheet)], i: usize) -> Option<Figure> {
    let kind = m.get(0x7ac8 + i);
    if kind == 0 || m.get(0x7aa3 + i) & 0x10 == 0 { return None }
    let p = m.get(0x7a59 + i) as usize | (m.get(0xcd + i) as usize) << 8;
    let at = |n: usize| -> usize { let a = p + n; match a >> 13 { 5 => 10 * 0x2000 + (a & 0x1fff), 6 => 5 * 0x2000 + (a & 0x1fff), _ => 0 } };
    if p < 0xa000 || p >= 0xe000 { return None }
    let b = |n: usize| data[at(n)];
    let mut x = m.low_high(0x345, 0x36a, i);
    let mut y = m.low_high(0x423, 0x448, i);
    let slot = m.get(0x6060 + i);
    let shot = i >= 16;
    let (w, h) = if shot { (1, 1) } else { (b(3) as usize, b(4) as usize) };
    if w == 0 || h == 0 || w > 12 || h > 12 { return None }
    if !shot { x -= b(0) as i32; y -= b(1) as i32 }
    if let Ok(n) = people.binary_search_by_key(&(kind, p as u16), |q| (q.0, q.1)) {
        let q = &people[n].2;
        let dots = q.dots.iter().map(|&c| if c == 0 { NONE } else { q.colours[c as usize] | NEAR }).collect();
        return Some(Figure { x, y: y + 1, w: q.w, h: q.h, dots, number: i, kind, behind: m.get(0x7aa3 + i) & 0x20 != 0 });
    }
    let mut dots = vec![NONE; w * 8 * h * 16];
    let slot = if shot { 0x40 } else { slot };
    let graphics = if slot & 0xc0 == 0x40 { s.tiles[3] } else { b(2) };
    let mut colours = [0u32; 16];
    for (k, c) in colours.iter_mut().enumerate() { *c = TV[s.colours[16 + k] as usize & 63] | NEAR }
    for r in 0..h {
        for c in 0..w {
            let n = 5 + (r * w + c) * 2;
            let (t, a) = (b(n), b(n + 1));
            if t == 0 && !shot { continue }
            let a = if shot { a | 1 } else { a | slot >> 6 };
            let base = if t & 1 == 0 && !shot { usize::MAX } else { part(graphics) + ((t & 0x3e) as usize) * 16 };
            if base == usize::MAX { continue }
            for j in 0..16usize {
                let jj = if a & 0x80 != 0 { 15 - j } else { j };
                let q = base + (jj & 8) * 2 + (jj & 7);
                for k in 0..8usize {
                    let bit = if a & 0x40 != 0 { k } else { 7 - k };
                    let v = data[q] >> bit & 1 | (data[q + 8] >> bit & 1) << 1;
                    if v != 0 { dots[(r * 16 + j) * w * 8 + c * 8 + k] = colours[((a & 3) << 2 | v) as usize] }
                }
            }
        }
    }
    Some(Figure { x, y: y + 1, w: w as i32 * 8, h: h as i32 * 16, dots, number: i, kind, behind: m.get(0x7aa3 + i) & 0x20 != 0 })
}

impl Wide {
    pub fn new() -> Wide {
        let mut people = Vec::new();
        if let Some(mut r) = chapter(60) { for _ in 0..r.u16() { people.push((r.u8() as u8, r.u16() as u16, Sheet::read(&mut r))) } people.sort_by_key(|p| (p.0, p.1)) }
        let bar = chapter(96).map(|mut r| (0..r.u8()).map(|_| Sheet::read(&mut r)).collect()).unwrap_or_default();
        Wide { bar, energy: 0, picture: Vec::new(), time: 0, land: None, figures: Vec::new(), people, scenes: crate::scene::Scenes::new(), last: 0, shot: Vec::new() } }
    /// Called when a picture is due.
    pub fn show(&mut self, ram: &[u8; 0x800], card: &[u8; 0x2000], data: &[u8; 0x40000], screen: &Screen) {
        let m = Moment { ram: Box::new(*ram), card: Box::new(*card) };
        self.time += 1;
        self.picture.clear();
        self.picture.resize(WIDE * TALL, 0);
        if m.work() != 0x8460 {
            if self.last == 0x8460 && self.land.is_some() { self.scenes.kept = core::mem::take(&mut self.shot) }
            self.last = m.work() as usize;
            self.scenes.draw(&mut Paper { dots: &mut self.picture }, &m, screen, self.time);
            return
        }
        self.last = 0x8460;
        if !screen.lines.iter().any(|l| l.2 & 0x18 != 0) { self.picture.iter_mut().for_each(|d| *d = NEAR); return }
        let l = m.level();
        if self.land.as_ref().map_or(true, |x| x.level != l) { self.land = Land::load(l).map(Box::new) }
        let Some(land) = &mut self.land else { self.scenes.draw(&mut Paper { dots: &mut self.picture }, &m, screen, self.time); return };
        let people = &self.people;
        self.figures = (0..36).filter_map(|i| figure(&m, data, screen, people, i)).collect();
        // hit a moment ago: the hero flashes
        if m.get(0x4a4) != 0 && self.time & 4 != 0 { for f in self.figures.iter_mut().filter(|f| f.number == 0) { for d in f.dots.iter_mut().filter(|d| **d != NONE) { *d = NEAR | (*d >> 1 & 0x7f7f7f) + 0x7f7f7f } } }
        land.draw(&mut Paper { dots: &mut self.picture }, &m, screen, &self.figures, self.time);
        if m.get(0x48f) != 0 && !self.bar.is_empty() { status(&mut Paper { dots: &mut self.picture }, &m, &self.bar, &mut self.energy, self.time) }
        // the colours of the level when it is fully lit are in the data: how far is it now?
        let at = |bank: usize, a: usize| data[bank * 0x2000 + (a & 0x1fff)] as usize;
        let place = at(13, 0xdae5 + 2 * l) | at(13, 0xdae6 + 2 * l) << 8;
        let bank = at(13, 0xd9f5 + l);
        let sum = |f: &dyn Fn(usize) -> usize| (0..16).filter(|i| i & 3 != 0).map(|i| { let v = TV[f(i) & 63]; (v >> 16) + (v >> 8 & 255) + (v & 255) }).sum::<u32>();
        let light = sum(&|i| screen.colours[i] as usize) * 256 / sum(&|i| at(bank, place + i)).max(1);
        if light < 200 { let f = |v: u32, s: u32| ((v >> s & 255) * light >> 8) << s; for d in self.picture.iter_mut() { *d = *d & 0xff00_0000 | f(*d, 16) | f(*d, 8) | f(*d, 0) } }
        else { self.shot.clone_from(&self.picture) }
    }
}

/// The status bar of a level: who it is, their energy, Luke's spare shields.
fn status(p: &mut Paper, m: &Moment, bar: &[Sheet], energy: &mut i32, time: i32) {
    let (x, y) = (6, 5);
    let who = (m.get(0x48e) as usize).min(2);
    let mut put = |s: &Sheet, x: i32, y: i32, whole: bool| for j in 0..s.h { for i in 0..s.w { let c = s.dots[(j * s.w + i) as usize]; if c != 0 && (whole || i < 34 || j < 19) { p.dot(x + i, y + j, s.colours[c as usize] | NEAR) } } };
    put(&bar[0], x, y, who == 0);
    let mut put = |s: &Sheet, x: i32, y: i32| put(s, x, y, true);
    put(&bar[1 + who], x + 5, y + 4);
    let real = m.get(0x729 + who) as i32 & 0x7f;
    if (*energy - real).abs() > 32 { *energy = real } else if *energy != real && time & 1 == 0 { *energy += (real - *energy).signum() }
    let k = if *energy < 16 { if time & 8 != 0 { 7 } else { 6 } } else if *energy < 33 { 5 } else { 4 };
    for i in 0..16 { put(&bar[if i * 4 < *energy { k } else { 7 }], x + 38 + i * 5, y + 6) }
    if who == 0 { let n = m.get(0x6df); for i in 0..if n > 7 { 0 } else { n as i32 } { put(&bar[8], x + 39 + i * 10, y + 21) } }
}
