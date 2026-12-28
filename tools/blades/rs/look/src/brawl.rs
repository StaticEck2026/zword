//! The fight, drawn: the two men in their movements, what flies when a blow lands, the gloves on the ice, whose shirt goes up.
use crate::prelude::*;
use crate::{art::{chapter, luck}, board::Canvas, layers::*, men::{Paint, Sheet}, view::put};
use blades_game::brawl::*;
fn blend(a: u32, b: u32, k: u32) -> u32 { let f = |s: u32| ((a >> s & 255) * (256 - k) + (b >> s & 255) * k) >> 8 << s; f(16) | f(8) | f(0) }
pub struct Fight { moves: Vec<(bool, Vec<Sheet>)>, glove: Sheet, helmet: Sheet, last: u16, bits: Vec<Bit> }
#[derive(Clone, Copy)]
struct Bit { x: f32, y: f32, vx: f32, vy: f32, age: u8, c: u32 }
/// the row their skates stand on
pub const FLOOR: i32 = 176;
impl Fight {
    pub fn load() -> Fight {
        let mut r = chapter(17).unwrap(); let n = r.u8();
        let moves = (0..n).map(|_| { let k = r.u16(); let round = r.u8() != 0; (round, (0..k).map(|_| crate::pix::hard(Sheet::read(&mut r))).collect()) }).collect();
        Fight { moves, glove: crate::pix::hard(Sheet::read(&mut r)), helmet: crate::pix::hard(Sheet::read(&mut r)), last: 0, bits: Vec::new() }
    }
    fn sheet(&self, act: u8, t: u16) -> &Sheet { let (round, f) = &self.moves[act as usize]; let t = t as usize; &f[if *round { t % f.len() } else { t.min(f.len() - 1) }] }
    pub fn paint(&mut self, out: &mut [u32], (w, h): (i32, i32), left: i32, b: &Brawl, p: &[Paint; 2]) {
        let place = |m: &Man| left + libm::roundf(m.x) as i32;
        // the shadows, dot by dot
        for (s, m) in b.men.iter().enumerate() {
            let long = if m.act == OUT { (m.t as i32).min(14) } else { 0 }; let (rx, x) = (19 + long, place(m) + if m.act == OUT { if s == 0 { -long - long / 3 } else { long + long / 3 } } else { 1 });
            for j in -3..4 { for i in -rx..rx + 1 { let (a, y) = (x + i, FLOOR + 1 + j); if (a + y) & 1 == 0 && (i * i * 12 + j * j * rx * rx) < 11 * rx * rx && a >= 0 && a < w && y < h { let c = &mut out[(y * w + a) as usize]; *c = blend(*c, 0x2c4468, 120) } } }
        }
        for s in 0..2 { if b.men[s].act != GLOVES { for (d, y, turn) in [(17, 0, false), (-20, 3, true)] { let x = left + [102 + d, 150 - d][s]; put(out, (w, h), &self.glove, x, FLOOR + y, (s == 1) != turn, &p[s], None) } } }
        // who hits is in front of who is hit; he who is held by the shirt is behind
        let front = |m: &Man| match m.act { PULL | SHORT => 3, JAB..=HAY | GRAB | SHOVE => 2, STANCE | STEP | HOLD | WIN => 1, _ => 0 };
        let order = if front(&b.men[0]) > front(&b.men[1]) { [1, 0] } else { [0, 1] };
        for s in order { let m = &b.men[s]; let shake = if b.hit.3 < 4 && b.hit.2 > 1 && matches!(m.act, FACE | GUT | STAGGER) { (b.hit.3 as i32 & 1) * 2 - 1 } else { 0 }; put(out, (w, h), self.sheet(m.act, m.t), place(m) + shake, FLOOR, s == 1, &p[s], None) }
        // his helmet goes flying
        for s in 0..2 { let m = &b.men[s]; if m.act == OUT { let t = m.t as f32; let to = [-1.0, 1.0][s]; let u = t.min(34.0); let y = if t < 26.0 { 48.0 + t * 1.3 - t * t * 0.12 } else { let q = (t - 26.0).min(8.0); q * 0.9 - q * q * 0.115 }; put(out, (w, h), &self.helmet, place(m) + (to * (4.0 + u * 1.3)) as i32, FLOOR + 3 - y.max(0.0) as i32, (m.t / 5) & 1 == s as u16 && t < 34.0, &p[s], None) } }
        self.fly(out, (w, h), left, b)
    }
    /// a star where it hits, drops of sweat, all in whole dots
    fn fly(&mut self, out: &mut [u32], (w, h): (i32, i32), left: i32, b: &Brawl) {
        let (hx, hy, cost, age) = b.hit;
        if b.hits != self.last { self.last = b.hits; if b.hits > 0 { let to = if b.men[0].x + b.men[1].x > hx * 2.0 { -1.0 } else { 1.0 }; for k in 0..if cost == 0 { 3 } else { 4 + cost as i32 * 3 } { let q = |n: i32| luck(b.hits as i32 * 31 + k, n); self.bits.push(Bit { x: hx, y: hy, vx: to * (0.2 + q(1) * 1.5) - 0.3, vy: -0.4 - q(2) * 1.7, age: 0, c: if k % 3 == 0 { 0xffffff } else { 0x8cc8f0 } }) } } }
        for b in &mut self.bits { b.x += b.vx; b.y += b.vy; b.vy += 0.09; b.age += 1 } self.bits.retain(|b| b.y < FLOOR as f32 && b.age < 60);
        for b in &self.bits { let (x, y) = (b.x as i32 + left, b.y as i32); let z = if b.age < 10 { 2 } else { 1 }; for j in 0..z { for i in 0..z { if x + i >= 0 && x + i < w && y + j >= 0 && y + j < h { out[((y + j) * w + x + i) as usize] = b.c } } } }
        if b.hits > 0 && age < 8 {
            let (x, y) = (hx as i32 + left, hy as i32); let r = if cost == 0 { 3 } else { 4 + cost as i32 + (age as i32 / 2).min(2) }; let mut o = Canvas { dots: out, w, h };
            for j in -r - 1..r + 2 { for i in -r - 1..r + 2 { let (a, c) = (i.abs(), j.abs()); let d = a.min(c) * 3 + a.max(c); if d <= r + 1 && !(age > 4 && d < r - 1) { o.dot(x + i, y + j, if d == r + 1 { 0xc04010 } else if d > r / 2 { if cost == 0 { 0xb8c8dc } else { 0xffd038 } } else { 0xffffff }) } } }
        }
    }
}
