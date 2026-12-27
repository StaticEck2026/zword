//! The other worlds as wide pictures (320 x 180). Everything that differs from place to place is data (tools: build.py):
//! which layers lie behind each other and how fast they move, what flies, swims, falls, burns, drips and grows.
use crate::wide::*;
use alloc::{boxed::Box, collections::VecDeque, vec, vec::Vec};
use libm::{floorf, rintf, sinf, sqrtf};

static WORLDS: &[u8] = include_bytes!("../data/worlds.dat");
const MIXED: [u8; 16] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
fn mixed(x: i32, y: i32) -> f32 { MIXED[((y & 3) * 4 + (x & 3)) as usize] as f32 / 16.0 }

/// a part of the file: what it is, of which world, which number
fn part(what: u8, world: usize, number: usize) -> Option<Reader> {
    let w = |i: usize| u32::from_le_bytes([WORLDS[i], WORLDS[i + 1], WORLDS[i + 2], WORLDS[i + 3]]) as usize;
    let at = (0..w(4)).map(|i| 8 + 12 * i).find(|&i| WORLDS[i] == what && WORLDS[i + 1] as usize == world && WORLDS[i + 2] as usize == number)?;
    let (a, l) = (w(at + 4), w(at + 8));
    Some(Reader { b: miniz_oxide::inflate::decompress_to_vec_zlib(&WORLDS[a..a + l]).ok()?, at: 0 })
}

/// a layer: dots with how much they sway in their two highest bits
pub struct Sheet { x: f32, drift: f32, around: bool, y0: usize, w: usize, dots: Vec<u8>, sways: bool }
impl Sheet {
    /// where it stands by itself
    pub fn show(&self, p: &mut Paper, n: i32) { self.draw(p, (n as f32 * self.drift) as i32, n as f32, 1.0) }
    /// does it reach down to the lower edge, all along it?
    pub fn is_ground(&self) -> bool { self.w > 0 && self.y0 + self.dots.len() / self.w >= TALL && self.dots[self.dots.len() - self.w..].iter().filter(|&&d| d == NONE).count() * 7 < self.w }
    pub fn read(r: &mut Reader) -> Sheet {
        let (x, drift, around, y0, h, w) = (r.f32(), r.f32(), r.u8() != 0, r.u8(), r.u8(), r.u16());
        let dots = r.take(w * h);
        let sways = dots.iter().any(|&d| d != NONE && d > 63);
        Sheet { x, drift, around, y0, w, dots, sways }
    }
    fn draw(&self, p: &mut Paper, x: i32, t: f32, strength: f32) {
        for (j, row) in self.dots.chunks(self.w).enumerate() {
            let y = self.y0 + j;
            if y >= TALL { break }
            for (i, d) in p.dots[y * WIDE..(y + 1) * WIDE].iter_mut().enumerate() {
                let mut q = x + i as i32;
                if self.around { q = q.rem_euclid(self.w as i32) }
                if q >= 0 && (q as usize) < self.w && row[q as usize] < 64 { *d = row[q as usize] }
            }
        }
        if !self.sways { return }
        let mut wave = [0.0; WIDE + 16];
        for (i, w) in wave.iter_mut().enumerate() { *w = wind((x + i as i32 - 8) as f32 * 0.7, t) * strength }
        for (j, row) in self.dots.chunks(self.w).enumerate() {
            let y = self.y0 + j;
            if y >= TALL { break }
            for i in -8..WIDE as i32 + 8 {
                let mut q = x + i;
                if self.around { q = q.rem_euclid(self.w as i32) }
                if q < 0 || q as usize >= self.w { continue }
                let c = row[q as usize];
                if c == NONE || c < 64 { continue }
                let k = (c >> 6) as f32;
                let at = rintf(wave[(i + 8) as usize] * k) as i32;
                p.dot(i + at, y as i32, c & 63);
                // where the wind pulls the dots apart there must be no gap
                if i + 9 < wave.len() as i32 && rintf(wave[(i + 9) as usize] * k) as i32 > at { p.dot(i + at + 1, y as i32, c & 63) }
            }
        }
    }
}

/// something that moves by itself; `way` says how: 0 from edge to edge, 1 to and fro, 2 leaps, 3 up and down, 4 runs past now and then, 5 stays
pub struct Mover { sprite: usize, frames: usize, ticks: i32, swing: bool, way: u8, pub slot: u8, turned: u8, par: f32, x: f32, y: f32, v: f32, span: f32, high: f32, often: f32, phase: f32, every: f32 }
impl Mover {
    pub fn read(r: &mut Reader) -> Mover {
        Mover { sprite: r.u16(), frames: r.u8().max(1), ticks: r.u8().max(1) as i32, swing: r.u8() != 0, way: r.u8() as u8, slot: r.u8() as u8, turned: r.u8() as u8, par: r.f32(), x: r.f32(), y: r.f32(), v: r.f32(), span: r.f32(), high: r.f32(), often: r.f32(), phase: r.f32(), every: r.f32() }
    }
    pub fn draw(&self, p: &mut Paper, small: &[Small], n: i32, cam: f32) {
        let t = n as f32;
        let f = (n + (self.phase * 7.0) as i32) / self.ticks;
        let k = self.frames as i32;
        let frame = if k == 1 { 0 } else if self.swing { let q = f % (2 * k - 2); if q < k { q } else { 2 * k - 2 - q } } else { f % k };
        let s = &small[self.sprite + frame as usize];
        let wobble = sinf(t * self.often + self.phase) * self.high;
        let mut turned = self.turned == 1 || self.turned == 2 && self.v < 0.0;
        let (mut x, mut y) = (self.x, self.y);
        match self.way {
            0 => { x = rest(self.x + t * self.v - cam * self.par, self.span) - 70.0; y += wobble + wobble * 0.0; }
            1 => {
                let u = rest(t * self.v / self.span + self.phase, 2.0);
                x = self.x + if u < 1.0 { u } else { 2.0 - u } * self.span - cam * self.par;
                y += wobble;
                if self.turned >= 2 { turned = (u >= 1.0) != (self.turned == 3) }
            }
            2 => {
                let u = rest(t + self.phase, self.every);
                let long = self.span / self.v.abs();
                if u > long { return }
                let q = u / long;
                x = self.x + q * self.span * if self.v < 0.0 { -1.0 } else { 1.0 } - cam * self.par;
                y -= sinf(q * core::f32::consts::PI) * self.high;
                if x < -60.0 || x > WIDE as f32 { return }
                // nothing of it is seen below the line it leaps from
                for j in 0..s.h { for i in 0..s.w { let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize]; if c != NONE && y + (j as f32) < self.y + s.h as f32 * 0.5 { p.dot(x as i32 + i, y as i32 + j, c) } } }
                if q < 0.12 || q > 0.88 { let at = x as i32 + s.w / 2; let low = (self.y + s.h as f32 * 0.5) as i32; for d in [-4i32, -2, 0, 2, 4] { p.dot(at + d, low - 1 - (4 - d.abs()) / 2 - (n & 1), 0x3e) } }
                return;
            }
            3 => { x -= cam * self.par; y += (0.5 - 0.5 * sinf(t * self.v + self.phase)) * self.span; x += wobble; }
            4 => {
                let u = rest(t + self.phase, self.every);
                let way = u * self.v.abs();
                if way > self.span { return }
                x = self.x + if self.v < 0.0 { self.span - way } else { way } - cam * self.par;
                y += wobble;
            }
            _ => { x -= cam * self.par; y += wobble; }
        }
        if self.way == 3 && self.every > 0.0 { // it hangs on a thread
            for q in self.every as i32..y as i32 { p.dot(x as i32 + s.w / 2, q, 0x15) }
        }
        p.put_turned(s, x, y, turned);
    }
}

