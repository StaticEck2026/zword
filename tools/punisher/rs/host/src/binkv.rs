//! Bink film pictures (kinds BIKf to BIKi). Written after FFmpeg's Bink decoder
//! (libavcodec/bink.c, © 2009 Konstantin Shishkov, © 2011 Peter Ross), GNU Lesser General Public License 2.1 or later.
use crate::binkt::*;

struct Bits<'a> { d: &'a [u8], at: usize }
impl Bits<'_> {
    fn one(&mut self) -> bool { let v = self.d.get(self.at >> 3).map_or(0, |b| b >> (self.at & 7) & 1); self.at += 1; v != 0 }
    fn get(&mut self, n: u32) -> i32 { let mut v = 0; for k in 0..n { v |= (self.one() as i32) << k } v }
    fn sign(&mut self, v: i32) -> i32 { if self.one() { -v } else { v } }
    fn over(&self) -> bool { self.at > self.d.len() * 8 }
}
#[derive(Clone, Copy, Default)] struct Tree { n: usize, s: [u8; 16] }
impl Tree {
    fn read(b: &mut Bits) -> Tree {
        let n = b.get(4) as usize; let mut s: [u8; 16] = std::array::from_fn(|k| k as u8); if n == 0 { return Tree { n, s } }
        if b.one() {
            let len = b.get(3) as usize; let mut had = [false; 16]; for k in 0..=len { s[k] = b.get(4) as u8; had[s[k] as usize] = true }
            let mut k = len; for i in 0..16 { if !had[i] && k < 15 { k += 1; s[k] = i as u8 } }
        } else { for i in 0..=b.get(2) as usize {
            let z = 1usize << i; let old = s; let mut o = 0;
            for t in (0..16).step_by(z * 2) { let (mut p, mut q) = (t, t + z); while p < t + z && q < t + 2 * z { if !b.one() { s[o] = old[p]; p += 1 } else { s[o] = old[q]; q += 1 } o += 1 } while p < t + z { s[o] = old[p]; p += 1; o += 1 } while q < t + 2 * z { s[o] = old[q]; q += 1; o += 1 } }
        } }
        Tree { n, s }
    }
    fn sym(&self, b: &mut Bits) -> u8 { let (l, c) = (&TREE_LENS[self.n], &TREE_BITS[self.n]); let (mut v, mut n) = (0u8, 0u8); while n < 8 { v |= (b.one() as u8) << n; n += 1; for k in 0..16 { if l[k] == n && c[k] == v { return self.s[k] } } } 0 }
}
#[derive(Default)] struct Bundle { len: u32, t: Tree, v: Vec<i16>, at: usize, end: bool }
impl Bundle { fn next(&mut self) -> i32 { let v = self.v.get(self.at).copied().unwrap_or(0); self.at += 1; v as i32 }
    /// how many more to read now: none while some are left, and none ever again after a zero
    fn more(&mut self, b: &mut Bits) -> usize { if self.end || self.at < self.v.len() { return 0 } self.v.clear(); self.at = 0; let n = b.get(self.len); if n == 0 { self.end = true } n as usize } }
const TYPE: usize = 0; const SUB: usize = 1; const COLOUR: usize = 2; const PATTERN: usize = 3; const XOFF: usize = 4; const YOFF: usize = 5; const INTRA: usize = 6; const INTER: usize = 7; const RUN: usize = 8;

#[derive(Default, Clone)] pub struct Plane { pub w: usize, pub h: usize, pub d: Vec<u8> }
impl Plane { fn new(w: usize, h: usize, v: u8) -> Plane { let (w, h) = ((w + 15) & !15, (h + 15) & !15); Plane { w, h, d: vec![v; w * h] } } }
pub struct Video { kind: u8, w: usize, h: usize, alpha: bool, pub p: [Plane; 4], pub shown: Option<u32> }

