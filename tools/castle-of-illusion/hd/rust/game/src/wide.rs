//! Draws the game anew: 320 x 180 dots instead of 256 x 192, with new scenery in the console's 64 colours.
//! The rules run on unchanged. This only looks at what the game remembers (level, room, camera, map, figures) and paints its own picture of it.
use crate::land::Land;
use crate::things::Objects;
use crate::plates::Plates;
use crate::screen::Screen;
use crate::hall::Now;
use alloc::{boxed::Box, vec, vec::Vec};
use libm::{floorf, sinf};

pub const WIDE: usize = 320;
pub const TALL: usize = 180;
/// the status bar is above the room; the room's first line is here
pub const TOP: i32 = 20;
/// a dot that is not there
pub const NONE: u8 = 255;
/// the map of the room in the game's memory: 12 blocks for each column, of which the console showed 10 (the rest was behind its status bar)
pub const MAP: usize = 0x0a00;
pub const ROWS: usize = 12;
const LONG: usize = 128 * ROWS;
/// the number under which the arena of a world is kept
const ARENA: usize = 40;
/// what the 128 kinds of blocks are made of: four entries of the console's map each
const BLOCKS: usize = 0x1000;
/// the colours of the level when nothing is faded
const FULL: usize = 0x0040;

pub const fn rgb(v: u32) -> u8 { ((v >> 22 & 3) | (v >> 14 & 3) << 2 | (v >> 6 & 3) << 4) as u8 }

pub struct Reader { pub b: Vec<u8>, pub at: usize }
impl Reader {
    pub fn u8(&mut self) -> usize { self.at += 1; self.b[self.at - 1] as usize }
    pub fn u16(&mut self) -> usize { self.u8() | self.u8() << 8 }
    pub fn i16(&mut self) -> i32 { self.u16() as u16 as i16 as i32 }
    pub fn take(&mut self, n: usize) -> Vec<u8> { self.at += n; self.b[self.at - n..self.at].to_vec() }
    pub fn f32(&mut self) -> f32 { f32::from_bits((self.u16() | self.u16() << 16) as u32) }
}

/// A small picture.
#[derive(Clone)]
pub struct Small { pub w: i32, pub h: i32, pub dots: Vec<u8> }

/// Where grass and the like grow: people stand in it, so what of them is lower than the ground is behind it.
pub struct Roots { columns: Vec<Vec<i16>> }
impl Roots {
    /// from the lowest dots of the blades that stand in front
    pub fn new(w: usize, blades: impl Iterator<Item = (i32, i32)>) -> Roots {
        let mut own = vec![Vec::new(); w];
        for (x, y) in blades { if let Some(c) = own.get_mut(x as usize) { if !c.contains(&(y as i16)) { c.push(y as i16) } } }
        // between two blades there is ground too
        let columns = (0..w as i32).map(|x| {
            let mut c: Vec<i16> = Vec::new();
            for d in [0, 1, -1, 2, -2, 3, -3, 4, -4] {
                for &y in own.get((x + d) as usize).into_iter().flatten() { if !c.iter().any(|q| (q - y).abs() < 9) { c.push(y) } }
            }
            c
        }).collect();
        Roots { columns }
    }
    fn at(&self, x: i32, feet: i32) -> Option<i32> { self.columns.get(x as usize)?.iter().map(|y| *y as i32).find(|y| (*y..*y + 9).contains(&feet)) }
}
/// Draws the figures, the first in front of the others, and what grows on the things that carry them. `left` is the column of the room at the left edge.
pub fn people(p: &mut Paper, figures: &[Figure], shift: i32, left: i32, roots: &Roots) {
    for (k, f) in figures.iter().enumerate().rev() {
        let (w, x0) = (f.dots.w, f.x + shift);
        let Some(last) = f.dots.dots.iter().rposition(|d| *d != NONE) else { continue };
        let feet = f.y + last as i32 / w;
        for i in 0..w {
            let x = x0 + i;
            let mut end = if f.front.is_some() { None } else { roots.at(x + left, feet) };
            if end.is_none() && f.front.is_none() { end = figures[k..].iter().chain(&figures[..k]).find(|c| c.front.is_some() && (2..c.dots.w - 2).contains(&(x - c.x - shift)) && (c.y + 4..c.y + 13).contains(&feet)).map(|c| c.y + 4) }
            let end = end.map_or(f.dots.h, |e| (e - f.y).clamp(0, f.dots.h));
            for j in 0..end { let c = f.dots.dots[(j * w + i) as usize]; if c != NONE { p.dot(x, f.y + j, c) } }
        }
        rim(p, f, x0, last as i32 / w + 1);
    }
    for f in figures { if let Some(s) = &f.front { p.put(s, (f.x + shift) as f32, f.y as f32) } }
}