/// many small things: snow, bubbles, sparks, petals, dust, glow-worms
pub struct Swarm { pub left: f32, many: i32, pub slot: u8, size: u8, sprite: usize, frames: usize, colours: [u8; 4], par: f32, vx: f32, vy: f32, sway: f32, often: f32, blink: f32, w: f32, top: f32, low: f32 }
impl Swarm {
    pub fn read(r: &mut Reader) -> Swarm {
        Swarm { left: 0.0, many: r.u16() as i32, slot: r.u8() as u8, size: r.u8() as u8, sprite: r.u16(), frames: r.u8(), colours: [r.u8() as u8, r.u8() as u8, r.u8() as u8, r.u8() as u8], par: r.f32(), vx: r.f32(), vy: r.f32(), sway: r.f32(), often: r.f32(), blink: r.f32(), w: r.f32(), top: r.f32(), low: r.f32() }
    }
    pub fn draw(&self, p: &mut Paper, small: &[Small], n: i32, cam: f32) {
        let t = n as f32;
        for k in 0..self.many {
            let of = k + self.slot as i32 * 1000 + self.many * 77;
            let own = between(of, 1, 0.65, 1.35);
            let ph = luck(of, 2) * 6.28;
            let x = rest(luck(of, 3) * self.w + t * self.vx * own - cam * self.par, self.w) - 10.0 + self.left + sinf(t * self.often * own + ph) * self.sway;
            let y = self.top + rest(luck(of, 4) * (self.low - self.top) + t * self.vy * own, self.low - self.top);
            if !(-12.0..WIDE as f32 + 4.0).contains(&x) { continue }
            let c = self.colours[(luck(of, 5) * 4.0) as usize & 3];
            let glow = if self.blink > 0.0 { sinf(t * self.blink * own + ph * 3.0) } else { 1.0 };
            if glow < -0.1 { continue }
            if self.frames > 0 { p.put(&small[self.sprite + ((t * 0.10 * own + ph) as usize) % self.frames], x, y); continue }
            let (x, y) = (x as i32, y as i32);
            match self.size {
                1 => p.dot(x, y, c),
                2 => { p.dot(x, y, c); p.dot(x + 1, y, c); p.dot(x, y + 1, c); p.dot(x + 1, y + 1, c) }
                3 => { p.dot(x, y, self.colours[0]); if glow > 0.45 { for (a, b) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { p.dot(x + a, y + b, self.colours[1]) } } }
                4 => { for (a, b) in [(1, 0), (2, 0), (0, 1), (3, 1), (0, 2), (3, 2), (1, 3), (2, 3)] { p.dot(x + a, y + b, c) } p.dot(x + 1, y + 1, self.colours[0]) }
                5 => { p.dot(x, y, c); p.dot(x + 1, y, c); p.dot(x + 2, y, c) }
                _ => { p.dot(x, y, c); p.dot(x - 1, y + 2, c); p.dot(x - 1, y + 1, c) }
            }
        }
    }
}
pub fn list<T>(r: &mut Reader, f: fn(&mut Reader) -> T) -> Vec<T> { let n = r.u16(); (0..n).map(|_| f(r)).collect() }

/// what one sees through the openings of a room
struct Back { number: usize, sky: Vec<u8>, sheets: Vec<Sheet>, movers: Vec<Mover>, swarms: Vec<Swarm> }
impl Back {
    fn load(number: usize) -> Option<Back> {
        let mut r = part(2, 0, number)?;
        let sky = r.take(WIDE * TALL);
        Some(Back { number, sky, sheets: list(&mut r, Sheet::read), movers: list(&mut r, Mover::read), swarms: list(&mut r, Swarm::read) })
    }
    fn draw(&self, p: &mut Paper, small: &[Small], n: i32, cam: i32) {
        let t = n as f32;
        p.dots.copy_from_slice(&self.sky);
        for k in 0..=self.sheets.len() {
            if k > 0 { let s = &self.sheets[k - 1]; s.draw(p, (cam as f32 * s.x + t * s.drift) as i32, t, 1.0) }
            for m in self.movers.iter().filter(|m| m.slot as usize == k) { m.draw(p, small, n, cam as f32) }
            for m in self.swarms.iter().filter(|m| m.slot as usize == k) { m.draw(p, small, n, cam as f32) }
            // what hardly moves along is far away
            let x = if k > 0 { self.sheets[k - 1].x } else { 0.0 };
            p.far(if x < 0.16 { 3 } else if x < 0.5 { 2 } else { 1 });
        }
    }
}

/// the blocks of a kind of rooms: how the game draws them, and how they look here when something has changed
pub struct Style { number: usize, looks: Vec<u8>, atlas: Vec<u8> }
impl Style {
    fn load(world: usize, number: usize) -> Option<Style> {
        let mut r = part(1, world, number)?;
        Some(Style { number, looks: r.take(128), atlas: r.take(128 * 256) })
    }
}

