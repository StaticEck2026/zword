//! Letters, the score above the ice, the big screen, the band of lights under the roof.
use crate::art::chapter;
use crate::men::{tones, TV};
#[allow(unused_imports)] use crate::prelude::*;

pub struct Canvas<'a> { pub dots: &'a mut [u32], pub w: i32, pub h: i32 }
impl Canvas<'_> {
    #[inline] pub fn dot(&mut self, x: i32, y: i32, c: u32) { if x >= 0 && x < self.w && y >= 0 && y < self.h { self.dots[(y * self.w + x) as usize] = c } }
    #[inline] pub fn at(&self, x: i32, y: i32) -> u32 { if x >= 0 && x < self.w && y >= 0 && y < self.h { self.dots[(y * self.w + x) as usize] } else { 0 } }
    pub fn fill(&mut self, x: i32, y: i32, w: i32, h: i32, c: u32) { for j in y.max(0)..(y + h).min(self.h) { for i in x.max(0)..(x + w).min(self.w) { self.dots[(j * self.w + i) as usize] = c } } }
    /// a steel plate: light above and left, dark below and right
    pub fn plate(&mut self, x: i32, y: i32, w: i32, h: i32, f: [u32; 3]) {
        self.fill(x, y, w, h, f[0]);
        self.fill(x, y, w, 1, f[1]);
        self.fill(x, y, 1, h, f[1]);
        self.fill(x, y + h - 1, w, 1, f[2]);
        self.fill(x + w - 1, y, 1, h, f[2]);
    }
}
pub const TEAMS: [&str; 8] = ["NEW YORK", "CHICAGO", "LOS ANGELES", "MONTREAL", "TORONTO", "EDMONTON", "VANCOUVER", "MINNESOTA"];
/// numbers of light: seven strokes in 5 x 7 dots
const STROKES: [u8; 10] = [0b1110111, 0b0100100, 0b1011101, 0b1101101, 0b0101110, 0b1101011, 0b1111011, 0b0100101, 0b1111111, 0b1101111];
pub struct Board { letters: Vec<(u8, i32, Vec<u8>)> }
impl Board {
    pub fn load() -> Board {
        let mut r = chapter(5).unwrap();
        Board { letters: (0..r.u8()).map(|_| { let (c, w) = (r.u8() as u8, r.u8()); (c, w as i32, r.take(w * 5)) }).collect() }
    }
    pub fn letter(&self, c: u8) -> Option<&(u8, i32, Vec<u8>)> { self.letters.iter().find(|l| l.0 == c) }
    pub fn long(&self, s: &str) -> i32 { s.bytes().map(|c| self.letter(c).map_or(3, |l| l.1 + 1)).sum::<i32>() - 1 }
    pub fn text(&self, o: &mut Canvas, s: &str, mut x: i32, y: i32, c: u32) {
        for b in s.bytes() {
            let Some(l) = self.letter(b) else { x += 3; continue };
            for j in 0..5 { for i in 0..l.1 { if l.2[(j * l.1 + i) as usize] != 0 { o.dot(x + i, y + j, c) } } }
            x += l.1 + 1;
        }
    }
    /// text with a dark line round it
    pub fn cry(&self, o: &mut Canvas, s: &str, x: i32, y: i32, c: u32) {
        for (a, b) in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)] { self.text(o, s, x + a, y + b, 0x0c0e1a) }
        self.text(o, s, x, y, c)
    }
    pub fn number(&self, o: &mut Canvas, n: u8, x: i32, y: i32, on: u32, off: u32) {
        let s = STROKES[n as usize % 10];
        // top, upper left, upper right, middle, lower left, lower right, bottom
        let part = [(0, 1, 0, 3, 1), (1, 0, 1, 1, 2), (2, 4, 1, 1, 2), (3, 1, 3, 3, 1), (4, 0, 4, 1, 2), (5, 4, 4, 1, 2), (6, 1, 6, 3, 1)];
        let bit = [0, 1, 2, 3, 4, 5, 6];
        for (k, a, b, w, h) in part { o.fill(x + a, y + b, w, h, if s >> bit[k] & 1 != 0 { on } else { off }) }
    }
    /// The hanging board with names, score, time and period.
    pub fn score(&self, o: &mut Canvas, m: &Match) {
        let (w, x, y) = (190, (o.w - 190) / 2, 3);
        for k in [24, w - 25] { for j in 0..y { o.dot(x + k, j, if j % 2 == 0 { 0x8c96b0 } else { 0x3c4460 }) } }
        o.plate(x, y, w, 17, [0x262c48, 0xa8b4cc, 0x10121e]);
        o.fill(x + 2, y + 2, w - 4, 13, 0x0c0e1a);
        for side in 0..2 {
            let c = tones(TV[m.colours[side] as usize & 63]);
            let name = TEAMS[m.teams[side] as usize & 7];
            let n = self.long(name);
            let a = if side == 0 { x + 3 } else { x + w - 3 - 50 };
            o.fill(a, y + 3, 50, 11, c[1]);
            o.fill(a, y + 3, 50, 1, c[0]);
            o.fill(a, y + 13, 50, 1, c[0]);
            self.text(o, name, a + (50 - n) / 2, y + 6, 0xf4f6fa);
            let b = if side == 0 { x + 55 } else { x + w - 55 - 13 };
            let v = m.score[side];
            let lit = if m.scored == Some(side) && m.now / 6 % 2 == 0 { 0xffffff } else { 0xffb030 };
            if v > 9 { self.number(o, v / 10 % 10, b, y + 5, lit, 0x2c2010) } else { self.number(o, 0, b, y + 5, 0x1c1a1c, 0x1c1a1c) }
            self.number(o, v % 10, b + 7, y + 5, lit, 0x2c2010);
        }
        let a = x + 72;
        for (k, d) in [(0, m.time[0]), (7, m.time[1]), (17, m.time[2]), (24, m.time[3])] { if k == 0 && d == 0 { self.number(o, 0, a + k, y + 5, 0x1c1212, 0x1c1212) } else { self.number(o, d, a + k, y + 5, 0xff4038, 0x2c1210) } }
        o.fill(a + 13, y + 6, 1, 2, 0xff4038);
        o.fill(a + 13, y + 10, 1, 2, 0xff4038);
        for k in 0..3 { o.fill(a + 34, y + 4 + k * 4, 8, 2, if k < m.period as i32 { 0x40e060 } else { 0x142818 }) }
    }
    /// Letters of light running along under the roof; `x`: place of the view in the rink
    pub fn band(&self, o: &mut Canvas, s: &str, vx: i32, vy: i32, now: i32, c: u32) {
        if vy > 7 { return }
        let n = self.long(s) + 24;
        for y in 1..8 { for x in 0..o.w { if (vx + x + y) % 2 == 0 { o.dot(x, y - vy, 0x16182a) } } }
        let from = -(now / 2 % n) - vx % n;
        let mut x = from - n;
        while x < o.w { self.text(o, s, x, 2 - vy, c); x += n }
    }
}
/// what the board shows
#[derive(Clone, Copy, Default)]
pub struct Match { pub teams: [u8; 2], pub colours: [u8; 2], pub score: [u8; 2], pub time: [u8; 4], pub period: u8, pub scored: Option<usize>, pub now: i32 }
