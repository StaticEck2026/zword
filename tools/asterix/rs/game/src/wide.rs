//! The first level as a wide picture (320 x 180) with new scenery: layers that move at different speeds, plants that
//! bend in the wind, leaves, birds and ships that go their own way. The rules of the game know nothing of this; it
//! only looks at the game's variables and draws the figures from the tiles the game has put on the screen.
use crate::{land::Land, objects::Objects, screen::Screen, screens::Screens};
use alloc::{boxed::Box, vec, vec::Vec};
use crate::plates::{Places, Plates};
use libm::{floorf, powf, rintf, sinf};

pub const WIDE: usize = 320;
pub const TALL: usize = 180;
static SCENERY: &[u8] = include_bytes!("../data/hd.dat");
pub const NONE: u8 = 255;
const MAP: usize = 0x0a00;
const PLAYER: usize = 0x200;
/// the colours of the level when nothing is faded
const COLOURS: [u8; 16] = [0x00, 0x3f, 0x07, 0x15, 0x2a, 0x39, 0x30, 0x0e, 0x05, 0x09, 0x04, 0x00, 0x01, 0x06, 0x0a, 0x1b];
// places in the list of small pictures (tools/pack.py)
const SHIP: usize = 0;
const BOAT: usize = 1;
const OX: usize = 2;
const BOAR: usize = 4;
const GULL: usize = 6;
const BUTTERFLY: usize = 9;
const LEAF: usize = 17;
const BIRD: usize = 37;
const BLOOM: usize = 40;
const CLOUD: usize = 50;
const FAR_CLOUD: usize = 57;
const TORCH: usize = 62;
const STAND: usize = 66;
const BAT: usize = 67;
const STONE: usize = 70;
const COBBLE: usize = 71;
const OLD_STONE: usize = 76;
const NEAR_BAT: usize = 79;
const DOOR: usize = 82;
/// the figure that carries people through the air
/// the tile with which the game covers a room when one enters or leaves it
const COVER: u16 = 0x1bf;
pub const DARK_DOOR: u16 = 0x100;
pub const fn rgb(v: u32) -> u8 { ((v >> 22 & 3) | (v >> 14 & 3) << 2 | (v >> 6 & 3) << 4) as u8 }

pub struct Reader { pub b: Vec<u8>, pub at: usize }
impl Reader {
    pub fn u8(&mut self) -> usize { self.at += 1; self.b[self.at - 1] as usize }
    pub fn u16(&mut self) -> usize { self.u8() | self.u8() << 8 }
    pub fn i16(&mut self) -> i32 { self.u16() as u16 as i16 as i32 }
    pub fn take(&mut self, n: usize) -> Vec<u8> { self.at += n; self.b[self.at - n..self.at].to_vec() }
    pub fn f32(&mut self) -> f32 { f32::from_bits((self.u16() | self.u16() << 16) as u32) }
    fn part(n: usize) -> Reader {
        let w = |i: usize| u32::from_le_bytes([SCENERY[i], SCENERY[i + 1], SCENERY[i + 2], SCENERY[i + 3]]) as usize;
        let (a, l) = (w(4 + 8 * n), w(8 + 8 * n));
        Reader { b: miniz_oxide::inflate::decompress_to_vec_zlib(&SCENERY[a..a + l]).unwrap_or_default(), at: 0 }
    }
}
#[derive(Clone)]
pub struct Small { pub w: i32, pub h: i32, pub dots: Vec<u8> }
struct Layer { w: usize, dots: Vec<u8> }
struct Blade { x: i32, y: i32, k: f32, h: f32, colour: u8 }
struct Flower { x: i32, y: i32, h: i32, colour: usize, big: usize, front: bool }
struct Tree { x: f32, y: f32, w: f32, front: bool }
struct Room {
    number: usize, cave: bool, w: i32, pad: i32, layers: Vec<Layer>, ground: Vec<u8>, plants: Vec<u8>, blades: [Vec<Blade>; 2], roots: Roots,
    flowers: Vec<Flower>, trees: Vec<Tree>, woods: Vec<[f32; 4]>, smoke: Vec<[f32; 2]>, torches: Vec<[i32; 2]>, drips: Vec<[i32; 3]>,
    /// the blocks of the room as they are at first, column by column
    map: Vec<u8>,
}
impl Room {
    /// how far the figures stand to the right in the picture, which column is at its left edge, and where they stand in the grass
    fn stage(&self, camera: i32) -> (i32, i32, &Roots) {
        let left = (camera - 32).clamp(-self.pad, (self.w - self.pad - WIDE as i32).max(-self.pad));
        (camera - left, left + self.pad, &self.roots)
    }
    fn load(number: usize) -> Room {
        let mut r = Reader::part(number + 1);
        let cave = r.u8() != 0;
        let w = r.u16() as i32;
        let pad = r.u16() as i32;
        let n = r.u8();
        let layers = (0..n).map(|_| { let w = r.u16(); Layer { w, dots: r.take(w * TALL) } }).collect();
        let ground = r.take(w as usize);
        let n = r.u16();
        let plants = r.take(n);
        let mut blades = [Vec::new(), Vec::new()];
        for list in blades.iter_mut() {
            let n = r.u16() | r.u16() << 16;
            list.reserve(n);
            for _ in 0..n { list.push(Blade { x: r.u16() as i32, y: r.u8() as i32, k: r.u8() as f32, h: r.u8() as f32, colour: r.u8() as u8 }) }
        }
        let n = r.u16();
        let flowers = (0..n).map(|_| Flower { x: r.i16(), y: r.i16(), h: r.u8() as i32, colour: r.u8(), big: r.u8(), front: r.u8() != 0 }).collect();
        let n = r.u16();
        let trees = (0..n).map(|_| Tree { x: r.i16() as f32, y: r.i16() as f32, w: r.i16() as f32, front: r.i16() != 0 }).collect();
        let n = r.u16();
        let woods = (0..n).map(|_| [r.i16() as f32, r.i16() as f32, r.i16() as f32, r.i16() as f32]).collect();
        let n = r.u16();
        let smoke = (0..n).map(|_| [r.i16() as f32, r.i16() as f32]).collect();
        let n = r.u16();
        let torches = (0..n).map(|_| [r.i16(), r.i16()]).collect();
        let n = r.u16();
        let drips = (0..n).map(|_| [r.i16(), r.i16(), r.i16()]).collect();
        let n = r.u16();
        let map = r.take(n);
        let roots = Roots::new(w as usize, blades[1].iter().filter(|b| b.k == 1.0).map(|b| (b.x, b.y)));
        Room { number, cave, w, pad, layers, ground, plants, blades, roots, flowers, trees, woods, smoke, torches, drips, map }
    }
}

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
    }
    for f in figures { if let Some(s) = &f.front { p.put(s, (f.x + shift) as f32, f.y as f32) } }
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
struct Moment { memory: Box<[u8; 0x2000]>, figures: Vec<u16> }

