//! The panel: energy, lives, tools, score, depth, and the time the way out stays open. Also all writing.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{chapter, sheets, Sheet};
use crate::view::{Moment, Paper, WIDE};
use alloc::collections::BTreeMap as HashMap;
#[derive(Default)]
pub struct Hud { sheets: Vec<Sheet>, names: HashMap<String, usize>, score: [f32; 6], slide: i32, energy: i32, hurt: i32, time: i32, pick: i32, picked: u8, had: [u8; 4], new: [i32; 4] }
/// colours of the letters
pub const GOLD: u8 = 0; pub const BONE: u8 = 1; pub const ICE: u8 = 2; pub const RED: u8 = 3;
/// left edge of the first pouch, and the width of one
pub const POUCH: (i32, i32) = (286, 50);
impl Hud {
    pub fn load() -> Hud { Hud { sheets: sheets(50), names: chapter(51).map(|mut r| (0..r.u16()).map(|i| { let n = r.u8(); (String::from_utf8(r.take(n)).unwrap(), i) }).collect()).unwrap_or_default(), ..Default::default() } }
    pub fn get(&self, n: &str) -> Option<&Sheet> { self.names.get(n).map(|&i| &self.sheets[i]) }
    pub fn put(&self, p: &mut Paper, n: &str, x: i32, y: i32) { if let Some(s) = self.get(n) { p.put(s, x, y, false) } }
    /// size 1 or 2; gives the place after the last letter
    pub fn write(&self, p: &mut Paper, t: &str, x: i32, y: i32, colour: u8, size: i32) -> i32 {
        let (mut x, y) = (x & !1, y & !1);
        for c in t.chars() { if c == ' ' { x += 6 * size; continue } if let Some(s) = self.get(&if size == 2 { format!("g{c}") } else { format!("f{colour}{c}") }) { p.put(s, x, y, false); x += s.w - 2 } }
        x
    }
    pub fn wide(&self, t: &str, size: i32) -> i32 { t.chars().map(|c| if c == ' ' { 6 * size } else { self.get(&if size == 2 { format!("g{c}") } else { format!("f0{c}") }).map_or(0, |s| s.w - 2) }).sum() }
    pub fn middle(&self, p: &mut Paper, t: &str, x: i32, y: i32, colour: u8, size: i32) { self.write(p, t, x - self.wide(t, size) / 2, y, colour, size); }
    pub fn show(&mut self, p: &mut Paper, m: &Moment) {
        let r = m.ram; self.time += 1;
        // energy: two rows of eighteen
        let e = r[0x0a] as i32; if e < self.energy { self.hurt = 24 } self.energy = e; self.hurt = (self.hurt - 1).max(0);
        let shake = if self.hurt > 12 { (self.hurt & 2) * 2 - 2 } else { 0 };
        let (x, y) = (4 + shake, 0);
        self.put(p, "left", x, y); self.put(p, "life", x + 14, y + 12);
        self.write(p, &format!("x{}", r[0x1b].min(99)), x + 52, y + 22, GOLD, 1);
        for i in 0..18 { let c = if i < e - 18 { "cell2" } else if i < e { if e < 5 && self.time / 12 & 1 == 0 { "cell0" } else { "cell1" } } else { "cell0" }; self.put(p, c, x + 96 + i * 6, y + 30) }
        // tools
        let bonus = r[7] & 0x80 != 0;
        if !bonus {
            self.put(p, "belt", 270, 0);
            let which = r[0x181].min(3); if which != self.picked { self.picked = which; self.pick = 10 } self.pick = (self.pick - 1).max(0);
            for (i, n) in ["i_shovel", "i_ladder", "i_dynamite", "i_gem"].iter().enumerate() {
                let has = r[0x17d + i]; if has > self.had[i] && has < 0xf0 { self.new[i] = 20 } self.had[i] = has; self.new[i] = (self.new[i] - 1).max(0);
                let x = POUCH.0 + i as i32 * POUCH.1; let on = which as usize == i; let up = if on { self.pick / 3 } else { 0 } + self.new[i] / 5;
                self.put(p, if on { "pouch1" } else { "pouch0" }, x, -up & !1);
                if i == 0 || has != 0 {
                    self.put(p, n, x + 22, 22 - up * 2 & !1);
                    let t = if has & 0x80 != 0 { "99+".to_string() } else { has.to_string() };
                    if i == 0 { continue }
                    let w = self.wide(&t, 1); self.write(p, &t, x + 43 - w, 34 - up, GOLD, 1);
                }
            }
        } else { self.put(p, "belt", 270, 0); self.middle(p, "BONUS CAVE", 384, 20, ICE, 1) }
        // score: the drums turn to their places
        let x = WIDE as i32 - 240; self.put(p, "right", x, 0);
        for i in 0..6 {
            let to = if i == 5 { 0 } else { r[0x140 + i].wrapping_sub(0x30) % 10 } as f32; let v = &mut self.score[i]; let mut d = to - *v; if d < -0.01 { d += 10.0 }
            *v = if d < 0.13 { to } else { *v + (d * 0.22).max(0.12) } % 10.0;
            let (n, f) = (v.floor() as i32 % 10, v.fract()); let (dx, dy) = (x + 88 + i as i32 * 22, 18);
            if f < 0.01 { self.put(p, &format!("num{n}"), dx, dy) } else { let s = (f * 24.0) as i32; for (n, a, b, y) in [(n, s, 24, dy), ((n + 1) % 10, 0, s, dy + 24 - s)] { if let Some(q) = self.get(&format!("num{n}")) { for j in a..b { for i in 0..q.w { let c = q.at(i, j); if c != 0 { p.dot(dx + i, y + j - a, c) } } } } } }
        }
        self.write(p, &format!("{}{}{}", r[0x183].wrapping_sub(0x30) % 10, r[0x184].wrapping_sub(0x30) % 10, r[0x185].wrapping_sub(0x30) % 10), x + 178, 64, GOLD, 1);
        // the sign with the time
        let t = r[0x186]; let on = t & 0xc0 != 0;
        self.slide = (self.slide + if on { 4 } else { -4 }).clamp(0, 70);
        if self.slide > 0 {
            let (x, y) = (338, self.slide - 18 - if self.slide > 60 { (self.slide - 60) / 3 } else { 0 });
            self.put(p, "sign", x, y); self.put(p, "exit", x + 8, y + 27);
            let (a, b) = (t & 15, r[0x187] & 15); let red = t & 0x80 != 0 && a == 0 && self.time / 8 & 1 == 0;
            if !red { self.put(p, &format!("num{a}"), x + 44, y + 30); self.put(p, &format!("num{b}"), x + 64, y + 30) }
        }
    }
}