/// Black ears in front of a dark wall would be lost: there they get a fine line of light around them.
fn rim(p: &mut Paper, f: &Figure, x0: i32, high: i32) {
    let w = f.dots.w;
    let of = |i: i32, j: i32| if (0..w).contains(&i) && (0..high).contains(&j) { f.dots.dots[(j * w + i) as usize] } else { NONE };
    for j in -1..high {
        for i in -1..=w {
            let (x, y) = (x0 + i, f.y + j);
            if of(i, j) != NONE || !(0..WIDE as i32).contains(&x) || !(0..TALL as i32).contains(&y) { continue }
            if ![(1, 0), (-1, 0), (0, 1), (0, -1)].iter().any(|(a, b)| of(i + a, j + b) & 63 == 0 && of(i + a, j + b) != NONE) { continue }
            let c = p.dots[y as usize * WIDE + x as usize] & 63;
            if (c & 3) + (c >> 2 & 3) + (c >> 4) <= 2 { p.dot(x, y, 0x25) }
        }
    }
}

/// always the same number between 0 and 1 for the same two numbers
pub fn luck(a: i32, b: i32) -> f32 {
    let mut v = (a as u32).wrapping_mul(0x9e37_79b1) ^ (b as u32).wrapping_mul(0x85eb_ca77) ^ 0x1234_5679;
    v ^= v >> 15;
    v = v.wrapping_mul(0x2c1b_3c6d);
    v ^= v >> 12;
    v = v.wrapping_mul(0x297a_2d39);
    (v ^ v >> 15) as f32 / 4_294_967_296.0
}
pub fn between(a: i32, b: i32, low: f32, high: f32) -> f32 { low + luck(a, b) * (high - low) }
pub fn wind(x: f32, t: f32) -> f32 {
    (sinf(t * 0.075 - x * 0.050) * 0.62 + sinf(t * 0.041 - x * 0.019 + 1.0) * 0.5) * (0.72 + 0.28 * sinf(t * 0.012)) + 0.18
}
pub fn rest(v: f32, n: f32) -> f32 { v - floorf(v / n) * n }

/// What the game showed: it is drawn one picture later, when the tiles for it have arrived.
#[derive(Clone)]
pub struct Moment { memory: Box<[u8; 0x2000]>, figures: Vec<u16> }

/// The room one leaves, and how far it has moved: `at` is the game's own count, `since` the pictures it has stood there.
struct Slide { old: Vec<u8>, at: u8, since: i32 }

pub struct Wide {
    pub picture: Vec<u8>,
    /// figures the game drew since the last picture (places of the objects in memory)
    pub figures: Vec<u16>,
    pub(crate) before: Option<Moment>, time: i32, shown: bool,
    pub(crate) land: Option<Box<Land>>,
    figure_colours: [u8; 16],
    /// how many of the tiles on the screen were those of the map, in percent (for the checks)
    pub same: u32,
    arena: bool,
    /// the console's list of figures in the last picture, as one number
    list: u32, still: u32,
    pub(crate) objects: Objects, pub(crate) last: Now, pub(crate) boards: Vec<(i32, i32, u8, Small)>,
    /// while one room moves away and the next comes in
    ways: Vec<Way>, way_at: (i32, usize), slide: Option<Slide>, camera: i32, blocks: Vec<u8>,
    /// the signs at the top, and what stood on them when it last changed: score, power, tries
    pub(crate) plates: Plates, pub(crate) seen: [(u32, i32); 3],
    /// tiles that show the dragon: column and row in the map, dots
    dragon: Vec<(i32, i32, [u8; 64])>,
    /// the colour in which the dragon lights up when it is hit: its body is on the screen, its head is a figure, and both have to light up together
    dragon_lit: Option<u8>,
    /// pictures since the screen last showed the room
    behind: u8,
}
impl Default for Wide { fn default() -> Self { Wide::new() } }

