//! Everything outside of the levels: the story, the title, the menu, the halls of the castle, the end and the names.
//! The scenery comes from the same drawings as that of the levels; what the game writes is taken over from its own picture.
use crate::{land::Land, plates, screen::Screen, wide::*};
use alloc::{boxed::Box, vec, vec::Vec};

/// What is on the screen: a room of a level, a room of the castle (its number), only a view (number of the view), or nothing known.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Now { Nothing, Room, Hall(usize), Story(usize), Page, Title, Menu, Names }

/// the numbers of the views in the file
const LIBRARY: usize = 5;
const NIGHT: usize = 9;
const TITLE: usize = 17;
/// rooms of the castle in the file of world 5, by the number of the scene
const HALLS: [usize; 7] = [41, 42, 43, 44, 45, 42, 46];
const KISS: usize = 47;
/// the rock under Mickey's feet, which belongs to his picture in the title
const STONE1: u8 = rgb(0x550055);
const STONE2: u8 = rgb(0xAA5555);
const STONE3: u8 = rgb(0xFFAAAA);
const INK: u8 = rgb(0x550000);

fn tile(screen: &Screen, x: usize, y: usize) -> u16 { let e = 0x3800 + (y * 32 + x) * 2; screen.memory[e] as u16 | (screen.memory[e + 1] as u16) << 8 }

impl Wide {
    fn world(&mut self, world: usize) -> Option<&mut Land> {
        if self.land.as_ref().map_or(true, |l| l.world != world) { self.land = Land::new(world).map(Box::new) }
        self.land.as_deref_mut()
    }
    /// Is this room of the castle on the screen? Nobody has to tell: its tiles are there.
    fn is_hall(&mut self, room: usize, screen: &Screen) -> bool {
        let Some(l) = self.world(5) else { return false };
        l.add(room);
        let Some(r) = l.room(room) else { return false };
        r.tiles.iter().enumerate().filter(|(k, &t)| tile(screen, k % 32, k / 32) & 0x7ff == t & 0x7ff).count() * 100 >= r.tiles.len() * 45
    }
    pub(crate) fn what(&mut self, m: &[u8; 0x2000], screen: &Screen) -> Now {
        // after "game over" the old picture stays for a while
        if m[0x60] == 0 && self.last == Now::Hall(41) && self.is_hall(41, screen) { return Now::Hall(41) }
        match m[0x60] {
            0 | 1 => match m[0x1c32] { 3 => Now::Story(41), 7 => Now::Story(42), _ => Now::Page },
            9 => Now::Title,
            23 => Now::Menu,
            15 => { let r = HALLS[(m[0xb9] as usize).min(6)]; if self.is_hall(r, screen) { Now::Hall(r) } else { Now::Nothing } }
            25 => if self.is_hall(41, screen) { Now::Hall(41) } else { Now::Nothing },
            19 => Now::Hall(KISS),
            21 => Now::Names,
            _ => Now::Nothing,
        }
    }

    /// something to write on; it is painted once
    fn board(&mut self, p: &mut Paper, x: i32, y: i32, w: i32, h: i32, how: u8) {
        if !self.boards.iter().any(|b| (b.0, b.1, b.2) == (w, h, how)) {
            if self.boards.len() > 6 { self.boards.remove(0); }
            self.boards.push((w, h, how, plates::notice(w, h, how as i32)));
        }
        if let Some(b) = self.boards.iter().find(|b| (b.0, b.1, b.2) == (w, h, how)) { p.put(&b.3, x as f32, y as f32) }
    }

