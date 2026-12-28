//! What hangs over the ice: a camera on four ropes that goes with the play and turns after it, and the cube with the score,
//! of which one sees only what the ice gives back.
use crate::board::{Board, Canvas, Match};
use crate::layers::{Layers, HOLE};
use crate::men::{Paint, Sheet};
use crate::rink::{Rink, TALL, WIDE};
#[allow(unused_imports)] use crate::prelude::*;

// the head of the camera, seen from the front and below: it looks E, SE, S, NE, N; the others are turned round
const HEAD: [&str; 5] = [
    "....kkkkkkkkkk.......|...kwwwwwwwwwkkkkk..|..kwlllllllllkhhhbk.|..klllrrllllhkhbbwbk|..kgggggggggdkhbbbbk|..kggooooogggkhhbbk.|..kddddddddddkkkkk..|...kkkkkkkkkk.......",
    "....kkkkkkkkkk......|...kwwwwwwwwwk.....|..kwllllllllllkkk..|..klllrrlllllkhhhk.|..kggggggggghkbbbbk|..kggoooogggkhbbwbk|..kdddddddddkhbbbbk|...kkkkkkkkkkkhhhk.|.............kkk...",
    ".....kkkkkkkkk.....|....kwwwwwwwwwk....|...kwlllllllllkk...|...kllkkkkkllrrk...|...kgkhhbbhkggdk...|...kkhbbwbbhkgdk...|...kkhbbbbbhkddk...|....kkhbbbhkkkk....|.....kkkkkkk.......",
    "......kkkkkkkkkk....|.....kwwwwwwwwwkkkk.|....kwllllllllkhhbk|...kwwlllllllgkhbbk|...kllllrrlllgkhhk.|...kggggggggggdkk..|...kgggooooggdk....|...kdddddddddk.....|....kkkkkkkkk......",
    ".....kkkkkkkkk.....|....kwwwwwwwwwk....|...kwlllllllllk....|...klllllllllgk....|...kllrrllllggk....|...kgggggggggdk....|...kggoooooggdk....|...kddddddddddk....|....kkkkkkkkkk....."];
