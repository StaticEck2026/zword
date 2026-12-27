//! The row of figures at the top as things of the castle: signs that hang on ropes and chains, a shield with Mickey's face, stars of power,
//! the stones of the rainbow, the score on a red banner, an hourglass. In every world they are made of something else: wood with ivy, toy bricks,
//! chocolate with icing, the leather of old books, steel and brass, gold and purple.
use crate::wide::{rgb, Small, NONE, WIDE};
use alloc::{vec, vec::Vec};
use libm::{sinf, sqrtf};

const HIGH: i32 = 30;
const DARK: u8 = rgb(0x550000);
const WOOD: u8 = rgb(0xAA5500);
const PALE: u8 = rgb(0xFFAA55);
const CREAM: u8 = rgb(0xFFFFAA);
const GOLD: u8 = rgb(0xFFAA00);
const SHINE: u8 = rgb(0xFFFF55);
const WHITE: u8 = rgb(0xFFFFFF);

const BLUE: [u8; 3] = [rgb(0x55AAFF), rgb(0x0055AA), rgb(0x0000AA)];

fn hash(a: i32, b: i32, c: i32) -> f32 {
    let mut h = (a.wrapping_mul(0x9E37_79B1u32 as i32) ^ b.wrapping_mul(0x85EB_CA77u32 as i32) ^ c.wrapping_mul(0xC2B2_AE3Du32 as i32)) as u32;
    h ^= h >> 15; h = h.wrapping_mul(0x2C1B_3C6D); h ^= h >> 12; h = h.wrapping_mul(0x297A_2D39); h ^= h >> 15;
    (h & 0xffff) as f32 / 65536.0
}
/// soft chance along a line
fn along(x: f32, row: i32, seed: i32) -> f32 {
    let i = libm::floorf(x) as i32; let f = x - i as f32; let f = f * f * (3.0 - 2.0 * f);
    hash(i, row, seed) * (1.0 - f) + hash(i + 1, row, seed) * f
}

/// Where everything stands in the row.
#[derive(Clone, Copy, PartialEq, Default)]
pub struct Places { pub world: usize, pub lives: i32, pub stars: i32, pub most: i32, pub gems: i32, pub many: i32, pub score: i32 }
pub const STEP: i32 = 12;
pub const CLOCK: i32 = 271;
impl Places {
    pub fn new(world: usize, two: bool, most: i32, many: i32) -> Places {
        let stars = if two { 58 } else { 50 };
        let gems = if most == 0 { stars } else { stars + 14 + STEP * most.max(3) };
        // the score hangs in the middle of what is left
        let end = gems + 9 + 11 * many;
        Places { world, lives: stars - 2, stars, most, gems, many, score: if most == 0 { 256 } else { end + (CLOCK - 5 - end - 56) / 2 } }
    }
}
/// what the signs are made of in this world: 0 wood, 1 toy bricks, 2 chocolate, 3 leather of old books, 4 steel and brass, 6 gilded and purple as in the castle (5 is stone: the touch controls)
fn stuff(world: usize) -> i32 { match world { 0 | 6 => 0, 1 | 7 => 1, 2 | 8 => 2, 3 => 3, 4 => 4, _ => 6 } }

pub struct Plates { places: Places, dots: Vec<u8> }
impl Plates {
    pub fn new() -> Plates { Plates { places: Places::default(), dots: Vec::new() } }
    pub fn draw(&mut self, picture: &mut [u8], places: Places) {
        if self.places != places || self.dots.is_empty() { self.dots = paint(places); self.places = places }
        for (d, s) in picture.iter_mut().zip(&self.dots) { if *s != NONE { *d = *s } }
    }
}

