//! Reads the game's drawing lists and turns them into plain triangles, textures and settings for the graphics chip.
use crate::hall::Hall;
use crate::sys::Sys;
use std::collections::HashMap;
#[derive(Clone, Copy, Default, Debug)] #[repr(C)] pub struct Vert { pub p: [f32; 4], pub uv: [f32; 2], pub c: [u8; 4], /** mist */ pub f: f32 }
/// how one of the two textures repeats: first texel, last texel, mask bits, 1 clamp + 2 mirror, shift as a factor
#[derive(Clone, Copy, Default, PartialEq, Debug)] pub struct Tex { pub id: u64, pub lo: [f32; 2], pub hi: [i32; 2], pub mask: [i32; 2], pub how: [i32; 2], pub k: [f32; 2] }
/// everything that decides how triangles are painted; `mode` are the console's own mixing and depth bits
#[derive(Clone, Copy, Default, PartialEq, Debug)] pub struct Look { pub comb: (u32, u32), pub cyc: u8, pub mode: u32, pub smooth: bool, pub tex: [Tex; 2], pub prim: u32, pub env: u32, pub fog: u32, pub bl: u32, pub lod: u8, pub clip: [i32; 4], pub view: [f32; 4], pub zv: [f32; 2], pub flat: bool, pub deep: bool, pub mist: bool }
#[derive(Clone, Copy, PartialEq, Debug)] pub enum What { Paint, /** wipe the depths */ Wipe, /** the arena of the remix, `from` says which entry of `hall` */ Hall }
pub struct Draw { pub what: What, pub look: Look, pub from: usize, pub n: usize, pub to: u32, pub w: f32, pub h: f32 }
#[derive(Default)] pub struct Frame { pub v: Vec<Vert>, pub d: Vec<Draw>, pub new: Vec<(u64, u32, u32, Vec<u8>)>, pub n: u64, /** the arena, each time it is to be drawn */ pub hall: Vec<Hall> }
impl Frame { pub fn done(&mut self) { self.v.clear(); self.d.clear(); self.new.clear(); self.hall.clear() } }
#[derive(Clone, Copy, Default)] struct Tile { fmt: u8, siz: u8, line: u16, tmem: u16, pal: u8, cm: [u8; 2], mask: [u8; 2], shift: [u8; 2], lo: [u16; 2], hi: [u16; 2] }
type M = [[f32; 4]; 4];
#[derive(Clone, Copy, Default)] struct Lamp { c: [f32; 3], d: [f32; 3], /** as the model sees it */ m: [f32; 3] }
/// where everything stood in a picture: the matrices by their places in memory, the cameras and the flat things in their order
#[derive(Default)] struct Snap { m: HashMap<u32, M>, cam: Vec<M>, flat: Vec<(u64, [f32; 4])> }
/// the game's stands are placed by this matrix, and nothing else is
const LOW: M = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 8.0, 0.0, 1.0]];
#[derive(Default)] struct Stands { on: bool, own: bool, high: bool, low: bool, up: bool, due: bool, score: [i16; 2], goal: u64, wild: f32 }
/// the two colours of each team, for the shirts in the stands, the seats and the boards of light
fn colours(t: usize) -> ([f32; 3], [f32; 3]) {
    const C: [(u32, u32); 47] = [(0x00685e, 0x532a78), (0xf0b020, 0x181818), (0xc01828, 0x202020), (0xc8202c, 0xf0b428), (0xc8102e, 0x202020), (0xc8102e, 0x181818), (0x6c2240, 0x286090), (0x00704c, 0xb09048), (0xc8102e, 0xe8e8e8), (0x1c3c78, 0xe87028), (0xc01c30, 0x10284c), (0x4c2c80, 0xa0a4a8),
        (0xa81c30, 0x1c3478), (0xf0b020, 0x10284c), (0xc8102e, 0x181818), (0x0c5090, 0xf07820), (0x1440a0, 0xc8202c), (0xc01c30, 0xb89050), (0xf06020, 0x181818), (0x7c2838, 0x1c5048), (0xf0b020, 0x181818), (0x143c84, 0xf0b428), (0x007078, 0x181818), (0x143c84, 0xe0e0e8), (0x143c84, 0xe8e8f0), (0x1c2c50, 0xa02838), (0x1c5090, 0xb08850),
        (0x1c3c84, 0xc8202c), (0xc8202c, 0x1c3c84), (0xc8202c, 0xf0f0f0), (0xc8202c, 0x208040), (0xc8202c, 0xf0f0f0), (0x1c3c84, 0xc8202c), (0xe8e8f0, 0xc8202c), (0x1c50a0, 0xf0f0f0), (0x1c3c98, 0xc8202c), (0x202020, 0xc8202c), (0x1c60b0, 0x208040), (0xc8202c, 0xf0f0f0), (0x20a0b8, 0xf0c838), (0xc8202c, 0x1c3478), (0xc8202c, 0xf0f0f0), (0xc8202c, 0x1c3c98), (0x1c3c98, 0xc8202c), (0xf0c020, 0x1c50a0), (0xc8202c, 0xf0f0f0), (0x1c3478, 0xc8202c)];
    let f = |c: u32| [c >> 16 & 255, c >> 8 & 255, c & 255].map(|v| v as f32 / 255.0); let (a, b) = C[t.min(46)]; (f(a), f(b))
}
/// halfway between two places: turned evenly, its size kept; None when that is no movement but a jump
fn halfway(a: &M, b: &M, far: f32) -> Option<M> {
    let len = |v: &[f32; 4]| (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt(); let d: [f32; 3] = std::array::from_fn(|j| a[3][j] - b[3][j]); if d.iter().map(|v| v * v).sum::<f32>() > far * far { return None }
    let mut o = [[0.0; 4]; 4]; for i in 0..4 { for j in 0..4 { o[i][j] = (a[i][j] + b[i][j]) * 0.5 } }
    for i in 0..3 { let (p, q, n) = (len(&a[i]), len(&b[i]), len(&o[i])); if p > 0.0 && q > 0.0 { let t = (p + q) * 0.5; if n < t * 0.5 { return None } let k = t / n; for v in &mut o[i][..3] { *v *= k } } } Some(o)
}
/// halfway between two views, unless the picture cuts to another camera
fn still(a: &M, b: &M) -> Option<M> {
    // the direction looked in is the last column, the place follows from where the view vanishes
    let dir = |m: &M| { let v = [m[0][3], m[1][3], m[2][3]]; let n = v.iter().map(|x| x * x).sum::<f32>().sqrt(); (v.map(|x| x / n.max(1e-9)), n) }; let ((p, n), (q, k)) = (dir(a), dir(b));
    if (n < 1e-6) != (k < 1e-6) { return None } if n > 1e-6 { if p[0] * q[0] + p[1] * q[1] + p[2] * q[2] < 0.985 { return None } let d: f32 = (0..4).filter(|j| *j != 2).map(|j| { let l = (0..3).map(|i| b[i][j] * b[i][j]).sum::<f32>().sqrt().max(1e-6); ((a[3][j] - b[3][j]) / l).powi(2) }).sum::<f32>().sqrt(); if d > 420.0 { return None } }
    Some(std::array::from_fn(|i| std::array::from_fn(|j| (a[i][j] + b[i][j]) * 0.5)))
}
/// the skeletons of the fifteen men: one after the other, each with room for two pictures
const MEN: u32 = 0x6dc70; const MAN: u32 = 0x1bf0;
/// how far something moves from one picture to the next at most; beyond that it was put elsewhere
const FAR: f32 = 320.0;
pub struct Gfx { seg: [u32; 16], tm: Box<[u8; 4096]>, tl: [Tile; 8], vb: [Vert; 128], mv: M, pr: M, mp: M, stack: Vec<M>, moved: bool, lamps: [Lamp; 12], nl: usize, mist: [f32; 2], view: [f32; 4], zv: [f32; 2], img: (u8, u32, u32), geo: u32, h: u32, l: u32, comb: (u32, u32), prim: u32, env: u32, fog: u32, bl: u32, fill: u32, lod: u8, pz: f32, clip: [i32; 4], sc: [f32; 2], tile: u8, texon: bool, known: HashMap<u64, ()>, tk: Option<[Tex; 2]>, pub f: Frame, cimg: u32, zimg: u32, last: Option<Look>, w: f32, hgt: f32, half: u32, pub odd: u64, /** the picture that belongs between the last one and this; its number is that of `f` when there is one */ pub mid: Frame, tween: bool, old: Snap, now: Snap, seen_cam: Vec<M>, stands: Stands, nflat: usize, jump: bool, pub tasks: u64, pub jumps: u64, /** for looking at how evenly things move */ pub log: Option<Vec<(bool, u32, f32, f32, f32)>>, pub lost: u64, pub seen: HashMap<(u32, u32), u32> }
const ONE: M = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]];
fn mul(a: &M, b: &M) -> M { let mut o = [[0.0; 4]; 4]; for i in 0..4 { for j in 0..4 { o[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] + a[i][3] * b[3][j] } } o }
impl Default for Gfx { fn default() -> Self { Gfx { seg: [0; 16], tm: Box::new([0; 4096]), tl: [Tile::default(); 8], vb: [Vert::default(); 128], mv: ONE, pr: ONE, mp: ONE, stack: vec![], moved: true, lamps: [Lamp::default(); 12], nl: 0, mist: [0.0; 2], view: [160.0, 120.0, 160.0, 120.0], zv: [511.0, 511.0], img: (0, 0, 0), geo: 0, h: 0, l: 0, comb: (0, 0), prim: 0, env: 0, fog: 0, bl: 0, fill: 0, lod: 0, pz: 0.0, clip: [0, 0, 320, 240], sc: [1.0; 2], tile: 0, texon: false, known: HashMap::new(), tk: None, f: Frame::default(), cimg: 0, zimg: 1, last: None, w: 320.0, hgt: 240.0, half: 0, odd: 0, mid: Frame::default(), tween: false, old: Snap::default(), now: Snap::default(), seen_cam: vec![], stands: Stands::default(), nflat: 0, jump: false, tasks: 0, jumps: 0, log: None, lost: 0, seen: HashMap::new() } } }
fn hash(h: &mut u64, d: &[u8]) { let mut c = d.chunks_exact(8); for w in &mut c { *h = (*h ^ u64::from_le_bytes(w.try_into().unwrap())).wrapping_mul(0x9e37_79b9_7f4a_7c15); *h ^= *h >> 29 } for b in c.remainder() { *h = (*h ^ *b as u64).wrapping_mul(0x100_0000_01b3) } }
fn c5(v: u16) -> [u8; 4] { let e = |x: u16| { let x = (x & 31) as u8; x << 3 | x >> 2 }; [e(v >> 11), e(v >> 6), e(v >> 1), if v & 1 != 0 { 255 } else { 0 }] }
/// how much wider than four by three things are still worth drawing
const WIDE: f32 = 1.8;
/// is it before the camera, and which side faces us
pub fn faces(v: &[Vert; 3], g: u32) -> bool {
    if v.iter().all(|v| v.p[3] <= 0.0) { return false }
    if g & 0x600 != 0 {
        let [a, b, c] = [0, 1, 2].map(|i| [v[i].p[0] as f64, v[i].p[1] as f64, v[i].p[3] as f64]);
        let d = a[0] * (b[1] * c[2] - c[1] * b[2]) - a[1] * (b[0] * c[2] - c[0] * b[2]) + a[2] * (b[0] * c[1] - c[0] * b[1]);
        if g & 0x200 != 0 && d >= 0.0 || g & 0x400 != 0 && d <= 0.0 { return false }
    }
    true
}
impl Gfx {
    fn ad(&self, a: u32) -> u32 { (a & 0xffffff).wrapping_add(self.seg[(a >> 24 & 15) as usize]) & 0x7fffff }
    /// the picture a tile shows, taken out of texture memory
    fn texture(&mut self, n: usize) -> Tex {
        let mut t = self.tl[n & 7]; if self.h >> 14 & 3 != 0 && t.siz < 2 { t.fmt = 2 } let size = |i: usize| ((t.hi[i].wrapping_sub(t.lo[i])) >> 2 & 1023) as i32;
        let hi = [size(0), size(1)]; let dim = |i: usize| if t.mask[i] > 0 && t.mask[i] < 11 { (1i32 << t.mask[i]).min(if t.cm[i] & 2 != 0 { (hi[i] + 1).max(1) } else { 1024 }) } else { hi[i] + 1 }; let (w, h) = (dim(0).max(1), dim(1).max(1));
        let bits = 4usize << t.siz; let line = t.line as usize * 8; let base = t.tmem as usize * 8; let row = (w as usize * bits.min(16) + 63) / 64 * 8;
        let mut k = 0xcbf2_9ce4_8422_2325u64; hash(&mut k, &[t.fmt, t.siz, t.pal, t.line as u8, (self.h >> 14 & 3) as u8, w as u8, (w >> 8) as u8, h as u8, (h >> 8) as u8]);
        for y in 0..h as usize { let a = base + y * line; if a >= 4096 { break } hash(&mut k, &self.tm[a..(a + row).min(4096)]); if t.siz == 3 { let a = a + 2048; if a < 4096 { hash(&mut k, &self.tm[a..(a + row).min(4096)]) } } }
        if t.fmt == 2 { let (a, n) = if t.siz == 0 { (2048 + t.pal as usize * 128, 128) } else { (2048, 2048) }; hash(&mut k, &self.tm[a..a + n]) }
        if self.known.insert(k, ()).is_none() {
            let mut o = Vec::with_capacity((w * h * 4) as usize); let tm = &self.tm;
            for y in 0..h as usize { let sw = if y & 1 == 1 { 4 } else { 0 }; let a = base + y * line; let full = if line > 0 { line * 8 / bits.min(16) } else { 1 << 10 }; for x in 0..w as usize {
                let x = x.min(full - 1); // a tile asked for wider than its rows shows its last column, not the next row
                let b = |o: usize| tm[((a + o) ^ sw) & 4095]; let w16 = |o: usize| u16::from_be_bytes([b(o), b(o + 1)]);
                let pal = |i: usize| { let i = (2048 + i * 8) & 4095; let v = u16::from_be_bytes([tm[i], tm[i + 1]]); if self.h >> 14 & 3 == 3 { let i = (v >> 8) as u8; [i, i, i, v as u8] } else { c5(v) } };
                let nib = |x: usize| if x & 1 == 0 { b(x / 2) >> 4 } else { b(x / 2) & 15 };
                o.extend(match (t.fmt, t.siz) {
                    (0, 2) => c5(w16(x * 2)), (0, 3) => { let v = w16(x * 2); let i = ((a + x * 2) ^ sw) + 2048 & 4095; [(v >> 8) as u8, v as u8, tm[i], tm[(i + 1) & 4095]] }
                    (2, 0) => pal(t.pal as usize * 16 + nib(x) as usize), (2, 1) => pal(b(x) as usize),
                    (3, 0) => { let v = nib(x); let i = v >> 1; let i = i << 5 | i << 2 | i >> 1; [i, i, i, if v & 1 != 0 { 255 } else { 0 }] }
                    (3, 1) => { let v = b(x); let i = (v >> 4) * 17; [i, i, i, (v & 15) * 17] } (3, 2) => { let v = w16(x * 2); let i = (v >> 8) as u8; [i, i, i, v as u8] }
                    (4, 0) => [nib(x) * 17; 4], (4, 1) => [b(x); 4], _ => [255, 0, 255, 255] });
            } }
            self.f.new.push((k, w as u32, h as u32, o))
        }
        let f = |s: u8| if s <= 10 { 1.0 / (1u32 << s) as f32 } else { (1u32 << (16 - s)) as f32 };
        Tex { id: k, lo: [t.lo[0] as f32 / 4.0, t.lo[1] as f32 / 4.0], hi, mask: [t.mask[0] as i32, t.mask[1] as i32], how: [0, 1].map(|i| (t.cm[i] as i32 >> 1 & 1) | (t.cm[i] as i32 & 1) << 1 | if t.mask[i] == 0 { 1 } else { 0 }), k: [f(t.shift[0]), f(t.shift[1])] }
    }
    fn uses(&self) -> (bool, bool) { // does the colour mixer read texture 0 / 1
        let (a, b) = self.comb; if self.h >> 20 & 3 == 2 { return (true, false) } let two = self.h >> 20 & 3 == 1;
        let f = |x: [u32; 8]| { let c = |n: u32| x[0] == n || x[1] == n || x[2] == n || x[3] == n || x[4] == n || x[5] == n || x[6] == n || x[7] == n || x[2] == n + 7; (c(1), c(2)) };
        let one = f([a >> 20 & 15, b >> 28 & 15, a >> 15 & 31, b >> 15 & 7, a >> 12 & 7, b >> 12 & 7, a >> 9 & 7, b >> 9 & 7]); let tw = f([a >> 5 & 15, b >> 24 & 15, a & 31, b >> 6 & 7, b >> 21 & 7, b >> 3 & 7, b >> 18 & 7, b & 7]);
        if two { (one.0 || tw.1, one.1 || tw.0) } else { tw }
    }
    fn look(&mut self, tile: u8, rect: bool) -> Look {
        let cyc = (self.h >> 20 & 3) as u8; let u = self.uses(); let on = rect || self.texon;
        let tex = match self.tk { Some(t) if !rect => t, _ => { let mut t = [Tex::default(); 2]; if on && u.0 { t[0] = self.texture(tile as usize) } if on && u.1 { t[1] = self.texture(tile as usize + 1) } if !rect { self.tk = Some(t) } t } };
        Look { comb: self.comb, cyc, mode: self.l, smooth: self.h >> 12 & 3 != 0 && cyc != 2, tex, prim: self.prim, env: self.env, fog: self.fog, bl: self.bl, lod: self.lod, clip: self.clip, view: if rect { [self.w / 2.0, self.hgt / 2.0, self.w / 2.0, self.hgt / 2.0] } else { self.view }, zv: if rect { [0.0, self.pz] } else { self.zv }, flat: rect, deep: cyc < 2 && if rect { self.l & 4 != 0 } else { self.geo & 1 != 0 }, mist: !rect && self.geo & 0x10000 != 0 }
    }
    fn put(&mut self, look: Look, v: &[Vert]) {
        let from = self.f.v.len(); self.f.v.extend_from_slice(v);
        if self.last == Some(look) && !self.f.d.is_empty() { self.f.d.last_mut().unwrap().n += v.len() } else { self.last = Some(look); self.f.d.push(Draw { what: What::Paint, look, from, n: v.len(), to: self.cimg, w: self.w, h: self.hgt }) }
    }
    /// names follow their men: the same letter in the same order a little further
    fn slide(&mut self, id: u64, r: [f32; 4]) -> [f32; 4] {
        if !self.tween { self.now.flat.push((id, r)); return r } let i = self.nflat; self.nflat += 1; if self.jump || self.old.flat.contains(&(id, r)) { return r }
        match self.old.flat.get(i) { Some((k, a)) if *k == id && (0..4).all(|j| (a[j] - r[j]).abs() < 24.0) && (a[2] - a[0] - r[2] + r[0]).abs() < 1.0 => std::array::from_fn(|j| (a[j] + r[j]) * 0.5), _ => r }
    }
    fn rect(&mut self, x0: f32, y0: f32, x1: f32, y1: f32, uv: [f32; 4], tile: u8, c: [u8; 4]) {
        let [x0, y0, x1, y1] = if self.cimg == self.zimg { [x0, y0, x1, y1] } else { let id = self.img.2 as u64 | (uv[0].to_bits() as u64) << 32 ^ (uv[1].to_bits() as u64) << 24; self.slide(id, [x0, y0, x1, y1]) };
        if self.cimg == self.zimg { let look = Look { clip: self.clip, ..Look::default() }; let from = self.f.v.len(); let to = self.f.d.last().map_or(0, |d| d.to); self.last = None; self.f.d.push(Draw { what: What::Wipe, look, from, n: 0, to, w: self.w, h: self.hgt }); return }
        // what covers the whole width without a picture covers it on a wider screen too
        let u = self.uses(); let bare = self.h >> 20 & 3 == 3 || !u.0 && !u.1; let (x0, x1) = if bare && x0 <= 2.0 && x1 >= self.w - 2.0 { (-self.w * 2.0, self.w * 3.0) } else { (x0, x1) };
        let (wd, hd) = (self.w / 2.0, self.hgt / 2.0); let v = |x: f32, y: f32, s, t| Vert { p: [x / wd - 1.0, 1.0 - y / hd, 0.0, 1.0], uv: [s, t], c, f: 0.0 }; let (a, b, d, e) = (v(x0, y0, uv[0], uv[1]), v(x1, y0, uv[2], uv[1]), v(x0, y1, uv[0], uv[3]), v(x1, y1, uv[2], uv[3])); let look = self.look(tile, true); self.put(look, &[a, b, d, b, e, d])
    }
    fn tri(&mut self, w: u32) {
        if self.stands.own || self.stands.high { return }
        let mut v = [16, 8, 0].map(|s| self.vb[(w >> s & 255) as usize / 2]); if !faces(&v, self.geo) { return }
        if self.geo & 0x200000 == 0 { let c = v[0].c; v[1].c = c; v[2].c = c } let look = self.look(self.tile, false); self.put(look, &v)
    }
    fn settle(&mut self) {
        if !self.moved { return } self.moved = false; self.stands.own = self.stands.on && self.mv == LOW; self.mp = mul(&self.mv, &self.pr); let m = self.mv;
        for l in self.lamps.iter_mut() { let v: [f32; 3] = std::array::from_fn(|i| m[i][0] * l.d[0] + m[i][1] * l.d[1] + m[i][2] * l.d[2]); let n = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt(); l.m = if n > 0.0 { v.map(|x| x / n) } else { v } }
    }
    /// looks at what is coming: the game's stands, roof and cube make room for the arena of the remix, its banners stay
    fn watch(&mut self, s: &Sys, q: u32, n: u32) {
        let t = &mut self.stands; if t.own { if !t.low { t.low = true; self.build(s, false) } return } t.high = false; if self.mv != ONE { return self.raise(s) }
        let (mut a, mut b) = ([i32::MAX; 3], [i32::MIN; 3]); for i in 0..n { for j in 0..3 { let v = s.lh(q + i * 16 + j * 2) as i16 as i32; let j = j as usize; a[j] = a[j].min(v); b[j] = b[j].max(v) } }
        let cube = a[1] >= 2330 && b[0].max(-a[0]) <= 1700 && b[2].max(-a[2]) <= 1700 && (a[1] < 4080 || b[0].max(-a[0]) < 640 && b[2].max(-a[2]) < 900 && b[1] > 5800); let wall = a[2].abs() >= 6500 && b[2].abs() >= 6500 && a[1] > 900 && b[1] < 2300 && b[0] < 1000 && a[0] > -1000; let roof = a[1] >= 5600;
        if cube || wall || roof { t.high = true; t.due = true } else if a[1] < 4150 { self.raise(s) }
    }
    /// roof and cube come after everything that hangs behind them
    fn raise(&mut self, s: &Sys) { if self.stands.due { self.stands.due = false; if !self.stands.up { self.stands.up = true; self.build(s, true) } } }
    fn build(&mut self, s: &Sys, top: bool) {
        let m = self.pr; let t = &mut self.stands; let h = |a: u32| s.lh(a) as i16; let up = [m[0][1], m[1][1], m[2][1]]; let l = up.iter().map(|v| v * v).sum::<f32>().sqrt().max(1e-6);
        // somebody scored when a number on the board has gone up by one
        let now = [h(0x908fa), h(0x90938)]; if self.tween { } else if now != t.score { if now[0] == t.score[0] + 1 && now[1] == t.score[1] { t.goal = s.frame + 420; t.wild = 1.0 } else if now[1] == t.score[1] + 1 && now[0] == t.score[0] { t.wild = 0.0 } t.score = now }
        let goal = s.frame < t.goal; if !self.tween { let aim = if goal { 1.0 } else { 0.12 }; t.wild += (aim - t.wild) * 0.012 } let (shirt, trim) = colours(h(0x89a56) as usize);
        let hall = Hall { m, eye: crate::hall::eye(&m), up: up.map(|v| v / l), time: (s.frame + !self.tween as u64) as f32, shirt, trim, wild: t.wild, goal, top, score: now, clock: h(0x9411c), period: h(0x94118), names: [0x8fe90, 0x9034c].map(|a| std::array::from_fn(|i| s.lb(a + i as u32))) };
        let (mut look, from) = (self.look(self.tile, false), self.f.hall.len()); look.tex = Default::default(); self.f.hall.push(hall); self.last = None; self.f.d.push(Draw { what: What::Hall, look, from, n: 0, to: self.cimg, w: self.w, h: self.hgt });
    }
    fn points(&mut self, s: &Sys, q: u32, n: u32, e: u32) {
        self.settle(); if self.stands.on { self.watch(s, q, n) } let m = self.mp; let lit = self.geo & 0x20000 != 0; let sc = self.sc;
        for i in 0..n {
            let k = (e.wrapping_sub(n).wrapping_add(i) & 127) as usize; let o = q + i * 16; let f = |d: u32| s.lh(o + d) as f32; let (x, y, z) = (f(0), f(2), f(4)); let p: [f32; 4] = std::array::from_fn(|j| x * m[0][j] + y * m[1][j] + z * m[2][j] + m[3][j]);
            let mut uv = [f(8) * sc[0] / 32.0, f(10) * sc[1] / 32.0]; let mut c = [0, 1, 2, 3].map(|j| s.lb(o + 12 + j));
            if lit {
                let nn = [0, 1, 2].map(|j| c[j] as i8 as f32 / 127.0); let dot = |d: &[f32; 3]| nn[0] * d[0] + nn[1] * d[1] + nn[2] * d[2]; let mut r = self.lamps[2 + self.nl].c;
                for l in &self.lamps[2..2 + self.nl] { let k = dot(&l.m); if k > 0.0 { for j in 0..3 { r[j] += l.c[j] * k } } } for j in 0..3 { c[j] = r[j].min(255.0) as u8 }
                if self.geo & 0x40000 != 0 { let (a, b) = (dot(&self.lamps[0].m), dot(&self.lamps[1].m)); let g = |v: f32| if self.geo & 0x80000 != 0 { (-v).clamp(-1.0, 1.0).acos() * 325.9493 } else { (v + 1.0) * 512.0 }; uv = [g(a) * sc[0], g(b) * sc[1]] }
            }
            let fog = if self.geo & 0x10000 != 0 { ((if p[3] > 0.0 { p[2] / p[3] } else { -1.0 }) * self.mist[0] + self.mist[1]).clamp(0.0, 255.0) / 255.0 } else { 0.0 };
            self.vb[k] = Vert { p, uv, c, f: fog }
        }
    }
    fn matrix(&self, s: &Sys, q: u32) -> M { std::array::from_fn(|i| std::array::from_fn(|j| { let o = q + (i * 4 + j) as u32 * 2; ((s.lh(o) as i32) << 16 | s.lh(o + 32) as u16 as i32) as f32 / 65536.0 })) }
    /// the place q in memory holds `m` now: where was it in the picture before? Everything that moves has two places that take turns.
    fn before(&mut self, s: &Sys, q: u32, m: &M) -> Option<M> {
        if let Some(a) = self.old.m.get(&q) { return halfway(a, m, FAR) }
        let r = q.wrapping_sub(MEN); if r < 15 * MAN { let c = r % MAN / 64; let d: i32 = match c { 0..=19 | 40..=59 => 20, 20..=39 | 60..=79 => -20, 80..=83 => 4, 84..=87 => -4, _ => 0 }; if d != 0 { let w = (q as i32 + d * 64) as u32; if let Some(a) = self.old.m.get(&w) { return halfway(a, m, FAR) }
            // a limb that was left out of the last picture while the rest of the man was there: its place is still in the memory
            let first = w - if c < 80 { c % 20 * 64 } else { c % 4 * 64 }; if (0..if c < 80 { 20 } else { 4 }).any(|k| self.old.m.contains_key(&(first + k * 64))) { let a = self.matrix(s, w); return if a[3][3] == 1.0 { halfway(&a, m, FAR) } else { None } } self.lost += 1; return None } }
        let near = |a: &M| (0..4).map(|i| (0..3).map(|j| { let d = (a[i][j] - m[i][j]) * if i < 3 { 100.0 } else { 1.0 }; d * d }).sum::<f32>()).sum::<f32>();
        let a = [64i32, -64].iter().filter_map(|d| self.old.m.get(&((q as i32 + d) as u32))).min_by(|a, b| near(a).total_cmp(&near(b))).copied(); if a.is_none() { self.lost += 1 } a.and_then(|a| halfway(&a, m, FAR))
    }
    /// a matrix from the drawing list: remembered, or for the picture in between put halfway
    fn place(&mut self, s: &Sys, q: u32, m: M, view: bool) -> M {
        if !self.tween { if view { if !self.now.cam.contains(&m) { self.now.cam.push(m) } } else { self.now.m.insert(q, m); } return m }
        // the same view comes again and again; the first wide one belongs to the first wide one of the picture before, the second to the second
        if view { let wide = |a: &M| a[0][3] != 0.0 || a[1][3] != 0.0 || a[2][3] != 0.0; if self.jump { return m } let i = match self.seen_cam.iter().position(|a| *a == m) { Some(i) => i, None => { self.seen_cam.push(m); self.seen_cam.len() - 1 } }; let k = self.seen_cam[..i].iter().filter(|a| wide(a) == wide(&m)).count();
            return match self.old.cam.iter().filter(|a| wide(a) == wide(&m)).nth(k) { None => m, Some(a) => match still(a, &m) { Some(v) => v, None => { self.jump = true; self.jumps += 1; m } } } }
        if self.jump { return m } self.before(s, q, &m).unwrap_or(m)
    }
    /// one whole drawing task; with `fill` also the picture between the last one and this
    pub fn run(&mut self, s: &Sys, task: u32, fill: bool) {
        self.tasks += 1; self.f.new.append(&mut self.mid.new); self.mid.done();
        if fill && !self.old.cam.is_empty() { self.tween = true; self.jump = false; std::mem::swap(&mut self.f, &mut self.mid); let n = self.f.n; self.pass(s, task); self.f.n = n; std::mem::swap(&mut self.f, &mut self.mid); self.tween = false; if self.jump { self.mid.v.clear(); self.mid.d.clear(); self.f.new.append(&mut self.mid.new) } else { self.mid.n = self.f.n + 1 } }
        self.now.m.clear(); self.now.cam.clear(); self.now.flat.clear(); self.pass(s, task); std::mem::swap(&mut self.now, &mut self.old); if !fill { self.old.cam.clear() }
    }
    fn pass(&mut self, s: &Sys, task: u32) {
        { let t = &mut self.stands; t.on = s.remix && crate::sys::half() == 2; (t.own, t.high, t.low, t.up, t.due) = (false, false, false, false, false) } self.seen_cam.clear(); self.nflat = 0; self.f.n += 1; self.last = None; self.tk = None; self.stack.clear(); self.moved = true; self.geo = 0; self.nl = 0; let mut st = vec![]; let mut p = s.lw(task + 0x30) & 0x7fffff;
        for _ in 0..400000 {
            let (a, b) = (s.lw(p), s.lw(p + 4)); p += 8; let op = (a >> 24) as u8;
            if !matches!(op, 5 | 6 | 7 | 1 | 0xde | 0xdf | 0xe6..=0xe9 | 0xdc | 0xda | 0xd8 | 0xd9 | 0xdb) { self.tk = None }
            match op {
                0x00 | 0xe0 | 0xe6..=0xe9 | 0xc0 | 0xdd => {}
                0x01 => { let n = a >> 12 & 255; let e = (a & 255) >> 1; let q = self.ad(b); self.points(s, q, n, e) }
                0x02 => { let k = (a & 0xffff) as usize / 2 & 127; let (h, l) = ((b >> 16) as i16 as f32, b as i16 as f32); match a >> 16 & 255 { 0x10 => self.vb[k].c = b.to_be_bytes(), 0x14 => self.vb[k].uv = [h * self.sc[0] / 32.0, l * self.sc[1] / 32.0], 0x18 => { let v = self.view; let q = &mut self.vb[k].p; let w = q[3]; q[0] = (h / 4.0 - v[2]) / v[0] * w; q[1] = (v[3] - l / 4.0) / v[1] * w } 0x1c => { let z = self.zv; let q = &mut self.vb[k].p; if z[0] != 0.0 { q[2] = (b as f32 / 65536.0 - z[1]) / z[0] * q[3] } } _ => self.odd += 1 } }
                0x03 => { let (i, j) = ((a & 0xffff) as usize / 2 & 127, (b & 0xffff) as usize / 2 & 127); let mut o = 31; if i <= j { for v in &self.vb[i..=j] { let [x, y, z, w] = v.p; let x = x / WIDE; o &= (x > w) as u8 | ((x < -w) as u8) << 1 | ((y > w) as u8) << 2 | ((y < -w) as u8) << 3 | ((z > w) as u8) << 4 } if o & 31 != 0 { match st.pop() { Some(v) => p = v, None => return } } } }
                0x04 => { let v = self.vb[(a & 0xfff) as usize / 2 & 127].p; let z = if v[3] > 0.0 { (v[2] / v[3] * self.zv[0] + self.zv[1]) as f64 * 65536.0 } else { 0.0 }; if v[3] <= 0.0 || z <= b as i32 as f64 { p = self.ad(self.half) } }
                0x05 => self.tri(a), 0x06 | 0x07 => { self.tri(a); self.tri(b) }
                0xd7 => { self.texon = a >> 1 & 127 != 0; self.tile = (a >> 8 & 7) as u8; self.sc = [(b >> 16) as f32 / 65536.0, (b & 0xffff) as f32 / 65536.0] }
                0xd8 => { for _ in 0..b / 64 { if let Some(m) = self.stack.pop() { self.mv = m } } self.moved = true }
                0xd9 => self.geo = self.geo & a & 0xffffff | b,
                0xda => { let q = self.ad(b); let k = a & 255 ^ 1; let m = self.matrix(s, q); let m = self.place(s, q, m, k & 4 != 0); if let Some(l) = &mut self.log { let r = q.wrapping_sub(MEN); if k & 4 == 0 && r < 15 * MAN && matches!(r % MAN / 64, 1 | 21) { let t = m[3]; let v: [f32; 4] = std::array::from_fn(|j| t[0] * self.pr[0][j] + t[1] * self.pr[1][j] + t[2] * self.pr[2][j] + self.pr[3][j]); l.push((self.tween, r / MAN, v[0] / v[3] * 640.0, v[1] / v[3] * 360.0, self.pr[3][3])) } } if k & 4 != 0 { self.pr = if k & 2 != 0 { m } else { mul(&m, &self.pr) } } else { if k & 1 != 0 { self.stack.push(self.mv) } self.mv = if k & 2 != 0 { m } else { mul(&m, &self.mv) } } self.moved = true }
                0xdb => match a >> 16 & 255 { 6 => self.seg[(a >> 2 & 15) as usize] = b & 0xffffff, 2 => { self.nl = (b / 24).min(8) as usize; self.moved = true } 8 => self.mist = [(b >> 16) as i16 as f32, b as i16 as f32], 10 => { let i = (a & 0xffff) as usize / 24; if (a & 0xffff) % 24 == 0 && i + 2 < 12 { let c = b.to_be_bytes(); self.lamps[i + 2].c = [0, 1, 2].map(|j| c[j] as f32) } } 4 | 0xc | 0xe => {} _ => self.note(a, b) },
                0xdc => { let q = self.ad(b); match a & 255 {
                    8 => { let f = |d: u32| s.lh(q + d) as f32 / 4.0; self.view = [f(0), f(2), f(8), f(10)]; self.zv = [s.lh(q + 4) as f32, s.lh(q + 12) as f32] }
                    10 => { let i = (a >> 8 & 255) as usize * 8 / 24; if i < 12 { self.lamps[i].c = [0, 1, 2].map(|j| s.lb(q + j) as f32); self.lamps[i].d = [0, 1, 2].map(|j| s.lb(q + 8 + j) as i8 as f32); self.moved = true } }
                    14 => { self.mp = self.matrix(s, q); self.moved = false } _ => self.note(a, b) } }
                0xde => { if a >> 16 & 1 == 0 { st.push(p) } p = self.ad(b) }
                0xdf => match st.pop() { Some(v) => p = v, None => return },
                0xe1 => self.half = b, 0xf1 => {}
                0xe2 | 0xe3 => { let n = (a & 255) + 1; let sh = 32u32.saturating_sub(n + (a >> 8 & 255)); let m = (((1u64 << n) - 1) as u32) << sh; let r = if op == 0xe3 { &mut self.h } else { &mut self.l }; *r = *r & !m | b }
                0xef => { self.h = a & 0xffffff; self.l = b }
                0xe4 | 0xe5 => { let (c, d) = (s.lw(p + 4), s.lw(p + 12)); p += 16; let f = |v: u32| (v & 4095) as f32 / 4.0; let (mut x1, mut y1, x0, y0) = (f(a >> 12), f(a), f(b >> 12), f(b)); let copy = self.h >> 20 & 3 >= 2; if copy { x1 = x1.floor() + 1.0; y1 = y1.floor() + 1.0 }
                    let (u, v) = ((c >> 16) as i16 as f32 / 32.0, c as i16 as f32 / 32.0); let (mut du, dv) = ((d >> 16) as i16 as f32 / 1024.0, d as i16 as f32 / 1024.0); if self.h >> 20 & 3 == 2 { du /= 4.0 }
                    let e = self.prim.to_be_bytes(); let uv = if op == 0xe5 { [u, v, u + (y1 - y0) * du, v + (x1 - x0) * dv] } else { [u, v, u + (x1 - x0) * du, v + (y1 - y0) * dv] }; self.rect(x0, y0, x1, y1, uv, (b >> 24 & 7) as u8, e) }
                0xed => { let f = |v: u32| (v & 4095) as i32; self.clip = [f(a >> 12), f(a), f(b >> 12), f(b)].map(|v| (v + 2) / 4) }
                0xf0 => { let n = (b >> 14 & 1023) as usize + 1; let t = self.tl[(b >> 24 & 7) as usize]; for i in 0..n { let v = (s.lh(self.img.2 + i as u32 * 2) as u16).to_be_bytes(); for j in 0..4 { let o = (t.tmem as usize * 8 + i * 8 + j * 2) & 4095; self.tm[o] = v[0]; self.tm[o + 1] = v[1] } } }
                0xf2 => { let t = &mut self.tl[(b >> 24 & 7) as usize]; t.lo = [(a >> 12 & 4095) as u16, (a & 4095) as u16]; t.hi = [(b >> 12 & 4095) as u16, (b & 4095) as u16] }
                0xf3 => { let t = self.tl[(b >> 24 & 7) as usize]; let n = (b >> 12 & 4095) as usize + 1; let by = ((n << self.img.0) >> 1).min(4096); let dxt = b & 4095; let base = t.tmem as usize * 8; let mut c = 0u32;
                    if t.siz == 3 { for i in 0..by / 4 { let o = base + i * 2; let sw = if c >> 11 & 1 == 1 { 2 } else { 0 }; let o = (o ^ sw * 2) & 2047; for j in 0..2 { self.tm[o + j] = s.lb(self.img.2 + (i * 4 + j) as u32); self.tm[o + j + 2048] = s.lb(self.img.2 + (i * 4 + j + 2) as u32) } if i & 1 == 1 { c += dxt } } }
                    else { for i in 0..(by + 7) / 8 { let sw = if c >> 11 & 1 == 1 { 4 } else { 0 }; for j in 0..8 { self.tm[(base + i * 8 + (j ^ sw)) & 4095] = s.lb(self.img.2 + (i * 8 + j) as u32) } c += dxt } } }
                0xf4 => { let i = (b >> 24 & 7) as usize; let (x0, y0, x1, y1) = ((a >> 14 & 1023) as usize, (a >> 2 & 1023) as usize, (b >> 14 & 1023) as usize, (b >> 2 & 1023) as usize); let t = &mut self.tl[i]; t.lo = [(a >> 12 & 4095) as u16, (a & 4095) as u16]; t.hi = [(b >> 12 & 4095) as u16, (b & 4095) as u16]; let t = *t; let (sz, w) = (self.img.0 as usize, self.img.1 as usize);
                    for y in y0..=y1 { let from = self.img.2 as usize + ((y * w + x0) << sz >> 1); let o = t.tmem as usize * 8 + (y - y0) * t.line as usize * 8; let sw = if (y - y0) & 1 == 1 { 4 } else { 0 };
                        if sz == 3 { for x in 0..=x1 - x0 { let o = ((o + x * 2) ^ sw) & 2047; for j in 0..2 { self.tm[o + j] = s.lb((from + x * 4 + j) as u32); self.tm[o + j + 2048] = s.lb((from + x * 4 + j + 2) as u32) } } }
                        else { for x in 0..((x1 - x0 + 1) << sz).div_ceil(2) { self.tm[((o + x) ^ sw) & 4095] = s.lb((from + x) as u32) } } } }
                0xf5 => { let g = |v: u32, s: u32, m: u32| (v >> s & m) as u8; self.tl[(b >> 24 & 7) as usize] = Tile { fmt: g(a, 21, 7), siz: g(a, 19, 3), line: (a >> 9 & 511) as u16, tmem: (a & 511) as u16, pal: g(b, 20, 15), cm: [g(b, 8, 3), g(b, 18, 3)], mask: [g(b, 4, 15), g(b, 14, 15)], shift: [g(b, 0, 15), g(b, 10, 15)], ..self.tl[(b >> 24 & 7) as usize] } }
                0xf6 => { let f = |v: u32| (v & 4095) as f32 / 4.0; let (mut x1, mut y1, x0, y0) = (f(a >> 12), f(a), f(b >> 12), f(b)); let k = self.h >> 20 & 3; if k >= 2 { x1 = x1.floor() + 1.0; y1 = y1.floor() + 1.0 } let c = if k == 3 { c5(self.fill as u16) } else { [255; 4] }; self.rect(x0, y0, x1, y1, [0.0; 4], 0, c) }
                0xf7 => self.fill = b, 0xf8 => self.fog = b, 0xf9 => self.bl = b, 0xee => self.pz = (b >> 16) as f32 / 32.0,
                0xfa => { self.prim = b; self.lod = a as u8 } 0xfb => self.env = b, 0xfc => self.comb = (a & 0xffffff, b),
                0xfd => self.img = ((a >> 19 & 3) as u8, (a & 4095) + 1, self.ad(b)), 0xfe => self.zimg = self.ad(b),
                0xff => { self.cimg = self.ad(b); let w = ((a & 4095) + 1) as f32; if self.cimg != self.zimg { self.w = w; self.hgt = w * 0.75 } self.last = None }
                _ => self.note(a, b)
            }
        }
        eprintln!("a drawing list without end")
    }
    fn note(&mut self, a: u32, b: u32) { self.odd += 1; if self.odd < 12 { eprintln!("drawing: unknown {a:08x} {b:08x}") } }
}
impl Tex {
    /// how the chip itself may repeat this picture of w by h dots (per direction: 0 again and again, 1 held at the edge, 2 mirrored), if it can do exactly what is asked for
    pub fn plain(&self, w: i32, h: i32) -> Option<[usize; 2]> {
        let one = |i: usize, n: i32| { let (m, how) = (self.mask[i], self.how[i]); if how & 1 != 0 { if n == self.hi[i] + 1 && (m == 0 || n <= 1 << m) { Some(1) } else { None } } else if m > 0 && n == 1 << m { Some(if how & 2 != 0 { 2 } else { 0 }) } else { None } };
        Some([one(0, w)?, one(1, h)?])
    }
}
/// how the finished colour meets what is there: (code for the shading program, mixing for the chip: 0 none, 1 by alpha, 2 added by alpha, 3 what is there times the rest)
pub fn mixing(k: &Look) -> (String, u8) {
    if k.cyc >= 2 { return (String::new(), 0) } let l = k.mode; let st = |s: u32| (l >> (28 + s) & 3, l >> (24 + s) & 3, l >> (20 + s) & 3, l >> (16 + s) & 3);
    let col = |n: u32| ["cb.rgb", "vec3(0.0)", "blc.rgb", "fogc.rgb"][n as usize]; let al = |n: u32| ["ain", "fogc.a", "sh", "0.0"][n as usize]; let mut s = String::from("float ain=cb.a;");
    if k.cyc == 1 { let (p, a, m, b) = st(2); if m != 1 && p != 1 { let rest = ["(1.0-k1)", "1.0", "1.0", "0.0"][b as usize]; s += &format!("{{float k1={};cb.rgb={}*k1+{}*{rest};}}", al(a), col(p), col(m)); } }
    let (p, a, m, b) = st(if k.cyc == 1 { 0 } else { 2 }); if l & 0x4000 == 0 { s += "cb.a=1.0;"; return (s, 0) }
    match (p, m) { (1, 1) => { s += "cb.a=0.0;"; (s, 1) } (1, _) => { s += &format!("cb.rgb={};cb.a=1.0-{};", col(m), al(a)); (s, 1) }
        (_, 1) => { s += &format!("cb.rgb={};cb.a={};", col(p), al(a)); (s, match b { 2 => 2, 3 => 3, _ => 1 }) }
        _ => { let rest = ["(1.0-k2)", "1.0", "1.0", "0.0"][b as usize]; s += &format!("{{float k2={};cb.rgb={}*k2+{}*{rest};}}cb.a=1.0;", al(a), col(p), col(m)); (s, 0) } }
}
/// the shading language for one way of mixing
pub fn shader(k: &Look, plain: [bool; 2]) -> String {
    let (a, b) = k.comb;
    let ca = |n: u32, w: u8| match n { 0 => "cb.rgb", 1 => "t0.rgb", 2 => "t1.rgb", 3 => "prim.rgb", 4 => "vc.rgb", 5 => "env.rgb", 6 if w != 1 => "vec3(1.0)", 7 if w == 0 => "vec3(0.5)", _ => "vec3(0.0)" };
    let cc = |n: u32| match n { 0..=5 => ca(n, 1), 7 => "vec3(cb.a)", 8 => "vec3(t0.a)", 9 => "vec3(t1.a)", 10 => "vec3(prim.a)", 11 => "vec3(vc.a)", 12 => "vec3(env.a)", 13 => "vec3(0.0)", 14 => "vec3(lod)", _ => "vec3(0.0)" };
    let al = |n: u32| ["cb.a", "t0.a", "t1.a", "prim.a", "vc.a", "env.a", "1.0", "0.0"][n as usize & 7]; let am = |n: u32| ["0.0", "t0.a", "t1.a", "prim.a", "vc.a", "env.a", "lod", "0.0"][n as usize & 7];
    let one = format!("cb=vec4(({}-{})*{}+{},({}-{})*{}+{});", ca(a >> 20 & 15, 0), ca(b >> 28 & 15, 1), cc(a >> 15 & 31), ca(b >> 15 & 7, 2), al(a >> 12 & 7), al(b >> 12 & 7), am(a >> 9 & 7), al(b >> 9 & 7));
    let two = format!("cb=vec4(({}-{})*{}+{},({}-{})*{}+{});", ca(a >> 5 & 15, 0), ca(b >> 24 & 15, 1), cc(a & 31), ca(b >> 6 & 7, 2), al(b >> 21 & 7), al(b >> 3 & 7), am(b >> 18 & 7), al(b & 7));
    let body = match k.cyc { 3 => "cb=vc;".into(), 2 => "cb=t0;".into(), 1 => format!("{one}cb=clamp(cb,0.0,1.0);vec4 x=t0;t0=t1;t1=x;{two}"), _ => two };
    let (mix, _) = mixing(k); let l = k.mode; let cut = if k.cyc == 2 { "if(cb.a<0.5)discard;" } else if k.cyc > 2 { "" } else { match (l & 0x3000, l & 0x4000 != 0) { (0x1000 | 0x3000, false) => "if(cb.a<0.5)discard;", (0x2000, _) => "cb.a=1.0;", _ => "" } }; let cut2 = if k.cyc < 2 && l & 3 == 1 { "if(cb.a<blc.a)discard;" } else if k.cyc < 2 && l & 0x4000 != 0 { "if(cb.a<=0.0)discard;" } else { "" };
    format!("#version 300 es
precision highp float;precision highp int;in vec2 uv;in vec4 vi;in float fo;uniform vec4 fogc,blc;out vec4 o;vec4 vc;uniform sampler2D s0,s1;uniform vec4 prim,env;uniform float lod;uniform vec4 lk0,lk1;uniform ivec4 mh0,mh1;uniform ivec2 hi0,hi1;uniform vec4 in0,in1;uniform float soft;
int one(int i,int m,int h,int hi){{if((h&1)!=0)i=clamp(i,0,hi);if(m>0){{int n=1<<m;if((h&2)!=0&&((i>>m)&1)!=0)i=n-1-(i&(n-1));else i=i&(n-1);}}return i;}}
vec4 tx(sampler2D s,ivec2 p,ivec4 mh,ivec2 hi){{ivec2 z=textureSize(s,0);return texelFetch(s,min(ivec2(one(p.x,mh.x,mh.z,hi.x),one(p.y,mh.y,mh.w,hi.y)),z-1),0);}}
vec4 get(sampler2D s,vec2 u,vec4 lk,ivec4 mh,ivec2 hi){{u=u*lk.zw-lk.xy;if(soft<0.5)return tx(s,ivec2(floor(u)),mh,hi);ivec2 i=ivec2(floor(u));vec2 f=u-vec2(i);
return mix(mix(tx(s,i,mh,hi),tx(s,i+ivec2(1,0),mh,hi),f.x),mix(tx(s,i+ivec2(0,1),mh,hi),tx(s,i+ivec2(1,1),mh,hi),f.x),f.y);}}
void main(){{vc=vi;float sh={};vec4 cb=vec4(0.0),t0={},t1={};{body}cb=clamp(cb,0.0,1.0);{cut2}{cut}{mix}o=cb;}}", if k.mist { "fo" } else { "vi.a" }, if k.tex[0].id != 0 { if plain[0] { "texture(s0,uv*in0.xy+in0.zw)" } else { "get(s0,uv,lk0,mh0,hi0)" } } else { "vec4(1.0)" }, if k.tex[1].id != 0 { if plain[1] { "texture(s1,uv*in1.xy+in1.zw)" } else { "get(s1,uv,lk1,mh1,hi1)" } } else { "vec4(1.0)" })
}