const FRAME: &str = "k.................k|koo.............ook|.kkkkkkkkkkkkkkkkk.|..kwwwwwwwwwwwwwk..|...kkklllllllkkk...|.....kkkgggkkk.....|.......kldk........|......kklddk.......";
const KEY: &[u8] = b".klgdhbwro";
fn sheet(rows: &[&str], turned: bool) -> Sheet {
    let q: Vec<&[u8]> = rows.iter().flat_map(|r| r.split('|')).map(|r| r.as_bytes()).collect(); let (w, h) = (21, q.len());
    let dots = q.iter().flat_map(|r| (0..w).map(move |i| { let i = if turned { 20 - i } else { i }; r.get(i).and_then(|c| KEY.iter().position(|k| k == c)).unwrap_or(0) as u8 })).collect();
    Sheet { w: w as i32, h: h as i32, ox: -9 - turned as i32 * 2, oy: 0, foot: h as i32, dots }
}
#[derive(Default)]
pub struct Sky { x: f32, y: f32, high: f32, vx: f32, vy: f32, way: f32, swing: f32, vs: f32, was: (f32, f32), open: bool, side: f32, heads: Vec<Sheet>, cube: Vec<u32>, last: i32 }
const CW: i32 = 84; const CH: i32 = 44;
fn blend(a: u32, b: u32, k: u32) -> u32 { let f = |s: u32| ((a >> s & 255) * (256 - k) + (b >> s & 255) * k) >> 8 << s; f(16) | f(8) | f(0) }
const GRAIN: [i32; 16] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
fn grain(x: i32, y: i32) -> i32 { GRAIN[((y & 3) * 4 + (x & 3)) as usize] }
impl Sky {
    /// one picture on: `to` is what it looks at, `top` the upper edge of the view, `near`: it comes down for a closer look
    pub fn step(&mut self, to: (f32, f32), top: f32, near: bool, now: i32) {
        if self.heads.is_empty() { for k in 0..8 { let (n, t) = [(0, false), (1, false), (2, false), (1, true), (0, true), (3, true), (4, false), (3, false)][k]; self.heads.push(sheet(&[FRAME, HEAD[n]], t)) } self.side = -1.0 }
        // it keeps a little to one side of the play, on the far side of the ice; now and then it changes over
        if now - self.last > 540 && (to.0 - self.x) * self.side < -20.0 || self.last == 0 { self.last = now; self.side = -self.side }
        let side = if to.0 < 190.0 { 1.0 } else if to.0 > 640.0 { -1.0 } else { self.side };
        let want = ((to.0 + side * if near { 34.0 } else { 64.0 }).clamp(110.0, 721.0), (to.1 - 34.0).clamp(96.0, 146.0), if near { 44.0 } else { 58.0 });
        if !self.open || (want.0 - self.x).abs() > 330.0 { self.x = want.0; self.y = want.1; self.high = want.2; self.vx = 0.0; self.vy = 0.0; self.open = true; self.was = (self.x, self.y - self.high) } else { self.was = self.shown(top) }
        let pull = |at: f32, v: &mut f32, to: f32, most: f32| { let a = ((to - at) * 0.0034 - *v * 0.105).clamp(-0.11, 0.11); *v = (*v + a).clamp(-most, most); at + *v };
        let v = self.vx; self.x = pull(self.x, &mut self.vx, want.0, 3.4); self.y = pull(self.y, &mut self.vy, want.1, 1.4); self.high += (want.2 - self.high) * 0.02;
        // it swings when it sets off or stops
        self.vs += -self.swing * 0.022 - self.vs * 0.06 - (self.vx - v) * 2.6; self.swing = (self.swing + self.vs).clamp(-4.0, 4.0);
        // and turns after what it looks at
        let a = ((to.1 - self.y) * 1.57).atan2(to.0 - self.x) / 0.785_398; let d = (a - self.way + 4.0).rem_euclid(8.0) - 4.0; self.way = (self.way + (d * 0.08).clamp(-0.09, 0.09)).rem_euclid(8.0);
    }
    pub fn forget(&mut self) { self.open = false }
    fn shown(&self, top: f32) -> (f32, f32) { (self.x + self.swing, (self.y - self.high).max(top + 32.0)) }
    /// on the ice: its shadow, and the cube upside down
    pub fn below(&mut self, o: &mut Layers, rink: &Rink, board: &Board, g: &Match, c: [u32; 2], eye: f32, now: i32) {
        let what = &rink.places[0].what; let (w, h, vx, vy) = (o.w, o.h, o.x, o.y);
        let mut on = |x: i32, y: i32, c: u32, k: u32| { let (a, b) = (x - vx, y - vy); if a >= 0 && b >= 0 && a < w && b < h && x >= 0 && x < WIDE && y < TALL && what[(y * WIDE + x) as usize] & 16 != 0 { let d = &mut o.ground[(b * w + a) as usize]; *d = blend(*d, c, k) } };
        // ---- the cube: painted upright, then given back by the ice from the top down
        self.cube.clear(); self.cube.resize((CW * CH) as usize, HOLE); let mut q = Canvas { dots: &mut self.cube, w: CW, h: CH };
        for x in [14, 15, CW - 16, CW - 15] { q.fill(x, 0, 1, 5, 0x545c7a) }
        q.plate(4, 4, CW - 8, 7, [0x262c48, 0x6c7896, 0x10121e]); q.plate(0, 11, CW, 24, [0x1a1e34, 0x6c7896, 0x10121e]); q.plate(8, 35, CW - 16, 7, [0x262c48, 0x6c7896, 0x10121e]);
        for k in 0..18 { let lit = (k + now / 7) % 3 == 0; q.fill(7 + k * 4, 7, 2, 2, if lit { 0xffe890 } else { 0x7c5c20 }) }
        q.fill(3, 14, 22, 18, c[0]); q.fill(CW - 25, 14, 22, 18, c[1]); q.fill(27, 14, CW - 54, 18, 0x080a12);
        let two = |n: u8| [n / 10, n % 10];
        for (s, x) in [(0, 4), (1, CW - 24)] { let n = two(g.score[s]); if n[0] > 0 { board.number(&mut q, n[0], x + 3, 19, 0xffffff, c[s]) } board.number(&mut q, n[1], x + if n[0] > 0 { 11 } else { 7 }, 19, 0xffffff, c[s]) }
        if g.scored.is_some() { q.fill(27, 14, CW - 54, 18, if now / 8 % 2 == 0 { 0xffb030 } else { 0xd8283c }); board.text(&mut q, "GOAL", CW / 2 - 7, 20, 0xffffff) } else { for (k, x) in [(0, 29), (1, 35), (2, 43), (3, 49)] { board.number(&mut q, g.time[k], x, 19, 0xffb030, 0x080a12) } }
        for k in 0..CW / 6 - 4 { let v = crate::art::luck(k * 7 + now / 40, 31); q.fill(11 + k * 6, 37, 4, 2, if v < 0.3 { 0x50e070 } else { 0x2c5cd0 }) }
        // what hangs high moves over the ice as one passes by
        let x0 = 415 - CW / 2 + ((eye - 415.5) * 0.30).round() as i32; let t = now as f32;
        for j in 0..CH { let wave = ((j as f32 * 0.55 + t * 0.045).sin() * 0.9).round() as i32; let y = 236 - j; let from = CH - 1 - j; let k = 15 - (j - 4).max(0) / 7; let _ = from;
            for i in 0..CW { let v = self.cube[(j * CW + i) as usize]; if v == HOLE { continue } let x = x0 + i + wave; if grain(x, y) < k - 5 { on(x, y, v, 96) } else if grain(x, y) < 13 { on(x, y, v, 24) } } }
        // ---- the shadow of the camera
        if self.open { let (x, y) = (self.x.round() as i32, self.y.round() as i32); for j in -3..=3i32 { for i in -10..=10i32 { if i * i * 6 + j * j * 64 < 600 && (x + i + y + j) & 1 == 0 { on(x + i, y + j, 0x3c5888, 110) } } } }
    }
    /// the ropes and the camera itself, over everybody's head
    pub fn above(&self, o: &mut Layers, top: f32, now: i32) {
        if !self.open { return } let s = self.shown(top);
        // the ropes run to the four corners of the hall; they sag a little
        let (sx, sy) = (s.0, s.1);
        for (ax, ay, dx) in [(60.0, -40.0, -9.0), (771.0, -40.0, 9.0), (-120.0, 96.0, -9.0), (951.0, 96.0, 9.0)] {
            let (bx, by) = (sx + dx, sy + 1.0); let n = (ax - bx as f32).abs() as i32; let l = n as f32;
            let mut last = by.round() as i32;
            for i in 0..=n { let t = i as f32 / l; let x = bx + (ax - bx) * t; let y = by + (ay - by) * t + (t * (1.0 - t)) * l * 0.07; let (x, y) = (x.round() as i32, y.round() as i32);
                for q in if last < y { last + 1..=y } else if last > y { y..=last - 1 } else { y..=y } { let (a, b) = (x - o.x, q - o.y); if a >= 0 && b >= 0 && a < o.w && b < o.h { let d = &mut o.front[(b * o.w + a) as usize]; if *d == HOLE { *d = 150 << 24 | 0x15192a } } } last = y } }
        let mut p: Paint = [0; 32]; for (i, c) in [0, 0x10121e, 0xaab4cc, 0x6c7896, 0x3c4460, 0x1a3a78, 0x4c9cf0, 0xffffff, if now / 24 % 2 == 0 { 0xff3038 } else { 0x701820 }, 0xf4c020].iter().enumerate() { p[i] = *c }
        let k = (self.way + 0.5) as usize & 7; let f = |v: (f32, f32)| (v.0 + 0.5, v.1); o.put(&self.heads[k], false, &p, None, f(if (self.was.1 - s.1).abs() < 9.0 { self.was } else { s }), f(s), None);
    }
}