pub fn faded(d: u8, by: u8) -> u8 { [0, 2, 4].iter().fold(d & 0xc0, |c, s| c | (d >> s & 3).saturating_sub(by) << s) }

/// Pixels of the picture and nothing else, so that a layer can be read while it is written to.
pub struct Paper<'a> { pub dots: &'a mut [u8] }
impl Paper<'_> {
    /// All that has been drawn so far and has no distance yet is this far away (1 to 3). What is drawn over it later is near again.
    pub fn far(&mut self, how: u8) { for d in self.dots.iter_mut() { if *d < 64 { *d |= how << 6 } } }
    pub fn dot(&mut self, x: i32, y: i32, c: u8) {
        if (0..WIDE as i32).contains(&x) && (0..TALL as i32).contains(&y) { self.dots[y as usize * WIDE + x as usize] = c }
    }
    pub fn put(&mut self, s: &Small, x: f32, y: f32) { self.put_turned(s, x, y, false) }
    pub fn put_turned(&mut self, s: &Small, x: f32, y: f32, turned: bool) {
        let (x, y) = (floorf(x) as i32, floorf(y) as i32);
        if x >= WIDE as i32 || x + s.w <= 0 || y >= TALL as i32 || y + s.h <= 0 { return }
        for j in 0..s.h {
            for i in 0..s.w {
                let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize];
                if c != NONE { self.dot(x + i, y + j, c) }
            }
        }
    }
}

/// Where the picture of the game begins in its map. At the witch the game counts from 0 again, although she is at the end of the last tower.
fn camera_of(m: &[u8; 0x2000]) -> i32 {
    let c = m[0x70] as i32 | (m[0x71] as i32) << 8;
    if at_witch(m) { c + 512 } else { c }
}
fn at_witch(m: &[u8; 0x2000]) -> bool { m[0x6d] == TOWER && m[0xab] == 1 && !matches!(m[0x60], 10 | 11) }
const TOWER: u8 = 9;

/// One tile as the screen shows it, in these 16 + 16 colours. `none`: the number of a colour that is left out.
fn tile(screen: &Screen, colours: &[u8], e: u16, none: usize) -> [u8; 64] {
    let mut o = [NONE; 64];
    for (k, d) in o.iter_mut().enumerate() {
        let (x, y) = (if e & 0x200 != 0 { 7 - k % 8 } else { k % 8 }, if e & 0x400 != 0 { 7 - k / 8 } else { k / 8 });
        let t = &screen.memory[(e as usize & 511) * 32 + y * 4..][..4];
        let c = (0..4).fold(0, |c, b| c | (t[b] as usize >> (7 - x) & 1) << b);
        if c != none { *d = colours[c + if e & 0x800 != 0 { 16 } else { 0 }] & 63 }
    }
    o
}

/// states of the game in which a room is on the screen
fn in_room(state: u8) -> bool { matches!(state, 2 | 3 | 4 | 5 | 6 | 7 | 10 | 11 | 13 | 16 | 17) }

impl Wide {
    pub fn new() -> Wide {
        Wide { picture: Vec::new(), figures: Vec::new(), before: None, time: 0, shown: false, land: None, figure_colours: [0; 16], same: 0, arena: false, list: 0, still: 0, objects: Objects::new(), last: Now::Nothing, ways: Vec::new(), way_at: (0, 0), slide: None, camera: 0, blocks: Vec::new(), boards: Vec::new(), plates: Plates::new(), seen: [(0, -99); 3], dragon: Vec::new(), dragon_lit: None, behind: 0 }
    }

