//! What was drawn: textures, colours, pictures.
#[allow(unused_imports)] use crate::prelude::*;
static ART: &[u8] = include_bytes!("../data/art.dat");

pub struct Reader { pub b: Vec<u8>, pub at: usize }
impl Reader {
    pub fn u8(&mut self) -> usize { self.at += 1; self.b[self.at - 1] as usize }
    pub fn u16(&mut self) -> usize { self.u8() | self.u8() << 8 }
    pub fn i16(&mut self) -> i32 { self.u16() as u16 as i16 as i32 }
    pub fn take(&mut self, n: usize) -> Vec<u8> { self.at += n; self.b[self.at - n..self.at].to_vec() }
    pub fn signed(&mut self, n: usize) -> Vec<i8> { self.take(n).into_iter().map(|b| b as i8).collect() }
    pub fn colours(&mut self) -> Vec<u32> { (0..self.u8()).map(|_| (0xff << 24 | self.u8() << 16 | self.u8() << 8 | self.u8()) as u32).collect() }
    pub fn ramps(&mut self) -> Vec<Vec<u32>> { (0..self.u8()).map(|_| self.colours()).collect() }
}
pub fn chapter(n: usize) -> Option<Reader> {
    let count = u16::from_le_bytes([ART[0], ART[1]]) as usize;
    if n >= count { return None }
    let e = &ART[2 + n * 8..][..8];
    let (at, len) = (u32::from_le_bytes(e[..4].try_into().unwrap()) as usize, u32::from_le_bytes(e[4..].try_into().unwrap()) as usize);
    if len == 0 { return None }
    Some(Reader { b: miniz_oxide::inflate::decompress_to_vec(&ART[at..at + len]).ok()?, at: 0 })
}

/// always the same number between 0 and 1 for the same two numbers
pub fn luck(a: i32, b: i32) -> f32 {
    let mut v = (a as u32).wrapping_mul(0x9e37_79b1) ^ (b as u32).wrapping_mul(0x85eb_ca77) ^ 0x1234_5679;
    v ^= v >> 15; v = v.wrapping_mul(0x2c1b_3c6d); v ^= v >> 12; v = v.wrapping_mul(0x297a_2d39);
    (v ^ v >> 15) as f32 / 4_294_967_296.0
}

#[derive(Clone)]
/// A picture in up to 255 colours; 0 is a hole.
pub struct Sheet { pub w: i32, pub h: i32, pub ox: i32, pub oy: i32, pub dots: Vec<u8>, pub colours: Vec<u32> }
impl Sheet {
    pub fn read(r: &mut Reader) -> Sheet {
        let (w, h, ox, oy) = (r.u16() as i32, r.u16() as i32, r.i16(), r.i16());
        let mut colours = vec![0]; colours.extend(r.colours());
        let dots = r.take((w * h) as usize);
        Sheet { w, h, ox, oy, dots, colours }
    }
    pub fn at(&self, x: i32, y: i32) -> u32 { if x < 0 || y < 0 || x >= self.w || y >= self.h { 0 } else { self.colours[self.dots[(y * self.w + x) as usize] as usize] } }
}
pub fn sheets(n: usize) -> Vec<Sheet> { chapter(n).map(|mut r| (0..r.u16()).map(|_| Sheet::read(&mut r)).collect()).unwrap_or_default() }