pub struct Wide {
    pub picture: Vec<u8>,
    /// figures the game drew since the last picture (places of the objects in memory), the first in front
    pub figures: Vec<u16>,
    small: Vec<Small>, sky: Vec<u8>, blocks: Vec<u16>, rooms: Vec<Box<Room>>,
    /// the last picture of a room without the status bar
    scene: Vec<u8>,
     before: Option<Moment>, time: i32, shown: bool,
    /// how far the door at the end is open, in dots
    door: i32,
    number: usize,
    /// the other worlds
    land: Option<Box<Land>>,
    /// the colours of the scenery when nothing is faded
    colours: [u8; 16],
    figure_colours: [u8; 16], /// from the status bar: face and bone; kept for when the game has covered them
    icons: [Small; 2],
    /// how many of the tiles on the screen were those of the map, in percent (for the checks)
    pub same: u32,
    /// the console's list of figures in the last picture, as one number
    list: u32,
    /// the map of the room in that picture
    left_map: Vec<u8>,
    objects: Objects, screens: Screens,
    /// the signs at the top, and what stood on them when it last changed: score, energy, bones
    plates: Plates, seen: [(u32, i32); 3] }
impl Default for Wide { fn default() -> Self { Wide::new() } }

pub fn faded(d: u8, by: u8) -> u8 { [0, 2, 4].iter().fold(0, |c, s| c | (d >> s & 3).saturating_sub(by) << s) }

/// Pixels of the picture and nothing else, so that a layer can be read while it is written to.
pub struct Paper<'a> { pub dots: &'a mut [u8] }
impl Paper<'_> {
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
    fn layer(&mut self, l: &Layer, x: i32) {
        for y in 0..TALL {
            let row = &l.dots[y * l.w..(y + 1) * l.w];
            for (i, d) in self.dots[y * WIDE..(y + 1) * WIDE].iter_mut().enumerate() {
                let q = x + i as i32;
                if q >= 0 && (q as usize) < l.w && row[q as usize] != NONE { *d = row[q as usize] }
            }
        }
    }
    /// plants bend more at the top than at the root; hanging ones the other way round
    fn bent(&mut self, l: &Layer, x: i32, root: impl Fn(usize) -> f32, strength: f32, reach: f32, t: f32) {
        let mut wave = [0.0; WIDE];
        let mut base = [0.0; WIDE];
        for i in 0..WIDE { wave[i] = wind((x + i as i32) as f32, t) * strength; base[i] = root((x + i as i32).clamp(0, l.w as i32 - 1) as usize) }
        for y in 0..TALL {
            for i in 0..WIDE {
                let high = ((base[i] - y as f32) / reach).clamp(0.0, 1.2);
                let q = x + i as i32 - if high == 0.0 { 0 } else { rintf(wave[i] * high) as i32 };
                if q < 0 || q as usize >= l.w { continue }
                let c = l.dots[y * l.w + q as usize];
                if c != NONE { self.dots[y * WIDE + i] = c }
            }
        }
    }
}

impl Wide {
    pub fn new() -> Wide {
        let mut r = Reader::part(0);
        let n = r.u16();
        let small = (0..n).map(|_| { let w = r.u8(); let h = r.u8(); Small { w: w as i32, h: h as i32, dots: r.take(w * h) } }).collect();
        let sky = r.take(WIDE * TALL);
        let blocks = (0..512).map(|_| r.u16() as u16).collect();
        Wide { picture: Vec::new(), figures: Vec::new(), small, sky, blocks, rooms: Vec::new(), scene: Vec::new(), before: None, time: 0, shown: false, door: 0, number: 99, land: None, colours: COLOURS, figure_colours: [0; 16], icons: core::array::from_fn(|_| Small { w: 0, h: 0, dots: Vec::new() }), same: 0, list: 0, left_map: Vec::new(), objects: Objects::new(), screens: Screens::new(), plates: Plates::new(), seen: [(0, -99); 3] }
    }

    /// Called when the screen shows a picture. Leaves `picture` empty where the level is not on the screen.
    pub fn show(&mut self, memory: &[u8; 0x2000], data: &[u8; 0x80000], screen: &Screen) {
        // while the game stands still (pause, a door that opens), no figures are drawn anew: they stay where they were.
        // The same when there is nobody to be seen at all; then the console's own list of figures has changed.
        let new = !self.figures.is_empty();
        let list = (screen.settings[5] as usize & 0x7e) << 7;
        let list = screen.memory[list..list + 64].iter().take_while(|&&y| y != 208).chain(&screen.memory[list + 128..list + 192]).fold(1u32, |h, &b| (h ^ b as u32).wrapping_mul(16777619));
        let mut now = Moment { memory: Box::new(*memory), figures: core::mem::take(&mut self.figures) };
        let same_list = list == self.list;
        self.list = list;
        let Some(mut m) = self.before.take() else { self.before = Some(now); self.picture.clear(); return };
        let paused = matches!(memory[0x60], 14 | 15);
        // the number of the next room comes a moment before its map
        let same_world = self.land.as_ref().map_or(0, |l| l.world) == m.memory[0x90] as usize;
        if self.shown && same_world && m.memory[0x92] != self.number as u8 && !self.is_map_of(m.memory[0x92] as usize, &m.memory[MAP..MAP + 1440]) && self.is_map_of(self.number, &m.memory[MAP..MAP + 1440]) { m.memory[0x92] = self.number as u8 }
        // the pages for score, map and story fill the screen with the tile that covers a room: that is not the level
        let on = !matches!(memory[0x60], 1 | 5 | 11 | 13 | 17) && self.draw(&m, data, screen, !paused, !new && memory[0x60] == 3);
        if !new {
            let running = memory[0x60] == 3;
            if same_list || !running { now.figures = m.figures }
            if !running { now.memory = m.memory }
        }
        self.before = Some(now);
        // outside of the rounds there are pictures of their own
        if on { self.screens.leave() } else if memory[0x60] == 3 || !self.screens.draw(memory[0x60], screen, &mut self.picture) { self.picture.clear() }
        self.shown = on;
    }

    /// Are these the rooms for which there is new scenery? Fetches it if it is not there yet.
    fn fetch(&mut self, m: &[u8; 0x2000]) {
        let (world, room) = (m[0x90] as usize, m[0x92] as usize);
        if world == 0 { self.land = None; self.colours = COLOURS; return }
        if self.land.as_ref().map_or(true, |l| l.world != world) { self.rooms.clear(); self.land = Land::new(world).map(Box::new) }
        if let Some(l) = &mut self.land {
            l.enter(room);
            if let Some(s) = l.style() { self.colours = s.colours }
        }
    }
    fn knows(&self, m: &[u8; 0x2000]) -> bool {
        match &self.land { None => m[0x90] == 0 && m[0x92] < 6, Some(l) => l.world == m[0x90] as usize && l.room(m[0x92] as usize).is_some() }
    }
    /// Is this the map of that room (but for the few blocks that change while one plays)?
    fn is_map_of(&self, number: usize, map: &[u8]) -> bool {
        let room = match &self.land { None => self.rooms.iter().find(|r| r.number == number).map(|r| &r.map[..]), Some(l) => l.room(number).map(|r| &r.map[..]) };
        room.is_some_and(|r| r.iter().zip(map).filter(|(a, b)| (**a ^ **b) & 127 != 0).count() * 8 < r.len())
    }
    fn blocks(&self) -> &[u16] { self.land.as_ref().and_then(|l| l.style()).map_or(&self.blocks, |s| &s.blocks) }