    /// Called when the screen shows a picture. Leaves `picture` empty where there is no new one.
    pub fn show(&mut self, memory: &[u8; 0x2000], data: &[u8; 0x40000], screen: &Screen) {
        // while the game stands still (pause, a door that opens), no figures are drawn anew: they stay where they were.
        // The same when there is nobody to be seen at all; then the console's own list of figures has changed.
        let new = !self.figures.is_empty();
        let list = (screen.settings[5] as usize & 0x7e) << 7;
        let list = screen.memory[list..list + 64].iter().take_while(|&&y| y != 208).chain(&screen.memory[list + 128..list + 192]).fold(1u32, |h, &b| (h ^ b as u32).wrapping_mul(16777619));
        let mut now = Moment { memory: Box::new(*memory), figures: core::mem::take(&mut self.figures) };
        // the game turns their order round for every other picture; here it stays the same
        now.figures.sort_unstable();
        now.figures.dedup();
        let same_list = list == self.list;
        self.list = list;
        let Some(m) = self.before.take() else { self.before = Some(now); self.picture.clear(); self.picture.resize(WIDE * TALL, 0); return };
        let state = memory[0x60];
        self.draw(&m, data, screen, state != 5);
        if !new {
            let running = state == 3;
            // (the list of the last figures drawn arrives one picture later)
            self.still += 1;
            if (same_list || self.still < 3 || !running) && !matches!(state, 1 | 18..=23) && (state > 0 || self.last == Now::Hall(41)) { now.figures = m.figures }
            if !running && in_room(state) { now.memory = m.memory }
        } else { self.still = 0 }
        self.before = Some(now);
        self.shown = !self.picture.is_empty();
    }

    /// The arena of a boss: its picture is not made from a map. Tells whether it is on the screen.
    fn arena(&mut self, m: &[u8; 0x2000], screen: &Screen) -> bool {
        let Some(l) = &mut self.land else { return false };
        l.over.clear();
        l.signs.clear();
        if m[0xab] != 1 { return false }
        l.add(ARENA);
        let Some(room) = l.room(ARENA) else { return false };
        let at = |k: usize| screen.memory[0x3800 + k * 2] as u16 | (screen.memory[0x3801 + k * 2] as u16) << 8;
        let good = room.tiles.iter().enumerate().filter(|(k, &t)| at(*k) & 0x7ff == t & 0x7ff).count();
        if good * 100 < room.tiles.len() * 45 { return false }
        let mut over = Vec::new();
        let colours = &m[FULL..FULL + 32];
        for (k, &t) in room.tiles.iter().enumerate() {
            let e = at(k);
            if e & 0xfff == t & 0xfff { continue }
            let (mut new, old) = (tile(screen, colours, e, 99), tile(screen, colours, t, 99));
            for (n, o) in new.iter_mut().zip(old) { if *n == o { *n = NONE } }
            over.push((k as i32 % 32, k as i32 / 32, new));
        }
        l.over = over;
        l.enter(ARENA);
        true
    }

    /// The new scenery for this room, if there is any.
    fn fetch(&mut self, m: &[u8; 0x2000], screen: &Screen) -> bool {
        let (level, room) = (m[0x6d] as usize, m[0x90] as usize);
        if self.land.as_ref().map_or(true, |l| l.world != level) { self.land = Land::new(level).map(Box::new) }
        self.arena = self.arena(m, screen);
        if self.arena { return true }
        let Some(l) = &mut self.land else { return false };
        // the number of the next room comes before its map
        if l.now != room && !l.is_map_of(room, &m[MAP..MAP + LONG]) && l.is_map_of(l.now, &m[MAP..MAP + LONG]) { return true }
        l.enter(room);
        l.room(room).is_some()
    }

    /// Is the room on the screen? Compares the tiles with what its map says, in percent.
    fn is_level(&self, m: &[u8; 0x2000], screen: &Screen) -> u32 {
        let camera = camera_of(m) as usize;
        let (mut all, mut good) = (0, 0);
        for cy in 0..10 {
            for cx in 1..15 {
                let cell = (camera >> 4) + cx;
                let b = m[MAP + (cell * ROWS + cy).min(LONG - 1)] as usize & 127;
                let x = (cell * 16) as i32 - camera as i32;
                let column = ((x as u8).wrapping_sub(screen.settings[8]) >> 3) as usize;
                let e = 0x3800 + cy * 2 * 64 + (column & 31) * 2;
                all += 1;
                if (screen.memory[e], screen.memory[e + 1] & 7) == (m[BLOCKS + b * 8], m[BLOCKS + b * 8 + 1] & 7) { good += 1 }
            }
        }
        good * 100 / all
    }