    pub(crate) fn hall(&mut self, picture: &mut Vec<u8>, now: Now, m: &[u8; 0x2000], screen: &Screen, figures: &[Figure]) {
        let t = self.time();
        match now {
            Now::Title => {
                // the camera follows Mickey until he stands where the title is written
                let far = (m[0x32d] as i32 - 67).clamp(0, 140);
                if let Some(l) = self.world(5) { l.view(picture, TITLE, 140 - far, t) }
                let mut p = Paper { dots: picture };
                let signs: Vec<Small> = (1..=5).filter_map(|n| self.objects.sign(0xfff2, n).cloned()).collect();
                if m[0x320] == 0x11 { for f in figures.iter().filter(|f| f.y > 90) { let mut s = f.dots.clone(); for d in s.dots.iter_mut() { if matches!(*d, STONE1 | STONE2 | STONE3) { *d = NONE } } p.put(&s, (f.x + 32) as f32, (f.y - 44) as f32) } }
                // the words come when the camera stands still
                if tile(screen, 8, 2) & 0x1ff != tile(screen, 1, 0) & 0x1ff && far == 0 && m[0x1c30] != 8 {
                    for (k, s) in signs.iter().enumerate().take(4) {
                        if k == 1 && t / 26 % 4 == 3 { continue }
                        let (x, y) = [(160, 6), (160, 74), (160, 116), (160, 163)][k];
                        p.put(s, (x - s.w / 2) as f32, y as f32)
                    }
                }
            }
            Now::Menu | Now::Page | Now::Names => {
                let view = if now == Now::Page { LIBRARY } else { NIGHT };
                if let Some(l) = self.world(5) { l.view(picture, view, 40 + t / 16, t) }
                let mut p = Paper { dots: picture };
                match now {
                    Now::Menu => {
                        self.board(&mut p, 32 + 64, 38, 128, 60, 1);
                        write(&mut p, screen, (10, 5, 24, 10), 32, 3, Some(INK));
                    }
                    Now::Page => {
                        for d in p.dots.iter_mut() { *d = faded(*d & 63, 1) | *d & 0xc0 }
                        let (mut low, mut high) = (0, 24);
                        for y in 0..24 { if (0..32).any(|x| letter(tile(screen, x, y))) { low = y; high = high.min(y) } }
                        let (y, h) = if high > low { (90, 0) } else { (high as i32 * 8 - 24, (low - high) as i32 * 8 + 44) };
                        self.board(&mut p, 26, y.max(4), 268, h.min(172), 1);
                        write(&mut p, screen, (1, 1, 32, 24), 30, -4, Some(INK));
                    }
                    _ => {
                        for d in p.dots.iter_mut() { *d = faded(*d & 63, 1) | *d & 0xc0 }
                        self.names(&mut p, screen);
                    }
                }
            }
            Now::Hall(room) | Now::Story(room) => {
                let signs = if let Now::Hall(_) = now { self.signs(room, m, screen) } else { Vec::new() };
                let Some(l) = self.world(if let Now::Story(_) = now { 0 } else { 5 }) else { return };
                l.over.clear();
                l.signs = signs;
                l.enter(room);
                let Some(map) = l.room(room).map(|r| r.map.clone()) else { return };
                l.scene(picture, room, &map, 0, figures, t);
                l.signs.clear();
                let mut p = Paper { dots: picture };
                if matches!(now, Now::Story(_)) || room == KISS { return }
                self.bar(&mut p, m, true);
                // the boards with news: they open from the top
                for (x, y, w, h) in [(9, 4, 16, 7), (3, 1, 27, 11)] {
                    if tile(screen, x, y) & 0x1ff != 0x143 { continue }
                    let open = (1..h).take_while(|k| matches!(tile(screen, x, y + k) & 0x1ff, 0x143..=0x149)).count() as i32 + 1;
                    self.board(&mut p, x as i32 * 8 + 32, y as i32 * 8 + 20, w as i32 * 8, (open * 8).max(20), 1);
                    if open > 3 { write(&mut p, screen, (x + 1, y + 1, x + w - 1, y + h - 1), 32, 20, Some(INK)) }
                }
                // what is said is written on parchment at the bottom
                if tile(screen, 6, 20) & 0x1ff == 0x1b2 && tile(screen, 13, 20) & 0x1ff == 0x1b2 {
                    self.board(&mut p, 38, 147, 244, 31, 0);
                    write(&mut p, screen, (2, 21, 30, 23), 32, -14, Some(INK));
                }
            }
            _ => {}
        }
    }

    /// what has changed in a hall: doors that are walled up, how far the gate is open, the rainbow
    fn signs(&self, room: usize, m: &[u8; 0x2000], screen: &Screen) -> Vec<(i32, i32, Small)> {
        let mut o = Vec::new();
        let sign = |n: u16| self.objects.sign(0xfff1, n);
        match room {
            42 | 43 => {
                let (first, many, left) = if room == 42 { (0, 3, 80) } else { (3, 2, 144) };
                // the door that is just being walled up
                let step = m[0x180] as i32;
                let at = (m[0x182] as usize & 63) as i32 * 4 + 32;
                for d in 0..many {
                    if m[0xc4] >> (first + d) & 1 == 0 { continue }
                    let x = left + 64 * d as i32;
                    let Some(s) = sign(1 + (first + d) as u16) else { continue };
                    let mut s = s.clone();
                    if (1..7).contains(&step) && (at - x).abs() < 24 { let up = s.h - s.h * step / 7; for k in 0..(up * s.w) as usize { s.dots[k] = NONE } }
                    o.push((x - s.w / 2, 148 - s.h, s));
                }
            }
            41 | 45 => {
                let empty = |y: usize| { let t = tile(screen, 22, y); (0..32).all(|k| screen.memory[(t as usize & 0x1ff) * 32 + k] == 0) || t & 0x1ff == 0x094 };
                let rows = (10..16).filter(|&y| !empty(y)).count() as i32;
                if let (Some(gate), Some(hole)) = (sign(6), sign(7)) {
                    let mut s = Small { w: hole.w, h: hole.h, dots: vec![NONE; hole.dots.len()] };
                    let up = (6 - rows) * 8;
                    for y in 0..s.h - up { for x in 0..s.w { let k = (y * s.w + x) as usize; if hole.dots[k] != NONE && y + up < gate.h { s.dots[k] = gate.dots[((y + up) * gate.w + x) as usize] } } }
                    o.push((184 - s.w / 2, 148 - s.h, s));
                }
            }
            44 => {
                const COLUMNS: [usize; 15] = [28, 26, 25, 23, 23, 23, 22, 21, 20, 20, 19, 19, 18, 18, 18];
                let base = self.land_tiles(room);
                let rows = COLUMNS.iter().enumerate().take_while(|(k, &x)| base.get((k + 1) * 32 + x).is_some_and(|&t| t & 0x7ff != tile(screen, x, k + 1) & 0x7ff)).count() as i32;
                if let (Some(s), true) = (sign(8), rows > 0) {
                    let mut s = s.clone();
                    let low = if rows >= 15 { s.h } else { (rows + 1) * 8 };
                    s.dots.truncate((low.min(s.h) * s.w) as usize);
                    s.h = low.min(s.h);
                    // light runs along it
                    let t = self.time();
                    for (k, d) in s.dots.iter_mut().enumerate() { if *d != NONE { let (x, y) = (k as i32 % s.w, k as i32 / s.w); if (x * 2 + y * 3 + 4000 - t * 2) % 160 < 7 && (x + y) & 1 == 0 { *d = rgb(0xFFFFFF) } } }
                    o.push((128, 20, s));
                }
            }
            _ => {}
        }
        o
    }
    fn land_tiles(&self, room: usize) -> Vec<u16> { self.land_ref().and_then(|l| l.room(room)).map(|r| r.tiles.clone()).unwrap_or_default() }