    /// Is the level on the screen? Compares the tiles with what the map of the room says.
    fn is_level(&self, m: &[u8; 0x2000], screen: &Screen) -> u32 {
        if !self.knows(m) { return 0 }
        let blocks = self.blocks();
        let camera = m[0x71] as usize | (m[0x72] as usize) << 8;
        let (mut all, mut good, mut covered) = (0, 0, 0);
        for cy in 1..10 {
            for cx in 1..15 {
                let cell = (camera >> 4) + cx;
                let b = m[(MAP + cell * 10 + cy).min(0x1fff)] as usize & 127;
                let x = (cell * 16) as i32 - camera as i32;
                let column = ((x as u8).wrapping_sub(screen.settings[8]) >> 3) as usize;
                let e = 0x3800 + (4 + cy * 2) * 64 + (column & 31) * 2;
                let tile = screen.memory[e] as u16 | (screen.memory[e + 1] as u16) << 8;
                all += 1;
                if tile & 0x1ff == COVER { covered += 1; continue }
                if tile & 0x7ff == blocks[b * 4] & 0x7ff { good += 1 }
            }
        }
        if good == 0 && !self.shown || good * 2 < all && !matches!(m[0x60], 2 | 3 | 6 | 14 | 15) { return 0 }
        (good + covered) * 100 / all
    }

    fn draw(&mut self, moment: &Moment, data: &[u8; 0x80000], screen: &Screen, moving: bool, still: bool) -> bool {
        let m = &*moment.memory;
        let dark = screen.settings[1] & 0x40 == 0 || screen.colours.iter().all(|&c| c == 0);
        if dark {
            // between two rooms the screen is black: stay wide if it was wide
            if self.shown { self.picture.clear(); self.picture.resize(WIDE * TALL, 0) }
            return self.shown;
        }
        if matches!(m[0x60], 2 | 3 | 6 | 14 | 15) { self.fetch(m) }
        self.same = self.is_level(m, screen);
        let mut slide = None;
        if self.same == 0 && !matches!(m[0x60], 2 | 3 | 6 | 14 | 15) { return false }
        if self.same < 60 || still {
            slide = self.slide(m, screen);
            if slide.is_none() && self.same < 60 { return false }
        }
        let number = m[0x92] as usize;
        if number != self.number && slide.is_none() { self.number = number; self.door = 0 }
        // the rooms one can reach from here are unpacked at once, while the screen is still covered
        let world = self.land.is_some();
        let near: &[usize] = match number { 0 | 1 | 4 => &[1, 0, 4], _ => &[3, 2, 5] };
        if !world && self.rooms.iter().all(|r| r.number != number) { self.rooms.clear(); self.rooms = near.iter().map(|&n| Box::new(Room::load(n))).collect() }
        let door = if world { self.watch_doors(m, screen); None } else { self.watch_door(m, screen) };
        if moving { self.time = self.time.wrapping_add(1) & 0x3f_ffff }
        // fading: the console takes the same amount from every colour
        // (some rooms also let single colours change to and fro: what most of the colours say counts)
        let fits = |f: u8| screen.colours[1..16].iter().zip(&self.colours[1..]).flat_map(|(&now, &full)| [0, 2, 4].map(|s| (now >> s & 3, full >> s & 3))).filter(|&(now, full)| full > 0 && full.saturating_sub(f) == now).count();
        let mut fade = 0;
        for f in 1..4 { if fits(f) > fits(fade) { fade = f } }
        // where the lights go out only the scenery turns dark: the figures keep their bright colours and the bar can still be read
        let apart = fade > 0 && screen.colours[17..].iter().any(|c| [0, 2, 4].iter().any(|s| c >> s & 3 == 3));
        if fade == 0 || apart || self.figure_colours[1..].iter().all(|&c| c == 0) { self.figure_colours.copy_from_slice(&screen.colours[16..]) }

        let mut picture = core::mem::take(&mut self.picture);
        picture.resize(WIDE * TALL, 0);
        let camera = m[0x71] as i32 | (m[0x72] as i32) << 8;
        if slide.is_none() {
            let figures = figures(moment, data, screen, &self.figure_colours, &self.objects, self.time as usize);
            if let Some(l) = &mut self.land { l.scene(&mut picture, number, &m[MAP..MAP + 1440], camera, &figures, self.time) }
            else { self.scene(&mut picture, number, &m[MAP..MAP + 1440], camera, &figures, door) }
            self.scene.clear();
            self.scene.extend_from_slice(&picture);
            self.left_map.clear();
            self.left_map.extend_from_slice(&m[MAP..MAP + 1440]);
            if apart {
                let mut lit = vec![NONE; WIDE * TALL];
                let stage = match &self.land { Some(l) => l.stage(number, camera), None => self.rooms.iter().find(|r| r.number == number).map(|r| r.stage(camera)) };
                if let Some((shift, left, roots)) = stage { people(&mut Paper { dots: &mut lit }, &figures, shift, left, roots) }
                for (d, l) in picture.iter_mut().zip(&lit) { if *d != *l { *d = faded(*d, fade) } }
            }
        } else if let (Some(slide), true) = (slide, self.scene.len() == picture.len()) {
            // through a well: the old room moves away and the other one follows it, 8 dots for each picture
            let other = if number != self.number { number } else { self.beside(number, slide) };
            if let Some(l) = &mut self.land {
                let map = if number != self.number { m[MAP..MAP + 1440].to_vec() } else { l.room(other).map(|r| r.map.clone()).unwrap_or_default() };
                l.scene(&mut picture, other, &map, camera, &[], self.time);
            } else {
                let map = self.rooms.iter().find(|r| r.number == other).map(|r| r.map.clone()).unwrap_or_default();
                self.scene(&mut picture, other, &map, camera, &[], None);
            }
            let (from, by) = (20 * WIDE, slide.unsigned_abs() as usize * 8 * WIDE);
            if slide >= 0 {
                let end = picture.len();
                picture.copy_within(from..from + by, end - by);
                picture[..end - by].copy_from_slice(&self.scene[by..]);
            } else {
                let end = picture.len();
                picture.copy_within(end - by.., from);
                picture[from + by..].copy_from_slice(&self.scene[from..end - by]);
            }
        }
        let mut p = Paper { dots: &mut picture };
        self.bar(&mut p, m, screen, slide.is_none() && (fade == 0 || apart));
        self.curtain(&mut p, screen);
        if fade > 0 && (!apart || slide.is_some()) { for d in picture.iter_mut() { *d = faded(*d, fade) } }
        self.picture = picture;
        true
    }

    /// Draws a room with everything in it, without the status bar.
    fn scene(&self, picture: &mut [u8], number: usize, map: &[u8], camera: i32, figures: &[Figure], door: Option<(i32, i32)>) {
        let Some(room) = self.rooms.iter().find(|r| r.number == number) else { return };
        let mut p = Paper { dots: picture };
        let (shift, from, roots) = room.stage(camera);
        // left edge of the picture, counted from the left edge of the room
        let left = from - room.pad;
        let cells = Cells { map, left, small: &self.small, room };
        let me = figures.iter().find(|f| f.object == PLAYER as u16).map(|f| (f.x + shift + f.dots.w / 2, f.y + f.dots.h / 2));
        let v = View { t: self.time as f32, n: self.time, cam: left + room.pad, small: &self.small, sky: &self.sky, room };
        if room.cave { v.behind_cave(&mut p) } else { v.behind_forest(&mut p) }
        if let Some((x, y)) = door {
            // the door slides up behind its arch
            let leaf = &self.small[DOOR];
            for j in self.door..leaf.h {
                for i in 0..leaf.w {
                    let c = leaf.dots[(j * leaf.w + i) as usize];
                    let to = leaf.dots[((j - self.door) * leaf.w + i) as usize];
                    if c != NONE && to != NONE { p.dot(x - left + i, y + j - self.door, c) }
                }
            }
        }
        cells.draw(&mut p, false);
        if room.cave { v.drips(&mut p); v.bats(&mut p) }
        v.flowers(&mut p, false);
        v.grass(&mut p, 0);
        v.flying(&mut p);
        // what carries people lies behind them, its grass grows in front of their feet
        people(&mut p, figures, shift, from, roots);
        cells.draw(&mut p, true);
        v.in_front(&mut p, me);
    }

