//! Everything outside the levels: title, story, maps, flights. The game's own screens are recognised, and a painting takes their place;
//! letters, ships and whatever else moves are put on it as the game places them.
use crate::land::{chapter, Land};
use crate::screen::Screen;
use crate::wide::{luck, Moment, Paper, NEAR, TALL, TV, WIDE};
use alloc::{boxed::Box, vec, vec::Vec};
use libm::sinf;

/// the middle 256 dots belong to the old picture, and so many lines at its top are not shown
const LEFT: i32 = 64;
const TOP: i32 = 12;
#[derive(Clone, Copy, PartialEq)]
enum Kind { Portrait, Space, Letters, Cockpit, Whole, Lettering, Panel }
struct Known { part: u8, painting: usize, kind: Kind, colours: [u8; 16], map: Vec<u8> }
pub struct Scenes {
    known: Vec<Known>,
    land: Option<Box<Land>>,
    /// open space, behind letters
    sky: Option<Box<Land>>,
    since: i32,
    /// the last picture of a level: seen darkly behind a pause
    pub kept: Vec<u32>,
    /// letters being put together: colour numbers of the old picture
    layer: Vec<u8>,
}
fn mix(a: u32, b: u32, k: u32) -> u32 { let f = |s: u32| (((a >> s & 255) * (256 - k) + (b >> s & 255) * k) >> 8) << s; f(16) | f(8) | f(0) }
fn times(a: u32, k: u32) -> u32 { let f = |s: u32| (((a >> s & 255) * k) >> 8).min(255) << s; f(16) | f(8) | f(0) }
fn bright(c: u8) -> u32 { let v = TV[c as usize & 63]; (v >> 16) * 2 + (v >> 8 & 255) * 5 + (v & 255) }