    /// The dragon of the last tower is no figure: the game puts it straight onto the screen. What the screen shows there and the map does not know, is the dragon.
    fn dragon(&mut self, m: &[u8; 0x2000], screen: &Screen) {
        self.dragon_lit = None;
        if m[0x6d] != TOWER || m[0x90] != 0 || m[0xab] == 1 && !matches!(m[0x60], 10 | 11) { self.dragon.clear(); return }
        // (at the edges the screen is only just being written)
        if m[0x60] == 3 {
            let camera = camera_of(m);
            let mut colours = [0u8; 32];
            colours.copy_from_slice(&m[FULL..FULL + 32]);
            // hit: the console let the wall behind it light up, here it is the dragon
            let lit = screen.colours[3] != colours[3] && screen.settings[1] & 0x40 != 0;
            self.dragon_lit = lit.then_some(screen.colours[3]);
            if lit { for c in [4, 5, 18] { if colours[c] == 0 { colours[c] = screen.colours[3] } } }
            for x in (0..256).map(|x| x - camera % 8 + 16).step_by(8).take(30) {
                for y in 0..20 {
                    let c = camera + x;
                    let b = m[MAP + ((c >> 4) as usize * ROWS + (y >> 1) as usize).min(LONG - 1)] as usize & 127;
                    let q = BLOCKS + b * 8 + ((y & 1) * 2 + (c >> 3 & 1)) as usize * 2;
                    let at = 0x3800 + y as usize * 64 + ((x as u8).wrapping_sub(screen.settings[8]) >> 3) as usize * 2;
                    let (is, should) = (screen.memory[at] as u16 | (screen.memory[at + 1] as u16) << 8, m[q] as u16 | (m[q + 1] as u16) << 8);
                    let here = (c >> 3, y);
                    self.dragon.retain(|d| (d.0, d.1) != here);
                    if (is ^ should) & 0x7ff != 0 { self.dragon.push((here.0, here.1, tile(screen, &colours, is, if is & 0x800 != 0 { 0 } else { 3 }))) }
                }
            }
        }
        if let Some(l) = &mut self.land { l.over.clone_from(&self.dragon) }
    }