    /// The room above or below: in the first world the two halves of a pair, later on the next room is above, the one before below.
    fn beside(&self, number: usize, slide: i32) -> usize { if self.land.is_none() { number ^ 1 } else if slide > 0 { number.wrapping_sub(1) } else { number + 1 } }

    fn watch_doors(&mut self, m: &[u8; 0x2000], screen: &Screen) {
        let camera = m[0x71] as i32 | (m[0x72] as i32) << 8;
        let tile = |x: i32, y: i32| -> Option<u16> {
            let sx = x * 8 - camera;
            if !(8..240).contains(&sx) || !(0..20).contains(&y) { return None }
            let column = ((sx as u8).wrapping_sub(screen.settings[8]) >> 3) as usize;
            let e = 0x3800 + (4 + y as usize) * 64 + (column & 31) * 2;
            let t = screen.memory[e] as u16 | (screen.memory[e + 1] as u16 & 1) << 8;
            if t == COVER { None } else { Some(t) }
        };
        if let Some(l) = &mut self.land { l.watch(&tile) }
    }

    /// Down or up a well: how many rows of tiles the picture has moved towards the other room (down: more than 0).
    /// The number of the room and its map are those of the room left behind or already those of the next one.
    fn slide(&self, m: &[u8; 0x2000], screen: &Screen) -> Option<i32> {
        if !self.shown || !self.knows(m) || self.land.is_none() && m[0x92] > 3 { return None }
        let number = m[0x92] as usize;
        let arrived = number != self.number;
        let there = |s: i32| -> Option<(&[u8], &[u16])> {
            let other = self.beside(number, s);
            // the room left behind is as the player has left it
            if arrived { return if other == self.number { Some((&self.left_map[..], match &self.land { None => &self.blocks[..], Some(l) => &l.style_of(other)?.blocks[..] })) } else { None } }
            match &self.land {
                None => self.rooms.iter().find(|r| r.number == other).map(|r| (&r.map[..], &self.blocks[..])),
                Some(l) => Some((&l.room(other)?.map[..], &l.style_of(other)?.blocks[..])),
            }
        };
        let own = self.blocks();
        let camera = m[0x71] as usize | (m[0x72] as usize) << 8;
        let block = |map: &[u8], blocks: &[u16], cell: usize, row: usize| blocks[(map.get(cell * 10 + row / 2).copied().unwrap_or(0) as usize & 127) * 4 + (row & 1) * 2] & 0x7ff;
        let mut best = (0, 0);
        for s in (0..=20i32).flat_map(|s| [s, -s]) {
            let mut good = 0;
            let Some((map, blocks)) = (if s == 0 { Some((&m[MAP..MAP + 1440], own)) } else { there(s) }) else { continue };
            for row in 0..20i32 {
                for cx in 1..15 {
                    let cell = (camera >> 4) + cx;
                    let column = (((cell * 16) as i32 - camera as i32) as u8).wrapping_sub(screen.settings[8]) >> 3;
                    let e = 0x3800 + (4 + row as usize) * 64 + (column as usize & 31) * 2;
                    let tile = screen.memory[e] as u16 | (screen.memory[e + 1] as u16) << 8;
                    let from = row + s;
                    let want = if (0..20).contains(&from) { block(&m[MAP..MAP + 1440], own, cell, from as usize) } else { block(map, blocks, cell, from.rem_euclid(20) as usize) };
                    if tile & 0x7ff == want { good += 1 }
                }
            }
            if good > best.0 { best = (good, s) }
        }
        if best.0 < if arrived { 170 } else { 220 } { return None }
        match best.1 { 0 => None, s if !arrived => Some(s), s if s < 0 => Some(s + 20), s => Some(s - 20) }
    }

    /// The game covers a room with a paper that bears the player's name and opens it from the middle.
    fn curtain(&self, p: &mut Paper, screen: &Screen) {
        let is_covered = |column: usize| { let e = 0x3800 + 4 * 64 + column * 2; screen.memory[e] as u16 | (screen.memory[e + 1] as u16 & 1) << 8 == COVER };
        let covered = (0..32).filter(|&c| is_covered(c)).count();
        if covered == 0 { return }
        let mut usual = Box::new([0u8; 256 * 192]);
        screen.draw(&mut usual);
        let paper = screen.colours[16 + screen.dot_of(COVER as usize * 32, 0)];
        let open = (32 - covered as i32) * 5;
        for y in 0..TALL as i32 {
            for x in 0..WIDE as i32 {
                if (x - 160).abs() < open || x == 160 - open { continue }
                let sx = x - 32;
                // beside the console's picture there is only paper
let there = (8..248).contains(&sx) && is_covered(((sx as u8).wrapping_sub(screen.settings[8]) >> 3) as usize);
                p.dot(x, y, if there { usual[((y + 6) * 256 + sx) as usize] } else { paper });
            }
        }
    }

    /// Finds the door of the room and how far the game has opened it.
    fn watch_door(&mut self, m: &[u8; 0x2000], screen: &Screen) -> Option<(i32, i32)> {
        let place = (0..1440).find(|&i| m[MAP + i] & 127 == 96)?;
        let (x, y) = ((place / 10 * 16) as i32, (place % 10) as i32);
        let camera = m[0x71] as i32 | (m[0x72] as i32) << 8;
        if x >= camera && x + 32 <= camera + 248 {
            let column = (((x + 8 - camera) as u8).wrapping_sub(screen.settings[8]) >> 3) as usize;
            let tile = |row: i32| { let e = 0x3800 + (4 + y * 2 + row) as usize * 64 + column * 2; screen.memory[e] as u16 | (screen.memory[e + 1] as u16 & 1) << 8 };
            let open = (1..6).rev().take_while(|&r| tile(r) == DARK_DOOR).count() as i32;
            let to = open * 48 / 5;
            if (1..6).all(|r| tile(r) != COVER) { self.door += (to - self.door).clamp(-1, 1) * if (to - self.door).abs() > 10 { 2 } else { 1 } }
        }
        Some((x, 20 + y * 16))
    }