struct Item { what: usize, x: i32, y: i32, a: i32, b: i32, c: i32 }
struct Blade { x: i32, y: i32, k: f32, h: f32, soft: f32, colour: u8 }
pub struct Place {
    pub number: usize, style: usize, w: i32, pad: i32, backs: Vec<usize>, level: Vec<u8>, wall: Vec<u8>, zone: Vec<u8>, hang: Option<Sheet>,
    items: Vec<Item>, movers: Vec<Mover>, swarms: Vec<Swarm>, /// parts of the room that belong together (first, last dot): between them there is nothing
    spans: Vec<(i32, i32)>, blades: [Vec<Blade>; 2], roots: Roots, pub map: Vec<u8>,
    /// rooms that are not in the maps (the arenas): what the console's picture shows there when nobody is in it
    pub tiles: Vec<u16>,
}
/// how what grows on the ground looks: colours from the root to the tip, heights and how close it stands behind and in front of the figures, how much it bends
struct Growth { colours: [[u8; 3]; 4], back: (i32, i32, f32), front: (i32, i32, f32), soft: f32, tufts: f32, tall: i32 }
const fn c3(a: u32, b: u32, c: u32) -> [u8; 3] { [rgb(a), rgb(b), rgb(c)] }
static GROWTH: [Growth; 12] = [
    // 1 grass
    Growth { colours: [c3(0x005500, 0x55AA00, 0xAAFF00), c3(0x55AA00, 0x55AA00, 0xAAFF00), c3(0x55AA00, 0xAAFF00, 0xAAFF55), c3(0x005500, 0x55AA00, 0x55AA00)], back: (1, 4, 0.62), front: (2, 5, 0.74), soft: 1.0, tufts: 0.05, tall: 8 },
    // 2 weed under water
    Growth { colours: [c3(0x005555, 0x00AA55, 0x55FFAA), c3(0x005500, 0x00AA55, 0x00AAAA), c3(0x005555, 0x005555, 0x00AAAA), c3(0x5500AA, 0xAA55FF, 0xFFAAFF)], back: (2, 9, 0.34), front: (2, 6, 0.42), soft: 1.5, tufts: 0.03, tall: 24 },
    // 3 moss
    Growth { colours: [c3(0x005500, 0x005500, 0x55AA00), c3(0x005500, 0x55AA00, 0x55AA00), c3(0x005500, 0x005500, 0x55AA55), c3(0x005500, 0x55AA00, 0xAAFF55)], back: (1, 2, 0.35), front: (1, 3, 0.50), soft: 0.4, tufts: 0.012, tall: 5 },
    // 4 grass in the joints of a pavement
    Growth { colours: [c3(0x005500, 0x55AA00, 0xAAFF00), c3(0x555500, 0x55AA00, 0xAAFF55), c3(0x005500, 0x55AA00, 0x55AA00), c3(0x555500, 0xAAAA00, 0xFFFF55)], back: (1, 3, 0.16), front: (1, 4, 0.34), soft: 0.9, tufts: 0.022, tall: 7 },
    // 5 icing and sugar
    Growth { colours: [c3(0xFFAAFF, 0xFFFFFF, 0xFFFFFF), c3(0xFF55AA, 0xFFAAFF, 0xFFFFFF), c3(0xFFFFFF, 0xFFFFFF, 0xFFFFFF), c3(0xFFAA55, 0xFFFFAA, 0xFFFFFF)], back: (1, 2, 0.45), front: (1, 3, 0.85), soft: 0.0, tufts: 0.01, tall: 5 },
    // 6 sand with dry grass
    Growth { colours: [c3(0xFFAA55, 0xFFFF55, 0xFFFFAA), c3(0xAA5500, 0xFFAA55, 0xFFFF55), c3(0xFFFF55, 0xFFFFAA, 0xFFFFAA), c3(0x555500, 0xAAAA00, 0xAAAA55)], back: (1, 2, 0.30), front: (1, 3, 0.80), soft: 0.5, tufts: 0.010, tall: 9 },
    // 7 a rug
    Growth { colours: [c3(0x550000, 0xAA0000, 0xFF5555), c3(0x550000, 0xAA5500, 0xFFAA55), c3(0xAA0000, 0xAA0000, 0xFFAA00), c3(0x550055, 0xAA0055, 0xFF5555)], back: (1, 1, 0.40), front: (1, 3, 0.82), soft: 0.4, tufts: 0.0, tall: 3 },
    // 8 swamp grass
    Growth { colours: [c3(0x005555, 0x55AA55, 0xAAFF55), c3(0x000000, 0x005555, 0x55AA55), c3(0x005500, 0x55AA55, 0x55AA55), c3(0x555500, 0x55AA00, 0xAAAA55)], back: (1, 5, 0.50), front: (2, 5, 0.68), soft: 1.0, tufts: 0.05, tall: 14 },
    // 9 grass at night
    Growth { colours: [c3(0x000055, 0x005555, 0x55AA55), c3(0x000000, 0x005555, 0x00AAAA), c3(0x005500, 0x005555, 0x55AA55), c3(0x000055, 0x005500, 0x005555)], back: (1, 4, 0.58), front: (2, 5, 0.72), soft: 1.0, tufts: 0.05, tall: 9 },
    // 10 rubble and dust
    Growth { colours: [c3(0x555555, 0xAAAAAA, 0xFFFFFF), c3(0x555555, 0x555555, 0xAAAAAA), c3(0x555500, 0xAAAA55, 0xFFFFAA), c3(0x000000, 0x555555, 0xAAAAAA)], back: (1, 1, 0.14), front: (1, 2, 0.40), soft: 0.0, tufts: 0.0, tall: 2 },
    // 11 soft play carpet
    Growth { colours: [c3(0x5500AA, 0xFF55AA, 0xFFAAFF), c3(0x0000AA, 0x5555FF, 0x55FFFF), c3(0xAA5500, 0xFFAA00, 0xFFFF55), c3(0x005500, 0x55AA55, 0xAAFF55)], back: (1, 2, 0.50), front: (1, 3, 0.80), soft: 0.5, tufts: 0.012, tall: 5 },
    // 12 red flowers and clipped grass of a garden
    Growth { colours: [c3(0x005500, 0x00AA00, 0x55FF55), c3(0x005500, 0x00AA00, 0xAAFF55), c3(0x005500, 0x55AA00, 0x55FF55), c3(0x005500, 0x00AA00, 0xFF55AA)], back: (1, 3, 0.55), front: (2, 4, 0.72), soft: 0.8, tufts: 0.03, tall: 7 },
];
impl Place {
    pub fn load(world: usize, number: usize) -> Option<Place> {
        let mut r = part(3, world, number)?;
        let style = r.u8();
        r.u8();
        let w = r.u16() as i32;
        let pad = r.u16() as i32;
        let n = r.u8();
        let backs = (0..n).map(|_| r.u8()).collect();
        let size = w as usize * TALL;
        let (level, wall, zone) = (r.take(size), r.take(size), r.take(size));
        let hang = if r.u8() != 0 { Some(Sheet::read(&mut r)) } else { None };
        if r.u8() != 0 { Sheet::read(&mut r); }   // plants nearer to us than the game; no longer shown
        let items = list(&mut r, |r| Item { what: r.u8(), x: r.i16(), y: r.i16(), a: r.i16(), b: r.i16(), c: r.i16() });
        let movers = list(&mut r, Mover::read);
        let swarms = list(&mut r, Swarm::read);
        let spans = list(&mut r, |r| (r.u16() as i32, r.u16() as i32));
        let mut blades = [Vec::new(), Vec::new()];
        let mut lines = Vec::new();
        let n = r.u16();
        for _ in 0..n {
            let (x, y, kind) = (r.u16() as i32, r.u8() as i32, r.u8());
            let g = &GROWTH[kind - 1];
            if g.front.2 >= 0.6 { lines.push((x, y)) }
            let of = x * 7 + y * 4099;
            let mut blade = |front: usize, h: i32, salt: i32| {
                let c = &g.colours[(luck(of, salt + 2) * 3.4) as usize & 3];
                for k in 0..h { blades[front].push(Blade { x, y: y - 1 - k + front as i32, k: (k + 1) as f32, h: h as f32, soft: g.soft, colour: c[((k * 3) / h).min(2) as usize] }) }
            };
            for (f, (low, high, much)) in [g.back, g.front].into_iter().enumerate() {
                let f_ = f as i32 * 40;
                if luck(of, 10 + f_) < much { blade(f, low + (luck(of, 11 + f_) * (high - low + 1) as f32) as i32, 12 + f_) }
                // tufts: a few dots beside each other grow higher
                let near = (0..9).map(|d| (d - 4, luck((x + d - 4) * 7 + y * 4099, 30 + f_))).filter(|q| q.1 < g.tufts * if f == 0 { 1.0 } else { 0.6 }).map(|q| q.0.abs()).min();
                if let Some(d) = near { if luck(of, 31 + f_) < 0.8 { let most = if f == 0 { g.tall } else { g.tall.min(7) }; blade(f, (most as f32 * between(of, 32 + f_, 0.55, 1.0)) as i32 - d, 33 + f_) } }
            }
        }
        let n = r.u16();
        let map = r.take(n);
        let n = r.u16();
        let tiles = (0..n).map(|_| r.u16() as u16).collect();
        Some(Place { number, style, w, pad, backs, level, wall, zone, hang, items, movers, swarms, spans, blades, roots: Roots::new(w as usize, lines.into_iter()), map, tiles })
    }
    fn left(&self, camera: i32) -> i32 {
        let middle = camera + self.pad + 128;
        let (a, b) = self.spans.iter().find(|s| s.0 <= middle && middle < s.1).copied().unwrap_or((0, self.w));
        let left = camera - 32 + self.pad;
        (if b - a >= WIDE as i32 { left.clamp(a, b - WIDE as i32) } else { left }).clamp(0, (self.w - WIDE as i32).max(0))
    }
    fn is_water(&self) -> bool { self.items.iter().any(|i| i.what == 10) }
}