struct Board { w: i32, h: i32, stuff: i32, dots: Vec<u8> }
impl Board {
    fn new(w: i32, h: i32) -> Board { Board { w, h, stuff: 5, dots: vec![NONE; (w * h) as usize] } }
    fn dot(&mut self, x: i32, y: i32, c: u8) { if (0..self.w).contains(&x) && (0..self.h).contains(&y) { self.dots[(y * self.w + x) as usize] = c } }
    /// a small picture of letters
    fn stamp(&mut self, x: i32, y: i32, rows: &[&str], colours: &[(char, u8)]) {
        for (j, r) in rows.iter().enumerate() { for (i, l) in r.chars().enumerate() { if let Some(c) = colours.iter().find(|c| c.0 == l) { self.dot(x + i as i32, y + j as i32, c.1) } } }
    }
    fn rope(&mut self, x: i32, y: i32) {
        for j in 0..y {
            let k = (j + x) % 3;
            let (l, r) = match self.stuff {
                1 => (if (j + x) % 4 < 2 { rgb(0xFF0000) } else { SHINE }, if (j + x) % 4 < 2 { rgb(0xAA0000) } else { GOLD }),
                2 => (if (j + x) % 4 < 2 { rgb(0xFF0000) } else { WHITE }, if (j + x + 1) % 4 < 2 { rgb(0xAA0000) } else { rgb(0xAAAAFF) }),
                4..=6 => (if j % 3 == 2 { rgb(0x000000) } else { WHITE }, if j % 3 == 2 { rgb(0x555555) } else { rgb(0x5555AA) }),
                _ => (if k == 0 { WOOD } else { CREAM }, if k == 1 { DARK } else { PALE }),
            };
            self.dot(x, j, l); self.dot(x + 1, j, r)
        }
    }
    fn plank(&mut self, x: i32, w: i32, y: i32, h: i32) {
        match self.stuff { 0 => self.wood(x, w, y, h), 1 => self.brick(x, w, y, h), 2 => self.chocolate(x, w, y, h), 3 => self.leather(x, w, y, h), 4 | 6 => self.steel(x, w, y, h), _ => self.stone(x, w, y, h) }
    }
    /// is this dot a part of a plate with round corners? 0 no, 1 its edge, 2 the light next to it, 3 the shade next to it, 4 the inside
    fn plate(i: i32, j: i32, w: i32, h: i32, round: i32) -> i32 {
        let (a, b) = (i.min(w - 1 - i), j.min(h - 1 - j));
        if a + b < round { return 0 }
        if a == 0 || b == 0 || a + b == round { return 1 }
        if a == 1 || b == 1 || a + b == round + 1 { return if i + j * 2 < w.min(h * 2) / 2 || j == 1 || i == 1 { 2 } else { 3 } }
        4
    }
    /// a painted brick out of the box of toys
    fn brick(&mut self, x: i32, w: i32, y: i32, h: i32) {
        let c = [[0x000055, 0x0000AA, 0x5555FF, 0xAAAAFF], [0x550000, 0xAA0000, 0xFF5555, 0xFFAAAA], [0x005500, 0x00AA00, 0x55AA55, 0xAAFFAA], [0x550055, 0x5500AA, 0xAA55FF, 0xFFAAFF]][(x / 37 % 4) as usize].map(rgb);
        for j in 0..h { for i in 0..w {
            let d = match Self::plate(i, j, w, h, 3) {
                0 => continue, 1 => c[0], 2 => WHITE, 3 => c[1],
                _ => if j == 2 || i == 2 { c[3] } else if hash(i / 3, j, x) < 0.05 { c[3] } else if j > h - 6 && (i + j) & 1 == 0 || hash(i / 2, j, x + 1) < 0.04 { c[1] } else { c[2] },
            };
            self.dot(x + i, y + j, d);
        } }
        // the paint has come off at a corner
        for (i, j) in [(2, h - 2), (3, h - 2), (2, h - 3), (w - 3, 1), (w - 4, 1), (w - 3, 2)] { self.dot(x + i, y + j, PALE) }
    }
    fn chocolate(&mut self, x: i32, w: i32, y: i32, h: i32) {
        let n = (w / 9).max(1);
        for j in 0..h { for i in 0..w {
            let e = Self::plate(i, j, w, h, 2);
            let (u, v) = (i * n % w / n, j % 9);
            let d = match e {
                0 => continue, 1 => DARK,
                _ => if u == 0 || v == 0 { rgb(0x000000) } else if u == 1 || v == 1 { if (u + v) % 5 == 1 { PALE } else { rgb(0xAA5555) } } else if u >= w / n - 1 || v == 8 { DARK } else if u > 2 && v > 2 && v < 7 && u < w / n - 2 { if v == 3 { WOOD } else if (i + j) & 1 == 0 { WOOD } else { rgb(0xAA5500) } } else { rgb(0x550000) },
            };
            self.dot(x + i, y + j, d);
        } }
    }
    /// the back of an old book: leather with lines of gold
    fn leather(&mut self, x: i32, w: i32, y: i32, h: i32) {
        let c = [[0x550000, 0xAA0000, 0xFF5555], [0x000055, 0x0000AA, 0x5555AA], [0x005500, 0x005555, 0x55AA55], [0x550055, 0x5500AA, 0xAA55AA]][(x / 37 % 4) as usize].map(rgb);
        for j in 0..h { for i in 0..w {
            let (a, b) = (i.min(w - 1 - i), j.min(h - 1 - j));
            let d = match Self::plate(i, j, w, h, 1) {
                0 => continue, 1 => rgb(0x000000), 2 => c[2],
                _ => if a == 3 && b >= 3 || b == 3 && a >= 3 { if (i + j) % 7 < 2 { SHINE } else if (i + j) % 7 < 5 { GOLD } else { WOOD } } else if a == 4 && b == 4 { SHINE }
                    else if hash(i, j, x) < 0.16 { c[0] } else if hash(i, j, x) > 0.95 { c[2] } else if j > h - 4 { c[0] } else { c[1] },
            };
            self.dot(x + i, y + j, d);
        } }
    }
    fn steel(&mut self, x: i32, w: i32, y: i32, h: i32) {
        let c = if self.stuff == 6 { [0x000055, 0x5500AA, 0xAA00AA, 0xFF55FF] } else { [0x000055, 0x005555, 0x0055AA, 0x55AAFF] }.map(rgb);
        for j in 0..h { for i in 0..w {
            let (a, b) = (i.min(w - 1 - i), j.min(h - 1 - j));
            let d = match Self::plate(i, j, w, h, 2) {
                0 => continue, 1 => DARK,
                _ => if a < 3 || b < 3 { if j < 2 || i < 2 { WHITE } else if b == 2 || a == 2 { WOOD } else if j < h / 2 { SHINE } else { GOLD } } else { // brushed
                    let g = along(i as f32 / 6.0, j, x); if j == 3 || i == 3 { c[0] } else if g > 0.8 { c[3] } else if g < 0.25 { c[1] } else { c[2] } },
            };
            self.dot(x + i, y + j, d);
        } }
        for (i, j) in [(3, 3), (w - 5, 3), (3, h - 5), (w - 5, h - 5)] { self.stamp(x + i, y + j, &["wy", "yo"], &[('w', WHITE), ('y', SHINE), ('o', WOOD)]) }
    }
    /// hewn stones, no edge is straight
    fn stone(&mut self, x: i32, w: i32, y: i32, h: i32) {
        let c = [0x000055, 0x005555, 0x55AAAA, 0xAAFFFF].map(rgb); let seed = x * 3 + w + y;
        for i in 0..w {
            let (top, low) = ((along(i as f32 / 4.0, 0, seed) * 2.0) as i32, (along(i as f32 / 5.0, 1, seed) * 2.0) as i32);
            for j in top..h - low {
                let (l, r) = ((along(j as f32 / 2.6, 2, seed) * 2.4) as i32, (along(j as f32 / 2.6, 3, seed) * 2.4) as i32);
                if i < l || i >= w - r { continue }
                let row = j / 9; let long = 15; let u = (i + row * 8 + (hash(row, 6, seed) * 6.0) as i32) % long; let v = j % 9;
                let stone = hash((i + row * 8 + (hash(row, 6, seed) * 6.0) as i32) / long, row, seed + 4);
                let g = along(i as f32 / 2.4, j, seed + 7) + (stone - 0.5) * 0.5;
                let d = if j == top { if hash(i, 3, seed) < 0.15 { c[2] } else { c[3] } } else if i == l || i == w - r - 1 || j == h - low - 1 { c[0] }
                    else if v == 0 || u == 0 { c[0] } else if v == 1 || u == 1 { if g > 0.3 { c[3] } else { c[2] } } else if v == 8 || u == long - 1 { c[1] }
                    else if g < 0.22 { c[1] } else if g > 0.95 { c[3] } else if g < 0.42 && (i + j) & 1 == 0 { c[1] } else { c[2] };
                self.dot(x + i, y + j, d);
            }
        }
    }
    /// a plank, sawn by hand: no edge is straight
    fn wood(&mut self, x: i32, w: i32, y: i32, h: i32) {
        let seed = x + w * 7 + (y - 3) * 31;
        for i in 0..w {
            let top = (along(i as f32 / 5.0, 0, seed) * 2.0) as i32;
            let low = (along(i as f32 / 6.0, 1, seed) * 2.0) as i32;
            for j in top..h - low {
                let left = (along(j as f32 / 2.6, 2, seed) * 2.6) as i32;
                let right = (along(j as f32 / 2.6, 3, seed) * 2.6) as i32;
                if i < left || i >= w - right { continue }
                let edge = i == left || i == w - right - 1;
                // the grain runs along the wood and bends around a knot
                let (kx, ky) = (w as f32 * 0.82, 4.0);
                let near = sqrtf((i as f32 - kx) * (i as f32 - kx) * 0.3 + (j as f32 - ky) * (j as f32 - ky));
                let bend = if near < 4.0 { ((4.0 - near) * 0.9) as i32 } else { 0 };
                let g = along(i as f32 / 11.0 + j as f32 * 0.37, (j + bend) * 3, seed + 5);
                let c = if j == top { if hash(i, 3, seed) < 0.12 { WOOD } else { PALE } }
                    else if j >= h - low - 1 || edge { DARK }
                    else if j == h - low - 2 { if (i + j) & 1 == 0 { DARK } else { WOOD } }
                    else if g < 0.2 { if hash(i, j, seed) < 0.75 { DARK } else { WOOD } }
                    else if g > 0.74 { PALE }
                    else { WOOD };
                self.dot(x + i, y + j, c);
            }
        }
    }
    fn nail(&mut self, x: i32, y: i32) {
        if matches!(self.stuff, 1 | 4 | 6) { return }
        if self.stuff != 0 { return self.stamp(x, y, &["wy", "yo"], &[('w', WHITE), ('y', SHINE), ('o', WOOD)]) }
        self.dot(x, y, WHITE); self.dot(x + 1, y, rgb(0xAAAAAA)); self.dot(x, y + 1, rgb(0xAAAAAA)); self.dot(x + 1, y + 1, rgb(0x555555)) }
    fn parchment(&mut self, x: i32, w: i32, y: i32, h: i32) {
        for i in 0..w {
            let top = (along(i as f32 / 3.0, 4, x) * 1.8) as i32; let low = (along(i as f32 / 3.0, 5, x) * 1.8) as i32;
            for j in top..h - low {
                let (l, r) = ((along(j as f32 / 2.0, 6, x) * 1.9) as i32, (along(j as f32 / 2.0, 7, x) * 1.9) as i32);
                if i < l || i >= w - r { continue }
                let c = if i == w - r - 1 || j == h - low - 1 { WOOD } else if i == l || i >= w - r - 3 && (i + j) & 1 == 0 || j == h - low - 2 && (i + j) & 1 == 0 || hash(i, j, x) < 0.04 { PALE } else { CREAM };
                self.dot(x + i, y + j, c);
            }
        }
    }
    fn banner(&mut self, x: i32, w: i32) {
        // the cloth hangs in folds from a golden rod and ends in a fringe
        for i in 0..w {
            let f = sinf(i as f32 * 0.36 + 0.8) + 0.45 * sinf(i as f32 * 0.83);
            let sag = if sinf(i as f32 * 0.36 + 0.2) > 0.2 { 1 } else { 0 };
            for j in 4..19 + sag {
                let d = f + (hash(i, j, 5) - 0.5) * 0.5 - if j < 6 { 0.9 } else { 0.0 } - (j - 11) as f32 * 0.03;
                let c = if i == 0 || i == w - 1 { DARK } else if d > if (7..17).contains(&j) { 1.5 } else { 0.7 } { rgb(0xFF0000) } else if d > if (7..17).contains(&j) { -1.35 } else { -0.8 } { rgb(0xAA0000) } else { DARK };
                self.dot(x + i, j, c);
            }
            let y = 19 + sag;
            self.dot(x + i, y - 1, if i % 4 == 0 { SHINE } else { GOLD });
            if i % 3 != 2 { self.dot(x + i, y, if i % 3 == 0 { GOLD } else { WOOD }) }
            if i % 3 == 0 { self.dot(x + i, y + 1, WOOD) }
        }
        for i in -2..w + 2 { self.dot(x + i, 2, if (i + 2) % 13 < 4 { WHITE } else { SHINE }); self.dot(x + i, 3, GOLD); self.dot(x + i, 4, WOOD) }
        for e in [x - 4, x + w + 1] { self.stamp(e, 1, &[".oo.", "owyo", "oyyo", "dood", ".dd."], &[('o', GOLD), ('w', WHITE), ('y', SHINE), ('d', WOOD)]) }
    }
    /// field: its colour from the light side to the dark one
    fn shield(&mut self, cx: f32, cy: f32, r: f32, field: [u8; 3]) {
        for y in 0..self.h { for x in 0..self.w.min((cx + r) as i32 + 2) {
            let (dx, dy) = (x as f32 - cx, y as f32 - cy);
            let d = sqrtf(dx * dx + dy * dy);
            if d > r { continue }
            let light = -(dx + dy * 1.3) / (d + 0.01) * 0.62 + (hash(x, y, 9) - 0.5) * 0.35;
            let c = if d > r - 0.9 { if light > 0.55 { GOLD } else { DARK } }
                else if d > r - 2.8 { if light > 0.75 { WHITE } else if light > 0.2 { SHINE } else if light > -0.4 { GOLD } else { WOOD } }
                else if d > r - 3.6 { DARK }
                else { let s = -dx * 0.5 + dy + (hash(x, y, 2) - 0.5) * 3.0; if s > r * 0.302 { field[0] } else if s > r * -0.302 { field[1] } else { field[2] } };
            self.dot(x, y, c);
        } }
        // rivets on the rim
        for k in 0..8 { let a = 0.39 + k as f32 * 0.785; let (x, y) = ((cx + libm::cosf(a) * (r - 1.8) + 0.5) as i32, (cy + sinf(a) * (r - 1.8) + 0.5) as i32); self.dot(x, y, CREAM); self.dot(x + 1, y + 1, DARK) }
    }
    /// a box lined with velvet
    fn velvet(&mut self, x: i32, w: i32, y: i32, h: i32) {
        for j in 0..h { for i in 0..w {
            if (i == 0 || i == w - 1) && (j == 0 || j == h - 1) { continue }
            let c = if j == 0 || i == 0 { rgb(0x000000) } else if j == h - 1 || i == w - 1 { SHINE } else if j < 3 { rgb(0x000000) } else if j == 3 && (i & 1) == 0 { rgb(0x000000) } else if j > h - 5 && (i + j) & 1 == 0 { rgb(0x0000AA) } else { rgb(0x000055) };
            self.dot(x + i, y + j, c);
        } }
    }
}