    /// The status bar: the game's own digits and faces on signs of the village.
    fn bar(&mut self, p: &mut Paper, m: &[u8; 0x2000], screen: &Screen, whole: bool) {
        let bright = self.figure_colours;
        let scenery = self.colours;
        let colour = |c: usize, how: u8| screen_colour(&bright, &scenery, c, how);
        let entry = |x: usize, y: usize| { let e = 0x3800 + y * 64 + x * 2; (screen.memory[e] as usize | (screen.memory[e + 1] as usize & 1) << 8, screen.memory[e + 1]) };
        let dot = |x: usize, y: usize| {
            let (tile, how) = entry(x >> 3, y >> 3);
            let c = screen.dot_of(tile * 32 + if how & 4 != 0 { 7 - (y & 7) } else { y & 7 } * 4, if how & 2 != 0 { x & 7 } else { 7 - (x & 7) });
            colour(c, how)
        };
        // a small picture of the bar without the black around it
        let cut = |x0: usize, y0: usize, w: usize, h: usize| {
            let mut a: Vec<u8> = (0..w * h).map(|i| dot(x0 + i % w, y0 + i / w)).collect();
            let mut next: Vec<usize> = (0..w * h).filter(|i| (i % w == 0 || i % w == w - 1 || i / w == 0 || i / w == h - 1) && a[*i] == 0).collect();
            while let Some(i) = next.pop() {
                if a[i] != 0 { continue }
                a[i] = NONE;
                if i % w > 0 { next.push(i - 1) }
                if i % w < w - 1 { next.push(i + 1) }
                if i >= w { next.push(i - w) }
                if i + w < w * h { next.push(i + w) }
            }
            Small { w: w as i32, h: h as i32, dots: a }
        };
        let figure_colours = self.figure_colours;
        let seen = |x: usize, y: usize| { let t = entry(x, y).0; t != COVER as usize && t != 0x100 };
        if whole && seen(1, 0) && seen(1, 2) && seen(24, 1) && seen(29, 1) {
            self.icons = [cut(8, 0, 16, 16), cut(8, 16, 16, 16)];
        }
        let number = |p: &mut Paper, value: u32, digits: u32, x: i32, y: i32, c: (u8, u8)| {
            for pass in 0..2 {
                for k in 0..digits {
                    let v = (value >> (4 * (digits - 1 - k)) & 15).min(9) as usize;
                    for i in 0..64i32 {
                        let tile = if v == 0 { 0x19c } else { 0x1a4 + v };
                        if match screen.dot_of(tile * 32 + (i as usize >> 3) * 4, 7 - (i as usize & 7)) { c if c == 0 || figure_colours[c] & 0x2a != 0x2a => true, _ => false } { continue }
                        let (px, py) = (x + k as i32 * 8 + (i & 7), y + (i >> 3));
                        if pass == 1 { p.dot(px, py, if i >> 3 < 4 { c.0 } else { c.1 }) } else { for d in 0..9 { p.dot(px + d % 3 - 1, py + d / 3 - 1, rgb(0x550000)) } p.dot(px + 1, py + 2, rgb(0x550000)) }
                    }
                }
            }
        };
        let (white, cream, shine, gold) = (rgb(0xFFFFFF), rgb(0xFFFFAA), rgb(0xFFFF55), rgb(0xFFAA00));
        let now = |a: usize| m[a] as i32;
        let (energy, most, left) = (now(0x9a), now(0x9b).clamp(1, 6), (m[0xa3] as u32 & 15) << 8 | m[0xa2] as u32);
        let mut score = 0;
        for k in (0..7).rev() { score = score << 4 | (m[0xc0 + k] & 15) as u32 }
        // what has just changed catches the eye for a moment
        let t = self.time;
        let since = |k: usize, v: u32, better: bool, seen: &mut [(u32, i32); 3]| { if v != seen[k].0 { let more = (v > seen[k].0) == better; seen[k] = (v, if more { t } else { -99 }) } (t - seen[k].1) as u32 };
        let points = since(0, score, true, &mut self.seen);
        let hurt = since(1, energy as u32, false, &mut self.seen);
        let found = since(2, m[0x9f] as u32, true, &mut self.seen);
        let at = Places::new(m[0x90] as usize, m[0x9d] > 9, most);
        self.plates.draw(&mut p.dots[..], at);
        p.put(&self.icons[0], 5.0, 4.0);
        if m[0x9d] > 9 { number(p, if m[0x9d] > 0x0f { m[0x9d] as u32 } else { 0x10 + m[0x9d] as u32 - 10 }, 2, 32, 8, (white, cream)) } else { number(p, m[0x9d] as u32, 1, 31, 8, (white, cream)) }
        for k in 0..most {
            // the last heart beats; one that has just been lost blinks
            let whole = k < energy || k == energy && hurt < 40 && hurt / 5 % 2 == 0;
            let big = energy == 1 && k == 0 && matches!(t as u32 % 44, 0..=5 | 10..=15);
            p.put(&crate::plates::heart(whole, big), (at.hearts + 5 + at.step * k) as f32, 7.0)
        }
        if let Some(b) = self.objects.first(0x16) { p.put(b, (at.bones + 4) as f32, 4.0) } else { p.put(&self.icons[1], (at.bones + 3) as f32, 4.0) }
        number(p, m[0x9f] as u32, 2, at.bones + 21, if found < 6 { 7 } else { 8 }, if found < 12 { (white, shine) } else { (white, cream) });
        number(p, score, 7, at.score + 3, if points < 5 { 7 } else { 8 }, if points < 10 { (white, shine) } else { (shine, gold) });
        // what he carries, as on the boards where he found it
        let potion = match m[0x8b] { 1 => 3, 2 => 0x1d, 3 => 0x1e, 4 => 0x1f, _ => 0 };
        for (k, kind) in [potion, if m[0x8c] != 0 { 2 } else { 0 }].into_iter().enumerate() {
            if kind != 0 { if let Some(s) = self.objects.first(kind) { p.put(&off_the_board(s), (crate::plates::SLOTS[k] + 3) as f32, 6.0) } }
        }
        p.put(&crate::plates::hourglass((left >> 8) * 100 + (left >> 4 & 15) * 10 + (left & 15), t), (crate::plates::CLOCK + 5) as f32, 5.0);
        number(p, left, 3, crate::plates::CLOCK + 17, 8, if left < 0x50 && t / 12 % 2 == 0 { (rgb(0xFF5555), rgb(0xFF0000)) } else { (white, cream) });
    }
}
/// the picture on a small wooden board without the board
fn off_the_board(s: &Small) -> Small {
    let dot = |i: i32| s.dots.get(((i / 12 + 2) * s.w + i % 12 + 2) as usize).copied().unwrap_or(NONE);
    let ground = dot(0);
    Small { w: 12, h: 12, dots: (0..144).map(|i| if dot(i) == ground { NONE } else { dot(i) }).collect() }
}

/// The bar uses the background's colours; the figures' colours are the second half.
fn screen_colour(figures: &[u8; 16], scenery: &[u8; 16], c: usize, how: u8) -> u8 { if c == 0 { 0 } else if how & 8 != 0 { figures[c] } else { scenery[c] } }

