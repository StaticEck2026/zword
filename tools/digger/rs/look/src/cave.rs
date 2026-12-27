//! The cave itself. The game keeps one byte for each block of 32 x 32; digging changes them. This paints rock, earth, sand and all the rest
//! from materials, with edges that end at whole stones, and paints anew what was changed.
use crate::art::{chapter, luck, Reader, Sheet};
use crate::figures::Figures;

/// dots of the new picture for one dot of the game
pub const FINE: i32 = 2;
const BLOCK: i32 = 32 * FINE;
/// how far around a block its picture depends on its neighbours, in dots of the game
const REACH: i32 = 36;
const SPAN: usize = (32 + 2 * REACH) as usize;
pub const AIR: u8 = 0; pub const ROCK: u8 = 1; pub const SOIL: u8 = 2; pub const SAND: u8 = 3; pub const HEWN: u8 = 5; pub const SNOW: u8 = 6;

struct Texture { v: Vec<u8>, k: Vec<u8>, dx: Vec<i8>, dy: Vec<i8> }
impl Texture {
    fn read(r: &mut Reader) -> Texture { let n = 512 * 512; Texture { v: r.take(n), k: r.take(n), dx: r.signed(n), dy: r.signed(n) } }
    fn load(n: usize) -> Texture { Texture::read(&mut chapter(1 + n).unwrap()) }
}
#[inline] fn at(x: i32, y: i32) -> usize { ((y & 511) << 9 | x & 511) as usize }

/// What every block is made of, and noise.
pub struct Base { pub look: Vec<u8>, pub piece: Vec<u8>, pub rule: Vec<u8>, shapes: Vec<[u16; 16]>, noise: Vec<Vec<i8>> }
impl Base {
    fn load() -> Base {
        let mut r = chapter(0).unwrap();
        let (mut look, mut piece, mut rule) = (vec![0; 1024], vec![0; 1024], vec![0; 1024]);
        for i in 0..1024 { look[i] = r.u8() as u8; piece[i] = r.u8() as u8; rule[i] = r.u8() as u8 }
        let shapes = (0..r.u8()).map(|_| { let mut m = [0u16; 16]; for v in m.iter_mut() { *v = (r.u8() << 8 | r.u8()) as u16 } m }).collect();
        let noise = (0..4).map(|_| r.signed(65536)).collect();
        Base { look, piece, rule, shapes, noise }
    }
    #[inline] fn n(&self, k: usize, x: i32, y: i32) -> f32 { self.noise[k][((y & 255) << 8 | x & 255) as usize] as f32 / 110.0 }
}
pub struct Cave {
    /// columns of rock added left and right of a cave that is narrower than the picture
    pub pad: i32,
    pub homes: Vec<(i32, i32)>,
    pub number: usize, pub w: i32, pub h: i32, pub map: Vec<u8>, pub base: Base,
    tex: Vec<Texture>, rock: Vec<Vec<u32>>, soil: Vec<Vec<u32>>, sand: Vec<Vec<u32>>, back: Vec<Vec<u32>>, moss: Vec<Vec<u32>>, cover: u8,
    /// pictures that belong to a quarter of a block, or to a whole one, with their place
    small: Vec<Vec<(i32, i32, Sheet)>>, large: Vec<Vec<(i32, i32, Sheet)>>,
    /// painted blocks: 64 x 64 dots each, 0 is a hole that shows the far background
    dots: Vec<u32>, fresh: Vec<bool>,
}
const B4: [f32; 16] = [0.031, 0.531, 0.156, 0.656, 0.781, 0.281, 0.906, 0.406, 0.219, 0.719, 0.094, 0.594, 0.969, 0.469, 0.844, 0.344];
/// the colour of a ramp for a brightness from 0 to 1, with a little pattern between two colours
#[inline] fn tone(r: &[u32], v: f32, x: i32, y: i32, soft: f32) -> u32 {
    let n = r.len() as f32;
    let i = v.clamp(0.0, 0.999) * n + (B4[((y & 3) << 2 | x & 3) as usize] - 0.5) * soft;
    r[(i.max(0.0) as usize).min(r.len() - 1)]
}
#[inline] fn top_of(kind: &[u8], up: &[i32], down: &[i32], q: usize) -> i32 { if kind[q] == 0 { if down[q] == 1 { 0 } else { 99 } } else { up[q] } }
fn smooth(v: f32) -> f32 { let v = v.clamp(0.0, 1.0); v * v * (3.0 - 2.0 * v) }