fn paint(p: Places) -> Vec<u8> {
    let mut b = Board::new(WIDE as i32, HIGH);
    b.stuff = stuff(p.world);
    let shown = p.most.max(3);
    // the signs: hero, power, gems, time; each is (left, width)
    let signs = [(12, p.lives - 12), (p.gems, 5 + 11 * p.many), (p.stars, 11 + STEP * shown), (CLOCK, 46)];
    let signs = if p.most == 0 { &signs[..2] } else { &signs[..] };
    for (k, &(x, w)) in signs.iter().enumerate() {
        for r in if k == 0 { [x + w - 8, -9] } else { [x + 4, x + w - 6] } { b.rope(r, 5) }
        b.plank(x, w, 3, 18);
        for r in if k == 0 { [x + w - 8, -9] } else { [x + 4, x + w - 6] } { b.nail(r, 4) }
    }
    if p.most > 0 { b.velvet(p.stars + 3, 5 + STEP * shown, 5, 14) }
    b.velvet(p.gems + 2, 1 + 11 * p.many, 5, 14);
    b.banner(p.score, 56);
    let hung: Vec<(i32, i32)> = signs.iter().skip(1).copied().chain([(26, p.lives - 26)]).collect();
    for (k, &(x, w)) in hung.iter().enumerate() { dress(&mut b, p.world, x, w, k as i32) }
    b.shield(12.5, 11.5, 11.9, [rgb(0xFFFFFF), rgb(0xAAFFFF), rgb(0x55AAFF)]);
    b.dots
}