    fn draw(&mut self, moment: &Moment, data: &[u8; 0x40000], screen: &Screen, moving: bool) {
        let m = &*moment.memory;
        if screen.settings[1] & 0x40 == 0 || screen.colours.iter().all(|&c| c == 0) {
            // between two pictures the screen is black
            self.picture.clear();
            self.picture.resize(WIDE * TALL, 0);
            return;
        }
        if !matches!(m[0x60], 6 | 7) { self.slide = None } else if self.last == Now::Room && self.sliding(moment, data, screen) { return }
        let mut now = self.what(m, screen);
        // while the next thing is being fetched, what was there before is still on the screen
        if now == Now::Nothing && !in_room(m[0x60]) { now = self.last }
        if now == Now::Nothing || now == Now::Room {
            now = Now::Room;
            if !self.fetch(m, screen) { self.picture.clear(); return }
            self.same = if self.arena { 100 } else { self.is_level(m, screen) };
            // (for a moment the map can be ahead of the screen)
            if self.same < 50 { self.behind += 1; if self.behind > 2 || self.last != Now::Room { self.picture.clear() } return }
            self.behind = 0;
            if !self.arena { self.dragon(m, screen) }
        } else { self.arena = false; self.same = 100 }
        self.last = now;
        if moving { self.time = self.time.wrapping_add(1) & 0x3f_ffff }
        // fading: the console takes the same amount from every colour
        let full = &m[FULL..FULL + 32];
        let witch = now == Now::Room && at_witch(m);
        let fits = |f: u8| screen.colours.iter().zip(full).skip(if witch { 16 } else { 0 }).flat_map(|(&now, &full)| [0, 2, 4].map(|s| (now >> s & 3, full >> s & 3))).filter(|&(now, full)| full > 0 && full.saturating_sub(f) == now).count();
        let mut fade = 0;
        for f in 1..4 { if fits(f) > fits(fade) { fade = f } }
        self.figure_colours.copy_from_slice(&full[16..]);
        if fade == 0 { self.figure_colours.copy_from_slice(&screen.colours[16..]) }
        let mut picture = core::mem::take(&mut self.picture);
        picture.resize(WIDE * TALL, 0);
        let mut figures = figures(moment, data, screen, &self.figure_colours, &self.objects, self.time as usize);
        if let (Some(lit), true) = (self.dragon_lit, now == Now::Room && !self.arena) {
            for f in figures.iter_mut().filter(|f| f.who.kind == 0x71) { for d in f.dots.dots.iter_mut().filter(|d| **d == 0) { *d = lit } }
        }
        if now == Now::Room && !self.arena && m[0x60] == 3 { self.edges(&mut figures, m) } else if m[0x60] != 5 { self.ways.clear(); self.way_at.1 = 99 }
        if now == Now::Room {
            let Some(land) = &mut self.land else { return };
            let camera = if self.arena { 0 } else { camera_of(m) };
            let number = land.now;
            if m[0x60] == 3 { self.camera = camera; self.blocks.clear(); self.blocks.extend_from_slice(&m[MAP..MAP + LONG]) }
            let own = if self.arena { land.room(number).map(|r| r.map.clone()) } else { None };
            // when the witch comes, the light goes out in steps; the console left nothing but black behind the figures
            let light = |c: &[u8]| c[..16].iter().map(|c| ((c & 3) + (c >> 2 & 3) + (c >> 4 & 3)) as usize).sum::<usize>();
            let dark = if !witch || fade > 0 { 0 } else { let (is, was) = (light(&screen.colours), light(full)); if is * 10 >= was * 9 { 0 } else if is * 10 >= was * 4 { 1 } else { 2 } };
            let there: &[Figure] = if dark > 0 { &[] } else { &figures };
            land.scene(&mut picture, number, own.as_deref().unwrap_or(&m[MAP..MAP + LONG]), camera, there, self.time);
            if dark > 0 {
                for d in picture.iter_mut() { *d = faded(*d, dark); if dark > 1 && *d & 60 == 0 { *d &= 0xc0 } }
                if let Some((shift, left, _)) = land.stage(number, camera) { people(&mut Paper { dots: &mut picture }, &figures, shift, left, &Roots::new(0, core::iter::empty())) }
            }
            self.bar(&mut Paper { dots: &mut picture }, m, false);
        } else { self.hall(&mut picture, now, m, screen, &figures) }
        if fade > 0 { for d in picture.iter_mut() { *d = faded(*d & 63, fade) | *d & 0xc0 } }
        self.picture = picture;
    }
    /// What comes and goes at the edges of the console's picture, 32 dots inside of this one.
    fn edges(&mut self, figures: &mut Vec<Figure>, m: &[u8; 0x2000]) {
        const EDGE: i32 = (WIDE as i32 - 256) / 2;
        let camera = camera_of(m);
        let room = m[0x90] as usize;
        let (moved, fresh) = (camera - self.way_at.0, self.way_at.1 != room);
        if fresh || moved.abs() > 16 { self.ways.clear() }
        self.way_at = (camera, room);
        for w in self.ways.iter_mut() { if w.gone > 0 { w.gone += 1; w.x += w.speed - moved as f32 } else { w.gone = 1 } }
        for f in figures.iter_mut().filter(|f| f.who.ix >= 0x300) {
            let wide = f.dots.w;
            match self.ways.iter_mut().find(|w| w.who.ix == f.who.ix) {
                // still there
                Some(w) if w.gone == 1 && w.who.kind == f.who.kind && (w.who.at - f.who.at).abs() < 32 => {
                    let step = (f.who.at - w.who.at + moved) as f32;
                    w.speed += (step - w.speed) * 0.2;
                    w.off -= w.off.clamp(-3.0, 3.0);
                    (w.who, w.gone, w.y, w.wide) = (f.who, 0, f.y, wide);
                    f.x += w.off as i32;
                    w.x = f.x as f32;
                }
                // new: does it come in at an edge?
                old => {
                    let off = if fresh { 0 } else if f.who.at >= 246 { (256 + EDGE - f.x).max(0) } else if f.who.at <= 2 { (-EDGE - wide - f.x).min(0) } else { 0 };
                    f.x += off;
                    let w = Way { who: f.who, x: f.x as f32, y: f.y, wide, off: off as f32, speed: 0.0, gone: 0 };
                    if let Some(o) = old { *o = w } else { self.ways.push(w) }
                }
            }
        }
        for w in self.ways.iter_mut().filter(|w| w.gone == 1) {
            let way = if w.who.at <= 6 { -1.0 } else if w.who.at >= 250 { 1.0 } else { w.gone = 255; continue };
            w.speed = way * (w.speed * way).max(2.0);
            w.x += w.speed - moved as f32;
        }
        self.ways.retain(|w| w.gone == 0 || w.gone < 60 && w.x < (256 + EDGE) as f32 && w.x > (-EDGE - w.wide) as f32);
        for w in self.ways.iter().filter(|w| w.gone > 0) {
            if let Some((s, _, _, _)) = self.objects.find(m[0x6d] as usize, w.who.kind, w.who.list, self.time as usize + (w.who.ix & 0x1fff) as usize / 32 * 5) {
                figures.push(Figure { x: w.x as i32, y: w.y, dots: s.clone(), front: None, who: w.who });
            }
        }
    }
    /// The room moves up or down and the next one follows, 180 lines in 72 pictures. The console moved its map by whole tiles; here it is smooth.
    fn sliding(&mut self, moment: &Moment, data: &[u8; 0x40000], screen: &Screen) -> bool {
        let m = &*moment.memory;
        let Some(land) = &mut self.land else { return false };
        self.time = self.time.wrapping_add(1) & 0x3f_ffff;
        if self.slide.is_none() {
            let (number, map) = (land.now, core::mem::take(&mut self.blocks));
            if self.arena || map.is_empty() || land.room(number).is_none() { return false }
            let mut old = vec![0; WIDE * TALL];
            land.scene(&mut old, number, &map, self.camera, &[], self.time);
            self.blocks = map;
            self.slide = Some(Slide { old, at: 255, since: 0 });
        }
        let Some(slide) = &mut self.slide else { return false };
        // 1: the next room is above this one
        let above = m[0x91] == 1;
        let number = if m[0xab] == 1 { ARENA } else { m[0x90] as usize };
        let (mut camera, mut far) = (self.camera, 0);
        let mut picture = core::mem::take(&mut self.picture);
        picture.resize(WIDE * TALL, 0);
        if m[0x60] == 7 {
            land.enter(number);
            let own = if number == ARENA { land.room(number).map(|r| r.map.clone()) } else { None };
            camera = if number == ARENA { 0 } else { camera_of(m) };
            land.scene(&mut picture, number, own.as_deref().unwrap_or(&m[MAP..MAP + LONG]), camera, &[], self.time);
            if m[0x13a] != slide.at { slide.at = m[0x13a]; slide.since = 0 } else { slide.since = (slide.since + 1).min(2) }
            let step = if above { 0x17 - slide.at as i8 as i32 } else { slide.at as i32 };
            far = (TALL as i32 * (step * 3 + slide.since) / 72).clamp(0, TALL as i32);
        }
        let (far, all) = (far as usize * WIDE, WIDE * TALL);
        if above {
            picture.copy_within(all - far..all, 0);
            picture[far..].copy_from_slice(&slide.old[..all - far]);
        } else {
            picture.copy_within(0..far, all - far);
            picture[..all - far].copy_from_slice(&slide.old[far..]);
        }
        self.figure_colours.copy_from_slice(&screen.colours[16..]);
        let figures = figures(moment, data, screen, &self.figure_colours, &self.objects, self.time as usize);
        let mut p = Paper { dots: &mut picture };
        if let Some((shift, left, _)) = land.stage(if m[0x60] == 7 { number } else { land.now }, camera) { people(&mut p, &figures, shift, left, &Roots::new(0, core::iter::empty())) }
        self.bar(&mut p, m, false);
        self.picture = picture;
        true
    }
    pub(crate) fn time(&self) -> i32 { self.time }
    pub(crate) fn land_ref(&self) -> Option<&Land> { self.land.as_deref() }
}

