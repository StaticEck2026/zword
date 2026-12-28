//! What the game writes into its scenery itself: the man with the puck, the two boards beside him, menus, the title.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::chapter;
use crate::board::Canvas;
use crate::men::{Sheet, TV};
use crate::view::Moment;
use blades_game::Screen;

/// The scenery of the old picture, without figures: set * 4 + colour
pub fn back(s: &Screen, out: &mut Vec<u8>) {
    out.clear();
    out.resize(256 * 240, 0);
    let bank = (s.settings as usize & 0x10) << 8;
    let sx = (s.scroll as usize & 31) * 8 + s.fine as usize + (s.scroll as usize >> 10 & 1) * 256;
    let sy = (s.scroll as usize >> 5 & 31) * 8 + (s.scroll as usize >> 12 & 7);
    for y in 0..240 { for x in 0..256 {
        let (a, b) = ((x + sx) & 511, (y + sy) % 240);
        let p = (a >> 8) * 0x400;
        let (c, r) = (a >> 3 & 31, b >> 3);
        let t = bank + s.map[p + r * 32 + c] as usize * 16 + (b & 7);
        let k = s.tiles[t] >> (7 - (a & 7)) & 1 | (s.tiles[t + 8] >> (7 - (a & 7)) & 1) << 1;
        if k != 0 { out[y * 256 + x] = k | (s.map[p + 0x3c0 + (r >> 2) * 8 + (c >> 2)] >> ((r & 2) << 1 | c & 2) & 3) << 2 }
    } }
}
pub struct Scenes { shot: Vec<u8>, pub dots: Vec<u8>, reach: Vec<u8>, line: Vec<usize> }
impl Scenes {
    pub fn load() -> Scenes { Scenes { shot: chapter(10).unwrap().take(960), dots: Vec::new(), reach: Vec::new(), line: Vec::new() } }
    /// the man before the goal, if he stands there; and whether the boards are up
    pub fn shooter(&mut self, m: &Moment) -> (Option<Sheet>, bool) {
        back(m.screen, &mut self.dots);
        let (map, c) = (&m.screen.map, &m.screen.colours);
        let other = |x: usize, y: usize| map[y * 32 + x] != self.shot[y * 32 + x];
        let mut plates = 0;
        for y in 146..206 { for x in 0..84 { plates += (c[self.dots[y * 256 + x] as usize] == 0x0f) as i32 } }
        let (w, h) = (80, 104);
        let mut o = vec![0u8; w * h];
        let mut any = false;
        for y in 0..h { for x in 0..w {
            let (px, py) = (88 + x, 136 + y);
            if !other(px / 8, py / 8) { continue }
            any = true;
            let d = self.dots[py * 256 + px] as usize;
            o[y * w + x] = match (d >> 2, d & 3) { (_, 0) => 0, (_, 3) => 1, (0, 1) => 31, (0, 2) => if (207..214).contains(&py) { 0 } else { 16 }, (1, 1) => 2, (1, 2) => 5, (3, 1) => if c[13] == c[6] { 5 } else { 2 }, (3, 2) => 12, _ => 1 };
        } }
        if !any { return (None, plates > 1500) }
        // light spots inside the figure are white; those outside are ice
        self.reach.clear();
        self.reach.resize(w * h, 0);
        self.line.clear();
        for i in 0..w * h { if (i % w == 0 || i % w == w - 1 || i < w || i >= w * (h - 1)) && o[i] == 0 { self.reach[i] = 1; self.line.push(i) } }
        while let Some(i) = self.line.pop() { for j in [i.wrapping_sub(1), i + 1, i.wrapping_sub(w), i + w] { if j < w * h && (j % w).abs_diff(i % w) < 2 && o[j] == 0 && self.reach[j] == 0 { self.reach[j] = 1; self.line.push(j) } } }
        for i in 0..w * h { if o[i] == 0 && self.reach[i] == 0 { o[i] = 8 } }
        // shade and light, as the other figures have them
        let old = o.clone();
        let is = |x: i32, y: i32, v: u8| x >= 0 && y >= 0 && x < w as i32 && y < h as i32 && old[y as usize * w + x as usize] == v;
        for y in 0..h as i32 { for x in 0..w as i32 {
            let v = old[y as usize * w + x as usize];
            let (down, up) = match v { 2 => (3, 4), 5 => (6, 7), _ => continue };
            let q = |a, b| is(x + a, y + b, v);
            if (!q(0, 1) || !q(1, 0)) && q(0, -1) && q(-1, 0) { o[y as usize * w + x as usize] = down } else if (!q(0, -1) || !q(-1, 0)) && q(0, 1) && q(1, 0) && q(1, 1) { o[y as usize * w + x as usize] = up }
        } }
        (Some(Sheet { w: w as i32, h: h as i32, ox: 88, oy: 136, foot: h as i32, dots: o }), plates > 1500)
    }
    /// A board with what the game writes into it: `x`, `y` corner in the old picture; `to` where it goes
    pub fn plate(&self, o: &mut Canvas, m: &Moment, x: i32, w: i32, to: i32) {
        let (y, h, up) = (146, 62, 142);
        for j in 0..h + 12 { for i in 0..w + 12 { let (p, q) = (to + i, up + j); if (i > w + 7 || j > h + 7) && (p + q) & 1 == 0 && i > 4 && j > 4 { let c = o.at(p, q); o.dot(p, q, (c & 0xfefefe) >> 1) } } }
        o.plate(to, up, w + 8, h + 8, [0x3c4460, 0xa8b4cc, 0x10121e]);
        o.plate(to + 2, up + 2, w + 4, h + 4, [0x1a1e34, 0x10121e, 0x6c7896]);
        for (p, q) in [(1, 1), (w + 6, 1), (1, h + 6), (w + 6, h + 6)] { o.dot(to + p, up + q, 0xdfe7f2) }
        for j in 0..h { for i in 0..w {
            let d = self.dots[((y + j) * 256 + x + i) as usize];
            let c = m.screen.colours[if d & 3 == 0 { 0 } else { d as usize }];
            let v = match c & 63 { 0x0f | 0 | 0x0d | 0x0e => 0, 0x11 => 0x2c7cf0, 0x10 | 0x20 | 0x30 => 0xffb030, c => TV[c as usize] };
            o.dot(to + 4 + i, up + 4 + j, if v != 0 { v } else if (i & 1) + (j & 1) == 0 { 0x161a2c } else { 0x080a12 });
        } }
    }
    /// Windows and letters that the game puts over the rink or on black. `rink`: tiles of the rink are left out.
    pub fn windows(&mut self, o: &mut Canvas, m: &Moment, left: i32, top: i32, mut own: Vec<bool>) {
        back(m.screen, &mut self.dots);
        let Some(old) = &m.screen.old else { return };
        let c = &m.screen.colours;
        // only what has paper or ink in it is a window; black without letters is one that opens
        let mut empty = vec![false; 960];
        for t in 0..960 {
            let (mut paper, mut ink) = (0, 0);
            for j in 0..64 { match c[self.dots[(t / 32 * 8 + j / 8) * 256 + t % 32 * 8 + j % 8] as usize] & 63 { 0x20 | 0x30 => paper += 1, 0x0f => ink += 1, _ => {} } }
            if t < 32 || paper + ink == 0 { own[t] = true }
            empty[t] = ink == 64;
        }
        for i in 0..256 * 240 {
            let t = i / 2048 * 32 + i % 256 / 8;
            let (x, y) = ((i % 256) as i32 + left, (i / 256) as i32 + top);
            let v = c[if self.dots[i] & 3 == 0 { 0 } else { self.dots[i] as usize }] & 63;
            // a figure of the game over it: the arrow, the number of the player
            if old[i] != v { if matches!(old[i], 1 | 2) && own[t] { continue } o.dot(x, y, match old[i] & 63 { 0x0f => 0x0c0e1a, k => TV[k as usize] }); continue }
            if own[t] { continue }
            if empty[t] { o.dot(x, y, 0x1c2450); continue }
            o.dot(x, y, match v { 0x20 | 0x30 => 0x1c2450, 0x0f | 0x0d | 0x0e => 0xf4f6fa, 0x10 => 0xa8b4cc, 0 => 0x545c7a, 1 | 2 | 0x11 | 0x12 => 0xffd838, 6 | 0x16 | 0x05 | 0x15 => 0xf0404c, 3 | 4 | 0x13 | 0x14 => 0xff8c90, k => TV[k as usize] });
        }
    }
    /// The letters of the title: steel, light above and dark below
    pub fn title(&mut self, o: &mut Canvas, m: &Moment, left: i32, top: i32) {
        let Some(old) = &m.screen.old else { return };
        // a little window with players in it, as in the credits
        let rows: Vec<i32> = (0..240).filter(|y| old[y * 256..y * 256 + 256].iter().filter(|c| **c == 0x10).count() > 56).map(|y| y as i32).collect();
        let cols: Vec<i32> = (0..256).filter(|x| rows.iter().filter(|y| old[(**y * 256) as usize + x] == 0x10).count() * 2 > rows.len()).map(|x| x as i32).collect();
        let (mut a, mut b, mut c, mut d) = (999, 999, -1, -1);
        if rows.len() > 60 && cols.len() > 50 {
            (a, b, c, d) = (cols[0], rows[0], cols[cols.len() - 1], rows[rows.len() - 1].max(rows[0] + 95).min(239));
            o.plate(a - 4 + left, b - 4 + top, c - a + 9, d - b + 9, [0x3c4460, 0xa8b4cc, 0x10121e]);
            for y in b..=d { for x in a..=c { o.dot(x + left, y + top, match old[(y * 256 + x) as usize] & 63 { 0x10 => 0xd3e9f6, 0 => 0x7088a8, 0x0f => 0x10121e, k => TV[k as usize] }) } }
        }
        let at = |x: i32, y: i32| if (a - 4..=c + 4).contains(&x) && (b - 4..=d + 4).contains(&y) { None } else if (0..256).contains(&x) && (0..240).contains(&y) { match old[(y * 256 + x) as usize] & 63 { 0x0f | 0x0d | 0x0e => None, k => Some(k) } } else { None };
        for y in 0..240 { for x in -1..257 {
            if (a - 4..=c + 4).contains(&x) && (b - 4..=d + 4).contains(&y) { continue }
            if at(x, y).is_none() && [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)].iter().any(|(a, b)| at(x + a, y + b).is_some()) { o.dot(x + left, y + top, 0x080a14) }
            let Some(k) = at(x, y) else { continue };
            let logo = (40..136).contains(&y);
            o.dot(x + left, y + top, match k { 0x20 | 0x30 => 0xffffff, 0x10 if logo => 0xa8dcf8, 0 if logo => 0x3c7cc8, 0x10 => 0xc6cede, 0 => 0x7080a8, k => TV[k as usize] });
        } }
    }
}