/// what the world has left on a sign
fn dress(b: &mut Board, world: usize, x: i32, w: i32, n: i32) {
    let end = |i: i32| if i & 1 == 0 { x } else { x + w - 1 };
    match stuff(world) {
        1 => { // a paper star or a flag at one end
            let c = [(0xFF0000, 0xFF5555), (0xFFAA00, 0xFFFF55), (0x00AA00, 0xAAFF55), (0x0055FF, 0x55FFFF)][(n & 3) as usize];
            b.stamp(end(n) - 4, 0, &["....d....", "...dld...", "ddddlcddd", "dllllcccd", ".dlllccd.", ".dlcccd..", ".dlcdccd.", ".dcd.dcd.", ".dd...dd."], &[('d', DARK), ('l', rgb(c.1)), ('c', rgb(c.0))]);
        }
        2 => { // icing runs down from the top, coloured sugar on it
            let c = [(0xFF55AA, 0xFFAAFF, 0xAA0055), (0xFFFFFF, 0xFFFFFF, 0xFFAA55), (0x55FFAA, 0xAAFFFF, 0x00AA55)][(n % 3) as usize];
            for i in 0..w {
                let t = 3.4 + along(i as f32 / 3.2, 1, x) * 5.4 - if i < 2 || i > w - 3 { 1.8 } else { 0.0 };
                let t = if (3..w - 3).contains(&i) && b.stuff == 2 { t.min(4.4) } else { t } as i32;
                for j in 0..t { b.dot(x + i, 2 + j, rgb(if j == t - 1 { c.2 } else if j == 0 || j == 1 && (i / 2) % 3 != 0 { c.1 } else { c.0 })) }
                if i % 4 == 1 { b.dot(x + i, 2 + (hash(i, 5, x) * 2.6) as i32, rgb([0xFF0000, 0x5555FF, 0xFFFF55, 0xAA55FF][(hash(i, 6, x) * 4.0) as usize & 3])) }
                // drops below
                let k = hash(i / 5, 2, x);
                if k > 0.6 && i / 5 * 5 + 4 < w { let long = (k * 6.0) as i32; let m = i % 5; for j in 0..match m { 1 | 3 => long - 2, 2 => long, _ => 0 } { b.dot(x + i, 20 + j, rgb(if m == 1 { c.1 } else if m == 3 || j == long - 1 { c.2 } else { c.0 })) } }
            }
            if n == 1 || n == 3 { b.stamp(x + w - 6, 0, &["...gg..", "..g....", ".rrr...", "rwrrd..", "rrrrd..", "rrrdd..", ".ddd..."], &[('g', rgb(0x00AA00)), ('r', rgb(0xFF0000)), ('w', WHITE), ('d', rgb(0xAA0000))]) }
        }
        3 => { // a ribbon to find the page, a golden corner
            let q = x + if n & 1 == 0 { 7 } else { w - 10 };
            for j in 0..8 { for i in 0..3 { if j > 5 && i == 1 || j == 7 && i != 1 && j > 7 { continue } b.dot(q + i, 20 + j, if i == 0 { rgb(0xFF5555) } else if (i + j) % 4 == 0 { DARK } else { rgb(0xAA0000) }) } }
            for (qx, turned) in [(x, false), (x + w - 5, true)] { for (j, r) in ["yyyyo", "ywyo.", "yyo..", "yo...", "o...."].iter().enumerate() { for (i, l) in r.chars().enumerate() { let c = match l { 'y' => SHINE, 'w' => WHITE, 'o' => WOOD, _ => continue }; b.dot(if turned { qx + 4 - i as i32 } else { qx + i as i32 }, 3 + j as i32, c); b.dot(if turned { qx + 4 - i as i32 } else { qx + i as i32 }, 20 - j as i32, if c == WOOD { DARK } else { GOLD }) } } }
        }
        4 => { // a cog sits on the edge
            b.stamp(end(n) - 5, if n & 1 == 0 { 13 } else { 0 }, &["...yy.yy...", "..yyyyyyo..", ".yyyyyyyyo.", "yyyyoooyyyo", "yyyo...yyyo", ".yyo...yyo.", "yyyo...yyyo", "yyyyyyyyyoo", ".oyyyyyyoo.", "..oyyyyoo..", "...oo.oo..."], &[('y', GOLD), ('o', WOOD)]);
            b.stamp(end(n) - 3, if n & 1 == 0 { 15 } else { 2 }, &["ss.s", "s..."], &[('s', SHINE)]);
        }
        6 => { // a crown on top, a tassel at one end
            if w > 30 { b.stamp(x + w / 2 - 5, 0, &["y....y....y", "yy..yyy..yy", "yry.yby.yry", "wyyyyyyyyyo", ".oyyyyyyoo."], &[('y', SHINE), ('w', WHITE), ('o', WOOD), ('r', rgb(0xFF0000)), ('b', rgb(0x00AAFF))]); }
            let q = end(n) - if n & 1 == 0 { 1 } else { 2 };
            b.stamp(q, 5, &[".r.", ".R.", ".r.", ".R.", ".r.", ".R.", ".r.", ".R.", ".r.", "yyo", "yoo", "rrR", "rRR", "rrR", "rRd", "rrR", "rRd", "r.R"], &[('r', rgb(0xFF0000)), ('R', rgb(0xAA0000)), ('d', DARK), ('y', SHINE), ('o', GOLD)]);
        }
        k => { // ivy and moss
            let (moss, leaves) = (0.34, 4);
            for i in 0..w { if along(i as f32 / 3.0, 9, x) < moss { b.dot(x + i, 3, rgb(0x55AA00)); b.dot(x + i, 4, if i & 1 == 0 { rgb(0x005500) } else { rgb(0x55AA00) }); if hash(i, 4, x) < 0.4 { b.dot(x + i, 2, rgb(0xAAFF00)) } } }
            let leaf = |b: &mut Board, q: i32, y: i32, k: i32| {
                let shape: [&str; 4] = if k & 1 == 0 { [".gg.", "glgg", "gggd", ".gd."] } else { ["gg..", "glgg", ".ggd", "..d."] };
                let c = if k % 3 == 0 { (rgb(0x00AA00), rgb(0xAAFF55), rgb(0x005500)) } else { (rgb(0x55AA00), rgb(0xAAFF00), rgb(0x005500)) };
                b.stamp(q, y, &shape, &[('g', c.0), ('l', c.1), ('d', c.2)]);
            };
            // a branch hangs down at one end, the rest creeps along the top
            let q = end(n);
            for j in 0..15 + n % 3 * 2 { b.dot(q + if j % 5 < 2 { 0 } else { -1 }, 3 + j, rgb(0x005500)); if j % 4 == 1 { leaf(b, q + if j & 4 == 0 { -4 } else { 0 }, 2 + j, j + n) } }
            for s in 0..w / (2 * leaves) { let i = (hash(s, 11, x) * 5.0) as i32 + s * leaves * 2; if n & 1 == 0 || i < w - 8 { leaf(b, x + i, 1 + (hash(s, 12, x) * 2.4) as i32, s + n) } }
            if k == 0 { b.stamp(x + w / 2 + n * 3 % 9 - 4, 1, &[".w.", "wyw", ".w."], &[('w', WHITE), ('y', GOLD)]) }
        }
    }
}

