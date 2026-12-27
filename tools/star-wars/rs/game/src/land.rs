//! The levels: painted scenery, what moves in it, and how all of it comes on the screen.
use crate::screen::Screen;
use crate::wide::{luck, rest, wind, Figure, Moment, Paper, Reader, FIRST, NEAR, TALL, WIDE};
use alloc::vec::Vec;
use libm::{floorf, sinf};

static ART: &[u8] = include_bytes!("../data/art.dat");

/// a picture in up to 255 colours, 0 is a hole
pub struct Sheet { pub w: i32, pub h: i32, pub dots: Vec<u8>, pub colours: Vec<u32> }
impl Sheet {
    pub fn read(r: &mut Reader) -> Sheet {
        let (w, h) = (r.u16() as i32, r.u16() as i32);
        let colours = r.colours();
        let n = (w * h) as usize;
        let dots = r.b[r.at..r.at + n].to_vec();
        r.at += n;
        Sheet { w, h, dots, colours }
    }
}
/// a small thing with several pictures
pub struct Sprite { pub frames: Vec<Sheet> }
/// how something moves: see `Land::things`
pub struct Thing { pub sprite: usize, pub way: u8, pub layer: u8, pub x: f32, pub y: f32, pub v: [f32; 4] }

pub fn chapter(n: usize) -> Option<Reader> {
    let count = u16::from_le_bytes([ART[0], ART[1]]) as usize;
    if n >= count { return None }
    let e = &ART[2 + n * 8..][..8];
    let (at, len) = (u32::from_le_bytes(e[..4].try_into().unwrap()) as usize, u32::from_le_bytes(e[4..].try_into().unwrap()) as usize);
    if len == 0 { return None }
    Some(Reader { b: miniz_oxide::inflate::decompress_to_vec(&ART[at..at + len]).ok()?, at: 0 })
}
pub struct Land {
    pub level: usize,
    main: Sheet,
    /// where the level's upper left corner is in the picture, and which part of it may be seen
    origin: (i32, i32), room: [i32; 4],
    far: Vec<(Sheet, f32, f32, f32)>,
    sprites: Vec<Sprite>,
    things: Vec<Thing>,
    camera: (i32, i32),
    /// which cells of 8 x 8 carry somebody
    solid: (i32, i32, Vec<u8>),
    /// how high the flood stands, as a place in the level
    flood: i32,
}
impl Land {
    pub fn load(level: usize) -> Option<Land> {
        let mut r = chapter(level)?;
        let main = Sheet::read(&mut r);
        let origin = (r.i16(), r.i16());
        let room = [r.i16(), r.i16(), r.i16(), r.i16()];
        let far = (0..r.u8()).map(|_| { let v = (r.f32(), r.f32(), r.f32()); (Sheet::read(&mut r), v.0, v.1, v.2) }).collect();
        let sprites = (0..r.u8()).map(|_| Sprite { frames: (0..r.u8()).map(|_| Sheet::read(&mut r)).collect() }).collect();
        let things = (0..r.u16()).map(|_| Thing { sprite: r.u8(), way: r.u8() as u8, layer: r.u8() as u8, x: r.f32(), y: r.f32(), v: [r.f32(), r.f32(), r.f32(), r.f32()] }).collect();
        let (w, h) = (r.u16() as i32, r.u16() as i32);
        let solid = (w, h, r.b[r.at..].to_vec());
        Some(Land { level, main, origin, room, far, sprites, things, camera: (0, 0), solid, flood: 1000 })
    }
    /// the place in the level that is at the upper left of the picture
    pub fn view(&self, m: &Moment) -> (i32, i32) {
        let (x, y) = m.camera();
        let [x0, x1, y0, y1] = self.room;
        let c = |v: i32, a: i32, b: i32, n: i32| if b - a <= n { (a + b - n) / 2 } else { v.clamp(a, b - n) };
        (c(x - (WIDE as i32 - 256) / 2, x0, x1, WIDE as i32), c(y + FIRST, y0, y1, TALL as i32))
    }
    pub fn draw(&mut self, p: &mut Paper, m: &Moment, screen: &Screen, figures: &[Figure], time: i32) {
        let (vx, vy) = self.view(m);
        self.camera = (vx, vy);
        // the original shows the other half of its map from the line where the flood begins
        self.flood = m.camera().1 + (0..240).find(|l| screen.lines[*l].0 & 0x400 != 0).unwrap_or(400) as i32;
        // the depth, layer by layer
        for (k, (s, fx, fy, drift)) in self.far.iter().enumerate() {
            let dx = floorf(vx as f32 * fx + time as f32 * drift) as i32;
            let dy = floorf((vy - self.room[2]) as f32 * fy) as i32;
            for y in 0..TALL as i32 {
                let row = &s.dots[((y + dy).clamp(0, s.h - 1) * s.w) as usize..][..s.w as usize];
                for x in 0..WIDE as i32 {
                    let c = row[(x + dx).rem_euclid(s.w) as usize];
                    if c != 0 { p.dots[y as usize * WIDE + x as usize] = s.colours[c as usize] | 4 << 24 }
                }
            }
            self.things(p, k as u8, time, figures);
        }
        // the level itself
        let (ox, oy) = (vx + self.origin.0, vy + self.origin.1);
        for y in 0..TALL as i32 {
            let sy = (y + oy).clamp(0, self.main.h - 1);
            for x in 0..WIDE as i32 {
                let sx = (x + ox).clamp(0, self.main.w - 1);
                let c = self.main.dots[(sy * self.main.w + sx) as usize];
                if c != 0 { p.dots[y as usize * WIDE + x as usize] = self.main.colours[c as usize] | 2 << 24 }
            }
        }
        self.things(p, 8, time, figures);
        for f in figures.iter().filter(|f| f.number < 16) { self.shadow(p, f) }
        for f in figures.iter().rev() { put_figure(p, f, f.x - vx, f.y - vy) }
        self.things(p, 9, time, figures);
    }
    /// for a painting that fills the picture: what lies behind it
    pub fn far_away(&self, p: &mut Paper, time: i32) {
        for (k, f) in self.far.iter().enumerate() {
            for (d, c) in p.dots.iter_mut().zip(&f.0.dots) { if *c != 0 { *d = f.0.colours[*c as usize] | 4 << 24 } }
            self.things(p, k as u8, time, &[]);
        }
    }
    /// and the painting itself, moved by some dots, with what lives in it
    pub fn near(&self, p: &mut Paper, dx: i32, dy: i32, time: i32) {
        let (w, h) = (self.main.w, self.main.h);
        for y in 0..TALL as i32 { for x in 0..WIDE as i32 {
            let (mut sx, sy) = (x - dx + self.origin.0, y - dy + self.origin.1);
            if w == 512 { sx &= 511 } // a hall that goes on and on
            if sx < 0 || sy < 0 || sx >= w || sy >= h { continue }
            let c = self.main.dots[(sy * w + sx) as usize];
            if c != 0 { p.dots[y as usize * WIDE + x as usize] = self.main.colours[c as usize] | 2 << 24 }
        } }
        self.things(p, 8, time, &[]);
        self.things(p, 9, time, &[]);
    }
    /// is this place of the level firm ground?
    pub fn firm(&self, x: i32, y: i32) -> bool {
        let (w, h, s) = &self.solid;
        let (x, y) = (x >> 3, y >> 3);
        if x < 0 || y < 0 || x >= *w || y >= *h { return false }
        let i = (y * w + x) as usize;
        s[i >> 3] >> (7 - (i & 7)) & 1 != 0
    }
    /// the shadow of a figure on the ground under it, fainter the higher it is
    fn shadow(&self, p: &mut Paper, f: &Figure) {
        if self.solid.0 == 1 && f.kind == 48 { return } // brings its own shadow
        if self.solid.0 == 1 { // seen from above: the shape itself lies on the ground beside it
            for j in 0..f.h { for i in 0..f.w { if f.dots[(j * f.w + i) as usize] != 0 { p.dim(f.x + i + 4 - self.camera.0, f.y + j + 5 - self.camera.1, 150) } } }
            return
        }
        let Some(last) = f.dots.iter().rposition(|d| *d != 0) else { return };
        let feet = f.y + last as i32 / f.w;
        let x = f.x + f.w / 2;
        if self.firm(x, feet - 6) { return }
        let Some(d) = (-2..44).find(|d| self.firm(x, feet + d)) else { return };
        let g = (feet + d) & !7;
        let (r, k) = ((f.w as f32 * 0.42).min(13.0) * (1.0 - d.max(0) as f32 / 90.0), 150 - d.max(0) * 2);
        for j in -1..3 { for i in -(r as i32) - 1..=r as i32 + 1 {
            let q = (i as f32 / r) * (i as f32 / r) + (j as f32 / 2.2) * (j as f32 / 2.2);
            if q > 1.0 || !self.firm(x + i, g + 2) || q > 0.6 && (x + i + g + j) & 1 != 0 { continue }
            let (sx, sy) = (x + i - self.camera.0, g + j - self.camera.1);
            let c = p.get(sx, sy);
            let f = |s: u32| ((c >> s & 255) * (256 - k as u32) >> 8) << s;
            if c != 0 { p.dot(sx, sy, c & 0xff00_0000 | f(16) | f(8) | f(0)) }
        } }
    }
    fn put(&self, p: &mut Paper, s: &Sheet, x: f32, y: f32, turned: bool, deep: u32) {
        let (x, y) = (floorf(x) as i32, floorf(y) as i32);
        if x >= WIDE as i32 || y >= TALL as i32 || x + s.w <= 0 || y + s.h <= 0 { return }
        for j in 0..s.h { for i in 0..s.w {
            let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize];
            if c != 0 { p.dot(x + i, y + j, s.colours[c as usize] | deep) }
        } }
    }
    fn things(&self, p: &mut Paper, layer: u8, time: i32, figures: &[Figure]) {
        let (vx, vy) = (self.camera.0 as f32, self.camera.1 as f32);
        let t = time as f32;
        for (n, q) in self.things.iter().enumerate() {
            if q.layer != layer { continue }
            let n = n as i32;
            let s = &self.sprites[q.sprite].frames;
            let count = s.len() as i32;
            let [a, b, c, d] = q.v;
            let (sx, sy) = (q.x - vx, q.y - vy);
            let seen = |x: f32, y: f32| x > -80.0 && x < WIDE as f32 + 80.0 && y > -80.0 && y < TALL as f32 + 80.0;
            match q.way {
                // stands there; a: pictures of the game for each frame, b: starts at
                0 => if seen(sx, sy) { let f = if a > 0.0 { ((t / a + b) as i32).rem_euclid(count) } else { 0 }; self.put(p, &s[f as usize], sx, sy, false, if layer == 9 { NEAR } else { 2 << 24 }) },
                // grass: bends in the wind and where somebody walks; frames from left to right
                1 => if seen(sx, sy) {
                    let mut k = wind(q.x, t) * 0.8 + 0.5 + (luck(n, 1) - 0.5) * 0.3;
                    for f in figures { let (fx, fy) = ((f.x + f.w / 2) as f32, (f.y + f.h) as f32); let dx = q.x + s[0].w as f32 / 2.0 - fx; if dx > -12.0 && dx < 12.0 && fy > q.y && fy < q.y + 24.0 { k = if dx < 0.0 { 0.0 } else { 1.0 } } }
                    let f = floorf(k * count as f32).clamp(0.0, count as f32 - 1.0);
                    self.put(p, &s[f as usize], sx, sy, false, NEAR)
                },
                // flies across again and again: a speed, b length of the way, c ups and downs, d pictures for each frame. x is counted on the screen, moved a little with the view
                2 => {
                    let x = rest(q.x + t * a - vx * b, 900.0) - 200.0;
                    let y = q.y + sinf(t * 0.03 + n as f32) * c - vy * b * 0.5;
                    let f = if d > 0.0 { ((t / d) as i32 + n).rem_euclid(count) } else { 0 };
                    self.put(p, &s[f as usize], x, y, a < 0.0, 4 << 24)
                },
                // falls: a how far, b speed, c every so many pictures; the last frames are the splash
                3 => {
                    let k = rest(t + luck(n, 2) * c, c);
                    let y = k * k * b * 0.5;
                    let last = 4.0;
                    if y < a { if seen(sx, sy + y) { self.put(p, &s[0], sx, sy + y, false, 2 << 24) } }
                    else {
                        let done = libm::sqrtf(2.0 * a / b);
                        let f = 1 + floorf((k - done) / last) as i32;
                        if f < count && seen(sx, sy + a) { self.put(p, &s[f as usize], sx + (s[0].w - s[f as usize].w) as f32 * 0.5, sy + a + (s[0].h - s[f as usize].h) as f32, false, 2 << 24) }
                    }
                },
                // flutters about: a width, b height, c slowness, d pictures for each frame
                4 => {
                    let k = t / c + n as f32 * 1.7;
                    let x = sx + sinf(k) * a + sinf(k * 2.3 + 1.0) * a * 0.3;
                    let y = sy + sinf(k * 1.6 + 2.0) * b + sinf(k * 3.9) * b * 0.25;
                    if seen(x, y) { let v = libm::cosf(k) + libm::cosf(k * 2.3 + 1.0) * 0.69; let f = ((t / d) as i32 + n).rem_euclid(count); self.put(p, &s[f as usize], x, y, v < 0.0, 3 << 24) }
                },
                // drifts slowly downwards: dust and leaves. a: speed, b: sideways, c: high of the space it is in
                5 => {
                    let y = rest(q.y + t * a - vy * d, c) - 8.0;
                    let x = rest(q.x + sinf(t * 0.02 + n as f32) * b + t * b * 0.02 - vx * d, 420.0) - 18.0;
                    let f = ((t * 0.08) as i32 + n).rem_euclid(count);
                    self.put(p, &s[f as usize], x, y, false, 3 << 24)
                },
                // walks to and fro: a width, b speed, d pictures for each frame
                6 => {
                    let k = rest(t * b + luck(n, 3) * a * 2.0, a * 2.0);
                    let back = k > a;
                    let x = sx + if back { 2.0 * a - k } else { k };
                    if seen(x, sy) { let f = ((t / d) as i32 + n).rem_euclid(count); self.put(p, &s[f as usize], x, sy, back, 2 << 24) }
                },
                // blinks: a on for, b off for
                7 => if seen(sx, sy) && rest(t + luck(n, 4) * (a + b), a + b) < a { self.put(p, &s[0], sx, sy, false, 2 << 24) },
                // blinks in time with others: a on for, b off for, c where it begins
                11 => if seen(sx, sy) && rest(t + c, a + b) < a { self.put(p, &s[0], sx, sy, false, 2 << 24) },
                // rises and falls with the flood: y counts from its surface; a: pictures for each frame, b: starts at
                12 => { let sy = sy + self.flood as f32; if sy < TALL as f32 { let f = ((t / a + b) as i32).rem_euclid(count); self.put(p, &s[f as usize], sx, sy, false, if layer == 9 { NEAR } else { 2 << 24 }) } },
                // lies in the picture and is lit: the frames are masks of light. a: slowness, b: how strong
                8 => if seen(sx, sy) {
                    let g = &s[0];
                    let k = (b * (0.72 + 0.28 * sinf(t / a + n as f32 * 2.1) + 0.10 * sinf(t / a * 3.7 + n as f32))) as i32;
                    let (x, y) = (sx as i32, sy as i32);
                    for j in 0..g.h { for i in 0..g.w { let c = g.dots[(j * g.w + i) as usize]; if c != 0 { p.light(x + i, y + j, g.colours[c as usize], k) } } }
                },
                // flies over the land far and wide: a, b the way in each picture, d pictures for each frame; 10: only its shadow
                9 | 10 => {
                    let x = rest(q.x + t * a - vx, 1000.0) - 220.0;
                    let y = rest(q.y + t * b + sinf(t * 0.02) * c * 4.0 - vy, 560.0) - 150.0;
                    let f = if d > 0.0 { ((t / d) as i32).rem_euclid(count) } else { 0 };
                    let g = &s[f as usize];
                    if q.way == 9 { self.put(p, g, x, y, a < 0.0, if layer == 9 { NEAR } else { 2 << 24 }) }
                    else { let (x, y) = (floorf(x) as i32, floorf(y) as i32); for j in 0..g.h { for i in 0..g.w { if g.dots[(j * g.w + if a < 0.0 { g.w - 1 - i } else { i }) as usize] != 0 { p.dim(x + i, y + j, 165) } } } }
                },
                _ => {}
            }
        }
    }
}
pub fn put_figure(p: &mut Paper, f: &Figure, x: i32, y: i32) {
    for j in 0..f.h { for i in 0..f.w { let c = f.dots[(j * f.w + i) as usize]; if c & 0xff_ffff == 0x01_0101 { p.dim(x + i, y + j, 140) } else if c != 0 { p.dot(x + i, y + j, c) } } }
}
