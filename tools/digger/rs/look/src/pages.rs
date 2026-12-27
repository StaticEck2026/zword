//! Everything outside the caves: title, credits, cavern card, names, scores and the lost city itself.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{chapter, luck, sheets, Sheet};
use crate::figures::Figures;
use crate::hud::{Hud, BONE, GOLD, ICE, RED};
use crate::life::shine;
use crate::view::{Moment, Paper, TALL, WIDE};
use digger_game::Figure;
use alloc::collections::BTreeMap as HashMap;
const MID: i32 = WIDE as i32 / 2;
#[derive(Default)]
pub struct Pages { sheets: Vec<Sheet>, names: HashMap<String, usize>, pub maps: Vec<(i32, i32, Vec<u8>)>, row: Vec<u8>, slip: f32, stars: Vec<(i32, i32, i32)> }
/// darker, all of it
pub fn dim(p: &mut Paper, by: f32) { let k = (by.clamp(0.0, 1.0) * 256.0) as u32; if k >= 256 { return } for d in p.dots.iter_mut() { let c = *d; *d = 0xff000000 | ((c & 0xff00ff) * k >> 8) & 0xff00ff | ((c >> 8 & 0xff) * k) & 0xff00 } }
impl Pages {
    pub fn load() -> Pages {
        Pages { sheets: sheets(52), names: chapter(53).map(|mut r| (0..r.u16()).map(|i| { let n = r.u8(); (String::from_utf8(r.take(n)).unwrap(), i) }).collect()).unwrap_or_default(),
            maps: chapter(54).map(|mut r| (0..9).map(|_| { let (w, h) = (r.u16(), r.u16()); (w as i32, h as i32, r.take(w * h)) }).collect()).unwrap_or_default(), ..Default::default() }
    }
    fn put(&self, p: &mut Paper, n: &str, x: i32, y: i32) { p.put(&self.sheets[self.names[n]], x, y, false) }
    fn row(m: &Moment, y: usize) -> String { m.screen.map[y * 32..y * 32 + 32].iter().map(|&c| if c == 0 { ' ' } else if c == b'\\' { '.' } else if c == b']' { '-' } else { c as char }).collect() }
    /// the name of the game; `y`: top
    fn logo(&self, p: &mut Paper, y: i32) { self.put(p, "logo", 108, y) }
    pub fn credits(&mut self, p: &mut Paper, hud: &Hud) {
        self.logo(p, 78);
        for (y, t, c) in [(48, "MILTON BRADLEY COMPANY PRESENTS", BONE), (238, "THE LEGEND OF THE LOST CITY", GOLD), (292, "(c)1991 RARE LTD.", ICE), (330, "LICENSED TO MILTON BRADLEY COMPANY", BONE), (354, "BY RARE COIN-IT, INC.", BONE)] { hud.middle(p, &t.replace("(c)", "@"), MID, y, c, 1) }
    }
    pub fn title(&mut self, p: &mut Paper, hud: &Hud, figures: &mut Figures, m: &Moment, time: i32) {
        // the glow of the lamp behind him, then the letters, then Digger himself
        shine(p, 320, 70, 210, 0.42 + 0.03 * (time as f32 * 0.07).sin(), 0xffd890);
        self.logo(p, 206);
        self.put(p, "big", 253, 16 );
        shine(p, 313, 45, 34, 0.55 + 0.08 * (time as f32 * 0.31).sin(), 0xfff0b0);
        hud.middle(p, "MILTON BRADLEY PRESENTS", 612, 44, BONE, 1);
        hud.middle(p, "THE LEGEND OF THE LOST CITY", MID, 364, GOLD, 1);
        hud.write(p, "@1991 RARE LTD.", 24, 400, BONE, 1);
        if time / 28 % 3 != 2 { let t = "PRESS START"; hud.write(p, t, WIDE as i32 - 24 - hud.wide(t, 1), 400, RED, 1); }
        for f in m.placed { let (x, y) = ((f.x as f32 - 50.0) * 2.9 + 116.0, (f.y as f32 - 36.0) * 2.7 + 16.0); figures.at(p, f, x as i32, y as i32, 0, time, m.screen) }
    }
    pub fn card(&mut self, p: &mut Paper, hud: &Hud, m: &Moment) {
        dim(p, 0.42);
        hud.middle(p, &format!("CAVERN {}", (m.ram[7] & 7) + 1), MID, 190, GOLD, 2);
    }
    /// a board of wood to write on
    fn board(&self, p: &mut Paper, hud: &Hud, x0: i32, y0: i32, w: i32, h: i32) {
        if let Some(s) = hud.get("plank") {
            let mut y = 0;
            while y < h { for j in 0..s.h.min(h - y) { for x in 0..w { let e = 3 + (luck((y + j) / 2 + 900, 5) * 3.0) as i32; let e2 = 3 + (luck((y + j) / 2 + 300, 9) * 3.0) as i32; if x < e || x >= w - e2 { continue } let c = s.at(if x < 20 { x } else if x >= w - 20 { s.w - (w - x) } else { 20 + (x - 20) % (s.w - 40) }, j); if c != 0 { p.dot(x0 + x, y0 + y + j, if x == e || x == w - e2 - 1 { 0xff180b05 } else { let c = c >> 1 & 0x7f7f7f; 0xff000000 | c + (c >> 2 & 0x3f3f3f) }) } } } y += s.h }
        }
    }
    pub fn scores(&mut self, p: &mut Paper, hud: &Hud, m: &Moment) {
        dim(p, 0.62); self.logo(p, 14); hud.middle(p, "THE LEGEND OF THE LOST CITY", MID, 172, GOLD, 1);
        self.board(p, hud, 196, 204, 376, 204);
        for (i, y) in [14, 17, 20, 23, 26].into_iter().enumerate() {
            let t = Self::row(m, y); let y = 219 + i as i32 * 36; let c = [GOLD, BONE, BONE, BONE, BONE][i];
            let part = |a: usize, b: usize| t.get(a..b).unwrap_or("").trim().to_string();
            hud.write(p, &part(7, 12), 234, y, c, 1); let s = part(12, 20); hud.write(p, &s, 434 - hud.wide(&s, 1), y, c, 1); hud.write(p, &part(20, 26), 482, y, c, 1);
        }
    }
    pub fn name(&mut self, p: &mut Paper, hud: &Hud, figures: &mut Figures, m: &Moment, time: i32) {
        dim(p, 0.62); self.logo(p, 6);
        let t = Self::row(m, 13); hud.middle(p, t.trim(), MID, 166, ICE, 1);
        // the row of letters he walks on: a chain of boards
        let r = &m.ram[0x7d0..0x7f0]; let n = 32;
        if self.row.len() == n && self.row[..] != *r { if self.row[1..] == r[..n - 1] { self.slip += 1.0 } else if self.row[..n - 1] == r[1..] { self.slip -= 1.0 } }
        if self.row[..] != *r { self.row = r.to_vec() }
        self.slip *= 0.80; if self.slip.abs() < 0.04 { self.slip = 0.0 }
        let wide = 24; let at = |i: i32| i * wide + (self.slip * wide as f32) as i32;
        let top = 278;
        // the shaft below him
        for y in top..top + 118 { for x in -15..=15i32 { let e = 15 - (luck(y / 2, if x < 0 { 3 } else { 4 }) * 3.0) as i32; if x.abs() <= e { p.dot(396 + x, y, if x.abs() == e { 0xff5a3a1c } else if x < -e + 4 { 0xff070405 } else { 0xff120a08 }) } } }
        for i in -1..n as i32 + 1 {
            let c = self.row[i.rem_euclid(n as i32) as usize]; let x = at(i);
            if let Some(s) = hud.get(if (r.as_ptr() as usize + i as usize) & 1 == 0 { "tile0" } else { "tile1" }) { p.put(s, x, top, false) }
            let c = match c { b'\\' => '.', b']' => '-', 0 => ' ', c => c as char };
            if c != ' ' && !(i == 16 && self.falls(m)) { let g = c.to_string(); hud.write(p, &g, x + 12 - hud.wide(&g, 1) / 2 - 1, top + 5, GOLD, 1); }
        }
        // the letters that fell, the one that falls, the places still free
        self.board(p, hud, 294, 384, 132, 40);
        for s in m.ram[0x200..0x300].chunks(4).filter(|s| s[2] & 3 == 1 && s[0] > 146 && s[0] < 210) {
            let (x, y) = (396 + (s[3] as i32 - 128) * 5 / 4 * 2, (s[0] as i32 - 199) * 2 + 395); let c = match s[1] { b'\\' => '.', b']' | b'^' => '-', c => c as char };
            let g = c.to_string(); hud.write(p, &g, x - hud.wide(&g, 1) / 2 - 1, y, BONE, 1);
        }
        let t = Self::row(m, 25); let d: Vec<char> = t.chars().filter(|c| c.is_ascii_digit()).collect();
        if d.len() > 1 { self.board(p, hud, 204, 384, 64, 40); hud.put(p, &format!("num{}", d[d.len() - 2]), 214, 391); hud.put(p, &format!("num{}", d[d.len() - 1]), 236, 391) }
        for f in m.placed.iter().filter(|f| f.kind == 0) { figures.at(p, f, 396 - 16, top - 60, 0, time, m.screen) }
    }
    fn falls(&self, m: &Moment) -> bool { m.ram[0x200..0x300].chunks(4).any(|s| s[2] & 3 == 1 && s[0] > 151 && s[0] < 199 && s[3] == 128) }
    pub fn city(&mut self, p: &mut Paper, hud: &Hud, m: &Moment, time: i32) {
        self.put(p, "city", 0, 0);
        // stars that blink, windows that flicker
        for i in 0..40 { let (x, y) = (150 + (luck(i, 1) * 460.0) as i32, 28 + (luck(i, 2) * 120.0) as i32); let s = ((time as f32 * (0.03 + luck(i, 3) * 0.05)) + i as f32).sin(); if s > 0.8 && p.dots[y as usize * WIDE + x as usize] & 0xff > 0x20 && p.dots[y as usize * WIDE + x as usize] >> 16 & 255 < 0x40 { p.dot(x, y, 0xffffffff); if s > 0.95 { for (a, b) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { p.dot(x + a, y + b, 0xff7ca4d0) } } } }
        // bats before the moon
        for i in 0..3 { let t = (time + i * 190) % 900; let (x, y) = (650 - t, 60 + i * 16 + ((t as f32 * 0.05).sin() * 12.0) as i32); if x > 150 && x < 610 { let up = (time + i * 3) / 5 % 2; for (a, b) in [(-4, 0), (-3, 1), (-2, 1), (-1, 0), (0, 0), (0, 1), (1, 0), (2, 1), (3, 1), (4, 0)] { p.dot(x + a, y + if a.abs() > 1 { if up == 1 { -b - 1 } else { b } } else { b }, 0xff05060e) } } }
        shine(p, 384, 214, 90, 0.30 + 0.04 * (time as f32 * 0.13).sin(), 0xffb050);
        for (x, y) in [(552, 218), (607, 196)] { shine(p, x, y, 40, 0.30 + 0.05 * (time as f32 * 0.17 + x as f32).sin(), 0xffb050) }
        self.put(p, "jar", 468, 284); self.put(p, "basin", 0, 0);
        // the water: drops on their way, five streams that fall like an umbrella
        const W: [u32; 5] = [0xff1c78a8, 0xff40b0d8, 0xff98e4f4, 0xffe8fcff, 0xffffffff];
        for y in 0..56 { let w = 2 - y / 34; for x in -w..=w { let c = W[((luck(x * 7 + (y + time * 3) / 3, 3) * 3.0) as usize + 1 + (x == 0) as usize).min(4)]; p.dot(384 + x, 254 - y, c) } }
        for i in 0..220 {
            let a = luck(i, 11) * 6.283; let v = 0.35 + luck(i, 12) * 0.75; let life = 46.0; let t = ((time as f32 * 0.8 + luck(i, 13) * life) % life) as f32;
            let x = 384.0 + a.cos() * v * t * 1.35; let y = 200.0 - 0.9 * t + 0.052 * t * t + a.sin() * v * t * 0.22 - luck(i, 14) * 6.0;
            let c = W[(luck(i, 15) * 4.9) as usize]; p.dot(x as i32, y as i32, c); if t > 14.0 { p.dot(x as i32, y as i32 - 1, W[1]); if t > 26.0 { p.dot(x as i32, y as i32 - 2, W[0]) } }
            if t > 40.0 { let k = (t - 40.0) as i32; p.dot(x as i32 - k, y as i32 + 3, W[3]); p.dot(x as i32 + k, y as i32 + 3, W[2]) }
        }
        // Digger
        if let Some(f) = m.placed.iter().find(|f| f.kind == 5 && f.table < 0xe5dc) {
            let n = match f.table { 0xe4e4 => "end_stand", 0xe59c => "end_sit", _ => "end_jump" };
            let y = if n == "end_sit" { 0 } else { (f.y as i32 - 140) * 3 };
            let g = if n == "end_sit" { 40 } else { 32 }; for i in -g..=g { for j in -4..=4i32 { if (i * i) as f32 / (g * g) as f32 + (j * j) as f32 / 16.0 < 1.0 && (i + j) & 1 == 0 { p.dot(270 + i, 320 + j, 0xff0a0710) } } }
            self.put(p, n, 200, 206 + y);
        }
        // things that glint
        if time % 26 == 0 { let i = time / 26; let s = [(512, 330), (300, 270), (470, 272), (384, 252), (140, 366), (620, 372), (250, 372), (556, 320)][(luck(i, 21) * 7.99) as usize]; self.stars.push((s.0, s.1, 0)) }
        for s in &mut self.stars { let k = 5 - (s.2 / 3 - 5).abs(); for a in 0..=k { let c = if a < 2 { 0xffffffff } else { 0xffffe8a0 }; for (x, y) in [(a, 0), (-a, 0), (0, a), (0, -a)] { p.dot(s.0 + x, s.1 + y, c) } } s.2 += 1 }
        self.stars.retain(|s| s.2 < 30);
        self.put(p, "frame", 0, 0);
        // the board with the words, letter by letter as the game writes them
        self.board(p, hud, 162, 370, 444, 60);
        for (r, y) in [(25, 380), (26, 392), (27, 404)] { for i in 3..31 {
            let v = m.screen.map[r * 32 + i]; let c = match v { 0xb1..=0xca => (b'A' + v - 0xb1) as char, 0xcc => '.', 0xcd => '-', 0xce => '!', 0xcf => '\'', _ => continue };
            let g = c.to_string(); hud.write(p, &g, 177 + (i as i32 - 3) * 15 + 7 - hud.wide(&g, 1) / 2, y, if r == 25 { GOLD } else { ICE }, 1);
        } }
    }
    /// words the game puts in front of a cave: here they hang on chains
    pub fn talk(p: &mut Paper, hud: &Hud, table: u16, count: u8, drop: i32) {
        let (sign, t) = match table { 0xc6ba => ("sign_pause", "PAUSE".to_string()), 0xc6f2 => ("sign_over", "GAME OVER".to_string()), _ => ("sign_go", format!("CONTINUE {}", count.min(9))) };
        let y = 50 - drop & !1;
        hud.put(p, sign, MID, y); hud.middle(p, &t, MID + 2, y + 41, if table == 0xc6f2 { RED } else { GOLD }, 2);
    }
}