/// one world with the rooms around the player
pub struct Land {
    pub world: usize, small: Vec<Small>, styles: Vec<Style>, backs: Vec<Back>, rooms: Vec<Box<Place>>, wanted: VecDeque<usize>, other: Vec<u8>,
    pub now: usize,
    dark: Vec<u8>,
    /// tiles of the console that are laid over the ground: column, row, dots
    pub over: Vec<(i32, i32, [u8; 64])>,
    /// pictures that are laid over the walls behind everybody: walled up doors, a gate that goes up, a rainbow
    pub signs: Vec<(i32, i32, Small)>,
}
impl Land {
    pub fn new(world: usize) -> Option<Land> {
        let mut r = part(0, 0, 0)?;
        let small = list(&mut r, |r| { let (w, h) = (r.u8(), r.u8()); Small { w: w as i32, h: h as i32, dots: r.take(w * h) } });
        Some(Land { world, small, styles: Vec::new(), backs: Vec::new(), rooms: Vec::new(), wanted: VecDeque::new(), other: Vec::new(), now: 999, dark: Vec::new(), over: Vec::new(), signs: Vec::new() })
    }
    pub fn room(&self, number: usize) -> Option<&Place> { self.rooms.iter().find(|r| r.number == number).map(|r| &**r) }
    pub fn add(&mut self, number: usize) {
        if self.room(number).is_some() { return }
        let Some(p) = Place::load(self.world, number) else { return };
        if self.styles.iter().all(|s| s.number != p.style) { if let Some(s) = Style::load(self.world, p.style) { self.styles.push(s) } }
        for &b in &p.backs { if self.backs.iter().all(|q| q.number != b) { if let Some(b) = Back::load(b) { self.backs.push(b) } } }
        self.rooms.push(Box::new(p));
    }
    /// Is this the map of that room (but for the few blocks that change while one plays)?
    pub fn is_map_of(&self, number: usize, map: &[u8]) -> bool {
        self.room(number).is_some_and(|r| r.map.iter().zip(map).filter(|(a, b)| (**a ^ **b) & 127 != 0).count() * 8 < r.map.len())
    }
    /// Called for every picture: the room itself at once, its neighbours one by one afterwards.
    pub fn enter(&mut self, number: usize) {
        if number != self.now {
            self.now = number;
            self.rooms.retain(|r| r.number + 1 >= number && r.number <= number + 1 || r.number >= 40);
            self.add(number);
            let used: Vec<usize> = self.rooms.iter().flat_map(|r| r.backs.clone()).collect();
            self.backs.retain(|b| used.contains(&b.number));
            self.wanted.clear();
            self.wanted.extend([number + 1, number.wrapping_sub(1)]);
        } else if let Some(n) = self.wanted.pop_front() { self.add(n) }
    }
    pub fn style(&self) -> Option<&Style> { let s = self.room(self.now)?.style; self.styles.iter().find(|q| q.number == s) }
    pub fn style_of(&self, room: usize) -> Option<&Style> { let s = self.room(room)?.style; self.styles.iter().find(|q| q.number == s) }

    pub fn stage(&self, number: usize, camera: i32) -> Option<(i32, i32, &Roots)> { let r = self.room(number)?; let left = r.left(camera); Some((camera + r.pad - left, left, &r.roots)) }

    /// Draws only what one sees outside of the rooms.
    pub fn view(&mut self, picture: &mut [u8], back: usize, camera: i32, n: i32) {
        if self.backs.iter().all(|b| b.number != back) { self.backs.clear(); self.rooms.clear(); self.now = 999; if let Some(b) = Back::load(back) { self.backs.push(b) } }
        if let Some(b) = self.backs.iter().find(|b| b.number == back) { b.draw(&mut Paper { dots: picture }, &self.small, n, camera) }
    }

    /// Draws a room with everything in it, without the status bar.
    pub fn scene(&mut self, picture: &mut [u8], number: usize, map: &[u8], camera: i32, figures: &[Figure], n: i32) {
        let mut other = core::mem::take(&mut self.other);
        other.resize(WIDE * TALL, 0);
        let Some(room) = self.rooms.iter().find(|r| r.number == number) else { self.other = other; return };
        let Some(style) = self.styles.iter().find(|s| s.number == room.style) else { self.other = other; return };
        let left = room.left(camera);
        let shift = camera + room.pad - left;
        let (t, s) = (n as f32, &self.small);
        // behind the openings: up to three different views
        let mut seen = [false; 4];
        for y in 0..TALL { for z in &room.zone[y * room.w as usize + left as usize..][..WIDE] { seen[*z as usize & 3] = true } }
        for (k, b) in room.backs.iter().enumerate() {
            if !seen[k + 1] { continue }
            let Some(b) = self.backs.iter().find(|q| q.number == *b) else { continue };
            b.draw(&mut Paper { dots: &mut other }, s, n, left);
            for y in 0..TALL {
                let z = &room.zone[y * room.w as usize + left as usize..][..WIDE];
                for i in 0..WIDE { if z[i] as usize == k + 1 { picture[y * WIDE + i] = other[y * WIDE + i] } }
            }
        }
        self.other = other;
        let mut p = Paper { dots: picture };
        let v = Eye { room, left, n, t, small: s };
        v.movers(&mut p, 3);
        p.far(2);
        v.sheet(&mut p, &room.wall);
        v.lights(&mut p);
        v.movers(&mut p, 0);
        for m in room.swarms.iter().filter(|m| m.slot == 0) { m.draw(&mut p, s, n, left as f32) }
        p.far(1);
        if let Some(h) = &room.hang { h.draw(&mut p, left, t, 1.1) }
        // the ground, without the blocks the game has taken away or changed
        let mut changed: Vec<(i32, i32, usize, Vec<u8>)> = Vec::new();
        for cx in ((left - room.pad).max(0) >> 4)..=(left - room.pad + WIDE as i32) >> 4 {
            for cy in 0..10 {
                let at = cx as usize * ROWS + cy as usize;
                let (Some(&a), Some(&b)) = (map.get(at), room.map.get(at)) else { continue };
                let (a, b) = (a as usize & 127, b as usize & 127);
                let (x, y) = (cx * 16 + room.pad - left, 20 + cy * 16);
                if a != b && style.looks[0] != 8 {
                    let mut under = vec![NONE; 256];
                    for j in 0..16 { for i in 0..16 { if (0..WIDE as i32).contains(&(x + i)) { under[(j * 16 + i) as usize] = p.dots[(y + j) as usize * WIDE + (x + i) as usize] } } }
                    changed.push((x, y, a, under));
                }
            }
        }
        v.sheet(&mut p, &room.level);
        for (x, y, _, under) in &changed { for j in 0..16 { for i in 0..16 { p.dot(x + i, y + j, under[(j * 16 + i) as usize]) } } }
        for cx in ((left - room.pad).max(0) >> 4)..=(left - room.pad + WIDE as i32) >> 4 {
            for cy in 0..10 {
                let Some(&b) = map.get(cx as usize * ROWS + cy as usize) else { continue };
                let look = style.looks[b as usize & 127];
                let (x, y) = (cx * 16 + room.pad - left, 20 + cy * 16);
                if look >= 2 {
                    let k = match (cx * 7 + cy * 5 + cx * cy) % 4 { 0 => 0, k => k as usize };
                    p.put(&s[(look as usize - 2) * 4 + k], x as f32, y as f32);
                } else if look == 1 && changed.iter().any(|c| c.0 == x && c.1 == y) {
                    for j in 0..16 { for i in 0..16 { let c = style.atlas[(b as usize & 127) * 256 + (j * 16 + i) as usize]; if c != NONE { p.dot(x + i, y + j, c) } } }
                }
            }
        }
        for (cx, cy, dots) in &self.over { for (k, &c) in dots.iter().enumerate() { if c != NONE { p.dot(cx * 8 + k as i32 % 8 + room.pad - left, 20 + cy * 8 + k as i32 / 8, c) } } }
        for (x, y, dots) in &self.signs { p.put(dots, (x + room.pad - left) as f32, *y as f32) }
        v.movers(&mut p, 1);
        for m in room.swarms.iter().filter(|m| m.slot == 1) { m.draw(&mut p, s, n, left as f32) }
        v.items(&mut p);
        v.jets(&mut p, false);
        v.quicksand(&mut p);
        v.flowers(&mut p, 0);
        v.blades(&mut p, 0);
        let before = room.items.iter().any(|i| i.what == 4).then(|| p.dots.to_vec());
        people(&mut p, figures, shift, left, &room.roots);
        v.jets(&mut p, true);
        v.blades(&mut p, 1);
        v.flowers(&mut p, 1);
        if let Some(b) = before { v.sink(&mut p, &b, figures, shift); v.surfaces(&mut p) }
        v.movers(&mut p, 2);
        for m in room.swarms.iter().filter(|m| m.slot == 2) { m.draw(&mut p, s, n, left as f32) }
        let mut dark = core::mem::take(&mut self.dark);
        self.darkness(&mut p, &mut dark, number, map, left);
        self.dark = dark;
    }

