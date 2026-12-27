//! The new picture: 768 x 432 dots, twice as fine as the game's own. The rules run on unchanged; this only looks at what the game remembers.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{sheets, Sheet};
use crate::cave::{Cave, FINE};
use crate::figures::{Figures, Spot};
use crate::hud::Hud;
use crate::life::{beam, shine, Life};
use crate::pages::{dim, Pages};
use digger_game::{Figure, Screen};

pub const WIDE: usize = 768;
pub const TALL: usize = 432;

/// the console's colours
pub const TV: [u32; 64] = [0x626262, 0x001fb2, 0x2404c8, 0x5200b2, 0x730076, 0x800024, 0x730b00, 0x522800, 0x244400, 0x005700, 0x005c00, 0x005324, 0x003c76, 0, 0, 0, 0xababab, 0x0d57ff, 0x4b30ff, 0x8a13ff, 0xbc08d6, 0xd21269, 0xc72e00, 0x9d5400, 0x607b00, 0x209800, 0x00a300, 0x009942, 0x007db4, 0, 0, 0,
    0xffffff, 0x53aeff, 0x9085ff, 0xd365ff, 0xff57ff, 0xff5dcf, 0xff7757, 0xfa9e00, 0xbdc700, 0x7ae700, 0x43f611, 0x26ef7e, 0x2cd5f6, 0x4e4e4e, 0, 0, 0xffffff, 0xb6e1ff, 0xced1ff, 0xe9c3ff, 0xffbcff, 0xffbdf4, 0xffc6c3, 0xffd59a, 0xe9e681, 0xcef481, 0xb6fb9a, 0xa9fac3, 0xa9f0f4, 0xb8b8b8, 0, 0];