fn log2(v: usize) -> u32 { v.ilog2() }
fn mul(a: i32, b: i32) -> i32 { a.wrapping_mul(b) >> 11 }
fn turn(s: [i32; 8]) -> [i32; 8] {
    let (a0, a1, a2, a3) = (s[0] + s[4], s[0] - s[4], s[2] + s[6], mul(2896, s[2] - s[6])); let (a4, a5, a6, a7) = (s[5] + s[3], s[5] - s[3], s[1] + s[7], s[1] - s[7]);
    let b0 = a4 + a6; let b1 = mul(3784, a5 + a7); let b2 = mul(-5352, a5) - b0 + b1; let b3 = mul(2896, a6 - a4) - b2; let b4 = mul(2217, a7) + b3 - b1;
    [a0 + a2 + b0, a1 + a3 - a2 + b2, a1 - a3 + a2 + b3, a0 - a2 - b4, a0 - a2 + b4, a1 - a3 + a2 - b3, a1 + a3 - a2 - b2, a0 + a2 - b0]
}
fn idct(b: &mut [i32; 64]) {
    for x in 0..8 { let o = turn(std::array::from_fn(|y| b[y * 8 + x])); if (1..8).any(|y| b[y * 8 + x] != 0) { for y in 0..8 { b[y * 8 + x] = o[y] } } else { let v = b[x]; for y in 0..8 { b[y * 8 + x] = v } } }
    for y in 0..8 { let o = turn(std::array::from_fn(|x| b[y * 8 + x])); for x in 0..8 { b[y * 8 + x] = (o[x] + 0x7f) >> 8 } }
}
/// the walk through a block's 64 places that both kinds of coefficients use
struct Walk { c: [i32; 128], m: [u8; 128], a: usize, z: usize }
impl Walk { fn new(l: &[(i32, u8)]) -> Walk { let mut w = Walk { c: [0; 128], m: [0; 128], a: 64, z: 64 }; for &(c, m) in l { w.push(c, m) } w } fn push(&mut self, c: i32, m: u8) { if self.z < 128 { self.c[self.z] = c; self.m[self.z] = m; self.z += 1 } } fn front(&mut self, c: i32) { if self.a > 0 { self.a -= 1; self.c[self.a] = c; self.m[self.a] = 3 } }
    /// one round; `put` takes a place and says whether to go on
    fn round(&mut self, b: &mut Bits, put: &mut dyn FnMut(&mut Bits, usize) -> bool) -> bool {
        let mut p = self.a;
        while p < self.z {
            if (self.c[p] == 0 && self.m[p] == 0) || !b.one() { p += 1; continue }
            let c = self.c[p]; let m = self.m[p];
            match m {
                0 | 2 => { if m == 0 { self.c[p] = c + 4; self.m[p] = 1 } else { self.c[p] = 0; self.m[p] = 0; p += 1 } for k in c..c + 4 { if b.one() { self.front(k) } else if !put(b, k as usize & 63) { return false } } }
                1 => { self.m[p] = 2; for k in 1..4 { self.push(c + 4 * k, 2) } }
                _ => { self.c[p] = 0; self.m[p] = 0; p += 1; if !put(b, c as usize & 63) { return false } }
            }
            if b.over() { return false }
        }
        true
    } }