/// Something to write on: parchment, `how` 0 a strip with rolled ends, 1 in a carved and gilded frame.
pub fn notice(w: i32, h: i32, how: i32) -> Small {
    let mut b = Board::new(w, h);
    let edge = if how == 1 { 7 } else { 0 };
    for j in 0..h { for i in 0..w {
        let (a, c) = (i.min(w - 1 - i), j.min(h - 1 - j));
        if how == 1 && a.min(c) < 7 {
            let q = a.min(c);
            let lit = j == q && j < h / 2 || i == q && i < w / 2;
            let along_ = if j == q || j == h - 1 - q { i } else { j };
            b.dot(i, j, match q {
                0 => DARK, 1 => if lit { WHITE } else { SHINE }, 2 => if lit { SHINE } else { GOLD },
                // a row of carved leaves
                3 | 4 => match (along_ + q * 2) % 8 { 0 | 1 => DARK, 2 => GOLD, 3 => SHINE, 4 => if lit { WHITE } else { SHINE }, 5 => GOLD, _ => WOOD },
                5 => if lit { WOOD } else { SHINE }, _ => DARK });
            continue;
        }
        let (top, low) = if how == 0 { ((along(i as f32 / 5.0, 4, w) * 2.6) as i32, (along(i as f32 / 5.0, 5, w) * 2.6) as i32) } else { (0, 0) };
        let (l, r) = if how == 0 { ((along(j as f32 / 3.0, 6, h) * 2.9) as i32, (along(j as f32 / 3.0, 7, h) * 2.9) as i32) } else { (0, 0) };
        if j < top || j >= h - low || i < l || i >= w - r { continue }
        let near = (i - l - edge).min(w - r - 1 - edge - i).min(j - top - edge).min(h - low - 1 - edge - j);
        let spot = along(i as f32 / 9.0, j / 4, w) * 0.6 + along(i as f32 / 3.0, j / 2 + 90, w) * 0.4;
        let d = near as f32 + spot * 6.0 + if (i + j) & 1 == 0 { 1.6 } else { 0.0 };
        b.dot(i, j, if how == 0 && near == 0 { WOOD } else if how == 1 && near < 2 && (j - edge < 2 || i - edge < 2) { WOOD } else if d < 5.0 { PALE } else if hash(i, j, w) < 0.02 { PALE } else if spot > 0.80 && (i + j) & 1 == 0 { WHITE } else { CREAM });
    } }
    if how == 1 { // corners with a red stone
        for (x, y) in [(0, 0), (w - 9, 0), (0, h - 9), (w - 9, h - 9)] { b.stamp(x, y, &["ddddddddd", "dwyyyyygd", "dyrrrrrgd", "dyrwrrRgd", "dyrrrrRgd", "dyrrrRRgd", "dyrRRRRgd", "dgggggggd", "ddddddddd"], &[('d', DARK), ('w', WHITE), ('y', SHINE), ('g', GOLD), ('r', rgb(0xFF0000)), ('R', rgb(0xAA0000))]) }
    }
    Small { w, h, dots: b.dots }
}

