//! Everything outside of the rounds as wide pictures (320 x 180): story, title, menu, map, the cards before a round, score, game over, ending.
//! The game goes on drawing its own picture into the console's memory. A few of its tiles say which picture that is; the new scenery is
//! drawn in its place and what lives in the old one (writing, people, things that change) is taken over dot by dot.
use crate::{land::{list, Mover, Sheet, Swarm}, screen::Screen, wide::*};
use alloc::{boxed::Box, vec, vec::Vec};

static SCREENS: &[u8] = include_bytes!("../data/screens.dat");
fn part(n: usize) -> Reader {
    let w = |i: usize| u32::from_le_bytes([SCREENS[i], SCREENS[i + 1], SCREENS[i + 2], SCREENS[i + 3]]) as usize;
    let (a, l) = (w(8 + 8 * n), w(12 + 8 * n));
    Reader { b: miniz_oxide::inflate::decompress_to_vec_zlib(&SCREENS[a..a + l]).unwrap_or_default(), at: 0 }
}

/// a tile the picture is known by: where it is on the map, what the map says there, how its dots look
struct Cell { at: usize, tile: u16, look: u32 }
/// a part of the old picture that is taken over; `how`: 1 ink, 2 with a shadow, 3 only the dots of the mask, 4 with a dark edge, 5 the same without the colour of the ground, 6 the figures in it are ink
struct Piece { x: usize, y: usize, w: usize, h: usize, dx: i32, dy: i32, how: u8, without: u32, only: usize }
/// when a part of the new picture is to be seen; `colour`: 255 or the colour that must differ from the ground
struct Mark { cells: Vec<Cell>, not: bool, colour: u8 }
struct Entry { states: u32, dx: i32, dy: i32, up: i32, under: usize, edged: bool, brown: bool, full: u8, cells: Vec<Cell>, pieces: Vec<Piece>, marks: Vec<Mark> }
struct Scene { number: usize, sky: Vec<u8>, sheets: Vec<Sheet>, movers: Vec<Mover>, swarms: Vec<Swarm>, over: Vec<Sheet>, front: Vec<Sheet>, mask: Vec<u8>, /// so many layers are out of focus, the sky counted; 0: none
    far: usize }
pub struct Screens { entries: Vec<Entry>, small: Vec<Small>, scene: Option<Box<Scene>>, time: i32, pub number: usize }

const GROUND: usize = 3;
/// the pages of the story, the map, the written pages
const FLAT: [usize; 5] = [16, 17, 18, 20, 26];
fn cells(r: &mut Reader) -> Vec<Cell> { let n = r.u8(); (0..n).map(|_| Cell { at: r.u16(), tile: r.u16() as u16, look: (r.u16() | r.u16() << 16) as u32 }).collect() }
fn bright(c: u8) -> u8 { (c & 3).max(c >> 2 & 3).max(c >> 4 & 3) }
/// old paper: the ending shows its last pictures in four browns
fn brown(c: u8) -> u8 {
    let v = (c & 3) as i32 * 5 + (c >> 2 & 3) as i32 * 8 + (c >> 4 & 3) as i32 * 3;
    [rgb(0), rgb(0x555500), rgb(0xAAAA55), rgb(0xFFFFAA)][if v < 9 { 0 } else if v < 22 { 1 } else if v < 36 { 2 } else { 3 }]
}

impl Screens {
    pub fn new() -> Screens {
        let mut r = part(0);
        let n = r.u16();
        let entries = (0..n).map(|_| {
            let states = (r.u16() | r.u16() << 16) as u32;
            let (dx, dy, up, under, full) = (r.u8() as i8 as i32, r.u8() as i8 as i32, r.u8() as i32, r.u8(), r.u8() as u8);
            let c = cells(&mut r);
            let n = r.u8();
            let pieces = (0..n).map(|_| Piece { x: r.u8(), y: r.u8(), w: r.u16(), h: r.u8(), dx: r.u8() as i8 as i32, dy: r.u8() as i8 as i32, how: r.u8() as u8, without: r.u16() as u32, only: r.u8() }).collect();
            let n = r.u8();
            let marks = (0..n).map(|_| Mark { cells: cells(&mut r), not: r.u8() != 0, colour: r.u8() as u8 }).collect();
            Entry { states, dx, dy, up, under: under & 63, edged: under & 128 != 0, brown: under & 64 != 0, full, cells: c, pieces, marks }
        }).collect();
        let n = r.u16();
        let small = (0..n).map(|_| { let (w, h) = (r.u8(), r.u8()); Small { w: w as i32, h: h as i32, dots: r.take(w * h) } }).collect();
        Screens { entries, small, scene: None, time: 0, number: 0 }
    }
    /// while a round is played its memory is of better use elsewhere
    pub fn leave(&mut self) { self.scene = None }

