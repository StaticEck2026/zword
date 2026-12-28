//! What happens at the boards and round the puck: glass that trembles and breaks, somebody who goes over the boards,
//! a puck that flies into the stands, its shadow on the ice, the nine places of the goal.
#[allow(unused_imports)] use crate::prelude::*;
use crate::layers::{HOLE, Layers};
use crate::men::Sheet;
use crate::rink::{Shake, TALL, WIDE};
use crate::view::{Grain, View, Moment};
use crate::Figure;

#[derive(Clone, Copy, Default)]
pub struct Thrown { pub who: usize, pub t: i32, pub x: f32, pub y: f32, pane: [f32; 4], near: bool }
#[derive(Clone, Copy, Default)]
pub struct Gone { pub t: i32, x: f32, y: f32, z: f32, vx: f32, vy: f32, vz: f32 }
#[derive(Default)]
pub struct Trouble { seen: u32, pub thrown: Option<Thrown>, pub gone: Option<Gone>, /** the picture jumps */ pub jolt: f32, why: u8, /** how somebody stands, taken from play */ pub stand: Option<crate::doll::Pose>, /** the smooth game is on: the old arrow at the goal is not needed */ pub fine: bool }
pub const BACK: i32 = 156;
fn drawn(rows: &str) -> Sheet { let v: Vec<&str> = rows.split(' ').collect(); let (w, h) = (v[0].len() as i32, v.len() as i32); Sheet { w, h, ox: -w / 2, oy: 1 - h, foot: h, dots: rows.bytes().filter(|c| *c != b' ').map(|c| match c { b'k' => 1, b'g' => 15, b'd' => 14, _ => 0 }).collect() } }
/// flat on the ice; tumbling through the air
pub fn puck(air: f32, now: i32) -> Sheet {
    if air < 3.0 { return drawn(".kkkkk. kgggggk kdddddk .kkkkk.") }
    match now / 3 % 4 { 0 => drawn(".kkkkk. kgggggk kdddddk .kkkkk."), 1 => drawn("kkk.... kggkk.. kdkggkk .kkddgk ...kkkk"), 2 => drawn("..kkk.. .kgggk. .kgggk. .kdddk. ..kkk.."), _ => drawn("....kkk ..kkggk kkggkdk kgddkk. kkkk...") }
}
fn tipped(s: &Sheet) -> Sheet { let mut t = s.clone(); let n = s.w; for j in 0..s.h { for i in 0..n { t.dots[(j * n + i) as usize] = s.dots[((s.h - 1 - j) * n + i) as usize] } } t.oy = -s.h; t.foot = s.h; t }
impl View {
    /// new things the game has told about
    pub fn trouble(&mut self, m: &Moment) {
        let n = m.screen.count; if n < self.trouble.seen { self.trouble.seen = n } if n - self.trouble.seen > 8 { self.trouble.seen = n - 8 }
        for s in &mut self.rink.shakes { s.t += 1 } self.rink.shakes.retain(|s| s.t < 44); for s in &mut self.rink.stir { s.2 -= 1 } self.rink.stir.retain(|s| s.2 > 0);
        self.trouble.jolt *= 0.82;
        // mended before the next face-off
        let phase = m.ram[0x30]; if matches!(phase, 0..=2 | 5 | 6) { self.rink.broken.clear(); self.trouble.gone = None; if phase < 3 { self.trouble.thrown = None; self.rink.room = None } }
        if let Some(t) = &mut self.trouble.thrown { t.t += 1; if t.t > BACK { self.trouble.thrown = None; self.rink.room = None } }
        while self.trouble.seen < n {
            let e = m.screen.events[self.trouble.seen as usize % 8]; self.trouble.seen += 1;
            if e.kind == 7 { self.trouble.jolt += (e.force * 0.35).min(1.2); for _ in 0..10 { self.chip(e.x, e.y, 10.0 + 6.0, 0.8, 14, e.vx * 0.3, e.vy * 0.2) } continue }
            if e.kind == 5 { for _ in 0..8 { self.chip(e.x, e.y, e.z, 1.0, 12, -e.vx * 0.1, 0.0) } continue }
            let k = self.rink.next_pane(e.x, e.y); let (id, p) = self.rink.panes[k]; let near = id >= 100;
            let glass = e.kind != 2 || e.z > 15.0; let hard = if e.kind == 1 { e.force - 0.5 } else { e.force * if glass { 0.8 } else { 0.0 } };
            // where the glass is above this spot
            let at = if near { (e.x, p[1] - 12.0) } else { (e.x + (p[0] - e.x) * 0.5, p[1] - 22.0) };
            if hard > if e.kind == 1 { 1.7 } else { 1.0 } && (at.0 < 350.0 || at.0 > 482.0 || near) { self.rink.shakes.push(Shake { x: at.0, y: at.1, t: 0, force: hard.min(4.5), near }) }
            if e.kind == 1 && e.force > 1.8 { self.trouble.jolt += ((e.force - 1.6) * 0.7).min(2.0); self.rink.stir.push((e.x, e.y - 24.0, 50, 26.0 + e.force * 7.0)); for _ in 0..(e.force * 3.5) as i32 { self.chip(e.x, e.y, 14.0, 0.7, 18, 0.0, 0.0) } }
            if matches!(e.kind, 3 | 4) {
                self.trouble.why = e.kind; self.trouble.jolt += 2.4; if !self.rink.broken.contains(&id) { self.rink.broken.push(id) }
                let wide = if near { 30.0 } else { 15.0 }; let l = (p[2] * p[2] + p[3] * p[3]).sqrt().max(1.0); let (ox, oy) = (p[2] / l, p[3] / l);
                for i in 0..70 { let (a, b, c) = (self.luck(), self.luck(), self.luck()); let s = (a - 0.5) * 2.0 * wide; let out = if i % 3 == 0 { 0.9 } else { -0.7 } * (0.3 + c);
                    let (vx, vy) = (ox * out * 1.4 + (a - 0.5) * 0.8, oy * out * 0.8 + (b - 0.5) * 0.4);
                    self.grains.push(Grain { x: p[0] - oy * s, y: p[1] + ox * s * 0.6 - 1.0, z: 15.0 + b * 20.0, vx, vy, vz: 0.3 + c * 0.9, c: [28, 30, 29, 30][i % 4], left: 70 + (b * 170.0) as u8, air: false, glass: true }) }
                self.rink.stir.push((p[0], p[1] - 24.0, 220, 74.0));
            }
            if e.kind == 6 { self.trouble.why = 4; self.rink.stir.push((e.x, e.y - 50.0, 120, 50.0)) }
            if e.kind == 3 { self.trouble.thrown = Some(Thrown { who: e.who as usize, t: 0, x: e.x, y: e.y, pane: p, near }) }
            if matches!(e.kind, 4 | 6) { let l = (e.vx * e.vx + e.vy * e.vy).sqrt().max(1.0); self.trouble.gone = Some(Gone { t: 0, x: e.x, y: e.y, z: e.z, vx: e.vx / l * 2.6, vy: e.vy / l * 1.7, vz: 0.5 }) }
        }
    }
    fn chip(&mut self, x: f32, y: f32, z: f32, v: f32, long: u8, vx: f32, vy: f32) {
        let (a, b, c) = (self.luck(), self.luck(), self.luck());
        self.grains.push(Grain { x: x + (a - 0.5) * 8.0, y: y + (b - 0.5) * 3.0, z: z * (0.4 + 0.8 * c), vx: vx + (a - 0.5) * 2.0 * v, vy: vy + (b - 0.5) * v, vz: 0.3 + c * v, c: [28, 29, 30][(c * 2.99) as usize], left: long + (b * 10.0) as u8, air: false, glass: false })
    }
    /// Is he over the boards? Then where he is and how he looks; true if the boards hide a part of him.
    pub fn flying(&mut self, all: &mut [(Figure, f32, f32)], sheets: &mut Vec<(usize, Sheet)>) -> Option<(usize, bool)> {
        let t = self.trouble.thrown?; let k = t.who + 1; let q = all.iter_mut().find(|q| q.0.slot as usize == k)?;
        let lies = match sheets.iter().position(|d| d.0 == k) { Some(i) => sheets.swap_remove(i).1, None => self.men.sheet(q.0.id as usize)?.clone() };
        let way = if t.near { 1.57 } else { t.pane[3].atan2(t.pane[2]) } as f64; let kick = if (22..84).contains(&t.t) && t.t / 6 % 3 == 0 { 0.7 } else { 0.0 };
        let s = match &self.trouble.stand { Some(p) => self.dolls.draw(p, if t.t > 104 { way + 3.14 } else { way + kick }, &[]), None => lies.clone() };
        // head down behind the first row: only what sticks out
        let sunk = |s: &Sheet| { let mut s = tipped(s); let n = if t.near { 0 } else if t.pane[2].abs() < t.pane[3].abs() * 0.3 { s.h / 5 } else { s.h * 2 / 5 }; s.h -= n; s.dots.truncate((s.w * s.h) as usize); s.oy = -s.h; s.foot = s.h; s };
        let foot = if t.near { (t.x, t.pane[1] + 27.0) } else { (t.pane[0] + t.pane[2] * 1.1, t.pane[1] - 9.0) };
        let arc = |a: (f32, f32), b: (f32, f32), u: f32, high: f32| (a.0 + (b.0 - a.0) * u, a.1 + (b.1 - a.1) * u - high * (u * core::f32::consts::PI).sin());
        let (p, s, hidden) = if t.t < 22 { let u = t.t as f32 / 22.0; (arc((t.x, t.y), foot, u, 24.0), if u > 0.8 { sunk(&s) } else if u > 0.45 { tipped(&s) } else { lies }, u > 0.6) }
            else if t.t < 104 { let kick = if t.t < 80 && t.t / 5 % 3 == 0 { -1.0 } else { 0.0 }; ((foot.0, foot.1 + kick), sunk(&s), true) }
            else if t.t < 132 { let u = (t.t - 104) as f32 / 28.0; ((foot.0, foot.1 + if t.near { 6.0 * (1.0 - u) } else { 16.0 * (1.0 - u) - 6.0 * u }), s, true) }
            else { let u = (t.t - 132) as f32 / 24.0; (arc((foot.0, foot.1 - if t.near { 0.0 } else { 6.0 }), (q.1, q.2), u, 9.0), s, u < 0.3) };
        self.rink.room = if t.t > 12 && t.t < 140 { Some((foot.0, foot.1 - 11.0)) } else { None };
        q.1 = p.0; q.2 = p.1; sheets.push((k, s)); Some((k, hidden && !t.near))
    }
    /// the shadow of the puck, and the streak of a hard shot
    pub fn below(&self, o: &mut Layers, p: (f32, f32), was: (f32, f32), air: f32) {
        let what = &self.rink.places[0].what; let mut dark = |x: i32, y: i32, f: u32| { let (a, b) = (x - o.x, y - o.y); if a < 0 || b < 0 || a >= o.w || b >= o.h || what[(y * WIDE + x) as usize] & 16 == 0 { return } let c = &mut o.ground[(b * o.w + a) as usize]; let g = |s: u32| ((*c >> s & 255) * f >> 8) << s; *c = g(16) | g(8) | g(0) };
        let v = (p.0 - was.0, p.1 - was.1); let n = (v.0 * v.0 + v.1 * v.1).sqrt();
        if n > 3.0 && n < 14.0 { let long = (n * 3.0) as i32; for k in 3..long { let (x, y) = (p.0 - v.0 / n * k as f32, p.1 - v.1 / n * k as f32); let (x, y) = (x.round() as i32, y.round() as i32); if (x + y) & 1 == 0 || k < long / 2 { dark(x, y - 1, 205 + (k * 40 / long) as u32) } } }
        if air > 1.5 { let r: i32 = if air > 12.0 { 2 } else { 3 }; for i in -r..=r { for j in -1..=1i32 { if i.abs() == r && j != 0 { continue } dark(p.0.round() as i32 + i, p.1.round() as i32 + j - 1, if air > 14.0 { 185 } else { 150 }) } } }
    }
    /// after the figures: the puck that left the rink, and where the one with the puck is aiming
    pub fn above(&mut self, m: &Moment, o: &mut Layers) {
        let (vx, vy) = (o.x, o.y); let (w, h) = (o.w, o.h);
        let mut dot = |x: i32, y: i32, c: u32| { let (a, b) = (x - vx, y - vy); if a >= 0 && b >= 0 && a < w && b < h && x < WIDE && y < TALL { let d = &mut o.front[(b * w + a) as usize]; if *d == HOLE || c != 0xffffff { *d = c } } };
        if let Some(g) = &mut self.trouble.gone { g.t += 1; if g.t < 34 { g.x += g.vx; g.y += g.vy; g.z += g.vz; g.vz -= 0.05; let (x, y) = (g.x.round() as i32, (g.y - g.z).round() as i32);
            for (j, r) in ["..kkk..", ".kgggk.", ".kkkkk.", "..kkk.."].iter().enumerate() { for (i, c) in r.bytes().enumerate() { if c != b'.' && i > 1 - (g.t < 12) as usize && i < 5 + (g.t < 12) as usize { dot(x - 3 + i as i32, y - 2 + j as i32, if c == b'g' { 0x505a70 } else { 0x10121e }) } } } } }
        let [s, c, r] = m.screen.aim; if s < 0 { return }
        for i in 0..3 { for j in 0..3 {
            let y = [137.5f32, 147.0, 156.5][i]; let l = 96.0 - 0.36 * (y - 135.0); let x = if s == 1 { 831.0 - l } else { l }; let (x, y) = (x.round() as i32, (y - [2.5, 9.5, 16.5][j]).round() as i32);
            if (i as i8, j as i8) == (c, r) { let p = self.now / 10 & 1; for (a, b) in [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)] { dot(x + a * 2, y + b * 2, 0x10121e); dot(x + a, y + b, 0x10121e) } for (a, b) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] { dot(x + a, y + b, if p == 0 { 0xffe050 } else { 0xfff8c0 }) } }
            else { for (a, b) in [(0, 0), (1, 0), (0, 1), (1, 1)] { dot(x + a, y + b, 0x2a2e4c) } }
        } }
    }
    pub fn call(&self) -> &'static str { match self.trouble.why { 3 => "THROUGH THE GLASS!", _ => "PUCK OUT!" } }
    pub fn odd(&self) -> bool { self.trouble.why != 0 }
    pub fn calm(&mut self) { self.trouble.why = 0 }
}