fn coeffs(b: &mut Bits, dc: i32, quant: &[[i32; 64]; 16]) -> [i32; 64] {
    let mut o = [0i32; 64]; o[0] = dc; let mut had = vec![]; let mut w = Walk::new(&[(4, 0), (24, 0), (44, 0), (1, 3), (2, 3), (3, 3)]);
    for bits in (0..b.get(4)).rev() { w.round(b, &mut |b, k| { let v = if bits == 0 { 1 } else { b.get(bits as u32) | 1 << bits }; o[SCAN[k] as usize] = b.sign(v); had.push(k); true }); }
    let q = &quant[b.get(4) as usize]; o[0] = o[0].wrapping_mul(q[0]) >> 11; for k in had { let v = &mut o[SCAN[k] as usize]; *v = v.wrapping_mul(q[k]) >> 11 } idct(&mut o); o
}
fn residue(b: &mut Bits) -> [i32; 64] {
    let mut left = b.get(7); let mut o = [0i32; 64]; let mut had: Vec<usize> = vec![]; let mut w = Walk::new(&[(4, 0), (24, 0), (44, 0), (0, 2)]); let mut mask = 1 << b.get(3);
    while mask != 0 {
        for &k in &had { if o[k] == 0 { continue } if !b.one() { continue } if o[k] < 0 { o[k] -= mask } else { o[k] += mask } left -= 1; if left < 0 { return o } }
        if !w.round(b, &mut |b, k| { let k = SCAN[k] as usize; had.push(k); o[k] = b.sign(mask); left -= 1; left >= 0 }) { return o }
        mask >>= 1
    }
    o
}
impl Video {
    pub fn new(kind: u8, w: usize, h: usize, alpha: bool) -> Video { let c = |v| Plane::new((w + 1) / 2, (h + 1) / 2, v); Video { kind, w, h, alpha, p: [Plane::new(w, h, 0), c(128), c(128), Plane::new(w, h, 255)], shown: None } }
    /// one picture's data (after its sound)
    pub fn frame(&mut self, d: &[u8]) { let mut b = Bits { d, at: 0 }; if self.alpha { if self.kind >= b'i' { b.at += 32 } self.plane(&mut b, 3, false) } if self.kind >= b'i' { b.at += 32 }
        for k in 0..3 { self.plane(&mut b, if k > 0 && self.kind >= b'h' { k ^ 3 } else { k }, k > 0); if b.at >= d.len() * 8 { break } } }
    fn plane(&mut self, b: &mut Bits, idx: usize, half: bool) {
        let s = half as usize; let (bw, bh, w) = if half { ((self.w + 15) >> 4, (self.h + 15) >> 4, self.w >> 1) } else { ((self.w + 7) >> 3, (self.h + 7) >> 3, self.w) }; let _ = s; let old = self.p[idx].clone(); let st = old.w; let out = &mut self.p[idx].d;
        let w = (w.max(8) + 7) & !7; let l = log2((w >> 3) + 511) + 1; let lens = [l, log2((w >> 4) + 511) + 1, log2(bw * 64 + 511) + 1, log2((bw << 3) + 511) + 1, l, l, l, l, log2(bw * 48 + 511) + 1];
        let mut u: [Bundle; 9] = Default::default(); let mut high = [Tree::default(); 16]; let mut last = 0usize;
        for k in 0..9 { u[k].len = lens[k]; if k == COLOUR { for h in high.iter_mut() { *h = Tree::read(b) } } if k != INTRA && k != INTER { u[k].t = Tree::read(b) } }
        for by in 0..bh {
            for k in [TYPE, SUB, COLOUR, PATTERN, XOFF, YOFF, INTRA, INTER, RUN] {
                let n = u[k].more(b); if n == 0 { continue } let t = u[k].t; let v = &mut u[k].v; if b.over() { return }
                match k {
                    TYPE | SUB => if b.one() { let x = b.get(4) as i16; v.resize(n, x) } else { let mut l = 0; while v.len() < n { let x = t.sym(b); if x < 12 { l = x as i16; v.push(l) } else { let r = [4, 8, 12, 32][x as usize - 12]; v.resize(v.len() + r, l) } } },
                    RUN => if b.one() { let x = b.get(4) as i16; v.resize(n, x) } else { while v.len() < n { v.push(t.sym(b) as i16) } },
                    PATTERN => while v.len() < n { let x = t.sym(b); v.push((x | t.sym(b) << 4) as i16) },
                    XOFF | YOFF => { let mut one = |b: &mut Bits, x: i32| (if x != 0 { b.sign(x) } else { 0 }) as i16; if b.one() { let x = b.get(4); let x = one(b, x); v.resize(n, x) } else { while v.len() < n { let x = t.sym(b) as i32; v.push(one(b, x)) } } }
                    COLOUR => { let kind = self.kind; let mut one = |b: &mut Bits| { last = high[last].sym(b) as usize; let x = (last << 4) as i32 | t.sym(b) as i32; (if kind < b'i' { let m = x & 0x7f; 128 + if x & 128 != 0 { -m } else { m } } else { x } & 255) as i16 }; if b.one() { let x = one(b); v.resize(n, x) } else { while v.len() < n { v.push(one(b)) } } }
                    _ => { let signed = k == INTER; let mut x = b.get(11 - signed as u32); if signed && x != 0 { x = b.sign(x) } v.push(x as i16); while v.len() < n { let m = (n - v.len()).min(8); let z = b.get(4) as u32; for _ in 0..m { if z != 0 { let d = b.get(z); if d != 0 { x += b.sign(d) } } v.push(x as i16) } } }
                }
            }
            let mut bx = 0;
            while bx < bw {
                let at = by * 8 * st + bx * 8; let mut kind = u[TYPE].next(); if kind == 1 && (by & 1 != 0 || bx & 1 != 0) { bx += 2; continue }
                let big = kind == 1; if big { kind = u[SUB].next() } let mut q = [0u8; 64];
                if matches!(kind, 0 | 2 | 4 | 7) { let (x, y) = if kind == 0 { (0, 0) } else { (u[XOFF].next() as isize, u[YOFF].next() as isize) }; let f = at as isize + x + y * st as isize; for r in 0..8 { for c in 0..8 { q[r * 8 + c] = old.d.get((f + (r * st + c) as isize) as usize).copied().unwrap_or(0) } } }
                match kind {
                    0 | 2 => {}
                    3 => { let scan = &PATTERNS[b.get(4) as usize]; let mut i = 0; while i < 63 { let r = u[RUN].next() as usize + 1; if i + r > 64 { return } if b.one() { let v = u[COLOUR].next() as u8; for k in i..i + r { q[scan[k] as usize] = v } } else { for k in i..i + r { q[scan[k] as usize] = u[COLOUR].next() as u8 } } i += r } if i == 63 { q[scan[63] as usize] = u[COLOUR].next() as u8 } }
                    4 => { let o = residue(b); for k in 0..64 { q[k] = q[k].wrapping_add(o[k] as u8) } }
                    5 => { let dc = u[INTRA].next(); let o = coeffs(b, dc, &INTRA_QUANT); for k in 0..64 { q[k] = o[k] as u8 } }
                    6 => q = [u[COLOUR].next() as u8; 64],
                    7 => { let dc = u[INTER].next(); let o = coeffs(b, dc, &INTER_QUANT); for k in 0..64 { q[k] = q[k].wrapping_add(o[k] as u8) } }
                    8 => { let c = [u[COLOUR].next() as u8, u[COLOUR].next() as u8]; for r in 0..8 { let v = u[PATTERN].next(); for k in 0..8 { q[r * 8 + k] = c[(v >> k & 1) as usize] } } }
                    9 => for v in q.iter_mut() { *v = u[COLOUR].next() as u8 },
                    _ => return,
                }
                if b.over() { return }
                let z = if big { 16 } else { 8 }; for r in 0..z { for c in 0..z { if let Some(v) = out.get_mut(at + r * st + c) { *v = if big { q[r / 2 * 8 + c / 2] } else { q[r * 8 + c] } } } }
                bx += 1 + big as usize
            }
        }
        b.at = (b.at + 31) & !31
    }
    /// red, green, blue of a dot
    pub fn dot(&self, x: usize, y: usize) -> [u8; 3] { let c = y / 2 * self.p[1].w + x / 2; let l = (self.p[0].d[y * self.p[0].w + x] as i32 - 16) * 76309; let (u, v) = (self.p[1].d[c] as i32 - 128, self.p[2].d[c] as i32 - 128); let f = |v: i32| ((v + 32768) >> 16).clamp(0, 255) as u8; [f(l + 104597 * v), f(l - 25675 * u - 53279 * v), f(l + 132201 * u)] }
}