pub struct Paper<'a> { pub dots: &'a mut [u32] }
impl Paper<'_> {
    #[inline] pub fn dot(&mut self, x: i32, y: i32, c: u32) { if (0..WIDE as i32).contains(&x) && (0..TALL as i32).contains(&y) { self.dots[y as usize * WIDE + x as usize] = c } }
    pub fn put(&mut self, s: &Sheet, x: i32, y: i32, turned: bool) {
        let x = if turned { x - s.w - s.ox } else { x + s.ox }; let y = y + s.oy;
        for j in (-y).max(0)..s.h.min(TALL as i32 - y) { for i in (-x).max(0)..s.w.min(WIDE as i32 - x) {
            let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize];
            if c != 0 { self.dots[(y + j) as usize * WIDE + (x + i) as usize] = s.colours[c as usize] }
        } }
    }
    /// the same; if `behind`, only where nothing solid is in front
    pub fn lay(&mut self, s: &Sheet, x: i32, y: i32, turned: bool, behind: bool) {
        if !behind { return self.put(s, x, y, turned) }
        let x = if turned { x - s.w - s.ox } else { x + s.ox }; let y = y + s.oy;
        for j in (-y).max(0)..s.h.min(TALL as i32 - y) { for i in (-x).max(0)..s.w.min(WIDE as i32 - x) {
            let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize];
            let d = &mut self.dots[(y + j) as usize * WIDE + (x + i) as usize];
            if c != 0 && *d >> 24 != 0xff { *d = s.colours[c as usize] }
        } }
    }
    /// bent by the wind: the end that is not fixed moves most
    pub fn bend(&mut self, s: &Sheet, x: i32, y: i32, turned: bool, by: f32, hangs: bool) {
        let x = if turned { x - s.w - s.ox } else { x + s.ox }; let y = y + s.oy;
        for j in (-y).max(0)..s.h.min(TALL as i32 - y) {
            let q = if hangs { j as f32 / 40.0 } else { (s.h - j) as f32 / 22.0 }; let x = x + (by * q * q.min(1.6)).round() as i32;
            for i in (-x).max(0)..s.w.min(WIDE as i32 - x) {
                let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize]; let d = &mut self.dots[(y + j) as usize * WIDE + (x + i) as usize];
                if c != 0 && (!hangs || *d >> 24 != 0xff) { *d = s.colours[c as usize] & 0xfeffffff }
            }
        }
    }
    /// some of the rows, at their place less `up`
    pub fn lay_rows(&mut self, s: &Sheet, x: i32, y: i32, up: i32) {
        let (x, y) = (x + s.ox, y + s.oy);
        for j in 0..s.h - up { for i in 0..s.w { let c = s.dots[((j + up) * s.w + i) as usize]; if c != 0 { self.dot(x + i, y + j, s.colours[c as usize]) } } }
    }
    /// only the upper rows
    pub fn lay_part(&mut self, s: &Sheet, x: i32, y: i32, rows: i32, behind: bool) {
        let (x, y) = (x + s.ox, y + s.oy);
        for j in (-y).max(0)..s.h.min(rows).min(TALL as i32 - y) { for i in (-x).max(0)..s.w.min(WIDE as i32 - x) {
            let c = s.dots[(j * s.w + i) as usize]; let d = &mut self.dots[(y + j) as usize * WIDE + (x + i) as usize];
            if c != 0 && (!behind || *d >> 24 != 0xff) { *d = s.colours[c as usize] }
        } }
    }
    /// a tile as the console draws it, in dots twice the size
    pub fn tile(&mut self, screen: &Screen, x: i32, y: i32, t: usize, a: u8) {
        let base = t * 16;
        for j in 0..8 { for i in 0..8 {
            let (u, v) = (if a & 0x40 != 0 { 7 - i } else { i }, if a & 0x80 != 0 { 7 - j } else { j });
            let c = screen.tiles[base + v] >> (7 - u) & 1 | (screen.tiles[base + v + 8] >> (7 - u) & 1) << 1;
            if c != 0 { let c = 0xff000000 | TV[screen.colours[16 + (a & 3) as usize * 4 + c as usize] as usize & 63]; for f in 0..4 { self.dot(x + i as i32 * 2 + (f & 1), y + j as i32 * 2 + (f >> 1), c) } }
        } }
    }
}
/// The picture in the dots of the game: 384 x 216.
pub const SMALL: (usize, usize) = (WIDE / 2, TALL / 2);
impl View {
    pub fn small(&self, out: &mut Vec<u32>) { out.clear(); for y in 0..SMALL.1 { let row = &self.picture[y * 2 * WIDE..][..WIDE]; out.extend(row.iter().step_by(2)) } }
}
/// A tool taken with a finger: only one that he has, and not in the bonus caves.
pub fn take(ram: &mut [u8; 0x800], tool: u32) { if (1..=4).contains(&tool) && ram[7] & 0x80 == 0 && matches!(ram[0] as u16 | (ram[1] as u16) << 8, 0x8394..=0x8418) && (tool == 1 || ram[0x17c + tool as usize] != 0) && ram[0x181] != tool as u8 - 1 { ram[0x181] = tool as u8 - 1; ram[0x13] |= 4 } }
/// PAUSE, GAME OVER, CONTINUE and its number: not things of the cave
fn word(f: &Figure) -> bool { f.kind == 1 && (0xc6ba..0xc7aa).contains(&f.table) }
/// Everything stands on the dots of the game, also what moves in smaller steps.
fn grid(d: &mut [u32]) {
    for two in d.chunks_exact_mut(WIDE * 2) {
        let (a, b) = two.split_at_mut(WIDE);
        for q in a.chunks_exact_mut(2) { q[1] = q[0] }
        b.copy_from_slice(a);
    }
}
/// What the game remembers.
pub struct Moment<'a> { pub ram: &'a [u8; 0x800], pub screen: &'a Screen, pub placed: &'a [Figure] }
impl Moment<'_> {
    pub fn two(&self, a: usize) -> i32 { u16::from_le_bytes([self.ram[a], self.ram[a + 1]]) as i32 }
    pub fn state(&self) -> u16 { self.two(0) as u16 }
    pub fn camera(&self) -> (i32, i32) { (self.two(0x1c), self.two(0x1e)) }
}
#[derive(Default)]
pub struct View { pub seen: (i32, i32), sign: i32, pub picture: Vec<u32>, pub time: i32, cave: Option<Cave>, far: Vec<Sheet>, figures: Figures, village: Vec<Sheet>, homes: Vec<(usize, i32, i32)>, life: Life, door: i32, last: Vec<Figure>, boom: bool, pub lamp: bool, pub hud: Hud, pages: Pages, light: f32, page: u16, beat: i32 }
impl View {
    pub fn new() -> View { 
        let mut village = sheets(46); for s in &mut village { for c in &mut s.colours { *c &= 0xfeffffff } }
        let homes = crate::art::chapter(47).map(|mut r| (0..r.u16()).map(|_| (r.u16(), r.i16(), r.i16())).collect()).unwrap_or_default();
        View { seen: (0, 0), sign: 140, picture: vec![0; WIDE * TALL], figures: Figures::load(), village, homes, life: Life::load(), lamp: true, hud: Hud::load(), pages: Pages::load(), ..Default::default() }
     }
    /// one picture for every beat of the game
    pub fn show(&mut self, m: &Moment) {
        self.time += 1;
        // states that only build a screen take one beat: the old picture stays
        let page = match m.state() { 0x8394..=0x8418 => 0x8394, 0x8116 => 0x8116, 0x81a5 | 0x829c => 0x81a5, 0xfe13 => 0xfe13, 0x890c => 0x890c, 0x89f7 => 0x89f7, 0xfe9e => 0xfe9e, _ => 0 };
        if page == 0 { self.light = 0.0; dim(&mut Paper { dots: &mut self.picture }, 0.0); return }
        if page != self.page { self.page = page; self.beat = 0; self.light = 0.0 } self.beat += 1;
        let lit = m.ram[0x16] & 15 == 12; self.light = (self.light + if lit { 0.07 } else { -0.10 }).clamp(0.0, 1.0);
        let t = self.beat;
        match page {
            0x8394 => {
                let k = if m.ram[7] & 0x80 != 0 { 8 } else { m.ram[7] as usize & 7 };
                let w = m.ram[0x3e] as i32; let n = m.two(0x38); if w == 0 { return }
                self.cave(m, k, w, (n + w - 1) / w, &m.ram[0x400..(0x400 + n as usize).min(0x700)], m.camera(), true)
            }
            0x8116 => self.still(m, 5, (120 + t / 6, 300)),
            0x81a5 => { let x = (t as f32 * 0.004).sin(); self.still(m, 3, (520 + (x * 220.0) as i32, 60)) }
            0xfe13 => { let k = m.ram[7] as usize & 7; let (x, y) = [(150, 0), (10, 60), (20, 60), (10, 60), (10, 60), (10, 60), (10, 60), (10, 60)][k]; self.still(m, k, (x + t / 3, y)) }
            0x890c => self.still(m, 6, (330, 180)), 0x89f7 => self.still(m, 2, (120, 300 + t / 4)), _ => {}
        }
        let time = self.time; let p = &mut Paper { dots: &mut self.picture };
        match page {
            0x8116 => { dim(p, 0.42); self.pages.credits(p, &self.hud) }
            0x81a5 => { dim(p, 0.62); self.pages.title(p, &self.hud, &mut self.figures, m, time) }
            0xfe13 => self.pages.card(p, &self.hud, m), 0x890c => self.pages.name(p, &self.hud, &mut self.figures, m, time),
            0x89f7 => self.pages.scores(p, &self.hud, m), 0xfe9e => self.pages.city(p, &self.hud, m, time), _ => {}
        }
        grid(p.dots);
        if self.light < 1.0 { dim(p, (self.light * 6.0).ceil() / 6.0) }
    }
    /// a cave as it is before anybody has dug in it
    fn still(&mut self, m: &Moment, k: usize, at: (i32, i32)) {
        if self.pages.maps.is_empty() { return }
        let (w, h, map) = core::mem::take(&mut self.pages.maps[k]); self.cave(m, k, w, h, &map, at, false); self.pages.maps[k] = (w, h, map);
    }
    fn cave(&mut self, m: &Moment, k: usize, w: i32, h: i32, map: &[u8], camera: (i32, i32), live: bool) {
        if self.cave.as_ref().map_or(true, |c| c.number != k || c.w != w + 2 * c.pad) { let c = Cave::load(k, w, h, &mut self.figures); self.life.dress(&c); self.door = -1; self.cave = Some(c); self.far = sheets(30 + k); if self.far.is_empty() { self.far = sheets(30) } }
        let cave = self.cave.as_mut().unwrap();
        let new = cave.follow(map);
        if live && new.len() < 9 { for (x, y, ..) in new { let g = cave.gone(x, y, 34, self.time); self.life.crumbs(&g) } }
        let (cx, cy) = camera; let cx = cx + cave.pad * 32; let w = cave.w;
        let c = |v: i32, all: i32, see: i32| if all <= see { (all - see) / 2 } else { v.clamp(0, all - see) };
        let (vx, vy) = (c(cx - 64, w * 32, 384) * FINE, c(cy - 26, h * 32, 216) * FINE);
        if !live { self.last.clear() } else if !m.placed.is_empty() { self.last = m.placed.to_vec() }
        let digger = self.last.iter().find(|f| f.kind == 0).copied();
        let p = &mut Paper { dots: &mut self.picture };
        // the distance
        for (n, s) in self.far.iter().enumerate() {
            let (dx, dy) = if n == 0 { (vx * 5 / 20, vy * 5 / 20) } else { (vx * 9 / 20, vy * 9 / 20) };
            for y in 0..TALL as i32 {
                let row = &s.dots[((y + dy).rem_euclid(s.h) * s.w) as usize..][..s.w as usize];
                for x in 0..WIDE as i32 { let c = row[((x + dx) & (s.w - 1)) as usize]; if c != 0 { p.dots[y as usize * WIDE + x as usize] = s.colours[c as usize] & 0xfdffffff } }
            }
        }
        self.life.distance(p, cave, vx, vy, self.time);
        // the cave
        for by in (vy >> 6)..=(vy + TALL as i32 - 1) >> 6 { for bx in (vx >> 6)..=(vx + WIDE as i32 - 1) >> 6 {
            let b = cave.block(bx.clamp(0, w - 1), by.clamp(0, h - 1));
            let (x0, y0) = (bx * 64 - vx, by * 64 - vy);
            for j in (-y0).max(0)..64.min(TALL as i32 - y0) { for i in (-x0).max(0)..64.min(WIDE as i32 - x0) { let c = b[(j * 64 + i) as usize]; if c != 0 { p.dots[(y0 + j) as usize * WIDE + (x0 + i) as usize] = c } } }
        } }
        // the village stands before the far wall
        for (_, bx, by) in self.homes.iter().filter(|h| h.0 == k) { for s in &self.village { p.lay(s, bx * 64 - vx, by * 64 - vy, false, true) } }
        // the way out: a slab that slides up, light behind it
        for (bx, by) in cave.gates() {
            let open = cave.at(bx + 1, by + 1) == 0x0c; let (x, y) = (bx * 64 - vx, by * 64 - vy + 32);
            if self.door < 0 { self.door = if open { 60 } else { 0 } }
            self.door = (self.door + if open { 2 } else { -3 }).clamp(0, 60);
            if self.door > 0 { shine(p, x + 80, y + 62, 50 + self.door * 4 / 3, self.door as f32 / 60.0 * (0.34 + 0.03 * (self.time as f32 * 0.11).sin()), 0xffc470); p.put(self.figures.thing(&format!("light{}", self.time / 6 & 7)), x, y, false) }
            if self.door < 60 { let s = self.figures.thing("door"); p.lay_rows(s, x, y, self.door * s.h / 60) }
        }
        let feet = digger.map_or((-999, -999), |f| (f.x as i32 + 16 + cx, f.y as i32 + 32 + cy));
        self.life.show(p, cave, vx, vy, self.time, feet);
        // figures; the first lies on top
        self.seen = (vx, vy);
        let spot = Spot { sx: cx * FINE - vx, sy: cy * FINE - vy, cx, cave: k, time: self.time };
        for f in m.screen.around.iter().rev().filter(|_| live) { self.figures.draw(p, f, spot, m.screen) }
        for f in self.last.iter().rev().filter(|f| !word(f)) { self.figures.draw(p, f, spot, m.screen) }
        self.life.fly(p, cave, vx, vy);
        // light
        let mut boom = false;
        for f in self.last.iter().filter(|f| f.kind == 1) { let (x, y) = (spot.sx + f.x as i32 * 2 + 16, spot.sy + f.y as i32 * 2 + 16); match f.table {
            0xd906..=0xd936 => { boom = true; if !self.boom { self.life.sparks(x + vx, y + vy, 70) } shine(p, x, y, 190 - (f.table as i32 - 0xd906) * 2, 1.1 - (f.table - 0xd906) as f32 * 0.018, 0xffb050) }
            0xd67e | 0xd68e | 0xd69e | 0xd716 | 0xd726 | 0xd736 => shine(p, x + 8, y - 4, 44, 0.55 + 0.25 * (self.time as f32 * 0.9).sin(), 0xffb050),
            _ => {} } }
        self.boom = boom;
        if self.lamp { if let Some(f) = digger { if f.look & 0x20 == 0 { let left = f.look & 0x40 != 0; beam(p, spot.sx + f.x as i32 * 2 + if left { 8 } else { 26 }, spot.sy + f.y as i32 * 2 + 8, if left { -1 } else { 1 }) } } }
        if !live { return }
        let says = self.last.iter().find(|f| f.kind == 1 && matches!(f.table, 0xc6ba | 0xc6f2 | 0xc72e)).map(|f| f.table);
        match says { Some(t) => { self.sign = (self.sign - 14).max(0); Pages::talk(p, &self.hud, t, m.ram[0x3f9], self.sign) } None => self.sign = 140 }
        self.hud.show(p, m);
    }
}
