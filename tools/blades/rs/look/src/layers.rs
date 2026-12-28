//! The picture in parts: ground, everybody by himself, what stands before them, the score. Each part has a place finer
//! than a dot, now and one picture ago, so that it can be put together for every picture the screen shows.
#[allow(unused_imports)] use crate::prelude::*;
use crate::men::{Paint, Sheet};

/// nothing here
pub const HOLE: u32 = 0x0100_0000;
pub const MORE: i32 = 4; pub const ACROSS: i32 = 640; pub const DOWN: i32 = 360; pub const BAR: i32 = 24;
#[derive(Clone, Copy, Default, Debug)]
pub struct Sprite { /** where it is on the sheet */ pub ax: i32, pub ay: i32, pub w: i32, pub h: i32, /** its corner in the rink, one picture ago and now */ pub x0: f32, pub y0: f32, pub x1: f32, pub y1: f32 }
#[derive(Default)]
pub struct Layers {
    pub on: bool,
    /// size of ground and front, and their corner in the rink
    pub w: i32, pub h: i32, pub x: i32, pub y: i32,
    pub ground: Vec<u32>, pub front: Vec<u32>, /** whole width, `BAR` high */ pub bar: Vec<u32>,
    pub sheet: Vec<u32>, pub sprites: Vec<Sprite>, /** the corner of the view, one picture ago and now */ pub from: (f32, f32), pub to: (f32, f32),
    row: (i32, i32, i32),
}
/// to the nearest whole number, halves upwards, as Java does it
pub fn near(v: f32) -> i32 { (v + 0.5).floor() as i32 }
impl Layers {
    pub fn begin(&mut self, w: i32, h: i32, x: i32, y: i32, wide: i32) {
        self.on = true; self.w = w; self.h = h; self.x = x; self.y = y;
        let n = (w * h) as usize; self.ground.resize(n, 0); self.front.clear(); self.front.resize(n, HOLE); self.bar.clear(); self.bar.resize((wide * BAR) as usize, HOLE);
        self.sheet.clear(); self.sheet.resize((ACROSS * DOWN) as usize, 0); self.sprites.clear(); self.row = (0, 0, 0);
    }
    fn room(&mut self, w: i32, h: i32) -> Option<(i32, i32)> {
        if self.row.0 + w > ACROSS { self.row = (0, self.row.1 + self.row.2 + 1, 0) }
        if self.row.1 + h > DOWN || w > ACROSS { return None }
        let p = (self.row.0, self.row.1); self.row.0 += w + 1; self.row.2 = self.row.2.max(h); Some(p)
    }
    /// how much of the sheet is used
    pub fn used(&self) -> i32 { self.row.1 + self.row.2 }
    /// a figure at a place now and before; `edge`: with a light line round it; `may`: which dots of the rink it may cover
    #[allow(clippy::too_many_arguments)]
    pub fn put(&mut self, s: &Sheet, turned: bool, p: &Paint, edge: Option<u32>, was: (f32, f32), now: (f32, f32), may: Option<&dyn Fn(i32, i32) -> bool>) {
        let (w, h) = (s.w + 2, s.h + 2); let Some((ax, ay)) = self.room(w, h) else { return };
        let ox = if turned { -s.w - s.ox } else { s.ox } - 1; let oy = s.oy - 1; let (gx, gy) = (now.0.round() as i32 + ox, now.1.round() as i32 + oy);
        for j in 0..s.h { for i in 0..s.w {
            let c = s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize];
            if c == 0 || may.is_some_and(|f| !f(gx + 1 + i, gy + 1 + j)) { continue }
            self.sheet[((ay + 1 + j) * ACROSS + ax + 1 + i) as usize] = p[c as usize] & 0xff_ffff | 0xff00_0000;
        } }
        if let Some(e) = edge {
            let at = |i: i32, j: i32| i >= 0 && j >= 0 && i < s.w && j < s.h && !matches!(s.dots[(j * s.w + if turned { s.w - 1 - i } else { i }) as usize], 0 | 28..=30);
            for j in -1..=s.h { for i in -1..=s.w { let d = &mut self.sheet[((ay + 1 + j) * ACROSS + ax + 1 + i) as usize]; if *d == 0 && (at(i - 1, j) || at(i + 1, j) || at(i, j - 1) || at(i, j + 1)) { *d = e | 0xff00_0000 } } }
        }
        self.sprites.push(Sprite { ax, ay, w, h, x0: was.0 + ox as f32, y0: was.1 + oy as f32, x1: now.0 + ox as f32, y1: now.1 + oy as f32 });
    }
    /// the lower part of a figure once more, upside down in the ice, every other dot
    pub fn mirror(&mut self, s: &Sheet, turned: bool, p: &Paint, was: (f32, f32), now: (f32, f32), may: &dyn Fn(i32, i32) -> bool) {
        let n = s.foot.min(14); if n <= 0 { return }
        let Some((ax, ay)) = self.room(s.w, n) else { return };
        let ox = if turned { -s.w - s.ox } else { s.ox }; let oy = s.oy + s.foot; let (gx, gy) = (now.0.round() as i32 + ox, now.1.round() as i32 + oy);
        for k in 0..n { for i in 0..s.w {
            // the chequer keeps to the ice's own dots as long as he stands
            if (ox + i + oy + k) & 1 != 0 { continue }
            let c = s.dots[((s.foot - 1 - k) * s.w + if turned { s.w - 1 - i } else { i }) as usize];
            if matches!(c, 0 | 28..=30) || !may(gx + i, gy + k) { continue }
            let a = 96 - k as u32 * 3; let v = p[c as usize]; let f = |s: u32| ((v >> s & 255) * a >> 8) << s;
            self.sheet[((ay + k) * ACROSS + ax + i) as usize] = a << 24 | f(16) | f(8) | f(0);
        } }
        self.sprites.push(Sprite { ax, ay, w: s.w, h: n, x0: was.0 + ox as f32, y0: was.1 + oy as f32, x1: now.0 + ox as f32, y1: now.1 + oy as f32 });
    }
    /// all colours through one change, then ready for the screen: with how thick each dot is above its colour
    pub fn finish(&mut self, f: Option<&dyn Fn(u32) -> u32>) {
        let rows = (self.used() * ACROSS) as usize; let g = |c: u32| f.map_or(c, |f| f(c));
        for c in &mut self.ground { *c = g(*c & 0xff_ffff) | 0xff00_0000 }
        for v in [&mut self.front, &mut self.bar] { for c in v.iter_mut() { *c = if *c == HOLE { 0 } else if *c >> 24 == 0 { g(*c) | 0xff00_0000 } else { g(*c & 0xff_ffff) | *c & 0xff00_0000 } } }
        if f.is_some() { for c in &mut self.sheet[..rows] { *c = g(*c & 0xff_ffff) | *c & 0xff00_0000 } }
    }
    /// Puts it together: `z` dots of the screen for each dot, `a` the time between the last picture (0) and this one (1).
    pub fn flat(&self, out: &mut [u32], wide: i32, high: i32, z: i32, a: f32) {
        let part = |v: f32| (v * 1024.0) as i32 as f32; let mid = |p: f32, q: f32| (part(p) + (part(q) - part(p)) * a) / 1024.0; let (cx, cy) = (mid(self.from.0, self.to.0), mid(self.from.1, self.to.1));
        let (gx, gy) = (near((self.x as f32 - cx) * z as f32), near((self.y as f32 - cy) * z as f32)); let (w, h) = (wide * z, high * z);
        for y in 0..h { let v = (y - gy).div_euclid(z).clamp(0, self.h - 1); for x in 0..w { out[(y * w + x) as usize] = self.ground[(v * self.w + (x - gx).div_euclid(z).clamp(0, self.w - 1)) as usize] } }
        let mut lay = |src: &[u32], sw: i32, ax: i32, ay: i32, pw: i32, ph: i32, px: i32, py: i32| {
            for y in (-py).max(0)..(ph * z).min(h - py) { for x in (-px).max(0)..(pw * z).min(w - px) {
                let c = src[((ay + y / z) * sw + ax + x / z) as usize]; let t = c >> 24; if t == 0 { continue }
                let d = &mut out[((py + y) * w + px + x) as usize];
                *d = if t == 255 { c } else { let f = |s: u32| ((c >> s & 255) + (*d >> s & 255) * (255 - t) / 255).min(255) << s; 0xff00_0000 | f(16) | f(8) | f(0) } } }
        };
        for s in &self.sprites { let (x, y) = (mid(s.x0, s.x1), mid(s.y0, s.y1)); lay(&self.sheet, ACROSS, s.ax, s.ay, s.w, s.h, gx + near((x - self.x as f32) * z as f32), gy + near((y - self.y as f32) * z as f32)) }
        lay(&self.front, self.w, 0, 0, self.w, self.h, gx, gy); lay(&self.bar, wide, 0, 0, wide, BAR, 0, 0);
    }
}