    /// Draws the new picture for what the console shows; false: there is none for it.
    pub fn draw(&mut self, state: u8, screen: &Screen, picture: &mut Vec<u8>) -> bool {
        self.time = self.time.wrapping_add(1) & 0x3f_ffff;
        picture.clear();
        if screen.settings[1] & 0x40 == 0 || screen.colours.iter().all(|&c| c == 0) { picture.resize(WIDE * TALL, 0); return true }
        let tile = |at: usize| { let e = 0x3800 + at * 2; (screen.memory[e] as u16 | (screen.memory[e + 1] as u16) << 8) & 0x7ff };
        let is = |c: &Cell| tile(c.at) == c.tile && screen.memory[(c.tile as usize & 0x1ff) * 32..][..32].iter().fold(2166136261u32, |h, &b| (h ^ b as u32).wrapping_mul(16777619)) == c.look;
        // when the game goes on to something else, what was there before is still to be seen while it fades
        let last = self.scene.as_ref().map(|s| s.number).filter(|&n| self.entries[n].cells.iter().all(is));
        let Some(number) = self.entries.iter().position(|e| e.states >> (state & 31) & 1 != 0 && e.cells.iter().all(is)).or(last) else { return false };
        self.number = number;
        if self.scene.as_ref().map_or(true, |s| s.number != number) { self.scene = None; self.scene = Some(Box::new(Scene::load(number))) }
        let (Some(s), e) = (&self.scene, &self.entries[number]) else { return false };
        let on: Vec<bool> = e.marks.iter().map(|m| (m.cells.iter().all(is) && (m.colour == 255 || screen.colours[m.colour as usize & 31] != screen.colours[GROUND])) != m.not).collect();

        // how much of the light is missing; and is it a brown picture?
        let colours = &screen.colours;
        let scenery = if e.cells.is_empty() || colours[..16].iter().all(|&c| c == 0) { &colours[..] } else { &colours[..16] };
        let missing = e.full.saturating_sub(scenery.iter().map(|&c| bright(c)).max().unwrap_or(3));
        let old = e.brown || colours[..16].iter().any(|&c| c != 0) && colours[..16].iter().all(|&c| c & 3 == c >> 2 & 3) && state >= 12 && state < 14 && colours[..16].iter().all(|&c| c >> 4 & 3 <= c & 3 && (c & 3) - (c >> 4 & 3) <= 1);
        let light = |c: u8| faded(if old { brown(c) } else { c }, missing);

        let t = self.time;
        picture.resize(WIDE * TALL, 0);
        let mut p = Paper { dots: picture };
        p.dots.copy_from_slice(&s.sky);
        for k in 0..=s.sheets.len() {
            if k > 0 { s.sheets[k - 1].show(&mut p, t) }
            for m in s.movers.iter().filter(|m| m.slot as usize == k) { m.draw(&mut p, &self.small, t, 0.0) }
            for m in s.swarms.iter().filter(|m| m.slot as usize == k) { m.draw(&mut p, &self.small, t, 0.0) }
            if k < s.far { p.far(if k == 0 { 3 } else if k * 2 < s.far { 2 } else { 1 }) }
        }
        for (i, o) in s.over.iter().enumerate().take(e.under) { if on[i] { o.show(&mut p, t) } }
        for d in p.dots.iter_mut() { *d = light(*d & 63) | *d & 0xc0 }

        // what lives in the old picture
        let dot = |x: i32, y: i32| -> usize {
            if !(0..256).contains(&x) || !(0..192).contains(&y) { return 0 }
            let (x, y) = (x as usize, (y as usize + e.up as usize) % 224);
            let q = 0x3800 + (y >> 3) * 64 + (x >> 3) * 2;
            let (low, how) = (screen.memory[q] as usize, screen.memory[q + 1]);
            let ty = if how & 4 != 0 { 7 - (y & 7) } else { y & 7 };
            screen.dot_of((low | (how as usize & 1) << 8) * 32 + ty * 4, if how & 2 != 0 { x & 7 } else { 7 - (x & 7) }) + if how & 8 != 0 { 16 } else { 0 }
        };
        let piece = |p: &mut Paper, q: &Piece| {
            if q.only > 0 && !on[q.only - 1] { return }
            let look = |x: i32, y: i32| -> Option<u8> {
                let c = dot(x, y);
                if c & 15 == 0 && q.how != 3 || c < 16 && q.without >> c & 1 != 0 { return None }
                let v = colours[c];
                if q.how == 3 { return Some(v) }
                if v == 0 || q.how == 5 && c < 16 && v == colours[GROUND] { None } else { Some(v) }
            };
            let (x0, y0) = (q.x as i32, q.y as i32);
            let shade: &[(i32, i32)] = match q.how { 2 => &[(1, 1), (2, 2)], 4 | 5 => &[(-1, 0), (1, 0), (0, -1), (0, 1), (1, 1), (-1, 1), (1, -1), (-1, -1), (2, 2), (1, 2), (2, 1)], _ => &[] };
            for front in [false, true] {
                if !front && shade.is_empty() { continue }
                for y in y0..y0 + q.h as i32 {
                    for x in x0..x0 + q.w as i32 {
                        if q.how == 3 && s.mask.get((y as usize * 256 + x as usize) >> 3).map_or(true, |m| m >> (x & 7) & 1 == 0) { continue }
                        let Some(c) = look(x, y) else { continue };
                        let (x, y) = (x + q.dx, y + q.dy);
                        if !front { for (a, b) in shade { p.dot(x + a, y + b, 0) } }
                        else if q.how == 1 { p.dot(x, y, faded(rgb(0x550000), missing)) }
                        else { p.dot(x, y, c) }
                    }
                }
            }
        };
        for q in e.pieces.iter().filter(|q| q.how == 3) { piece(&mut p, q) }
        // the ground shakes: everything but the figures moves up and down
        let shift = (screen.settings[9] as i8 as i32 - e.up).clamp(-6, 6);
        if shift > 0 { p.dots.copy_within(shift as usize * WIDE.., 0) }
        if shift < 0 { let n = WIDE * TALL - shift.unsigned_abs() as usize * WIDE; p.dots.copy_within(..n, shift.unsigned_abs() as usize * WIDE) }

        let written = e.pieces.iter().find(|q| q.how == 6);
        if written.is_none() {
            if e.edged { sprites(&mut p, screen, e.dx, e.dy, &|_| Some(0), true) }
            sprites(&mut p, screen, e.dx, e.dy, &|c| Some(colours[16 + c]), false)
        }

        let mut near = vec![NONE; WIDE * TALL];
        let mut n = Paper { dots: &mut near };
        for (i, o) in s.over.iter().enumerate().skip(e.under) { if on[i] { o.show(&mut n, t) } }
        for o in &s.front { o.show(&mut n, t) }
        for (d, c) in p.dots.iter_mut().zip(&near) { if *c != NONE { *d = light(*c) } }
        for q in e.pieces.iter().filter(|q| q.how != 3 && q.how != 6) { piece(&mut p, q) }
        if let Some(q) = written {
            // names that come up from below: they are only to be seen on the paper
            let mut names = vec![NONE; WIDE * TALL];
            let ink = light(rgb(0x550000));
            sprites(&mut Paper { dots: &mut names }, screen, q.dx, q.dy, &|c| (colours[16 + c] != 0).then_some(ink), false);
            let (x0, y0) = ((q.x as i32 + q.dx) as usize, (q.y as i32 + q.dy) as usize);
            for y in y0..(y0 + q.h).min(TALL) { for x in x0..(x0 + q.w).min(WIDE) { let c = names[y * WIDE + x]; if c != NONE { p.dots[y * WIDE + x] = c } } }
        }
        true
    }
}