impl Cave {
    pub fn load(number: usize, w: i32, h: i32, figures: &mut Figures) -> Cave {
        let pad = if w < 12 { (13 - w + 1) / 2 } else { 0 }; let w = w + 2 * pad;
        let base = Base::load();
        let mut r = chapter(20 + number).unwrap_or_else(|| chapter(20).unwrap());
        let rock_tex = r.u8(); let cover = r.u8() as u8;
        let tex = [rock_tex, 2, 3, 6, 7].map(Texture::load).into_iter().collect();
        let (rock, soil, sand, back, moss) = (r.ramps(), r.ramps(), r.ramps(), r.ramps(), r.ramps());
        let trim = r.ramps();
        figures.dress(&rock[0], &trim[0]);
        let t = |n: &str| figures.thing(n).clone();
        let (mut small, mut large): (Vec<Vec<(i32, i32, Sheet)>>, Vec<Vec<(i32, i32, Sheet)>>) = (vec![vec![]; 256], vec![vec![]; 256]);
        for q in [59, 60, 63, 64, 65, 73, 74, 75] { small[q].push((99, 20, t("slab"))) }
        for (q, n) in [(7, "pillar0"), (9, "pillar1"), (10, "pillar2"), (8, "pillar3"), (40, "rung"), (139, "mushroom"), (23, "rocks"), (142, "roll"), (143, "bundle"), (144, "rocks")] { small[q].push((0, 0, t(n))) }
        for q in [29, 30] { for i in 0..4 { small[q].push((0, 0, t(&format!("ball_b{i}")))) } }
        for (b, x, y) in [(0x08, 0, 32), (0x09, -64, 32), (0x0b, 0, -32), (0x0c, -64, -32), (0x0e, -64, -32), (0xb8, 0, 32), (0xb9, -64, 32), (0xba, 0, -32)] { large[b].push((x, y, t("gate"))) }
        let n = (w * h) as usize;
        let homes = chapter(47).map(|mut r| (0..r.u16()).map(|_| (r.u16(), r.i16(), r.i16())).filter(|h| h.0 == number).map(|h| (h.1, h.2)).collect()).unwrap_or_default();
        Cave { homes, pad, number, w, h, map: vec![0; n], base, tex, rock, soil, sand, back, moss, cover, small, large, dots: vec![0; n * (BLOCK * BLOCK) as usize], fresh: vec![false; n] }
    }
    /// takes over the map as the game has it now; what changed is painted anew. Gives the changed blocks.
    pub fn follow(&mut self, live: &[u8]) -> Vec<(i32, i32, u8, u8)> {
        let mut o = vec![];
        for i in 0..self.map.len() {
            let v = if self.pad == 0 { live.get(i).copied().unwrap_or(2) } else { let (x, y) = (i as i32 % self.w - self.pad, i as i32 / self.w); let w = self.w - 2 * self.pad; if x < 0 || x >= w { 2 } else { live.get((y * w + x) as usize).copied().unwrap_or(2) } };
            if self.map[i] != v {
                let (x, y) = (i as i32 % self.w, i as i32 / self.w);
                o.push((x, y, self.map[i], v));
                self.map[i] = v;
                for b in (y - 1).max(0)..=(y + 1).min(self.h - 1) { for a in (x - 1).max(0)..=(x + 1).min(self.w - 1) { self.fresh[(b * self.w + a) as usize] = false } }
            }
        }
        o
    }
    /// colours of rock, of what grows, and of the far wall
    pub fn ramps(&self) -> (&[u32], &[u32], &[u32]) { (&self.rock[0], &self.moss[0], &self.back[0]) }
    /// nothing fixed stands in this quarter (counted in quarters of blocks)
    pub fn empty(&self, cx: i32, cy: i32) -> bool {
        let q = self.base.piece[self.cell(cx * 16 + 8, cy * 16 + 8)];
        !(matches!(q, 7..=18 | 22..=24 | 29 | 30 | 40 | 59 | 60 | 63..=65 | 73..=75 | 139 | 142..=144) || self.near_home(cx >> 1, cy >> 1))
    }
    /// dots that lie in the open now but were part of the picture before: place in the cave and colour
    pub fn gone(&self, x: i32, y: i32, n: i32, seed: i32) -> Vec<(i32, i32, u32)> {
        let i = (y * self.w + x) as usize * (BLOCK * BLOCK) as usize; let mut o = vec![];
        for k in 0..n * 4 { let (a, b) = ((luck(k, seed) * 64.0) as i32, (luck(k, seed + 1) * 64.0) as i32); let c = self.dots[i + (b * 64 + a) as usize]; if c >> 24 == 0xff && self.stuff(x * 32 + a / 2, y * 32 + b / 2) == AIR { o.push((x * 64 + a, y * 64 + b, c)); if o.len() as i32 >= n { break } } }
        o
    }
    pub fn at(&self, x: i32, y: i32) -> u8 { if x < 0 || y < 0 || x >= self.w || y >= self.h { 2 } else { self.map[(y * self.w + x) as usize] } }
    fn near_home(&self, x: i32, y: i32) -> bool { self.homes.iter().any(|(a, b)| (*a..a + 9).contains(&x) && (*b..b + 10).contains(&y)) }
    /// the ways out: their first blocks
    pub fn gates(&self) -> Vec<(i32, i32)> { self.map.iter().enumerate().filter(|(_, b)| matches!(**b, 0x08 | 0xb8)).map(|(i, _)| (i as i32 % self.w, i as i32 / self.w)).collect() }
    #[inline] fn cell(&self, x: i32, y: i32) -> usize {
        let bx = x >> 5; let by = (y >> 5).clamp(0, self.h - 1);
        if bx < 0 || bx >= self.w { return 2 * 4 }
        self.map[(by * self.w + bx) as usize] as usize * 4 + ((y >> 4 & 1) << 1 | x >> 4 & 1) as usize
    }
    /// what is at this place (dots of the game): nothing or a material
    #[inline] pub fn stuff(&self, x: i32, y: i32) -> u8 {
        let l = self.base.look[self.cell(x, y)];
        if self.base.shapes[(l >> 3) as usize][(y & 15) as usize] >> (15 - (x & 15)) & 1 != 0 { if l & 7 == SAND && matches!(self.number, 3 | 6) { AIR } else if self.base.piece[self.cell(x, y)] == 72 && matches!(self.number, 3 | 6) && self.near_home(x >> 5, y >> 5) { AIR } else { l & 7 } } else { AIR } // there, those are the roots of the village
    }
    pub fn block(&mut self, bx: i32, by: i32) -> &[u32] {
        let i = (by * self.w + bx) as usize; let n = (BLOCK * BLOCK) as usize;
        if !self.fresh[i] { let p = self.paint(bx, by); self.dots[i * n..(i + 1) * n].copy_from_slice(&p); self.fresh[i] = true }
        &self.dots[i * n..(i + 1) * n]
    }
    fn paint(&self, bx: i32, by: i32) -> Vec<u32> {
        let (x0, y0) = (bx * 32 - REACH, by * 32 - REACH);
        let s = SPAN;
        let mut kind = vec![0u8; s * s];
        for y in 0..s { for x in 0..s { kind[y * s + x] = self.stuff(x0 + x as i32, y0 + y as i32) } }
        // distance to the edge, inside and outside, in thirds of a dot
        let far = |solid: bool| -> Vec<i32> {
            let mut d: Vec<i32> = kind.iter().map(|k| if (*k != 0) == solid { 999 } else { 0 }).collect();
            for y in 0..s { for x in 0..s { let i = y * s + x; let mut v = d[i]; if x > 0 { v = v.min(d[i - 1] + 3) } if y > 0 { v = v.min(d[i - s] + 3); if x > 0 { v = v.min(d[i - s - 1] + 4) } if x + 1 < s { v = v.min(d[i - s + 1] + 4) } } d[i] = v } }
            for y in (0..s).rev() { for x in (0..s).rev() { let i = y * s + x; let mut v = d[i]; if x + 1 < s { v = v.min(d[i + 1] + 3) } if y + 1 < s { v = v.min(d[i + s] + 3); if x + 1 < s { v = v.min(d[i + s + 1] + 4) } if x > 0 { v = v.min(d[i + s - 1] + 4) } } d[i] = v } }
            d
        };
        let (inside, outside) = (far(true), far(false));
        let sd: Vec<f32> = (0..s * s).map(|i| if kind[i] != 0 { inside[i] as f32 / 3.0 - 0.5 } else { 0.5 - outside[i] as f32 / 3.0 }).collect();
        // solid: how far up to the open; open: how far down to the ground
        let mut up = vec![90i32; s * s]; let mut down = vec![90i32; s * s]; let mut roof = vec![90i32; s * s];
        for x in 0..s {
            let mut v = 90; let mut c = 90;
            for y in 0..s { let i = y * s + x; if kind[i] == 0 { v = 0; c = (c + 1).min(90); roof[i] = c } else { v = (v + 1).min(90); up[i] = v; c = 0 } }
            let mut v = 90; for y in (0..s).rev() { let i = y * s + x; if kind[i] != 0 { v = 0 } else { v = (v + 1).min(90); down[i] = v } }
        }
        let g = |x: i32, y: i32| (y.clamp(0, s as i32 - 1) as usize) * s + x.clamp(0, s as i32 - 1) as usize;
        let mut out = vec![0u32; (BLOCK * BLOCK) as usize];
        let rock = &self.tex[0];
        for j in 0..BLOCK { for i in 0..BLOCK {
            let (gx, gy) = (bx * BLOCK + i, by * BLOCK + j); // place in the cave, in fine dots
            let (px, py) = (i / FINE + REACH, j / FINE + REACH);
            // the distance between the dots of the game
            let (ax, ay) = (if i & 1 == 0 { -1 } else { 1 }, if j & 1 == 0 { -1 } else { 1 });
            let q = g(px, py);
            let d = sd[q] * 0.5625 + (sd[g(px + ax, py)] + sd[g(px, py + ay)]) * 0.1875 + sd[g(px + ax, py + ay)] * 0.0625;
            let (n1, n2, n3) = (self.base.n(0, gx, gy), self.base.n(1, gx, gy), self.base.n(2, gx, gy));
            let t = at(gx, gy);
            let ground = kind[q] == 0 && down[q] <= 4;
            let mut what = AIR; let mut whole = false;
            if d > if ground { -0.9 } else { -2.4 - (n1 + n3) * 1.3 } {
                let c = g((px * FINE + (i & 1) + rock.dx[t] as i32) / FINE, (py * FINE + (j & 1) + rock.dy[t] as i32) / FINE);
                if matches!(kind[c], ROCK | SNOW) { what = ROCK; whole = true }
            }
            if !whole {
                let flat = d.abs() < 5.0 && (ground || kind[q] != 0 && up[q] < 7);
                let c = g(px + (n1 * 3.0 + n3 * 1.2).round() as i32, py + if flat { (n2 * 0.45 + 0.3).floor() } else { (n2 * 3.6 + n3 * 1.6).round() } as i32);
                what = kind[c]; if what == SNOW { what = ROCK }
            }
            let o = &mut out[(j * BLOCK + i) as usize];
            if what == AIR {
                // the wall behind, with openings into the distance
                let (bxx, byy) = (gx + 203, gy + 77);
                let hole = self.base.n(3, (gx >> 1) + (n1 * 16.0 + n2 * 9.0) as i32, (gy >> 1) + (n2 * 16.0 - n1 * 7.0) as i32) - 0.10 + ((-d) / 26.0 - 0.75).clamp(-0.8, 0.25);
                let core = self.base.n(3, gx >> 1, gy >> 1) - 0.10 + ((-d) / 26.0 - 0.75).clamp(-0.8, 0.25);
                let hole = if core < 0.05 + (n1 + n3) * 0.045 { hole.min(-0.002).min((core - 0.05 - (n1 + n3) * 0.045) * 0.3) } else if hole < 0.0 { hole.min(-0.002) } else { hole + (n1 * 0.22).min(0.0) * (1.0 - hole * 3.0).max(0.0) };
                if hole > 0.0 { continue }
                let b = at(bxx, byy);
                let mut v = rock.v[b] as f32 / 256.0 * 0.72 + 0.04;
                v *= 0.42 + 0.58 * smooth(-d / 13.0);
                if roof[q] < 26 { v *= 0.62 + roof[q] as f32 / 68.0 }
                v *= 0.55 + 0.45 * smooth(-hole * 7.0);
                *o = tone(&self.back[0], v, gx, gy, 0.55) & 0xfeffffff; // may be in front of nothing
                continue
            }
            let (tex, ramps): (&Texture, &[Vec<u32>]) = match what { SOIL => (&self.tex[1], &self.soil), SAND => (&self.tex[2], &self.sand), HEWN => (&self.tex[3], &self.rock), _ => (rock, &self.rock) };
            let mut v = tex.v[t] as f32 / 256.0;
            let mut k = tex.k[t] as usize;
            // round towards the open, lit from above left
            if d < 7.0 {
                let (hx, hy) = (sd[g(px + 2, py)] - sd[g(px - 2, py)], sd[g(px, py + 2)] - sd[g(px, py - 2)]);
                let l = ((hx * 0.40 + hy * 0.75) / 4.0).clamp(-1.0, 0.75);
                let e = 1.0 - d.max(0.0) / 7.0;
                v += l * e * if what == ROCK { 0.20 } else { 0.24 };
                if !whole && what == ROCK { v -= e * 0.12 }
            }
            v *= 1.0 - 0.60 * smooth((d - 7.0) / 24.0);
            // what grows on the ground: strands, hanging down over the edge
            if what != SAND && kind[g(px, py + if kind[q] == 0 { 2 } else { 0 })] == SNOW && top_of(&kind, &up, &down, q) < 12 {
                // snow, or sand that has drifted: lies thick, with soft lumps
                let y = top_of(&kind, &up, &down, q) as f32 - 0.5 + (j & 1) as f32 * 0.5;
                let deep = 3.6 + n1 * 2.4 + n2 * 1.6 + n3 * 0.5;
                if y < deep { k = 99; v = (0.98 - (y / deep).powi(2) * 0.46 + (self.tex[4].v[t] as f32 / 256.0 - 0.8) * 0.5).clamp(0.2, 0.99) } else if y < deep + 2.0 { v *= 0.55 }
            } else if self.cover == 2 && what != SAND {
                // hoar or lichen: only a thin crust
                let y = top_of(&kind, &up, &down, q) as f32 - 0.5 + (j & 1) as f32 * 0.5;
                let deep = 0.9 + n1 * 1.5 + n2 * 1.1 + n3 * 0.6;
                if y < deep { k = 99; v = (0.86 - y / deep * 0.40 + (n3 - 0.2) * 0.12).clamp(0.15, 0.95) } else if y < deep + 1.0 { v *= 0.72 }
            } else if self.cover == 1 && what != SAND {
                let top = if kind[q] == 0 { if down[q] == 1 { 0 } else { 99 } } else { up[q] };
                if top < 20 {
                    let c = (gx + (n1 * 2.0) as i32).div_euclid(3); let l = luck(c, 5);
                    let long = 1.4 + (n1 + 0.75).max(0.0) * 2.2 + l * l * 5.0 + (luck(c.div_euclid(5), 9) - 0.4).max(0.0) * 5.0;
                    let y = top as f32 - 0.5 + (j & 1) as f32 * 0.5;
                    let mid = (gx + (n1 * 2.0) as i32).rem_euclid(3);
                    if y < long && (y < long * 0.6 || mid != 2) {
                        k = 99;
                        v = (0.90 - y / long * 0.52 - if mid == 2 { 0.17 } else if mid == 0 { 0.0 } else { 0.06 } + (luck(c, 7) - 0.5) * 0.20 - if y < 0.6 { 0.0 } else { 0.06 }).clamp(0.10, 0.97);
                    } else if y < long + 1.6 { v *= 0.55 }
                }
            }
            let r = if k == 99 { &self.moss[0] } else { &ramps[k.min(ramps.len() - 1)] };
            *o = tone(r, v, gx, gy, 0.55);
        } }
        // masonry, boulders and other fixed things
        let mut lay = |s: &Sheet, x: i32, y: i32| { let (x, y) = (x + s.ox, y + s.oy); for j in (-y).max(0)..s.h.min(BLOCK - y) { for i in (-x).max(0)..s.w.min(BLOCK - x) { let c = s.at(i, j); if c != 0 { out[((y + j) * BLOCK + x + i) as usize] = c } } } };
        let b = self.map[(by * self.w + bx) as usize] as usize;
        for q in 0..4 {
            let list = &self.small[self.base.piece[b * 4 + q] as usize]; if list.is_empty() { continue }
            let (x, y) = ((q as i32 & 1) * 32, (q as i32 >> 1) * 32);
            let l = &list[if list.len() > 1 { (luck(bx * 2 + (q as i32 & 1), by * 2 + (q as i32 >> 1)) * 3.99) as usize % list.len() } else { 0 }];
            if l.0 == 99 { let mut s = l.2.clone(); let s0 = if x == 0 { 0 } else { 32 }; s.dots = (0..s.h).flat_map(|j| (0..32).map(move |i| (i, j))).map(|(i, j)| l.2.dots[(j * l.2.w + (s0 + i).min(l.2.w - 1)) as usize]).collect(); s.w = 32; s.ox = 0; lay(&s, x, y + l.1) } else { lay(&l.2, x + l.0, y + l.1) }
        }
        for (x, y, s) in &self.large[b] { lay(s, *x, *y) }
        out
    }
}