/// a star of power: whole, whole and shining, or gone
pub fn star(whole: bool, big: bool) -> Small {
    let rows: [&str; 11] = if big { [".....d.....", "....dwd....", "...dwwrd...", "ddddwrrdddd", "dwwwwrrrrRd", ".dwrrrrrRd.", "..drrrrRd..", ".dwrrrrrRd.", ".drrRdRrRd.", "drRdd.ddRRd", "ddd.....ddd"] }
        else { ["...........", ".....d.....", "....dwd....", "....drd....", ".ddddrdddd.", ".dwwrrrrRd.", "..dwrrrRd..", "...drrRd...", "..drrRrRd..", "..drd.dRd..", "..dd...dd.."] };
    let c = |l: char| match (l, whole) { ('.', _) => NONE, ('d', true) => DARK, ('d', _) => rgb(0x5555AA), ('w', true) => WHITE, ('r', true) => rgb(0xFF0000), ('R', true) => rgb(0xAA0000), _ => rgb(0x000055) };
    Small { w: 11, h: 11, dots: rows.iter().flat_map(|r| r.chars().map(c)).collect() }
}
/// a stone of the rainbow, or its empty place
pub fn gem(n: usize, found: bool, shine: i32) -> Small {
    let rows = ["..ddddd..", ".dllmmrd.", "dlwwmmrrd", "dlwmmmrrd", "dmmmmmrkd", "dmmmmrrkd", "drrrrrkkd", ".drrkkkd.", "..ddddd.."];
    let c = [[0xFFAAAA, 0xFF5555, 0xFF0000, 0xAA0000], [0xFFFFAA, 0xFFAA55, 0xFF5500, 0xAA5500], [0xFFFFFF, 0xFFFFAA, 0xFFFF00, 0xFFAA00], [0xFFFFAA, 0xAAFF55, 0x55FF00, 0x00AA00], [0xFFAAFF, 0xAA55FF, 0x5500FF, 0x5500AA]][n % 5].map(rgb);
    let dots = rows.iter().enumerate().flat_map(|(j, r)| r.chars().enumerate().map(move |(i, l)| match (l, found) {
        ('.', _) => NONE, ('d', true) => rgb(0x000000), ('d', _) => rgb(0x5555AA), (_, false) => if (i + j) & 1 == 0 { rgb(0x000055) } else { rgb(0x000000) },
        (_, _) if (i + j) as i32 == shine => WHITE, ('w', _) => WHITE, ('l', _) => c[0], ('m', _) => c[1], ('r', _) => c[2], _ => c[3] })).collect();
    Small { w: 9, h: 9, dots }
}
/// a figure of the score, 7 dots wide and 9 high
pub fn figure(n: usize) -> [&'static str; 9] {
    [[".xxxx.", "xx..xx", "xx..xx", "xx..xx", "xx..xx", "xx..xx", "xx..xx", "xx..xx", ".xxxx."], ["..xx..", ".xxx..", "xxxx..", "..xx..", "..xx..", "..xx..", "..xx..", "..xx..", "xxxxxx"],
     [".xxxx.", "xx..xx", "....xx", "....xx", "...xx.", "..xx..", ".xx...", "xx....", "xxxxxx"], [".xxxx.", "xx..xx", "....xx", "....xx", "..xxx.", "....xx", "....xx", "xx..xx", ".xxxx."],
     ["...xx.", "..xxx.", ".x.xx.", "xx.xx.", "xx.xx.", "xxxxxx", "...xx.", "...xx.", "...xx."], ["xxxxxx", "xx....", "xx....", "xxxxx.", "....xx", "....xx", "....xx", "xx..xx", ".xxxx."],
     ["..xxx.", ".xx...", "xx....", "xxxxx.", "xx..xx", "xx..xx", "xx..xx", "xx..xx", ".xxxx."], ["xxxxxx", "....xx", "....xx", "...xx.", "...xx.", "..xx..", "..xx..", ".xx...", ".xx..."],
     [".xxxx.", "xx..xx", "xx..xx", "xx..xx", ".xxxx.", "xx..xx", "xx..xx", "xx..xx", ".xxxx."], [".xxxx.", "xx..xx", "xx..xx", "xx..xx", "xx..xx", ".xxxxx", "....xx", "...xx.", ".xxx.."]][n.min(9)]
}
/// an hourglass; the sand sinks with the time that is left
pub fn hourglass(left: u32, time: i32) -> Small {
    let rows = ["dyyyyyyyd", "doooooood", ".dg...wd.", ".dg...wd.", ".dg...wd.", "..dg.wd..", "...dsd...", "..dg.wd..", ".dg...wd.", ".dg...wd.", ".dg...wd.", "dyyyyyyyd", "doooooood"];
    let mut dots: Vec<u8> = rows.iter().flat_map(|r| r.chars().map(|l| match l { '.' => NONE, 'd' => DARK, 'y' => SHINE, 'o' => GOLD, 'w' => rgb(0x55AAFF), 'g' => WHITE, _ => SHINE })).collect();
    let level = (left.min(400) as i32 * 4 + 399) / 400; // rows of sand above
    for y in 2..11 { for x in 0..9 {
        let r = rows[y as usize].as_bytes(); let inside = r[x as usize] == b'.' && r[..x as usize].contains(&b'd') && r[x as usize..].contains(&b'd');
        if !inside { continue }
        let sand = if y < 6 { y >= 6 - level } else { y > 6 + level || x == 4 && (y + time / 4) % 2 == 0 };
        dots[(y * 9 + x) as usize] = if sand { if (x + y) & 1 == 0 { GOLD } else { SHINE } } else { rgb(0xAAFFFF) };
    } }
    Small { w: 9, h: 13, dots }
}