    /// the names of those who made the game, a strip of film next to them
    fn names(&self, p: &mut Paper, screen: &Screen) {
        let up = screen.settings[9] as usize;
        let colour = |x: usize, y: usize| {
            let e = tile(screen, x >> 3, y >> 3);
            let c = screen.dot_of((e as usize & 0x1ff) * 32 + if e & 0x400 != 0 { 7 - (y & 7) } else { y & 7 } * 4, if e & 0x200 != 0 { x & 7 } else { 7 - (x & 7) });
            (c, screen.colours[c + if e & 0x800 != 0 { 16 } else { 0 }], e)
        };
        for pass in 0..2 { for y in 0..TALL { for x in 0..192 {
            let (c, v, e) = colour(x, (y + 6 + up) % 224);
            if c == ground_of(screen) || !letter(e) || v & 0x15 == 0 && v & 0x2a == 0 { continue }
            let (x, y) = (x as i32 + 22, y as i32);
            if pass == 0 { for d in 0..9 { p.dot(x + d % 3 - 1, y + d / 3 - 1, rgb(0x000055)) } p.dot(x + 1, y + 2, rgb(0x000055)) } else { p.dot(x, y, if (y as usize + 6 + up) % 8 < 4 { rgb(0xFFFFFF) } else { rgb(0xFFFFAA) }) }
        } } }
        // the film: black with holes at both sides; it runs as the pictures on it do
        let ground = tile(screen, 1, 0);
        for y in 0..TALL { for x in 0..66 {
            let hole = (y + 2 * self.time() as usize / 3) % 8 < 4 && matches!(x, 2..=5 | 60..=63);
            p.dot(x as i32 + 236, y as i32, if x == 0 || x == 65 { rgb(0x555555) } else if hole { rgb(0xAAAAFF) } else { 0 });
        } }
        for y in 0..TALL { for x in 200..248 {
            let (_, v, e) = colour(x, (y + 6) % 224);
            if e & 0x1ff == ground & 0x1ff || e & 0x1ff == 0x100 { continue }
            p.dot(x as i32 + 45, y as i32, v);
        } }
    }
}

/// is this one of the letters?
fn letter(e: u16) -> bool { matches!(e & 0x1ff, 0x181..=0x1af) }
/// the colour behind the letters: that of the empty letter
fn ground_of(screen: &Screen) -> usize { screen.dot_of(0x1b0 * 32, 0) }
/// Takes over what is written: columns and rows of the old picture (first and after the last), and by how much it moves.
fn write(p: &mut Paper, screen: &Screen, from: (usize, usize, usize, usize), dx: i32, dy: i32, ink: Option<u8>) {
    let ground = ground_of(screen);
    for y in from.1..from.3 { for x in from.0..from.2 {
        let e = tile(screen, x, y);
        if !letter(e) { continue }
        // (a few of the signs are drawn on another ground)
        let mut many = [0; 16];
        for k in 0..64 { many[screen.dot_of((e as usize & 0x1ff) * 32 + k / 8 * 4, 7 - k % 8) & 15] += 1 }
        let own = if many[ground & 15] > 0 { ground } else { (0..16).max_by_key(|&c| many[c]).unwrap_or(0) };
        for k in 0..64 {
            let c = screen.dot_of((e as usize & 0x1ff) * 32 + k / 8 * 4, 7 - k % 8);
            let v = screen.colours[c + if e & 0x800 != 0 { 16 } else { 0 }];
            if c == own { continue }
            p.dot(x as i32 * 8 + (k % 8) as i32 + dx, y as i32 * 8 + (k / 8) as i32 + dy, ink.unwrap_or(v));
        }
    } }
}