/// A figure of the moment; x is counted from the left edge of the console's picture.
pub struct Figure { pub object: u16, pub x: i32, pub y: i32, pub dots: Small, pub front: Option<Small> }
/// Every figure of the moment, the first is in front.
fn figures(moment: &Moment, data: &[u8; 0x80000], screen: &Screen, colours: &[u8; 16], objects: &Objects, time: usize) -> Vec<Figure> {
    let get = |a: usize| if a >= 0x8000 { data[7 * 0x4000 + (a & 0x3fff)] } else { data[a] };
    let mut o = Vec::new();
    for &ix in &moment.figures {
        let i = ix as usize & 0x1fff;
        if i + 32 > 0x2000 { continue }
        let m = &moment.memory[i..i + 32];
        let animation = m[2] as usize | (m[3] as usize) << 8;
        let q = animation + 4 * m[5] as usize + 2 * m[8] as usize;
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
        let y = m[0x0b] as i32 + 192 * (m[0x12] as i8 as i32) + y0 + 1 - 12;
        let kind = m[0] as u16 | if i < 0x340 { 0x100 } else { 0 };
        if i >= 0x240 {
            if let Some((s, dx, dy, front)) = objects.find(moment.memory[0x90] as usize, kind, list as u16, time + i / 32 * 5) {
                o.push(Figure { object: ix & 0x1fff, x: x + dx, y: y + dy, dots: s.clone(), front: front.cloned() });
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
        o.push(Figure { object: ix & 0x1fff, x, y, dots: Small { w, h, dots }, front: None });
    }
    o
}

/// Stone blocks and wells: they can be broken or stand in front of the player, so they are drawn from the living map.
struct Cells<'a> { map: &'a [u8], left: i32, small: &'a [Small], room: &'a Room }
impl Cells<'_> {
    fn draw(&self, p: &mut Paper, front: bool) {
        let columns = (self.room.w - 2 * self.room.pad) / 16;
        for cx in (self.left.max(0) >> 4)..=((self.left + WIDE as i32) >> 4).min(columns - 1) {
            for cy in 0..10 {
                let at = |y: i32| if y < 0 { 0 } else { self.map.get((cx * 10 + y) as usize).map_or(0, |b| b & 127) };
                let b = at(cy);
                let which = match b {
                    31 if !front => match (cx * 7 + cy * 5 + cx * cy) % 4 { 0 => STONE, k => OLD_STONE + k as usize - 1 },
                    29 | 30 if !front => COBBLE + (b as usize - 29) + if at(cy - 1) == b { 2 } else { 0 },
                    109 | 110 => COBBLE + (b as usize - 109) + if at(cy - 1) == b { 2 } else { 0 },
                    _ => continue,
                };
                p.put(&self.small[which], (cx * 16 - self.left) as f32, (20 + cy * 16) as f32);
            }
        }
    }
}