/// The things one can touch, for the hosts to draw. 0 and 1: the switch for the television look, off and on (36 x 17). 2: pause (21 x 21).
/// 3: the settings (19 x 17). 4: the cross (64 x 64) and 5: the boss that follows the thumb (18 x 18). 6 to 9: button 1, let go and pressed, button 2, the same (36 x 36).
/// 10 to 33: the board with the settings; 10 + 4 * touch controls (0 wood, 1 basic, 2 off) + 1 with the television look + 2 with the soft distance + 12 with 1 and 2 of the controller flipped.
pub const BUTTONS: u32 = 34;
pub fn button(which: u32) -> Small {
    let mut b = match which { 0 | 1 => Board::new(36, 17), 2 => Board::new(21, 21), 3 => Board::new(19, 17), 4 => Board::new(64, 64), 5 => Board::new(18, 18), 6..=9 => Board::new(36, 36), _ => Board::new(PANEL.0, PANEL.1) };
    match which {
        0 | 1 => {
            let on = which == 1;
            b.plank(0, 36, 0, 17);
            const LETTERS: [[&str; 9]; 3] = [[".xxx.", "xx.xx", "xx...", "xx...", "xx...", "xx...", "xx...", "xx.xx", ".xxx."], ["xxxx.", "xx.xx", "xx.xx", "xx.xx", "xxxx.", "xxxx.", "xx.xx", "xx.xx", "xx.xx"], ["xxxxx", "xxxxx", "..x..", "..x..", "..x..", "..x..", "..x..", "..x..", "..x.."]];
            for (n, l) in LETTERS.iter().enumerate() { b.carve(12 + n as i32 * 7, 4, l, 1, if on { (WHITE, SHINE) } else { (CREAM, PALE) }) }
            b.lamp(3, 5, on);
        }
        2 => {
            b.shield(10.0, 10.0, 10.4, BLUE);
            for x in [6, 11] { for j in 0..9 { for i in 0..4 { b.dot(x + i, 6 + j, if i == 3 || j == 8 { DARK } else if j < 4 { WHITE } else { CREAM }) } } }
        }
        3 => { // a wheel with teeth
            b.plank(0, 19, 0, 17);
            b.carve(4, 3, &["....xxx....", ".xx.xxx.xx.", ".xxxxxxxxx.", "..xxxxxxx..", "xxxx...xxxx", "xxx.....xxx", "xxxx...xxxx", "..xxxxxxx..", ".xxxxxxxxx.", ".xx.xxx.xx.", "....xxx...."], 1, (SHINE, GOLD));
        }
        4 => { // two planks nailed crosswise inside a ring of rope
            for y in 0..64 { for x in 0..64 {
                let (dx, dy) = (x as f32 - 31.5, y as f32 - 31.5);
                let d = sqrtf(dx * dx + dy * dy);
                if d > 31.9 || d < 28.6 { continue }
                let turn = libm::atan2f(dy, dx) * 16.0 + (d - 30.0) * 0.9;
                b.dot(x, y, if d > 31.2 || d < 29.3 { DARK } else if sinf(turn) > 0.45 { CREAM } else if sinf(turn) > -0.55 { PALE } else { WOOD });
            } }
            let mut upright = Board::new(64, 64);
            upright.plank(5, 54, 21, 22);
            for y in 0..64 { for x in 0..64 { let c = upright.dots[(x * 64 + y) as usize]; if c != NONE { b.dot(x, y, c) } } }
            b.plank(5, 54, 21, 22);
            for k in 0..4 { for i in -1..8 { for j in -9..10i32 {
                // an arrow, carved into the end of each arm
                let inside = i >= 0 && i < 7 && j.abs() <= i; let near = j.abs() <= i + 1;
                if !near { continue }
                let c = if !inside { DARK } else if k == 1 || i < 3 { CREAM } else { WHITE };
                let (x, y) = match k { 0 => (31 + j, 9 + i), 1 => (31 + j, 54 - i), 2 => (9 + i, 31 + j), _ => (54 - i, 31 + j) };
                b.dot(x, y, c);
            } } }
            for (x, y) in [(23, 23), (39, 23), (23, 39), (39, 39)] { b.nail(x, y) }
        }
        5 => {
            for y in 0..18 { for x in 0..18 {
                let (dx, dy) = (x as f32 - 8.5, y as f32 - 8.5);
                let d = sqrtf(dx * dx + dy * dy);
                if d > 8.9 { continue }
                let light = -(dx + dy * 1.2) / 9.0 + (hash(x, y, 3) - 0.5) * 0.22 - if d > 6.2 && d < 7.2 { 0.5 } else { 0.0 };
                b.dot(x, y, if d > 8.0 { DARK } else if light > 0.62 { WHITE } else if light > 0.2 { SHINE } else if light > -0.45 { GOLD } else { WOOD });
            } }
        }
        6..=9 => {
            let on = which & 1 == 1;
            let field = match (which < 8, on) { (true, false) => [rgb(0xFF0000), rgb(0xAA0000), DARK], (true, true) => [rgb(0xFFAAAA), rgb(0xFF5555), rgb(0xFF0000)], (false, false) => BLUE, _ => [rgb(0xAAFFFF), rgb(0x55AAFF), rgb(0x0055AA)] };
            b.shield(17.5, 17.5, 17.9, field);
            const ONE: [&str; 9] = ["..xx.", ".xxx.", "xxxx.", "..xx.", "..xx.", "..xx.", "..xx.", "xxxxx", "xxxxx"];
            const TWO: [&str; 9] = [".xxx.", "xxxxx", "xx.xx", "...xx", "..xx.", ".xx..", "xx...", "xxxxx", "xxxxx"];
            b.carve(13, 9, if which < 8 { &ONE } else { &TWO }, 2, (WHITE, if on { SHINE } else { CREAM }));
        }
        _ => {
            let (flip, touch, dof, tv) = ((which - 10) / 12, (which - 10) % 12 / 4, (which - 10) >> 1 & 1, (which - 10) & 1);
            // the board: planks side by side, held by two bars
            for k in 0..9 { b.plank(0, PANEL.0, k * 19, 20) }
            for (x, y) in [(5, 6), (161, 6), (5, 25), (161, 25), (5, 63), (161, 63), (5, 82), (161, 82), (5, 101), (161, 101), (5, 120), (161, 120), (5, 158), (161, 158)] { b.nail(x, y) }
            b.write((PANEL.0 - 8 * 12) / 2 + 1, 6, "SETTINGS", 2, (SHINE, GOLD));
            b.write(12, 27, "TOUCH CONTROLS", 1, (WHITE, CREAM));
            b.write(12, 61, "CRT", 1, (WHITE, CREAM));
            b.write(12, 95, "DOF", 1, (WHITE, CREAM));
            b.write(12, 129, "FLIP CONTROLLER 1 AND 2", 1, (WHITE, CREAM));
            for (n, &(x, y, w, name)) in CHOICES.iter().enumerate() {
                let on = match n { 0..=2 => n as u32 == touch, 3 => tv == 1, 4 => tv == 0, 5 => dof == 1, 6 => dof == 0, 8 => flip == 1, 9 => flip == 0, _ => false };
                if n == 7 { b.cloth(x, y, w) } else { b.tablet(x, y, w, on); b.lamp(x + 3, y + 6, on) }
                let long = name.len() as i32 * 6 - 1;
                b.write(if n == 7 { x + (w - long) / 2 } else { x + 10 + (w - 12 - long) / 2 }, y + 5, name, 1, if n == 7 { (SHINE, GOLD) } else { (DARK, DARK) });
            }
        }
    }
    Small { w: b.w, h: b.h, dots: b.dots }
}
/// The board with the settings: its size, and what one can choose on it (left, top, width, name; all 17 high).
pub const PANEL: (i32, i32) = (168, 172);
const CHOICES: [(i32, i32, i32, &str); 10] = [(12, 37, 46, "STONE"), (61, 37, 46, "BASIC"), (110, 37, 46, "OFF"), (12, 71, 46, "ON"), (61, 71, 46, "OFF"), (12, 105, 46, "ON"), (61, 105, 46, "OFF"), (112, 139, 42, "DONE"), (12, 139, 46, "ON"), (61, 139, 46, "OFF")];
/// What is at this dot of the board: 1 to 3 touch controls of wood, basic, off; 4, 5 television look on, off; 6, 7 soft distance on, off; 8 done; 9, 10 the controller's 1 and 2 flipped, not flipped; 0 nothing.
pub fn panel_at(x: i32, y: i32) -> u32 { CHOICES.iter().position(|c| (c.0 - 1..c.0 + c.2 + 2).contains(&x) && (c.1 - 2..c.1 + 20).contains(&y)).map_or(0, |n| n as u32 + 1) }