/// the figures of the moment, just as the console has them
fn sprites(p: &mut Paper, screen: &Screen, dx: i32, dy: i32, colour: &dyn Fn(usize) -> Option<u8>, edge: bool) {
    let list = (screen.settings[5] as usize & 0x7e) << 7;
    let tall = if screen.settings[1] & 2 != 0 { 16 } else { 8 };
    let n = (0..64).take_while(|k| screen.memory[list + k] != 0xd0).count();
    for k in (0..n).rev() {
        let mut top = screen.memory[list + k] as i32 + 1;
        if top > 240 { top -= 256 }
        if top >= 192 { continue }
        let left = screen.memory[list + 128 + k * 2] as i32 - if screen.settings[0] & 8 != 0 { 8 } else { 0 };
        let mut t = screen.memory[list + 129 + k * 2] as usize | if screen.settings[6] & 4 != 0 { 256 } else { 0 };
        if tall == 16 { t &= !1 }
        for y in 0..tall {
            for x in 0..8 {
                let c = screen.dot_of((t * 32 + y * 4) & 0x3fff, 7 - x);
                if c == 0 { continue }
                let (x, y) = (left + x as i32 + dx, top + y as i32 + dy);
                let Some(c) = colour(c) else { continue };
                if edge { for (a, b) in [(-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)] { p.dot(x + a, y + b, c) } } else { p.dot(x, y, c) }
            }
        }
    }
}

impl Scene {
    fn load(number: usize) -> Scene {
        let mut r = part(number + 1);
        let r = &mut r;
        let sky = r.take(WIDE * TALL);
        let (sheets, movers, mut swarms) = (list(r, Sheet::read), list(r, Mover::read), list(r, Swarm::read));
        for s in &mut swarms { s.left = r.u16() as f32 }
        let (over, front) = (list(r, Sheet::read), list(r, Sheet::read));
        let mask = if r.u8() != 0 { r.take(192 * 256 / 8) } else { Vec::new() };
        // the last ground is the one the people stand on: what lies behind it is far away, with the trees on it begins what is near.
        // A page or a map on a table lies all at the same distance.
        let mut grounds = sheets.iter().enumerate().filter(|s| s.1.is_ground()).map(|s| s.0 + 1).rev();
        let far = if FLAT.contains(&number) || grounds.next().is_none() { 0 } else { grounds.next().unwrap_or(0) + 1 };
        Scene { number, sky, sheets, movers, swarms, over, front, mask, far }
    }
}
