//! The figures: the game's own dots, each with what it belongs to. The colours come from what the game gives the two teams.
use crate::art::{chapter, Reader};
#[allow(unused_imports)] use crate::prelude::*;

/// the console's colours
pub const TV: [u32; 64] = [0x626262, 0x001fb2, 0x2404c8, 0x5200b2, 0x730076, 0x800024, 0x730b00, 0x522800, 0x244400, 0x005700, 0x005c00, 0x005324, 0x003c76, 0, 0, 0, 0xababab, 0x0d57ff, 0x4b30ff, 0x8a13ff, 0xbc08d6, 0xd21269, 0xc72e00, 0x9d5400, 0x607b00, 0x209800, 0x00a300, 0x009942, 0x007db4, 0, 0, 0,
    0xffffff, 0x53aeff, 0x9085ff, 0xd365ff, 0xff57ff, 0xff5dcf, 0xff7757, 0xfa9e00, 0xbdc700, 0x7ae700, 0x43f611, 0x26ef7e, 0x2cd5f6, 0x4e4e4e, 0, 0, 0xffffff, 0xb6e1ff, 0xced1ff, 0xe9c3ff, 0xffbcff, 0xffbdf4, 0xffc6c3, 0xffd59a, 0xe9e681, 0xcef481, 0xb6fb9a, 0xa9fac3, 0xa9f0f4, 0xb8b8b8, 0, 0];

/// a picture in numbers of materials; 0 is nothing
#[derive(Clone, Default)]
pub struct Sheet { pub w: i32, pub h: i32, pub ox: i32, pub oy: i32, /** how many rows down to his skates */ pub foot: i32, pub dots: Vec<u8> }
impl Sheet {
    pub fn read(r: &mut Reader) -> Sheet { let (w, h, ox, oy) = (r.i16(), r.i16(), r.i16(), r.i16()); Sheet { w, h, ox, oy, foot: h, dots: r.take((w * h) as usize) } }
}
pub type Paint = [u32; 32];
fn mix(c: u32, f: impl Fn(f32, usize) -> f32) -> u32 { (0..3).fold(0, |v, i| v | (f((c >> (16 - 8 * i) & 255) as f32, i).clamp(0.0, 255.0) as u32) << (16 - 8 * i)) }
/// main tone, shade, light
pub fn tones(c: u32) -> [u32; 3] {
    let l = (c >> 16 & 255) as f32 * 0.3 + (c >> 8 & 255) as f32 * 0.59 + (c & 255) as f32 * 0.11;
    if l > 200.0 { [c, mix(c, |v, i| v * 0.74 + [0.0, 2.0, 10.0][i]), mix(c, |v, _| v * 1.06 + 8.0)] } else { [c, mix(c, |v, _| v * 0.58), mix(c, |v, _| v * 0.8 + 66.0)] }
}
pub struct Men { sheets: Vec<Option<Sheet>>, base: Paint }
impl Men {
    pub fn load() -> Men {
        let mut r = chapter(3).unwrap();
        let mut sheets = vec![None; 512];
        for _ in 0..r.u8() { let n = r.u8(); sheets[n] = Some(crate::pix::hard(Sheet::read(&mut r))) }
        let mut r = chapter(8).unwrap();
        for _ in 0..r.u8() { let n = r.u8(); sheets[256 + n] = Some(crate::pix::hard(Sheet::read(&mut r))) }
        let mut r = chapter(4).unwrap();
        let mut base = [0; 32];
        for b in &mut base { *b = (r.u8() << 16 | r.u8() << 8 | r.u8()) as u32 }
        Men { sheets, base }
    }
    /// from 256 on: figures of the scenes seen close
    pub fn sheet(&self, n: usize) -> Option<&Sheet> { self.sheets[n].as_ref() }
    /// colours of a player whose two colours are these (numbers of the console); `lit`: he has just been chosen
    pub fn paint(&self, a: u8, b: u8, lit: bool) -> Paint {
        let mut p = self.base;
        p[2..5].copy_from_slice(&tones(TV[a as usize & 63]));
        p[5..8].copy_from_slice(&tones(TV[b as usize & 63]));
        if lit { for c in &mut p[2..] { *c = mix(*c, |v, _| v * 0.35 + 166.0) } }
        p
    }
}