impl Board {
    /// letters with a dark edge; every dot of them `size` dots wide, the upper half in the first colour
    fn carve(&mut self, x: i32, y: i32, rows: &[&str], size: i32, colour: (u8, u8)) {
        for pass in 0..2 { for (j, r) in rows.iter().enumerate() { for (i, _) in r.bytes().enumerate().filter(|q| q.1 == b'x') { for k in 0..size * size {
            let (px, py) = (x + i as i32 * size + k % size, y + j as i32 * size + k / size);
            if pass == 1 { self.dot(px, py, if j * 2 <= rows.len() { colour.0 } else { colour.1 }) } else if colour.0 != DARK { for d in 0..9 { self.dot(px + d % 3 - 1, py + d / 3 - 1, DARK) } }
        } } } }
    }
    fn write(&mut self, x: i32, y: i32, text: &str, size: i32, colour: (u8, u8)) { for (n, l) in text.chars().enumerate() { self.carve(x + n as i32 * 6 * size, y, &letter(l), size, colour) } }
    /// a small lamp
    fn lamp(&mut self, x: i32, y: i32, on: bool) {
        let c = if on { [GOLD, WHITE, rgb(0xAAFF55), rgb(0x55FF00), rgb(0x00AA00)] } else { [DARK, rgb(0xAAAAAA), rgb(0x555555), rgb(0x555500), DARK] };
        self.stamp(x, y, &[".ooo.", "owlgo", "olggo", "oggdo", ".ooo."], &[('o', c[0]), ('w', c[1]), ('l', c[2]), ('g', c[3]), ('d', c[4])]);
    }
    /// a piece of parchment to choose from; the chosen one is bright and has a golden edge
    fn tablet(&mut self, x: i32, y: i32, w: i32, on: bool) {
        for j in 0..17 { for i in 0..w {
            let edge = i == 0 || j == 0 || i == w - 1 || j == 16; let second = i == 1 || j == 1 || i == w - 2 || j == 15;
            if (i < 2 || i > w - 3) && (j == 0 || j == 16) || (i == 0 || i == w - 1) && (j == 1 || j == 15) { continue }
            let c = if edge { DARK } else if second && on { if j == 1 || i == 1 { SHINE } else { GOLD } } else if on { if hash(i, j, x) < 0.05 { PALE } else { CREAM } } else if second { WOOD } else if hash(i / 3, j, x) < 0.06 { rgb(0xFFFFAA) } else { PALE };
            self.dot(x + i, y + j, c);
        } }
    }
    fn cloth(&mut self, x: i32, y: i32, w: i32) {
        for i in 0..w { for j in 0..16 {
            let f = sinf(i as f32 * 0.42 + 0.5) - if j < 3 { 0.6 } else { 0.0 };
            self.dot(x + i, y + j, if i == 0 || i == w - 1 { DARK } else if j == 15 { if i % 3 == 0 { SHINE } else { GOLD } } else if f > 0.9 { rgb(0xFF0000) } else if f > -0.95 { rgb(0xAA0000) } else { DARK });
        } if i % 3 != 2 { self.dot(x + i, y + 16, GOLD) } }
        for i in -2..w + 2 { self.dot(x + i, y - 1, SHINE); self.dot(x + i, y, WOOD) }
    }
}
/// the letters the board needs
fn letter(l: char) -> [&'static str; 7] {
    match l {
        '1' => ["..x..", ".xx..", "..x..", "..x..", "..x..", "..x..", ".xxx."],
        '2' => [".xxx.", "x...x", "....x", "...x.", "..x..", ".x...", "xxxxx"],
        'A' => [".xxx.", "x...x", "x...x", "xxxxx", "x...x", "x...x", "x...x"],
        'B' => ["xxxx.", "x...x", "x...x", "xxxx.", "x...x", "x...x", "xxxx."],
        'C' => [".xxxx", "x....", "x....", "x....", "x....", "x....", ".xxxx"],
        'D' => ["xxxx.", "x...x", "x...x", "x...x", "x...x", "x...x", "xxxx."],
        'E' => ["xxxxx", "x....", "x....", "xxxx.", "x....", "x....", "xxxxx"],
        'F' => ["xxxxx", "x....", "x....", "xxxx.", "x....", "x....", "x...."],
        'G' => [".xxxx", "x....", "x....", "x..xx", "x...x", "x...x", ".xxxx"],
        'H' => ["x...x", "x...x", "x...x", "xxxxx", "x...x", "x...x", "x...x"],
        'I' => ["xxxxx", "..x..", "..x..", "..x..", "..x..", "..x..", "xxxxx"],
        'L' => ["x....", "x....", "x....", "x....", "x....", "x....", "xxxxx"],
        'N' => ["x...x", "xx..x", "xx..x", "x.x.x", "x..xx", "x..xx", "x...x"],
        'O' => [".xxx.", "x...x", "x...x", "x...x", "x...x", "x...x", ".xxx."],
        'P' => ["xxxx.", "x...x", "x...x", "xxxx.", "x....", "x....", "x...."],
        'R' => ["xxxx.", "x...x", "x...x", "xxxx.", "x.x..", "x..x.", "x...x"],
        'S' => [".xxxx", "x....", "x....", ".xxx.", "....x", "....x", "xxxx."],
        'T' => ["xxxxx", "..x..", "..x..", "..x..", "..x..", "..x..", "..x.."],
        'U' => ["x...x", "x...x", "x...x", "x...x", "x...x", "x...x", ".xxx."],
        'V' => ["x...x", "x...x", "x...x", "x...x", "x...x", ".x.x.", "..x.."],
        'W' => ["x...x", "x...x", "x...x", "x.x.x", "x.x.x", "xx.xx", "x...x"],
        _ => ["....."; 7],
    }
}
/// The same in red, green, blue and how solid it is, 0 to 255 each.
pub fn button_colours(which: u32) -> (usize, usize, Vec<[u8; 4]>) {
    let s = button(which);
    (s.w as usize, s.h as usize, s.dots.iter().map(|&c| if c == NONE { [0; 4] } else { [(c & 3) * 85, (c >> 2 & 3) * 85, (c >> 4 & 3) * 85, 255] }).collect())
}