    /// places the game keeps dark until there is light: blocks of the look 1 .. see `looks` = 255
    fn darkness(&self, p: &mut Paper, level: &mut Vec<u8>, number: usize, map: &[u8], left: i32) {
        let Some(room) = self.room(number) else { return };
        let Some(style) = self.styles.iter().find(|s| s.number == room.style) else { return };
        if style.looks[0] != 9 { level.clear(); return }
        let cols = (room.map.len() / ROWS) as i32;
        // how dark every quarter of a block is, slowly following what the game says
        let w = 41;
        if level.len() != (w * 23) as usize { level.clear(); level.resize((w * 23) as usize, 255) }
        let is_dark = |x: i32, y: i32| { let (cx, cy) = ((x + left - room.pad).div_euclid(16).clamp(0, cols - 1), ((y - 20).div_euclid(16)).clamp(0, 9)); map.get(cx as usize * ROWS + cy as usize).is_some_and(|b| b & 127 == 104) };
        for y in 0..TALL as i32 {
            for x in 0..WIDE as i32 {
                let mut k = 0;
                for (a, b) in [(-5, 0), (5, 0), (0, -5), (0, 5), (-9, -6), (9, 6), (-9, 6), (9, -6)] { if is_dark(x + a, y + b) { k += 1 } }
                if k == 0 { continue }
                let d = &mut p.dots[y as usize * WIDE + x as usize];
                let q = k as f32 / 8.0 * 1.25 - 0.1;
                let steps = floorf(q * 3.0 + mixed(x + left, y) * 0.9) as u8;
                let mut c = *d & 0xc0;
                for s in [0, 2, 4] { c |= (*d >> s & 3).saturating_sub(steps) << s }
                *d = c;
            }
        }
    }
}