/// A figure of the moment; x is counted from the left edge of the console's picture.
pub struct Figure { pub x: i32, pub y: i32, pub dots: Small, pub front: Option<Small>, who: Who }
/// Which thing of the game it is: its place in memory, its kind, its picture in the game's list, and where the game has it.
#[derive(Clone, Copy)]
struct Who { ix: u16, kind: u16, list: u16, at: i32 }
/// The console let things come and go at the edges of its narrower picture. Here they come in from the edge of the wide one, and go on until they are out of it.
struct Way { who: Who, x: f32, y: i32, wide: i32, off: f32, speed: f32, gone: u8 }
/// Every figure of the moment, the first is in front.
fn figures(moment: &Moment, data: &[u8; 0x40000], screen: &Screen, colours: &[u8; 16], objects: &Objects, time: usize) -> Vec<Figure> {
    let get = |a: usize| if a >= 0x8000 { data[7 * 0x4000 + (a & 0x3fff)] } else { data[a] };
    let mut o = Vec::new();
    for &ix in &moment.figures {
        let i = ix as usize & 0x1fff;
        if i + 32 > 0x2000 { continue }
        let m = &moment.memory[i..i + 32];
        if m[1] & 1 != 0 { continue }
        let animation = m[2] as usize | (m[3] as usize) << 8;
        let q = animation + 4 * m[5] as usize + 2 * m[9] as usize;
        if animation == 0 || q >= 0xbfff { continue }
        let list = get(q) as usize | (get(q + 1) as usize) << 8;
        if list >= 0xbf80 { continue }
        let n = get(list) as usize;
        if n == 0 || n > 40 { continue }
        let parts: Vec<(i32, i32, usize)> = (0..n).map(|k| { let e = list + 2 + 3 * k; (get(e) as i8 as i32, get(e + 1) as i8 as i32, get(e + 2) as usize) }).collect();
        let (x0, x1) = (parts.iter().map(|p| p.1).min().unwrap(), parts.iter().map(|p| p.1).max().unwrap());
        let (y0, y1) = (parts.iter().map(|p| p.0).min().unwrap(), parts.iter().map(|p| p.0).max().unwrap());
        let (w, h) = (x1 - x0 + 8, y1 - y0 + 16);
        let x = m[0x0d] as i32 + 256 * (m[0x13] as i8 as i32) + x0;
        let y = m[0x0b] as i32 + 256 * (m[0x12] as i8 as i32) + y0 + 1 + TOP;
        // Mickey and what belongs to him have numbers of their own
        let kind = m[0] as u16 | if i < 0x300 { 0x100 } else { 0 };
        let who = Who { ix: i as u16, kind, list: list as u16, at: x - x0 };
        if i >= 0x300 {
            if let Some((s, dx, dy, front)) = objects.find(moment.memory[0x6d] as usize, kind, list as u16, time + i / 32 * 5) {
                o.push(Figure { x: x + dx, y: y + dy, dots: s.clone(), front: front.cloned(), who });
                continue;
            }
        }
        let mut dots = vec![NONE; (w * h) as usize];
        for &(dy, dx, t) in parts.iter().rev() {
            let t = (t + if screen.settings[6] & 4 != 0 { 256 } else { 0 }) & !1;
            for y in 0..16 {
                for x in 0..8 {
                    let c = screen.dot_of((t * 32 + y * 4) & 0x3fff, 7 - x);
                    if c != 0 { dots[((dy - y0 + y as i32) * w + dx - x0 + x as i32) as usize] = colours[c] }
                }
            }
        }
        o.push(Figure { x, y, dots: Small { w, h, dots }, front: None, who });
    }
    o
}
