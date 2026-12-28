//! The boards as white screens of light: lines that slide, drop and ripple in, little pictures, and one way after the
//! other from this to the next. The words are in `lines.rs`.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{chapter, luck};
use crate::board::{Board, TEAMS};
use crate::lines::*;

pub const LONG: usize = 840;
pub const HIGH: usize = 8;
type Dots = [u32; LONG * HIGH];
const INKS: [u32; 6] = [0x1c3a92, 0xd0203a, 0x0c7c48, 0x7430a4, 0xd45a10, 0x0c7c94];
/// what is going on
#[derive(Clone, Copy, PartialEq, Default, Debug)]
pub enum Now { #[default] Play, Title, Goal(usize), Welcome, Break, Icing, Penalty, Broken, Out, Fight, Duel }
pub struct Led { /** for each of the three places: how far along (+4096: letters), which row */ map: Vec<Vec<(i16, i16, u16)>>, dots: Vec<u32>, state: Now, since: i32, teams: [u8; 2], inks: [u32; 2], seed: i32 }
/// dark enough to be read on white
fn ink(c: u32) -> u32 { let l = (c >> 16 & 255) * 3 + (c >> 8 & 255) * 6 + (c & 255); if l > 1500 { let f = |s: u32| ((c >> s & 255) * 1500 / l) << s; f(16) | f(8) | f(0) } else { c } }
fn ease(t: f32) -> f32 { let t = t.clamp(0.0, 1.0); 1.0 - (1.0 - t) * (1.0 - t) * (1.0 - t) }
fn mix(a: u32, b: u32, k: u32) -> u32 { let f = |s: u32| ((a >> s & 255) * (256 - k) + (b >> s & 255) * k) >> 8 << s; f(16) | f(8) | f(0) }
#[inline] fn paper(x: i32, y: i32) -> u32 { if x & 1 == 0 && y & 1 == 0 { 0xe4eaf2 } else { 0xf6f8fc } }
struct Pen<'a> { d: &'a mut Dots, from: i32, to: i32 }
impl Pen<'_> {
    #[inline] fn dot(&mut self, x: i32, y: i32, c: u32) { if x >= self.from && x < self.to && (0..HIGH as i32).contains(&y) { self.d[y as usize * LONG + x as usize] = c } }
    fn fill(&mut self, x: i32, y: i32, w: i32, h: i32, c: u32) { for j in y..y + h { for i in x.max(self.from)..(x + w).min(self.to) { self.dot(i, j, c) } } }
    fn clear(&mut self) { for y in 0..HIGH as i32 { for x in self.from..self.to { self.d[y as usize * LONG + x as usize] = paper(x, y) } } }
    /// a flat puck, 9 by 5
    fn puck(&mut self, x: i32, y: i32) { for (j, r) in [".kkkkkkk.", "kgggggggk", "kkkkkkkkk", "kkkkkkkkk", ".kkkkkkk."].iter().enumerate() { for (i, c) in r.bytes().enumerate() { if c != b'.' { self.dot(x + i as i32, y + j as i32, if c == b'g' { 0x5a6684 } else { 0x141828 }) } } } }
}
/// large letters as on real boards of lamps: five columns each, top dot first; from the space to Z
const LARGE: [[u8; 5]; 59] = [
    [0, 0, 0, 0, 0], [0, 0, 0x5f, 0, 0], [0, 7, 0, 7, 0], [0x14, 0x7f, 0x14, 0x7f, 0x14], [0x24, 0x2a, 0x7f, 0x2a, 0x12], [0x23, 0x13, 8, 0x64, 0x62], [0x36, 0x49, 0x55, 0x22, 0x50], [0, 0, 7, 0, 0],
    [0, 0x1c, 0x22, 0x41, 0], [0, 0x41, 0x22, 0x1c, 0], [8, 0x2a, 0x1c, 0x2a, 8], [8, 8, 0x3e, 8, 8], [0, 0x50, 0x30, 0, 0], [0, 8, 8, 8, 0], [0, 0, 0x60, 0x60, 0], [0x20, 0x10, 8, 4, 2],
    [0x3e, 0x51, 0x49, 0x45, 0x3e], [0, 0x42, 0x7f, 0x40, 0], [0x42, 0x61, 0x51, 0x49, 0x46], [0x21, 0x41, 0x45, 0x4b, 0x31], [0x18, 0x14, 0x12, 0x7f, 0x10], [0x27, 0x45, 0x45, 0x45, 0x39], [0x3c, 0x4a, 0x49, 0x49, 0x30], [1, 0x71, 9, 5, 3], [0x36, 0x49, 0x49, 0x49, 0x36], [6, 0x49, 0x49, 0x29, 0x1e],
    [0, 0, 0x36, 0, 0], [0, 0x56, 0x36, 0, 0], [0, 8, 0x14, 0x22, 0x41], [0x14, 0x14, 0x14, 0x14, 0x14], [0x41, 0x22, 0x14, 8, 0], [2, 1, 0x51, 9, 6], [0x32, 0x49, 0x79, 0x41, 0x3e],
    [0x7e, 0x11, 0x11, 0x11, 0x7e], [0x7f, 0x49, 0x49, 0x49, 0x36], [0x3e, 0x41, 0x41, 0x41, 0x22], [0x7f, 0x41, 0x41, 0x22, 0x1c], [0x7f, 0x49, 0x49, 0x49, 0x41], [0x7f, 9, 9, 9, 1], [0x3e, 0x41, 0x41, 0x51, 0x72], [0x7f, 8, 8, 8, 0x7f], [0, 0x41, 0x7f, 0x41, 0], [0x20, 0x40, 0x41, 0x3f, 1], [0x7f, 8, 0x14, 0x22, 0x41], [0x7f, 0x40, 0x40, 0x40, 0x40],
    [0x7f, 2, 4, 2, 0x7f], [0x7f, 4, 8, 0x10, 0x7f], [0x3e, 0x41, 0x41, 0x41, 0x3e], [0x7f, 9, 9, 9, 6], [0x3e, 0x41, 0x51, 0x21, 0x5e], [0x7f, 9, 0x19, 0x29, 0x46], [0x26, 0x49, 0x49, 0x49, 0x32], [1, 1, 0x7f, 1, 1], [0x3f, 0x40, 0x40, 0x40, 0x3f], [0x1f, 0x20, 0x40, 0x20, 0x1f], [0x3f, 0x40, 0x38, 0x40, 0x3f], [0x63, 0x14, 8, 0x14, 0x63], [3, 4, 0x78, 4, 3], [0x61, 0x51, 0x49, 0x45, 0x43],
];
/// how far to the next letter; empty columns are left out
fn step(b: &Board, c: u8, big: bool) -> i32 { if big { let (a, e) = edges(c); if c == b' ' { 5 } else { e - a + 2 } } else { b.letter(c).map_or(3, |l| l.1 + 1) } }
fn edges(c: u8) -> (i32, i32) { let l = &LARGE[(c.clamp(32, 90) - 32) as usize]; (l.iter().position(|v| *v != 0).unwrap_or(0) as i32, l.iter().rposition(|v| *v != 0).unwrap_or(3) as i32) }
fn wide(b: &Board, s: &str, big: bool) -> i32 { s.bytes().map(|c| step(b, c, big)).sum::<i32>() - 1 }
/// `place`: for each letter its number and place, gives shift and colour; none leaves it out
fn write(b: &Board, p: &mut Pen, s: &str, x: i32, y: i32, big: bool, place: &dyn Fn(i32, i32) -> Option<(i32, i32, u32)>) {
    let mut x = x;
    for (k, c) in s.bytes().enumerate() {
        if c != b' ' { if let Some((a, q, ink)) = place(k as i32, x) {
            if big { let (f, e) = edges(c); let l = &LARGE[(c.clamp(32, 90) - 32) as usize]; for i in f..=e { for j in 0..7 { if l[i as usize] >> j & 1 != 0 { p.dot(x + a + i - f, y + q + j, ink) } } } }
            else if let Some(l) = b.letter(c) { for j in 0..5 { for i in 0..l.1 { if l.2[(j * l.1 + i) as usize] != 0 { p.dot(x + a + i, y + q + j, ink) } } } }
        } }
        x += step(b, c, big);
    }
}
impl Led {
    pub fn load() -> Led {
        let mut r = chapter(15).unwrap();
        // only the dots that shine, as a list: place in the rink, which lamp
        let map = [(840usize, 290usize, 0i32), (crate::rink::CLOSE.0, crate::rink::CLOSE.1, 96), (crate::rink::CLOSE.0, crate::rink::CLOSE.1, 256)].map(|(w, h, shift)| {
            let u: Vec<u16> = (0..w * h).map(|_| r.u16() as u16).collect(); let v = r.take(w * h);
            (0..w * h).filter(|i| u[*i] & 4095 != 0).map(|i| ((i % w) as i16, (i / w) as i16, ((v[i] as usize).min(HIGH - 1) * LONG + ((u[i] & 4095) as i32 - 1 + shift).clamp(0, LONG as i32 - 1) as usize) as u16)).collect() }).into();
        Led { map, dots: vec![0; LONG * HIGH], state: Now::Play, since: 0, teams: [0, 1], inks: [INKS[0], INKS[1]], seed: 0 }
    }
    /// one picture further
    pub fn step(&mut self, b: &Board, state: Now, teams: [u8; 2], colours: [u32; 2], now: i32, place: usize) {
        if state != self.state { self.state = state; self.since = now; self.seed = self.seed.wrapping_add(17) }
        self.teams = teams; self.inks = [ink(colours[0]), ink(colours[1])];
        let t = now - self.since;
        let mut d: Dots = [0; LONG * HIGH];
        // the sides of the rink follow with colours only; where letters go
        let zones: &[(i32, i32)] = if place == 0 { &[(130, 392), (440, 702)] } else { &[(96, 416), (416, 736)] };
        { let mut p = Pen { d: &mut d, from: 0, to: LONG as i32 }; p.clear() }
        for (z, &(a, e)) in zones.iter().enumerate() {
            let (a, e) = if place == 0 { (a, e) } else if place == 2 { (if z == 0 { 256 } else { 416 }, if z == 0 { 416 } else { 576 }) } else { (a, e) };
            // the middle first, a little later towards the ends
            self.zone(b, &mut d, a, e, t, z)
        }
        self.sides(&mut d, if place == 0 { (130, 702) } else if place == 2 { (256, 576) } else { (96, 736) }, t);
        self.dots.copy_from_slice(&d);
    }
    fn long(&self) -> i32 { match self.state { Now::Goal(_) => 130, Now::Play | Now::Title => 330, _ => 230 } }
    fn zone(&self, b: &Board, d: &mut Dots, a: i32, e: i32, t: i32, z: usize) {
        let long = self.long(); const OVER: i32 = 34; let n = t / long; let u = t % long;
        let mut new = *d; self.item(b, &mut Pen { d: &mut new, from: a, to: e }, n, u + OVER, z, long);
        if u < OVER && t >= OVER {
            // the way from the last one to this
            let mut old = *d; self.item(b, &mut Pen { d: &mut old, from: a, to: e }, n - 1, u + long + OVER, z, long);
            let k = (n.wrapping_mul(7) + self.seed + z as i32 * 3).rem_euclid(7); let p = u as f32 / OVER as f32; let w = (e - a) as f32; let c = INKS[(n + self.seed).rem_euclid(6) as usize];
            for y in 0..HIGH as i32 { for x in a..e {
                let i = y as usize * LONG + x as usize; let f = (x - a) as f32;
                let v = match k {
                    // a slanted bar sweeps across
                    0 => { let q = p * (w + 40.0) - 12.0 - f + y as f32 * 1.5; if q > 8.0 { new[i] } else if q > 0.0 { if q > 6.0 || q < 2.0 { mix(c, 0xffffff, 110) } else { c } } else { old[i] } }
                    // grain by grain
                    1 => if luck(x * 31 + y * 977, 5) < p * 1.05 { new[i] } else { old[i] },
                    // shutters
                    2 => if ((x - a) % 16) as f32 <= p * 17.0 - 0.5 { new[i] } else { old[i] },
                    // open from the middle
                    3 => { let q = (f - w / 2.0).abs(); let r = p * w * 0.52; if q < r - 3.0 { new[i] } else if q < r { c } else { old[i] } }
                    // roll upwards
                    4 => { let s = (p * HIGH as f32) as i32; if y + s < HIGH as i32 { old[(y + s) as usize * LONG + x as usize] } else { new[(y + s - HIGH as i32) as usize * LONG + x as usize] } }
                    // a puck wipes it clean
                    5 => { let q = p * (w + 30.0) - 10.0; if f < q { new[i] } else { old[i] } }
                    // blocks of colour
                    _ => { let q = luck((x - a) / 8 * 13 + y / 4 * 71 + n, 9); if p > q * 0.6 + 0.4 { new[i] } else if p > q * 0.6 + 0.1 { INKS[((x - a) / 8 + y / 4 + n).rem_euclid(6) as usize] } else { old[i] } }
                };
                d[i] = v } }
            if k == 5 { let q = a + (p * (w + 30.0)) as i32 - 14; let mut p = Pen { d, from: a, to: e }; for s in 0..3 { p.fill(q - 6 - s * 7, 2 + s % 2 * 2, 5, 1, 0xa8bcd4) } p.puck(q, 2) }
        } else { for y in 0..HIGH { d[y * LONG + a as usize..y * LONG + e as usize].copy_from_slice(&new[y * LONG + a as usize..y * LONG + e as usize]) } }
    }
    /// number `n` of the programme, `u` pictures after it began
    fn item(&self, b: &Board, p: &mut Pen, n: i32, u: i32, z: usize, long: i32) {
        p.clear(); let r = |k: i32| (luck(n * 131 + self.seed * 17 + k * 7 + z as i32 * 1009, 41) * 9973.0) as usize;
        let list = |l: &'static [&'static str]| l[(n + self.seed + z as i32 * (l.len() as i32 / 2)).rem_euclid(l.len() as i32) as usize];
        let c = INKS[r(1) % 6];
        match self.state {
            Now::Goal(s) => { let c = self.inks[s & 1]; match n % 5 {
                0 | 3 => self.repeat(b, p, "GOAL!", u, c, z, n),
                1 => { let s = format!("{} SCORES!", TEAMS[self.teams[s & 1] as usize & 7]); self.text(b, p, &s, u, 6, c, long) }
                2 => { self.burst(p, u, c); self.text(b, p, list(&GOALS[1..]), u, 1, c, long) }
                _ => { for y in 0..HIGH as i32 { for x in p.from..p.to { if ((x + (y / 4) * 8 + u / 7 % 2 * 8) / 8) & 1 == 0 { p.dot(x, y, c) } } } let m = (p.from + p.to) / 2; let l = wide(b, "GOAL!", true); p.fill(m - l / 2 - 6, 0, l + 12, 8, 0xf6f8fc); write(b, p, "GOAL!", m - l / 2, 0, true, &|_, _| Some((0, 0, c))) } } }
            Now::Welcome => if n % 2 == 0 { self.text(b, p, list(WELCOME), u, r(2), c, long) } else { self.team(b, p, z, u, n) },
            Now::Break => self.text(b, p, list(BREAKS), u, r(2), c, long), Now::Icing => self.text(b, p, list(ICINGS), u, r(2), c, long), Now::Penalty => self.text(b, p, list(PENALTIES), u, r(2), 0xd0203a, long),
            Now::Broken => self.text(b, p, list(BROKEN), u, r(2), c, long), Now::Out => self.text(b, p, list(OUTS), u, r(2), c, long), Now::Fight => self.text(b, p, list(FIGHTS), u, r(2), 0xd0203a, long), Now::Duel => self.text(b, p, list(DUELS), u, r(2), c, long),
            Now::Title => { let k = (n * 5 + z as i32 * 11 + self.seed * 3).rem_euclid(PUNS.len() as i32) as usize; if n % 4 == 3 { self.passing(p, u, c) } else { self.text(b, p, PUNS[k], u, r(2), c, long) } }
            Now::Play => match (n + z as i32 * 3 + self.seed).rem_euclid(6) {
                0 => self.team(b, p, z, u, n),
                2 => { let s = SHOUTS[r(3) % SHOUTS.len()]; self.bars(p, u, wide(b, s, true)); let l = wide(b, s, true); let m = (p.from + p.to) / 2; let big = u / 12 % 2; write(b, p, s, m - l / 2, 0, true, &|_, _| Some((0, 0, if big == 0 { 0xd0203a } else { 0x1c3a92 }))) }
                4 => self.passing(p, u, c),
                _ => { let k = (n * 5 + z as i32 * 11 + self.seed * 3).rem_euclid(PUNS.len() as i32) as usize; self.text(b, p, PUNS[k], u, r(2), c, long) }
            },
        }
    }
    /// a line with one of the ways to come in
    fn text(&self, b: &Board, p: &mut Pen, s: &str, u: i32, style: usize, c: u32, long: i32) {
        let (from, to) = (p.from, p.to); let room = to - from; let big = wide(b, s, true) <= room - 12; let l = wide(b, s, big); let x = from + (room - l) / 2; let y = if big { 0 } else { 1 };
        // now and then a light runs over the letters
        let shine = |at: i32| { let q = at - from + 40 - (u - 60) * 3; if u > 60 && q > -10 && q < 10 { mix(c, 0xffffff, 120) } else { c } };
        match style % 7 {
            0 => { let q = ((1.0 - ease(u as f32 / 46.0)) * (room as f32 + 20.0)) as i32; write(b, p, s, x + q, y, big, &|_, at| Some((0, 0, shine(at)))) }
            1 => { let n = u / 3; write(b, p, s, x, y, big, &|k, at| if k < n { Some((0, 0, shine(at))) } else { None }); let done = s.bytes().take(n as usize).map(|q| step(b, q, big)).sum::<i32>(); if (n as usize) < s.len() || u / 14 % 2 == 0 && u < long / 2 { p.fill(x + done, 0, 3, 7, c) } }
            2 => write(b, p, s, x, y, big, &|k, at| { let t = u as f32 - k as f32 * 2.0; if t < 0.0 { None } else { let q = t / 14.0; let h = if q < 1.0 { -9.0 * (1.0 - q * q) } else { -((q - 1.0) * 7.0).sin().abs() * 2.6 * (1.0 - (q - 1.0) * 0.7).max(0.0) }; Some((0, h as i32, shine(at))) } }),
            3 => { let l = wide(b, s, false); let x = from + (room - l) / 2; write(b, p, s, x, 1, false, &|_, at| { let f = (u as f32 * 0.14 - at as f32 * 0.09).sin(); let k = ease(u as f32 / 30.0); if at - from > (k * room as f32) as i32 { None } else { Some((0, (f * 1.45) as i32, c)) } }) }
            4 => { let q = 1.0 - ease(u as f32 / 40.0); let half = s.len() as i32 / 2; write(b, p, s, x, y, big, &|k, at| Some(((if k < half { -1.0 } else { 1.0 } * q * room as f32 * 0.6) as i32, 0, shine(at)))) }
            5 => write(b, p, s, x, y, big, &|k, _| if u < 8 { None } else { Some((0, 0, INKS[((k + 60 - u / 7) as usize) % 6])) }),
            _ => { let on = u > 40 || u / 6 % 2 == 0; let f = if on { c } else { mix(c, 0xffffff, 190) }; write(b, p, s, x, y, big, &|_, at| Some((0, 0, if u > 60 { shine(at) } else { f }))); for (a, e, w) in [(from + 2, x - 6, 1), (x + l + 5, to - 2, -1)] { let mut q = a; while q < e { let k = (q * w - u / 2).rem_euclid(12); if k < 4 { p.fill(q, 2, 1, 4, mix(c, 0xffffff, 60 + k as u32 * 45)) } q += 1 } } }
        }
    }
    fn team(&self, b: &Board, p: &mut Pen, z: usize, u: i32, n: i32) {
        // home on the left, the guests on the right; the name on their colour, then what they say
        let c = self.inks[z]; let name = TEAMS[self.teams[z] as usize & 7]; let l = SLOGANS[self.teams[z] as usize & 7]; let s = l[(n + self.seed).rem_euclid(l.len() as i32) as usize];
        let k = ease(u as f32 / 26.0) - ease((u - 105) as f32 / 26.0); let edge = ((p.to - p.from) as f32 * k) as i32;
        self.text(b, p, s, (u - 112).max(0), 0, c, 400);
        for y in 0..HIGH as i32 { for x in 0..edge + 6 { let at = if z == 0 { p.from + x } else { p.to - 1 - x }; let q = x + (y - 4) - edge; if q < 0 { p.dot(at, y, if q > -5 { mix(c, 0xffffff, 120) } else { c }) } else if u < 112 { p.dot(at, y, paper(at, y)) } } }
        let w = wide(b, name, true); let x = p.from + (p.to - p.from - w) / 2; let (a, e) = if z == 0 { (p.from, p.from + edge - 6) } else { (p.to - edge + 6, p.to) };
        write(b, p, name, x, 0, true, &|_, at| if at > a && at < e - 4 { Some((0, 0, 0xffffff)) } else { None });
    }
    fn repeat(&self, b: &Board, p: &mut Pen, s: &str, u: i32, c: u32, z: usize, n: i32) {
        let l = wide(b, s, true) + 12; let turn = u / 16 % 2 == 0; if turn { p.fill(p.from, 0, p.to - p.from, 8, c) }
        let go = if (z as i32 + n) & 1 == 0 { u } else { -u }; let mut x = p.from - l + go.rem_euclid(l); while x < p.to { write(b, p, s, x, 0, true, &|_, _| Some((0, 0, if turn { 0xffffff } else { c }))); x += l }
    }
    /// sparks of light
    fn burst(&self, p: &mut Pen, u: i32, c: u32) {
        for k in 0..12 { let t = u - k * 9; if !(0..30).contains(&t) { continue } let x = p.from + (luck(k * 77 + self.seed, 3) * (p.to - p.from) as f32) as i32; let q = [c, 0xffb030, 0x2c7cf0][k as usize % 3];
            for (a, e) in [(1.0, 0.0), (-1.0, 0.0), (0.7, 0.5), (-0.7, 0.5), (0.7, -0.5), (-0.7, -0.5), (0.0, 0.7), (0.0, -0.7)] { let f = t as f32 * 0.5; p.dot(x + (a * f) as i32, 4 + (e * f * 0.6) as i32, mix(q, 0xffffff, t as u32 * 8)) } }
    }
    /// how loud the hall is
    fn bars(&self, p: &mut Pen, u: i32, l: i32) {
        let m = (p.from + p.to) / 2; let mut x = 4;
        while m - l / 2 - 8 - x > p.from { let h = 1 + ((((u as f32 * 0.21 + x as f32 * 0.7).sin() * (u as f32 * 0.13 - x as f32 * 0.31).cos()).abs() * 7.4) as i32).min(7); for s in [-1, 1] { let at = m + s * (l / 2 + 6 + x) - if s < 0 { 2 } else { 0 }; for j in 0..h { p.fill(at, 7 - j, 3, 1, if j > 5 { 0xd0203a } else if j > 3 { 0xe8a010 } else { 0x20a058 }) } } x += 4 }
    }
    /// two sticks play a puck to and fro
    fn passing(&self, p: &mut Pen, u: i32, c: u32) {
        let (a, e) = (p.from + 22, p.to - 22); const T: i32 = 58; let k = u / T; let f = (u % T) as f32 / T as f32; let f = if k & 1 == 0 { f } else { 1.0 - f }; let x = a + 8 + ((e - a - 25) as f32 * f) as i32;
        for s in 1..9 { let q = if k & 1 == 0 { x - s * 6 } else { x + 9 + s * 6 }; if q > a + 8 && q < e - 8 { p.fill(q, 5, 4, 1, mix(c, 0xffffff, (s as u32 * 26).min(240))) } }
        p.puck(x, 3);
        for (at, w, hit) in [(a, 1, k & 1 == 0), (e, -1, k & 1 != 0)] { let sw = if hit && u % T < 10 { (10 - u % T) / 3 } else { 0 }; for j in 0..8 { let q = at - w * (7 - j) * 2 + w * sw * (7 - j) / 5; p.fill(q.min(q + w), j, 2, 1, if j == 0 { 0x141828 } else { 0xc88a40 }) } for i in 0..7 { p.fill(at + w * i, 6 + (i > 0) as i32, 1, 1 + (i == 0) as i32, 0x141828) } }
    }
    /// the bends and ends of the rink: too slanted for letters, but colours run round there
    fn sides(&self, d: &mut Dots, (a, e): (i32, i32), t: i32) {
        for y in 0..HIGH as i32 { for x in (0..a).chain(e..LONG as i32) {
            let from = if x < a { a - x } else { x - e }; let i = y as usize * LONG + x as usize;
            d[i] = match self.state {
                Now::Goal(s) => if (from - t).rem_euclid(24) < 12 { self.inks[s & 1] } else { paper(x, y) },
                _ => { let q = (from + y / 2 - t / 2).rem_euclid(150); let c = self.inks[(x > a) as usize]; if q < 10 { mix(c, 0xffffff, q as u32 * 22) } else { paper(x, y) } }
            } } }
    }
    /// onto the boards of a view
    pub fn paint(&self, k: usize, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32) {
        for &(x, y, d) in &self.map[k] { let (x, y) = (x as i32 - vx, y as i32 - vy); if x >= 0 && y >= 0 && x < w && y < h { out[(y * w + x) as usize] = self.dots[d as usize] } }
    }
}