struct View<'a> { t: f32, n: i32, cam: i32, small: &'a [Small], sky: &'a [u8], room: &'a Room }
impl View<'_> {
    fn layer(&self, i: usize) -> &Layer { &self.room.layers[i] }

    fn behind_forest(&self, p: &mut Paper) {
        let (t, cam) = (self.t, self.cam as f32);
        let s = self.small;
        p.dots.copy_from_slice(self.sky);
        for (k, y) in [70.0, 58.0, 78.0, 64.0, 74.0].into_iter().enumerate() { p.put(&s[FAR_CLOUD + k], rest(100.0 + k as f32 * 97.0 + t * 0.05 - cam * 0.02, 470.0) - 60.0, y) }
        for (k, (y, v)) in [(26.0, 0.16), (52.0, 0.11), (12.0, 0.2), (40.0, 0.13), (60.0, 0.09), (22.0, 0.18), (48.0, 0.12)].into_iter().enumerate() {
            p.put(&s[CLOUD + k], rest(10.0 + k as f32 * 104.0 + t * v - cam * 0.05, 720.0) - 130.0, y)
        }
        for k in 0..9 {
            let (a, b, v, ph) = (luck(k, 1) * 420.0, between(k, 2, 24.0, 74.0), between(k, 3, 0.25, 0.6), (luck(k, 4) * 40.0) as i32);
            let q = self.n + ph;
            let wing = if q / 60 % 3 != 0 { [0, 1, 2, 1][(q / 7 % 4) as usize] } else { 1 };
            p.put(&s[GULL + wing], rest(a + t * v - cam * 0.12, 400.0) - 30.0, b + sinf(t * 0.02 + ph as f32) * 3.0);
        }
        // the sea, with a ship that sails on whether anyone moves or not
        let sea = cam * 0.10;
        p.layer(self.layer(0), sea as i32);
        let x = rest(158.0 + t * 0.2 - sea, 560.0) - 60.0;
        p.put(&s[SHIP], x, 92.0 + if sinf(t * 0.06) > 0.3 { 1.0 } else { 0.0 });
        for k in 0..5 {
            if (self.n / 9 + k) % 3 != 0 {
                let (wx, wy) = (floorf(x) as i32 - 3 - k * 5, 112 + (k & 1));
                p.dot(wx, wy, rgb(if k & 1 != 0 { 0xFFFFFF } else { 0xAAFFFF }));
                if k & 1 != 0 { p.dot(wx + 1, wy, rgb(0xFFFFFF)) }
            }
        }
        p.put(&s[BOAT], rest(286.0 - t * 0.055 - sea, 470.0) - 30.0, 99.0 + if sinf(t * 0.05 + 2.0) > 0.0 { 1.0 } else { 0.0 });
        let near = cam * 0.22;
        for (a, q) in self.room.smoke.iter().enumerate() {
            if !(-40.0..WIDE as f32 + 40.0).contains(&(q[0] - near)) { continue }
            for j in 0..6 {
                let u = rest(t * 0.0042 + j as f32 / 6.0 + a as f32 * 0.13, 1.0);
                let r = 1 + (u * 4.0) as i32;
                let (x, y) = ((q[0] - near + sinf(u * 5.0 + a as f32) * 2.5 + u * 8.0) as i32, (q[1] - u * 27.0) as i32);
                for dy in -r..=r {
                    for dx in -r..=r {
                        if dx * dx + dy * dy <= r * r && (u < 0.45 || (x + dx + y + dy) & 1 == 0) && (u < 0.75 || (y + dy) & 1 == 0) {
                            p.dot(x + dx, y + dy, rgb(if dy <= 0 { 0xFFFFFF } else { 0xAAAAAA }))
                        }
                    }
                }
            }
        }
        p.layer(self.layer(1), near as i32);
        p.put(&s[OX + (self.n / 10 & 1) as usize], rest(210.0 + t * 0.16 - near, 620.0) - 60.0, 131.0);
        let woods = cam * 0.42;
        p.layer(self.layer(2), woods as i32);
        for (j, q) in self.room.woods.iter().enumerate() {
            let j = j as i32;
            if !(-20.0..WIDE as f32 + 20.0).contains(&(q[0] - woods)) { continue }
            let per = between(j, 900, 300.0, 700.0) as i32;
            let v = self.n + (luck(j, 901) * per as f32) as i32;
            let (c, u) = (v / per, (v % per) as f32);
            let y = q[1] + 4.0 + u * 0.3;
            if y < q[3] {
                let x = (q[0] + between(c, j, -1.0, 1.0) * q[2] + sinf(u * 0.07) * 4.0 - woods) as i32;
                p.dot(x, y as i32, [rgb(0xAAFF00), rgb(0x55AA00), rgb(0xFFAA55), rgb(0xFFFF55)][(luck(c, j + 50) * 4.0) as usize & 3]);
                p.dot(x + 1, y as i32, rgb(0x55AA00));
            }
        }
        let x = WIDE as f32 + 30.0 - ((self.n + 120) % 900) as f32 * 1.9;
        if x > -30.0 { p.put(&s[BOAR + (self.n / 5 & 1) as usize], x, 134.0 - sinf(t * 0.3).abs_() * 2.0) }
        let near = (cam * 0.7) as i32;
        p.layer(self.layer(3), near);
        let plants = &self.room.plants;
        p.bent(self.layer(4), near, |x| plants[x.min(plants.len() - 1)] as f32, 1.7, 24.0, t);
        p.layer(self.layer(5), near);
        p.layer(self.layer(6), self.cam);
        self.leaves(p, false);
        p.layer(self.layer(7), self.cam);
    }

    fn behind_cave(&self, p: &mut Paper) {
        let (t, cam) = (self.t, self.cam as f32);
        let s = self.small;
        p.dots.fill(0);
        p.layer(self.layer(0), (cam * 0.12) as i32);
        for k in 0..5 {
            let (v, ph) = (between(k, 11, 0.35, 0.8), luck(k, 12) * 500.0);
            let x = rest(ph + t * v * if k & 1 == 0 { 1.0 } else { -1.0 } - cam * 0.2, 460.0) - 60.0;
            p.put(&s[BAT + [0, 1, 2, 1][((self.n / 4 + k * 3) % 4) as usize]], x, between(k, 13, 46.0, 96.0) + sinf(t * 0.05 + ph) * 9.0 + sinf(t * 0.021 + ph) * 6.0);
        }
        p.layer(self.layer(1), (cam * 0.38) as i32);
        // torches: a warm, unsteady light on the rock behind
        for (k, q) in self.room.torches.iter().enumerate() {
            let (x, y) = (q[0] - self.cam, q[1]);
            if !(-60..WIDE as i32 + 60).contains(&x) { continue }
            let r = 34.0 + sinf(t * 0.31 + k as f32 * 2.0) * 1.6 + sinf(t * 0.83 + k as f32) * 1.2;
            for dy in -36..=36i32 {
                for dx in -36..=36i32 {
                    let (px, py) = (x + dx, y + 3 + dy);
                    if !(0..WIDE as i32).contains(&px) || !(0..TALL as i32).contains(&py) { continue }
                    let d = (dx * dx + dy * dy) as f32 / (r * r);
                    const MIXED: [u8; 16] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
                    let mix = MIXED[((py & 3) * 4 + (px + self.cam & 3)) as usize] as f32 / 16.0;
                    let light = (1.0 - d) * 1.75 - mix;
                    if light <= 0.0 { continue }
                    let c = &mut p.dots[py as usize * WIDE + px as usize];
                    let (mut red, mut green, mut blue) = (*c & 3, *c >> 2 & 3, *c >> 4 & 3);
                    red = (red + if light > 1.12 { 2 } else { 1 }).min(3);
                    if light > 0.85 { green = (green + 1).min(3) }
                    if light > 0.3 { blue = blue.saturating_sub(1) }
                    *c = red | green << 2 | blue << 4;
                }
            }
        }
        p.layer(self.layer(2), self.cam);
        for (k, q) in self.room.torches.iter().enumerate() {
            let (x, y) = ((q[0] - self.cam) as f32, q[1] as f32);
            p.put(&s[STAND], x - 2.0, y + 5.0);
            p.put(&s[TORCH + ((self.n / 5 + k as i32) & 3) as usize], x - 3.0, y - 2.0);
            // sparks
            for j in 0..2 {
                let u = rest(t * 0.013 + j as f32 * 0.5 + k as f32 * 0.37, 1.0);
                if u < 0.7 { p.dot((x + sinf(u * 9.0 + j as f32 * 3.0) * 4.0) as i32, (y - 3.0 - u * 26.0) as i32, rgb(if u < 0.35 { 0xFFFF55 } else { 0xFF5500 })) }
            }
        }
        // roots hang from the ceiling: their ends swing
        let l = self.layer(3);
        let mut turn = [0.0; WIDE];
        for i in 0..WIDE { turn[i] = wind((self.cam + i as i32) as f32 * 0.6, t * 0.7) }
        for y in 0..TALL {
            for i in 0..WIDE {
                let q = self.cam + i as i32 - rintf(turn[i] * ((y as f32 - 24.0) / 34.0).clamp(0.0, 1.4) * 1.5) as i32;
                if q < 0 || q as usize >= l.w { continue }
                let c = l.dots[y * l.w + q as usize];
                if c != NONE { p.dots[y * WIDE + i] = c }
            }
        }
        p.layer(self.layer(4), self.cam);
    }

    /// nearer bats: some flutter through the hall, from time to time a whole swarm comes by
    fn bats(&self, p: &mut Paper) {
        let t = self.t;
        let wing = |k: i32, speed: i32| [0, 1, 2, 1][((self.n / speed + k * 3) % 4) as usize];
        for k in 0..3 {
            let (v, ph) = (between(k, 61, 0.7, 1.3), luck(k, 62) * 900.0);
            let right = k & 1 == 0;
            let x = rest(ph + t * v * if right { 1.0 } else { -1.0 } - self.cam as f32 * 0.8, 780.0) - 60.0;
            let y = between(k, 63, 40.0, 84.0) + sinf(t * 0.047 + ph) * 15.0 + sinf(t * 0.113 + ph) * 5.0;
            p.put_turned(&self.small[NEAR_BAT + wing(k, 4)], x, y, !right);
        }
        let u = (self.n % 1130) as f32;
        let right = self.n / 1130 & 1 == 0;
        for k in 0..9 {
            let way = u * between(k, 71, 1.9, 2.6) - luck(k, 72) * 130.0;
            let x = if right { way - 20.0 } else { WIDE as f32 + 10.0 - way };
            let y = 92.0 - way * 0.12 + between(k, 73, -26.0, 22.0) + sinf(u * 0.13 + luck(k, 74) * 6.0) * 6.0;
            p.put_turned(&self.small[if k % 3 == 0 { NEAR_BAT } else { BAT } + wing(k, 3)], x, y, !right);
        }
    }

    /// water that drips from the ceiling
    fn drips(&self, p: &mut Paper) {
        for (k, q) in self.room.drips.iter().enumerate() {
            let k = k as i32;
            let x = q[0] - self.cam;
            if !(-4..WIDE as i32 + 4).contains(&x) { continue }
            let per = between(k, 21, 110.0, 260.0) as i32;
            let u = ((self.n + (luck(k, 22) * per as f32) as i32) % per) as f32;
            let fall = q[1] as f32 + if u < 40.0 { 0.0 } else { (u - 40.0) * (u - 40.0) * 0.045 };
            let end = q[2] as f32 - 1.0;
            if fall < end {
                p.dot(x, fall as i32, rgb(0x55AAFF));
                p.dot(x, fall as i32 + 1, rgb(0xAAFFFF));
            } else {
                let since = u - 40.0 - libm::sqrtf((end - q[1] as f32).max(0.0) / 0.045);
                if since < 9.0 { let w = 1 + (since / 3.0) as i32; let up = if since < 5.0 { 2 } else { 1 }; p.dot(x - w, end as i32 - up + 1, rgb(0xAAFFFF)); p.dot(x + w, end as i32 - up + 1, rgb(0xAAFFFF)) }
            }
        }
    }

    fn grass(&self, p: &mut Paper, front: usize) {
        let list = &self.room.blades[front];
        // the blades are kept in the order in which they were sown, not from left to right
        for b in list {
            let x = b.x - self.cam;
            if !(-8..WIDE as i32 + 8).contains(&x) { continue }
            let q = b.k / b.h;
            p.dot(x + rintf(wind(b.x as f32, self.t) * q * libm::sqrtf(q) * (b.h * 0.42 + 0.5)) as i32, b.y, b.colour);
        }
    }

    /// grass on something that moves: `which` tells one from another
    fn tuft(&self, p: &mut Paper, which: i32, x: i32, y: i32) {
        for k in 0..34 {
            if luck(which, 80 + k) > 0.8 { continue }
            let h = 2 + (luck(which, 120 + k) * 3.6) as i32;
            for j in 0..h {
                let q = j as f32 / h as f32;
                let dx = rintf(wind((which + k) as f32, self.t) * q * (h as f32 * 0.42 + 0.5)) as i32;
                p.dot(x - 1 + k + dx, y - j, rgb(if j == h - 1 { 0xAAFF00 } else if j == 0 && k % 3 == 0 { 0x005500 } else { 0x55AA00 }));
            }
        }
    }

    fn flowers(&self, p: &mut Paper, front: bool) {
        for f in &self.room.flowers {
            let x = f.x - self.cam;
            if f.front != front || !(-10..WIDE as i32 + 10).contains(&x) { continue }
            let w = wind(f.x as f32, self.t);
            let mut dx = 0;
            for k in 0..f.h {
                dx = rintf(w * powf(k as f32 / f.h as f32, 1.4) * f.h as f32 * 0.34) as i32;
                let (sx, sy) = (x + dx, f.y - 1 - k);
                p.dot(sx, sy, rgb(if k % 3 != 0 { 0x005500 } else { 0x55AA00 }));
                if k == f.h / 3 {
                    p.dot(sx - 1, sy, rgb(0x55AA00)); p.dot(sx - 2, sy - 1, rgb(0x55AA00));
                    p.dot(sx + 1, sy, rgb(0x005500)); p.dot(sx + 2, sy - 1, rgb(0x005500));
                }
            }
            let b = &self.small[BLOOM + f.colour * 2 + f.big];
            p.put(b, (x + dx - b.w / 2) as f32, (f.y - 1 - f.h - b.h / 2) as f32);
        }
    }

    /// leaves fall from the trees at random and stay on the ground for a moment
    fn leaves(&self, p: &mut Paper, front: bool) {
        let ground = |x: f32| self.room.ground[(x as i32).clamp(0, self.room.w - 1) as usize] as f32;
        for (j, tree) in self.room.trees.iter().enumerate() {
            let sx = tree.x - self.cam as f32;
            if tree.front != front || !(-120.0..WIDE as f32 + 120.0).contains(&sx) { continue }
            for k in 0..11 {
                let id = j as i32 * 31 + k;
                let per = between(id, 31, 230.0, 520.0) as i32;
                let v = self.n + (luck(id, 32) * per as f32) as i32 + 300;
                let (c, u) = (v / per * 1000 + id, (v % per) as f32);
                let (x0, y0) = (tree.x + between(c, 41, -1.0, 1.0) * tree.w, tree.y - between(c, 42, 2.0, 26.0));
                let (fall, wide, ph, drift) = (between(c, 43, 0.34, 0.62), between(c, 44, 3.0, 9.0), luck(c, 45) * 6.0, between(c, 46, -0.22, 0.03));
                let leaf = LEAF + (luck(c, 47) * 5.0) as usize * 4;
                let place = |u: f32| (x0 + sinf(u * 0.055 + ph) * wide + u * drift, y0 + u * fall);
                let (x, y) = place(u);
                if y < ground(x) - 2.0 {
                    p.put(&self.small[leaf + ((u * 0.11 + ph) as i32 & 3) as usize], x - self.cam as f32, y);
                    continue;
                }
                if ground(x) > 185.0 { continue }
                // where did it land?
                let down = (ground(x) - 2.0 - y0) / fall;
                if u - down > 70.0 { continue }
                let (x, _) = place(down);
                if ground(x) <= 185.0 { p.put(&self.small[leaf], x - self.cam as f32, ground(x) - 2.0) }
            }
        }
    }

    /// butterflies outside, glow-worms in the caves
    fn flying(&self, p: &mut Paper) {
        let t = self.t;
        let n = self.room.w / 88;
        for k in 0..n {
            let (x, ph) = (between(k, 51, 20.0, self.room.w as f32 - 20.0), luck(k, 52) * 9.0);
            let sx = x + sinf(t * 0.014 + ph) * 15.0 + sinf(t * 0.04 + ph) * 5.0 - self.cam as f32;
            if !(-5.0..WIDE as f32 + 5.0).contains(&sx) { continue }
            let g = self.room.ground[x as usize] as f32;
            let y = (if g > 185.0 { 130.0 } else { g }) - between(k, 53, 14.0, 34.0) + sinf(t * 0.027 + ph * 2.0) * 8.0;
            if !self.room.cave {
                p.put(&self.small[BUTTERFLY + (luck(k, 54) * 4.0) as usize * 2 + (self.n / 4 & 1) as usize], sx, y);
            } else if sinf(t * 0.045 + ph * 3.0) > -0.2 {
                let (x, y) = (sx as i32, y as i32);
                p.dot(x, y, rgb(0xFFFFAA));
                if sinf(t * 0.045 + ph * 3.0) > 0.4 { for (a, b) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { p.dot(x + a, y + b, rgb(0xAAFF00)) } }
            }
        }
    }

    fn in_front(&self, p: &mut Paper, me: Option<(i32, i32)>) {
        if !self.room.cave {
            // the crowns become see-through around the player
            let l = self.layer(8);
            let me = me.filter(|m| m.1 < 104);
            for y in 0..TALL {
                for i in 0..WIDE {
                    let q = self.cam as usize + i;
                    if q >= l.w { break }
                    let c = l.dots[y * l.w + q];
                    if c == NONE { continue }
                    if let (Some((mx, my)), true) = (me, y <= 62) {
                        let d = (i as i32 - mx).pow(2) + (y as i32 - my).pow(2);
                        if d <= 15 * 15 || d <= 26 * 26 && (i + y) & 1 != 0 { continue }
                    }
                    p.dots[y * WIDE + i] = c;
                }
            }
        }
        self.flowers(p, true);
        self.grass(p, 1);
        if !self.room.cave { self.leaves(p, true) }
        let last = self.room.layers.len() - 1;
        p.bent(self.layer(last), (self.cam as f32 * 1.35) as i32, |_| TALL as f32, if self.room.cave { 1.2 } else { 2.4 }, 20.0, self.t);
        if self.room.cave { return }
        for (k, (of, v, y, right)) in [(560, 1.9, 40.0, true), (549, 1.9, 47.0, true), (545, 1.9, 35.0, true), (200, 2.2, 58.0, false), (188, 2.2, 52.0, false)].into_iter().enumerate() {
            let k = k as i32;
            let u = ((self.n + of) % 620) as f32;
            let x = if right { -20.0 + u * v } else { WIDE as f32 + 10.0 - u * v };
            if (-20.0..WIDE as f32 + 10.0).contains(&x) { p.put_turned(&self.small[BIRD + [0, 1, 2, 1][((self.n + k * 5) / 5 & 3) as usize]], x, y + sinf(u * 0.045 + k as f32) * 5.0, !right) }
        }
    }
}
trait Abs { fn abs_(self) -> f32; }
impl Abs for f32 { fn abs_(self) -> f32 { if self < 0.0 { -self } else { self } } }