struct Eye<'a> { room: &'a Place, left: i32, n: i32, t: f32, small: &'a [Small] }
impl Eye<'_> {
    fn sheet(&self, p: &mut Paper, dots: &[u8]) {
        let w = self.room.w as usize;
        for y in 0..TALL {
            let row = &dots[y * w + self.left as usize..][..WIDE];
            for (d, &c) in p.dots[y * WIDE..(y + 1) * WIDE].iter_mut().zip(row) { if c != NONE { *d = c } }
        }
    }
    /// slot 3: outside, behind every wall; 0: in front of the back wall; 1: before the figures; 2: nearest to us.
    /// What flies does not do so under water.
    fn movers(&self, p: &mut Paper, slot: u8) {
        let water = self.room.is_water();
        for m in self.room.movers.iter().filter(|m| m.slot == slot) {
            if !water || m.way != 0 { m.draw(p, self.small, self.n, self.left as f32); continue }
            let before = p.dots.to_vec();
            m.draw(p, self.small, self.n, self.left as f32);
            for y in 0..TALL { let z = &self.room.zone[y * self.room.w as usize + self.left as usize..][..WIDE]; for i in 0..WIDE { if z[i] == 2 { p.dots[y * WIDE + i] = before[y * WIDE + i] } } }
        }
    }
    fn items_of(&self, what: usize) -> impl Iterator<Item = (usize, &Item)> { self.room.items.iter().enumerate().filter(move |(_, i)| i.what == what) }

    /// light on the wall behind: from fires (warm, unsteady) and from windows (still, slanting)
    fn lights(&self, p: &mut Paper) {
        let t = self.t;
        for (k, q) in self.items_of(1) {
            let (x, y) = (q.x - self.left, q.y);
            if q.a & 4 != 0 { continue } // one of several flames that stand together
            let size = [34.0, 58.0, 46.0, 24.0][q.a as usize & 3];
            let k = k as f32;
            let r: f32 = size + sinf(t * 0.31 + k * 2.0) * 1.6 + sinf(t * 0.83 + k) * 1.2;
            let e = r as i32 + 1;
            if x < -e || x > WIDE as i32 + e { continue }
            for dy in -e..=e {
                for dx in -e..=e {
                    let (px, py) = (x + dx, y + 3 + dy);
                    if !(0..WIDE as i32).contains(&px) || !(0..TALL as i32).contains(&py) { continue }
                    let light = (1.0 - (dx * dx + dy * dy) as f32 / (r * r)) * 1.75 - mixed(px + self.left, py);
                    if light <= 0.0 { continue }
                    if self.room.wall[py as usize * self.room.w as usize + (px + self.left) as usize] == NONE && self.room.level[py as usize * self.room.w as usize + (px + self.left) as usize] == NONE { continue }
                    let c = &mut p.dots[py as usize * WIDE + px as usize];
                    let (mut red, mut green, mut blue) = (*c & 3, *c >> 2 & 3, *c >> 4 & 3);
                    red = (red + if light > 1.12 { 2 } else { 1 }).min(3);
                    if light > 0.85 { green = (green + 1).min(3) }
                    if light > 0.3 { blue = blue.saturating_sub(1) }
                    *c = red | green << 2 | blue << 4;
                }
            }
        }
        for (k, q) in self.items_of(2) {
            let (x, y) = (q.x - self.left, q.y);
            if !(-90..WIDE as i32 + 90).contains(&x) { continue }
            let half = q.a / 2 - 2;
            for j in 0..62i32 {
                let mid = x + 8 + j * 3 / 4;
                let wide = half + j / 6;
                for i in -wide..=wide {
                    let (px, py) = (mid + i, y + 5 + j);
                    if !(0..WIDE as i32).contains(&px) || !(0..TALL as i32).contains(&py) { continue }
                    let light = 0.62 - j as f32 / 100.0 - (i.abs() as f32 / wide as f32) * 0.22 + sinf(t * 0.013 + k as f32) * 0.05;
                    if light < mixed(px + self.left, py) { continue }
                    if self.room.wall[py as usize * self.room.w as usize + (px + self.left) as usize] == NONE { continue }
                    let c = &mut p.dots[py as usize * WIDE + px as usize];
                    let (red, green, blue) = ((*c & 3) + 1, (*c >> 2 & 3) + 1, *c >> 4 & 3);
                    *c = red.min(3) | green.min(3) << 2 | blue << 4;
                }
            }
            for j in 0..6 {
                // dust in the light
                let u = rest(t * 0.0021 * between(j, 7, 0.6, 1.4) + luck(j + k as i32 * 9, 8), 1.0);
                let g = 8.0 + u * 52.0;
                p.dot(x + 8 + (g * 0.75 + sinf(t * 0.02 + j as f32) * half as f32 * 0.7) as i32, y + g as i32, rgb(0xFFFFAA));
            }
        }
    }

    /// Water that shoots up out of the bottom and throws up whoever lands on it. The column climbs in zigzag bands, as in the old game;
    /// on top it boils over and falls down on both sides. `front`: only the froth in front of the feet of those who stand on it.
    fn jets(&self, p: &mut Paper, front: bool) {
        let t = self.t;
        let (dark, deep, blue, pale, white) = (rgb(0x00AAFF), rgb(0x55AAFF), rgb(0x55FFFF), rgb(0xAAFFFF), rgb(0xFFFFFF));
        for (k, q) in self.items_of(11) {
            // a, b: how wide the column and its head are; c: where the column ends
            let (x, y, w, k) = (q.x - self.left, q.y, q.a, k as i32 * 97);
            let (mid, half) = (x + w / 2, q.b / 2);
            if mid + half < -30 || mid - half > WIDE as i32 + 30 { continue }
            let round = |p: &mut Paper, cx: f32, cy: f32, r: f32, low: i32| {
                let n = r as i32 + 1;
                for dy in -n..=n { for dx in -n..=n {
                    let (px, py) = (floorf(cx) as i32 + dx, floorf(cy) as i32 + dy);
                    let (ex, ey) = (px as f32 + 0.5 - cx, py as f32 + 0.5 - cy);
                    if ex * ex + ey * ey > r * r || py > low { continue }
                    let light = 0.5 - (ey + ex * 0.4) / r * 0.55 + (mixed(px + self.left, py) - 0.5) * 0.35;
                    p.dot(px, py, if light > 0.52 { white } else if light > 0.22 { pale } else if light > 0.04 { blue } else { deep });
                } }
            };
            if front {
                for j in 0..q.b / 5 {
                    let u = rest(t * 0.045 * between(j + k, 31, 0.7, 1.4) + luck(j + k, 32), 1.0);
                    let cx = (mid - half) as f32 + 3.0 + (j as f32 + luck(j + k, 33) * 0.6) * 5.0;
                    round(p, cx, y as f32 + 4.5 - sinf(u * 3.14) * 1.6, 1.6 + sinf(u * 3.14) * 1.0, y + 7);
                }
                continue;
            }
            for i in -1..=w {
                let px = x + i;
                if !(0..WIDE as i32).contains(&px) { continue }
                let side = i.min(w - 1 - i);
                // two teeth side by side, a little uneven
                let tooth = (i % 16 - 8).abs() as f32 * 0.55 + luck(i, 40 + k) * 2.2;
                let slow = 1.45 - 0.25 * (1.0 - (side.max(0) as f32 / (w / 2) as f32));
                for py in y + 8..q.c {
                    let j = (py - y) as f32;
                    let ripple = sinf(j * 0.22 + t * 0.31 + i as f32 * 0.9);
                    if side < 0 { if ripple < 0.55 { continue } } else if side == 0 && ripple < -0.7 { continue }
                    let u = rest(j - tooth + t * slow, 16.0);
                    let streak = rest(j * 0.9 + t * between(i, 41 + k, 2.2, 3.4) + luck(i, 42 + k) * 60.0, 41.0);
                    let mut c = if u < 3.6 { white } else if u < 7.6 { pale } else if u < 12.2 { blue } else { deep };
                    if streak < 4.0 { c = white } else if streak > 36.0 && c != white { c = dark }
                    if side <= 0 { c = if c == white { pale } else { deep } } else if side == 1 && c != white { c = blue }
                    p.dot(px, py, c);
                }
            }
            // what falls back beside the column
            for j in 0..18 {
                let s = if j & 1 == 0 { 1.0 } else { -1.0 };
                let u = rest(t * between(j + k, 51, 0.014, 0.026) + luck(j + k, 52), 1.0);
                let far = w as f32 / 2.0 + between(j + k, 53, 2.0, (half - w / 2) as f32 + 3.0) + u * between(j + k, 54, 0.0, 6.0);
                let py = y as f32 + 9.0 + u * u * between(j + k, 55, 46.0, 130.0);
                if py as i32 >= q.c { continue }
                let px = (mid as f32 + s * far) as i32;
                p.dot(px, py as i32, pale);
                p.dot(px, py as i32 + 1, if u > 0.3 { blue } else { white });
                if u > 0.5 { p.dot(px, py as i32 + 2, deep) }
            }
            for py in y + 6..y + 12 { for px in mid - half + 8..mid + half - 8 { p.dot(px, py, pale) } }
            // the head: balls of foam that swell and sink back, the lower ones first
            for row in [1, 0] {
                let many = q.b / 9 - row;
                for j in 0..many {
                    let f = (j as f32 + 0.5) / many as f32 * 2.0 - 1.0;
                    let swell = sinf(t * between(j + k, 61 + row, 0.10, 0.19) + luck(j + k, 63 + row) * 6.3);
                    let r = 6.6 - f * f * 1.6 + swell * 1.2 - row as f32 * 0.8;
                    let cx = mid as f32 + f * (half as f32 - 3.0 - row as f32 * 5.0) + sinf(t * 0.07 + j as f32 * 2.1) * 0.8;
                    // the uppermost stay below the line one stands on
                    round(p, cx, y as f32 + 1.0 + r + row as f32 * 5.0 + (1.0 - swell) * 0.5 + f * f * 2.0, r, 999);
                }
            }
            // drops that are thrown up
            for j in 0..9 {
                let u = rest(t * between(j + k, 71, 0.020, 0.034) + luck(j + k, 72), 1.0);
                let round = floorf(t * between(j + k, 71, 0.020, 0.034) + luck(j + k, 72)) as i32;
                let px = mid as f32 + (luck(j + k, round + 73) * 2.0 - 1.0) * (half as f32 * 0.6 + u * 12.0);
                let py = y as f32 + 2.0 - sinf(u * 3.14) * between(j + k, round + 74, 5.0, 15.0) + u * 8.0;
                p.dot(px as i32, py as i32, if j & 1 == 0 { white } else { pale });
                if j % 3 == 0 { p.dot(px as i32, py as i32 + 1, blue) }
            }
        }
    }

    /// Quicksand: it sinks in slow ripples, faster in the middle, and grains run down with it.
    fn quicksand(&self, p: &mut Paper) {
        let t = self.t;
        let c = [rgb(0x550000), rgb(0xAA5500), rgb(0xFFAA00), rgb(0xFFAA55), rgb(0xFFFF55)];
        for (_, q) in self.items_of(12) {
            for i in 0..q.a {
                let px = q.x - self.left + i;
                if !(0..WIDE as i32).contains(&px) { continue }
                let side = i.min(q.a - 1 - i);
                // the hollow on top, and how far the middle of a ripple runs ahead
                let deep = (side as f32 * 0.35).min(4.0);
                let ahead = sinf(i as f32 * 0.19 + q.x as f32) * 2.6 + (side as f32 * 0.35).min(7.0);
                let world = q.x + i;
                for j in deep as i32..q.b {
                    let u = rest(j as f32 - ahead - t * 0.26, 13.0);
                    let grain = mixed(world, j - (t * 0.26) as i32 + q.y);
                    let run = rest(j as f32 - t * between(world, 91, 0.5, 1.1) + luck(world, 92) * 53.0, 53.0);
                    let mut k = if u < 1.2 { 1 } else if u < 3.4 { if grain < 0.5 { 1 } else { 2 } } else if u < 7.5 { if grain < 0.4 { 2 } else { 3 } } else if u < 11.0 { if grain < 0.72 { 3 } else { 2 } } else if grain < 0.35 { 4 } else { 3 };
                    if run < 2.0 { k = 4 } else if run < 3.0 { k = 1 }
                    if side < 2 && grain < 0.7 - side as f32 * 0.3 { k = 1 }
                    if j as f32 <= deep + 1.0 { k = if grain < 0.6 { 1 } else { 0 } }
                    p.dot(px, q.y + j, c[k]);
                }
            }
        }
    }

    fn items(&self, p: &mut Paper) {
        let t = self.t;
        for (k, q) in self.room.items.iter().enumerate() {
            let (x, y) = (q.x - self.left, q.y);
            if !(-90..WIDE as i32 + 90).contains(&x) { continue }
            let kf = k as f32;
            match q.what {
                1 => {
                    let base = q.b as usize;
                    let f = ((self.n / 5 + k as i32) & 3) as usize;
                    let flame = &self.small[base + f];
                    if q.c > 0 { let s = &self.small[q.c as usize]; p.put(s, (x - s.w / 2) as f32, (y + 5) as f32) }
                    p.put(flame, (x - flame.w / 2) as f32, (y + 5 - flame.h) as f32);
                    let many = [2, 6, 4, 0][q.a as usize & 3];
                    for j in 0..many {
                        let u = rest(t * 0.013 + j as f32 / many as f32 + kf * 0.37, 1.0);
                        if u < 0.7 { p.dot(x + (sinf(u * 9.0 + j as f32 * 3.0) * (3.0 + many as f32)) as i32, y - 3 - (u * (20.0 + 6.0 * many as f32)) as i32, rgb(if u < 0.35 { 0xFFFF55 } else { 0xFF5500 })) }
                    }
                }
                3 => {
                    let ki = k as i32;
                    let per = between(ki, 21, 110.0, 260.0) as i32;
                    let u = ((self.n + (luck(ki, 22) * per as f32) as i32) % per) as f32;
                    let fall = q.y as f32 + if u < 40.0 { 0.0 } else { (u - 40.0) * (u - 40.0) * 0.045 };
                    let end = q.a as f32 - 1.0;
                    let (a, b) = [(0x55AAFF, 0xAAFFFF), (0x55AA00, 0xAAFF55), (0xFF5500, 0xFFFF55), (0xFF55AA, 0xFFAAAA)][q.b as usize & 3];
                    if fall < end { p.dot(x, fall as i32, rgb(a)); p.dot(x, fall as i32 + 1, rgb(b)) } else {
                        let since = u - 40.0 - sqrtf((end - q.y as f32).max(0.0) / 0.045);
                        if since < 9.0 { let w = 1 + (since / 3.0) as i32; let up = if since < 5.0 { 2 } else { 1 }; p.dot(x - w, end as i32 - up + 1, rgb(b)); p.dot(x + w, end as i32 - up + 1, rgb(b)) }
                    }
                }
                5 => {
                    // smoke
                    for j in 0..6 {
                        let u = rest(t * 0.0042 + j as f32 / 6.0 + kf * 0.13, 1.0);
                        let r = 1 + (u * (3.0 + q.b as f32)) as i32;
                        let (sx, sy) = (x + (sinf(u * 5.0 + kf) * 2.5 + u * 8.0) as i32, y - (u * (24.0 + 12.0 * q.b as f32)) as i32);
                        let (hi, lo) = if q.a == 0 { (0xFFFFFF, 0xAAAAAA) } else { (0x5555AA, 0x000055) };
                        for dy in -r..=r { for dx in -r..=r { if dx * dx + dy * dy <= r * r && (u < 0.45 || (sx + dx + sy + dy) & 1 == 0) && (u < 0.75 || (sy + dy) & 1 == 0) { p.dot(sx + dx, sy + dy, rgb(if dy <= 0 { hi } else { lo })) } } }
                    }
                }
                6 => {
                    // eyes that open in the dark and look about
                    let per = 420 + (k as i32 * 53) % 200;
                    let u = (self.n + k as i32 * 131) % per;
                    if u > 190 { continue }
                    let round = (self.n + k as i32 * 131) / per;
                    let (ex, ey) = (x + ((luck(round, k as i32) - 0.5) * q.a as f32) as i32, y + ((luck(round, 50 + k as i32) - 0.5) * q.b as f32 * 0.5) as i32);
                    let shut = u < 6 || u > 184 || (u / 5) % 15 == 9;
                    let look = if u / 60 == 1 { 1 } else { 0 };
                    for e in [-3, 2] { if !shut { p.dot(ex + e, ey, rgb(0xFFFF55)); p.dot(ex + e + 1, ey, rgb(0xFFFF55)); p.dot(ex + e + look, ey, rgb(0xAA5500)) } }
                }
                7 => {
                    // a waterfall: streaks that fall, spray at its foot
                    let (w, h) = (q.a, q.b);
                    let cs = [[0x0055AA, 0x55AAFF, 0xAAFFFF, 0xFFFFFF], [0x005500, 0x55AA00, 0xAAFF55, 0xFFFFAA], [0xAA5500, 0xFFAA55, 0xFFFF55, 0xFFFFAA], [0x000000, 0x555500, 0x555500, 0xAAAA55]][q.c as usize % 4];
                    for i in 0..w {
                        if !(0..WIDE as i32).contains(&(x + i)) { continue }
                        let ph = luck(i + k as i32 * 40, 3) * 64.0;
                        let side = i.min(w - 1 - i);
                        for j in 0..h {
                            let a = rest(j as f32 - t * between(i, 4, 1.5, 2.3) + ph, 23.0);
                            let b = rest(j as f32 * 0.8 - t * 1.1 + ph * 1.7, 37.0);
                            let c = if a < 3.0 { 3 } else if a < 8.0 { 2 } else if b < 12.0 { 1 } else if side == 0 { 0 } else { 1 + (luck(i, 6) > 0.6) as usize };
                            if side == 0 && (j + self.n / 3) % 5 == 0 { continue }
                            p.dot(x + i, y + j, rgb(cs[c]));
                        }
                    }
                    for j in 0..w * 2 {
                        let u = rest(t * 0.04 * between(j, 9, 0.7, 1.3) + luck(j, 10), 1.0);
                        p.dot(x + (luck(j, 11) * w as f32 + (luck(j, 12) - 0.5) * 16.0 * u) as i32, y + h - 1 - (sinf(u * 3.14) * between(j, 13, 2.0, 9.0)) as i32, rgb(cs[3 - (j & 1) as usize]));
                    }
                }
                8 => {
                    // a flag: columns that rise and fall, more the further from the pole
                    let s = &self.small[q.a as usize];
                    for i in 0..s.w {
                        let d = rintf(sinf(i as f32 * 0.42 - t * 0.13 + kf) * (i as f32 / s.w as f32) * 2.6) as i32;
                        let light = sinf(i as f32 * 0.42 - t * 0.13 + kf + 1.3);
                        for j in 0..s.h {
                            let mut c = s.dots[(j * s.w + i) as usize];
                            if c == NONE { continue }
                            if light < -0.55 && i > 1 { let mut e = 0; for b in [0, 2, 4] { e |= (c >> b & 3).saturating_sub(1) << b } c = e }
                            p.dot(x + if q.b != 0 { -i } else { i }, y + j + if i > 0 { d } else { 0 }, c);
                        }
                    }
                }
                _ => {}
            }
        }
    }

    /// the moving skin of water, lava and the like, in front of the figures' feet
    /// how high the skin of a liquid is at a column of the room
    fn skin(&self, q: &Item, x: i32) -> i32 { q.y + rintf(sinf(x as f32 * 0.11 + self.t * 0.05) * 0.9 + sinf(x as f32 * 0.047 - self.t * 0.031) * 0.9) as i32 }

    /// What of the figures is below the skin: mud, lava and slime hide it, in water it turns blue as long as the rest looks out.
    fn sink(&self, p: &mut Paper, before: &[u8], figures: &[Figure], shift: i32) {
        for (_, q) in self.items_of(4) {
            for f in figures {
                let x0 = f.x + shift;
                if f.y + f.dots.h < q.y - 2 || f.y > q.y + 48 { continue }
                let clear = matches!(q.b, 0 | 3 | 7);
                let Some(first) = f.dots.dots.iter().position(|d| *d != NONE) else { continue };
                if clear && f.y + first as i32 / f.dots.w > q.y - 4 { continue }
                for i in 0..f.dots.w {
                    let (sx, x) = (x0 + i, x0 + i + self.left);
                    if !(0..WIDE as i32).contains(&sx) || !(q.x..q.x + q.a).contains(&x) { continue }
                    for y in self.skin(q, x).max(f.y).max(0)..(f.y + f.dots.h).min(q.y + 48).min(TALL as i32) {
                        if f.dots.dots[((y - f.y) * f.dots.w + i) as usize] == NONE { continue }
                        let k = y as usize * WIDE + sx as usize;
                        let c = p.dots[k];
                        if !clear { p.dots[k] = before[k] }
                        else if (c ^ before[k]) & 63 != 0 { p.dots[k] = (c & 3).saturating_sub(1) | (c >> 2 & 3).max(1) << 2 | ((c >> 4 & 3) + 1).min(3) << 4 }
                    }
                }
            }
        }
    }

    fn surfaces(&self, p: &mut Paper) {
        let t = self.t;
        for (_, q) in self.items_of(4) {
            let (low, mid, high) = [(0x0055AA, 0x55AAFF, 0xFFFFFF), (0xFF0000, 0xFFAA00, 0xFFFF55), (0x005500, 0x55AA00, 0xAAFF55), (0x0055FF, 0x55FFFF, 0xFFFFFF), (0x000000, 0x555500, 0xAAAA55), (0x550055, 0xAA00AA, 0xFF55FF), (0xFFAAAA, 0xFFFFAA, 0xFFFFFF), (0xAA5500, 0xFFAA55, 0xFFFFAA), (0xAA5500, 0xFFAA00, 0xFFFF55)][q.b as usize % 9];
            for i in 0..q.a {
                let x = q.x + i;
                let sx = x - self.left;
                if !(0..WIDE as i32).contains(&sx) { continue }
                let y = self.skin(q, x);
                p.dot(sx, y, rgb(high));
                p.dot(sx, y + 1, rgb(mid));
                if (x + self.n / 9) % 7 < 3 { p.dot(sx, y + 2, rgb(mid)) } else if q.b == 1 { p.dot(sx, y + 2, rgb(low)) }
                let g = sinf(x as f32 * 0.19 - t * 0.04) + sinf(x as f32 * 0.083 + t * 0.027);
                if g > 1.35 { p.dot(sx, y + 5, rgb(mid)) }
                if g < -1.45 { p.dot(sx, y + 8, rgb(mid)) }
            }
            if matches!(q.b, 1 | 2 | 4 | 5 | 6 | 8) {
                // bubbles that swell and burst
                for j in 0..q.a / 22 {
                    let per = between(j, 81, 90.0, 220.0);
                    let u = rest(t + luck(j, 82) * per, per) / per;
                    let round = floorf((t + luck(j, 82) * per) / per) as i32;
                    let x = q.x + 3 + (luck(round, j) * (q.a - 6) as f32) as i32 - self.left;
                    if u < 0.3 { p.dot(x, q.y + 1, rgb(high)) }
                    else if u < 0.55 { for d in [-1, 0, 1] { p.dot(x + d, q.y - 1, rgb(mid)) } p.dot(x, q.y - 2, rgb(high)) }
                    else if u < 0.62 { p.dot(x - 3, q.y - 3, rgb(high)); p.dot(x + 3, q.y - 3, rgb(high)); p.dot(x, q.y - 5, rgb(mid)) }
                }
            }
        }
    }

    fn blades(&self, p: &mut Paper, front: usize) {
        for b in &self.room.blades[front] {
            let x = b.x - self.left;
            if !(-10..WIDE as i32 + 10).contains(&x) { continue }
            let q = b.k / b.h;
            let bend = if b.soft == 0.0 { 0.0 } else { wind(b.x as f32, self.t * if b.soft > 1.2 { 0.6 } else { 1.0 }) * q * sqrtf(q) * (b.h * 0.42 + 0.5) * b.soft };
            p.dot(x + rintf(bend) as i32, b.y, b.colour);
        }
    }

    fn flowers(&self, p: &mut Paper, front: i32) {
        for (_, f) in self.items_of(9) {
            let x = f.x - self.left;
            if f.c & 1 != front || !(-10..WIDE as i32 + 10).contains(&x) { continue }
            let w = wind(f.x as f32, self.t);
            let mut dx = 0;
            for k in 0..f.a {
                dx = rintf(w * libm::powf(k as f32 / f.a as f32, 1.4) * f.a as f32 * 0.34) as i32;
                let (sx, sy) = (x + dx, f.y - 1 - k);
                p.dot(sx, sy, rgb(if k % 3 != 0 { 0x005500 } else { 0x55AA00 }));
                if k == f.a / 3 { p.dot(sx - 1, sy, rgb(0x55AA00)); p.dot(sx - 2, sy - 1, rgb(0x55AA00)); p.dot(sx + 1, sy, rgb(0x005500)); p.dot(sx + 2, sy - 1, rgb(0x005500)) }
            }
            let b = &self.small[f.b as usize];
            p.put(b, (x + dx - b.w / 2) as f32, (f.y - 1 - f.a - b.h / 2) as f32);
        }
    }
}