impl Scenes {
    pub fn new() -> Scenes {
        let mut known = Vec::new();
        if let Some(mut r) = chapter(62) {
            for _ in 0..r.u8() {
                let (part, painting, kind) = (r.u8() as u8, r.u8(), match r.u8() { 1 => Kind::Portrait, 2 => Kind::Space, 3 => Kind::Letters, 4 => Kind::Cockpit, 5 => Kind::Whole, 7 => Kind::Lettering, _ => Kind::Panel });
                let mut colours = [0; 16];
                for c in colours.iter_mut() { *c = r.u8() as u8 }
                let map = (0..1024).map(|_| r.u8() as u8).collect();
                known.push(Known { part, painting, kind, colours, map });
            }
        }
        Scenes { known, since: 0, land: None, sky: Land::load(92).map(Box::new), kept: Vec::new(), layer: vec![0; 256 * 240] }
    }
    /// which of the game's screens is this?
    fn which(&self, s: &Screen, half: usize) -> Option<usize> {
        let mut best = (0.8, None);
        for (n, k) in self.known.iter().enumerate() {
            if s.tiles[0] & 254 != k.part { continue }
            let (mut all, mut same) = (0, 0);
            for i in 0..960 { if k.map[i] != 0 { all += 1; same += (k.map[i] == s.map[half + i]) as i32 } }
            // the same picture in other colours: the hue stays when it fades
            let hue = (0..16).filter(|i| s.colours[*i] & 15 == k.colours[*i] & 15).count();
            let v = same as f32 / all.max(1) as f32 + hue as f32 * 0.001;
            if v > best.0 { best = (v, Some(n)) }
        }
        best.1
    }
    pub fn draw(&mut self, p: &mut Paper, m: &Moment, s: &Screen, time: i32) {
        for d in p.dots.iter_mut() { *d = NEAR }
        let Some(line) = [120usize, 60, 200].into_iter().find(|l| s.lines[*l].2 & 0x18 != 0) else { return };
        let (place, fine) = (s.lines[line].0, s.lines[line].1);
        let half = s.spot(place & 0xc00) & 0x400;
        let found = self.which(s, half).or_else(|| self.which(s, half ^ 0x400));
        let half = if found.is_some() && self.which(s, half).is_none() { half ^ 0x400 } else { half };
        // where the old map stands in the old picture
        let ox = -((place as i32 & 31) * 8 + fine as i32) + if place & 0x400 != 0 { -256 } else { 0 } + if half != 0 { 256 } else { 0 };
        let oy = line as i32 - ((place as i32 >> 5 & 31) * 8 + (place as i32 >> 12 & 7));
        let ox = if ox < -256 { ox + 512 } else { ox };
        // how far it is lit, and whether everything flashes
        let flash = TV[s.colours[0] as usize & 63];
        let all_one = s.colours[1..16].iter().all(|c| *c == s.colours[0]);
        let light = match found {
            Some(n) => { let k = &self.known[n]; let f = |v: &[u8]| (1..16).filter(|i| i & 3 != 0 && k.colours[*i] & 15 < 13).map(|i| bright(v[i]) as u32).sum::<u32>(); (f(&s.colours[..16]) * 256 / f(&k.colours).max(1)).min(256) }
            None => { let v = s.colours[..16].iter().map(|c| bright(*c)).max().unwrap_or(0); (v * 256 / 1500).min(256) }
        };
        let kind = found.map_or(Kind::Letters, |n| self.known[n].kind);
        let painting = found.map_or(0, |n| self.known[n].painting);
        let painting = if painting == 0 { 92 } else { self.variant(painting, m) };
        if self.land.as_ref().map_or(true, |l| l.level != painting) { self.land = Land::load(painting).map(Box::new); self.since = time }
        let paused = found.is_none() && !self.kept.is_empty();
        if !paused { self.kept.clear() }
        if paused { for (d, k) in p.dots.iter_mut().zip(&self.kept) { *d = times(*k, 70 * light / 256) | NEAR } }
        else if let Some(l) = &self.land {
            let (dx, dy) = if kind == Kind::Lettering { (0, oy - TOP) } else if painting == 83 { (LEFT - (place as i32 & 31) * 8 - fine as i32 - if place & 0x400 != 0 { 256 } else { 0 }, 0) }
                else if painting == 84 { let t = (time - self.since) as f32; ((t * 0.42) as i32 - 38, (t * 0.36) as i32 - 34) } else { (0, 0) };
            if kind == Kind::Lettering { if let Some(q) = &self.sky { q.near(p, 0, 0, time) } }
            l.far_away(p, time);
            if kind == Kind::Letters { l.near(p, 0, 0, time) }
            if kind == Kind::Space || kind == Kind::Letters || kind == Kind::Lettering { twinkle(p, time) }
            if kind != Kind::Cockpit && kind != Kind::Letters { l.near(p, dx, dy, time) }
            if light < 252 { for d in p.dots.iter_mut() { *d = times(*d, light) | NEAR } }
        }
        if flash != 0 { let k = if all_one { 256 } else { 112 }; for d in p.dots.iter_mut() { *d = mix(*d, flash, k) | NEAR } }
        let stars = s.tiles[2] == 72;
        if stars && !paused && (kind != Kind::Whole || painting == 84) && kind != Kind::Portrait && kind != Kind::Panel { drifting(p, s, light) }
        self.sprites(s, stars);
        shaded(p, &self.layer, s);
        if kind == Kind::Cockpit { if let Some(l) = &self.land {
            let mut own = vec![0u32; WIDE * TALL];
            { let mut q = Paper { dots: &mut own }; l.near(&mut q, 0, 0, time); }
            for (d, c) in p.dots.iter_mut().zip(&own) { if *c != 0 { *d = times(*c, light) | NEAR } }
        } }
        self.letters(p, s, found, half, ox, oy, kind);
    }
    /// some paintings depend on where in the story they are seen
    fn variant(&self, painting: usize, m: &Moment) -> usize {
        let late = m.get(0x300) >= 42;
        match painting { 71 if late => 93, 73 if late => 94, 72 if late => 95, n => n }
    }
    /// what is in the map but not in the screen as it was recognised: letters, numbers, small pictures
    fn letters(&mut self, p: &mut Paper, s: &Screen, found: Option<usize>, half: usize, ox: i32, oy: i32, kind: Kind) {
        let data = crate::state::DATA;
        self.layer.iter_mut().for_each(|v| *v = 0);
        let tall = kind == Kind::Lettering || found.is_none();
        let font = |t: u8| t >= 0x80 || kind == Kind::Letters || kind == Kind::Cockpit;
        for part in 0..2usize {
            if part == 1 && !tall { break }
            let half = if part == 0 { half } else { half ^ 0x400 };
            for i in 0..960usize {
                let t = s.map[half + i];
                if part == 0 { if let Some(n) = found { let k = &self.known[n]; if k.map[i] == t && k.painting != 0 { continue } } }
                if t == 0 { continue }
                let (cx, cy) = (i as i32 % 32, i as i32 / 32);
                let c = s.map[half + 0x3c0 + (cy as usize / 4) * 8 + cx as usize / 4] >> ((cy & 2) * 2 + (cx & 2)) & 3;
                let g = s.tile_at((s.settings as u16 & 0x10) << 8 | t as u16 * 16);
                let (x, mut y) = (cx * 8 + if part == 1 && s.side_by_side { ox + 256 } else { ox }, cy * 8 + oy);
                if s.side_by_side { y = (y + 8).rem_euclid(240) - 8 }
                if tall && !s.side_by_side { if part == 1 { y += 240 } if y >= 240 { y -= 480 } if y < -8 { y += 480 } }
                for j in 0..8 { for k in 0..8 {
                    let v = data[g + j as usize] >> (7 - k) & 1 | (data[g + 8 + j as usize] >> (7 - k) & 1) << 1;
                    let (a, b) = (x + k, y + j);
                    if v != 0 && (0..256).contains(&a) && (0..240).contains(&b) { self.layer[(b * 256 + a) as usize] = (c << 2 | v) | ((j as u8) << 4) | if font(t) { 0x80 } else { 0 } }
                } }
            }
        }
        let l = &self.layer;
        let at = |x: i32, y: i32| if (0..256).contains(&x) && (0..240).contains(&y) { l[(y * 256 + x) as usize] } else { 0 };
        for y in 0..240 { for x in 0..256 {
            if at(x, y) & 15 != 0 { continue }
            // a dark rim, so that letters can be read on anything
            let near = at(x - 1, y) | at(x, y - 1) | at(x - 1, y - 1);
            let other = at(x + 1, y) | at(x, y + 1);
            if (near | other) & 0x80 == 0 { continue }
            if near & 15 != 0 { p.dim(x + LEFT, y - TOP, 40) } else if other & 15 != 0 { p.dim(x + LEFT, y - TOP, 90) }
        } }
        for y in 0..240 { for x in 0..256 {
            let v = at(x, y);
            if v & 15 == 0 { continue }
            let c = TV[s.colours[v as usize & 15] as usize & 63];
            if v & 0x80 == 0 {
                let (mut r, mut n) = ([0u32; 3], 0);
                for (dx, dy) in [(-1, 0), (1, 0), (0, -1), (0, 1)] { let q = at(x + dx, y + dy); let c = if q & 15 != 0 { TV[s.colours[q as usize & 15] as usize & 63] } else { 0x101018 }; r[0] += c >> 16; r[1] += c >> 8 & 255; r[2] += c & 255; n += 1 }
                p.dot(x + LEFT, y - TOP, mix(c, (r[0] / n) << 16 | (r[1] / n) << 8 | r[2] / n, 100) | NEAR);
                continue
            }
            let mut k = [280, 270, 262, 256, 244, 230, 215, 205][(v >> 4) as usize & 7];
            if at(x, y - 1) & 15 == 0 { k += 40 }
            p.dot(x + LEFT, y - TOP, times(c, k) | NEAR)
        } }
    }
    /// all sprites as colour numbers 1 to 15 (17 and up: in front of everything)
    fn sprites(&mut self, s: &Screen, stars: bool) {
        let data = crate::state::DATA;
        self.layer.iter_mut().for_each(|v| *v = 0);
        if s.lines[120].2 & 0x10 == 0 && s.lines[60].2 & 0x10 == 0 { return }
        let set = s.lines[120].3;
        for q in s.figures.chunks(4).rev() {
            let (y, t, a, x) = (q[0] as i32 + 1, q[1], q[2], q[3] as i32);
            if y >= 240 || stars && a & 3 == 0 && t < 0x0d { continue }
            let tall = if set & 0x20 != 0 { 16 } else { 8 };
            for j in 0..tall {
                let jj = if a & 0x80 != 0 { tall - 1 - j } else { j };
                let g = if tall == 16 { s.tile_at((t as u16 & 1) << 12 | (t as u16 & 0xfe | (jj as u16 >> 3)) * 16) } else { s.tile_at((set as u16 & 8) << 9 | t as u16 * 16) } + (jj as usize & 7);
                for i in 0..8 {
                    let b = if a & 0x40 != 0 { i } else { 7 - i };
                    let v = data[g] >> b & 1 | (data[g + 8] >> b & 1) << 1;
                    let (xx, yy) = (x + i, y + j);
                    if v != 0 && xx < 256 && yy < 240 { self.layer[(yy * 256 + xx) as usize] = (a & 3) << 2 | v }
                }
            }
        }
    }
}
/// small figures and ships with light and shade: tones run into each other, edges to the light are bright, gaps are filled with the dark of the hull
fn shaded(p: &mut Paper, l: &[u8], s: &Screen) {
    let at = |x: i32, y: i32| if (0..256).contains(&x) && (0..240).contains(&y) { l[(y * 256 + x) as usize] } else { 0 };
    let colour = |v: u8| TV[s.colours[16 + (v as usize & 15)] as usize & 63];
    for y in 0..240 { for x in 0..256 {
        let v = at(x, y);
        if v == 0 {
            // a gap inside a ship
            let look = |dx: i32, dy: i32| (1..4).map(|n| at(x + dx * n, y + dy * n)).find(|q| *q != 0).unwrap_or(0);
            let (a, b, c, d) = (look(-1, 0), look(1, 0), look(0, -1), look(0, 1));
            if a != 0 && b != 0 && c != 0 && d != 0 && a >> 2 != 3 && a >> 2 == b >> 2 { p.dot(x + LEFT, y - TOP, times(mix(colour(a), colour(d), 128), 70) | NEAR) }
            continue
        }
        let c = colour(v);
        let (mut r, mut n) = ([0u32; 3], 0);
        for (dx, dy) in [(-1, 0), (1, 0), (0, -1), (0, 1)] { let q = at(x + dx, y + dy); if q != 0 { let c = colour(q); r[0] += c >> 16; r[1] += c >> 8 & 255; r[2] += c & 255; n += 1 } }
        let c = if n > 0 { mix(c, (r[0] / n) << 16 | (r[1] / n) << 8 | r[2] / n, 90) } else { c };
        let mut k = 256;
        if at(x, y - 1) == 0 { k += 44 }
        if at(x - 1, y) == 0 { k += 16 }
        if at(x, y + 1) == 0 { k -= 60 }
        if at(x + 1, y) == 0 { k -= 30 }
        p.dot(x + LEFT, y - TOP, times(c, k) | NEAR)
    } }
}
/// some of the painted stars sparkle now and then
fn twinkle(p: &mut Paper, time: i32) {
    for n in 0..46 {
        let (x, y) = ((luck(n, 5) * WIDE as f32) as i32, (luck(n, 6) * TALL as f32) as i32);
        let k = sinf(time as f32 * (0.02 + luck(n, 7) * 0.05) + n as f32 * 2.0);
        if k < 0.2 { continue }
        let c = [0xb0c8ff, 0xffffff, 0xffe8c0][n as usize % 3];
        p.light(x, y, c, (k * 230.0) as i32);
        if k > 0.86 && n % 5 == 0 { for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { p.light(x + dx, y + dy, c, 90) } }
    }
}
/// the stars the game lets fly past, spread over the whole width and with fainter ones behind them
fn drifting(p: &mut Paper, s: &Screen, light: u32) {
    for (n, q) in s.figures.chunks(4).enumerate() {
        let (y, t, a, x) = (q[0] as i32 + 1, q[1], q[2], q[3] as i32);
        if y >= 239 || a & 3 != 0 || t >= 0x0d { continue }
        // the dot sits in the middle of its 8 x 16 field
        let (x, y) = (x + 3 - 128, y + 7 - TOP - 108);
        let big = matches!(t, 5 | 9 | 11);
        for (f, k) in [(1.5, 256u32), (2.3, 170), (0.85, 120)] {
            let (sx, sy) = (192 + (x as f32 * f) as i32, 108 + (y as f32 * if f > 1.0 { 1.0 + (f - 1.0) * 0.5 } else { f }) as i32);
            let c = [0x9ab4ff, 0xffffff, 0xcfe0ff, 0xffe6c0][(n + (f * 10.0) as usize) % 4];
            p.dot(sx, sy, times(c, k * light / 256) | NEAR);
            if big && k > 200 { for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { p.light(sx + dx, sy + dy, c, 80 * light as i32 / 256) } }
        }
    }
}
