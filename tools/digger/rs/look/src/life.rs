//! What lives and grows in the caves without having a part in the game: plants, icicles, drips, bats, glow-worms, torches; crumbs of what
//! was dug away; light of lamps and fire. The rules know nothing of it.
#[allow(unused_imports)] use crate::prelude::*;
use crate::art::{chapter, luck, sheets, Sheet};
use crate::cave::{Cave, AIR};
use crate::view::{Paper, TALL, WIDE};
use alloc::collections::BTreeMap as HashMap;

const B4: [f32; 16] = [0.031, 0.531, 0.156, 0.656, 0.781, 0.281, 0.906, 0.406, 0.219, 0.719, 0.094, 0.594, 0.969, 0.469, 0.844, 0.344];
pub struct Bit { x: f32, y: f32, vx: f32, vy: f32, left: i32, c: u32, big: bool, heavy: f32 }
struct Bat { x: f32, y: f32, v: f32, a: f32, far: bool }
#[derive(Default)]
pub struct Life { sheets: Vec<Sheet>, tint: Vec<u8>, names: HashMap<String, usize>, pub bits: Vec<Bit>, bats: Vec<Bat>, seed: u32, cave: usize }
/// which things grow in which cave: name, how many kinds, how often
type Kinds = &'static [(&'static str, i32, f32)];
const UP: [Kinds; 9] = [
    &[("up_fern", 3, 0.13), ("up_tuft", 3, 0.16), ("up_shroom_a", 3, 0.07), ("up_stones", 3, 0.08), ("up_shroom_c", 3, 0.03)],
    &[("up_shroom_b", 3, 0.14), ("up_fern", 3, 0.12), ("up_tuft", 3, 0.10), ("up_stones", 3, 0.07)],
    &[("up_tuft", 3, 0.17), ("up_crystal_1", 3, 0.09), ("up_stones", 3, 0.12), ("up_skull", 1, 0.03), ("up_ribs", 1, 0.02)],
    &[("up_fern", 3, 0.15), ("up_shroom_c", 3, 0.10), ("up_tuft", 3, 0.16), ("up_stones", 3, 0.06)],
    &[("up_shroom_b", 3, 0.09), ("up_stones", 3, 0.15), ("up_crystal_0", 3, 0.06), ("up_tuft", 3, 0.05)],
    &[("up_crystal_0", 3, 0.20), ("up_stones", 3, 0.08)],
    &[("up_fern", 3, 0.10), ("up_crystal_2", 3, 0.11), ("up_tuft", 3, 0.14), ("up_shroom_a", 3, 0.09)],
    &[("up_skull", 1, 0.06), ("up_ribs", 1, 0.03), ("up_stones", 3, 0.15), ("up_shroom_c", 3, 0.03)],
    &[("up_crystal_3", 3, 0.16)],
];
const DOWN: [Kinds; 9] = [
    &[("down_vine", 4, 0.22), ("down_root", 4, 0.14), ("down_stone", 4, 0.12)],
    &[("down_vine", 4, 0.20), ("down_stone", 4, 0.20), ("down_root", 4, 0.06)],
    &[("down_stone", 4, 0.30), ("down_root", 4, 0.08)],
    &[("down_root", 4, 0.20), ("down_vine", 4, 0.22), ("down_stone", 4, 0.08)],
    &[("down_stone", 4, 0.36), ("down_vine", 4, 0.05)],
    &[("down_ice", 4, 0.50)],
    &[("down_vine", 4, 0.20), ("down_root", 4, 0.12), ("down_stone", 4, 0.16)],
    &[("down_chain", 2, 0.16), ("down_stone", 4, 0.06), ("down_root", 4, 0.06)],
    &[("down_stone", 4, 0.16)],
];
/// colour of what floats in the air, and its manner: 0 glow-worms, 1 dust, 2 snow
const AIRY: [(u32, u8); 9] = [(0xc8ff70, 0), (0x7cf0ff, 0), (0xffc070, 1), (0xffe070, 0), (0xb0c8d8, 1), (0xf0faff, 2), (0xd8a0ff, 0), (0xe8d0a0, 1), (0xffb0e0, 1)];

/// light on what is already painted: a round shine that fades in steps
pub fn shine(p: &mut Paper, x: i32, y: i32, r: i32, strong: f32, c: u32) {
    let (cr, cg, cb) = ((c >> 16 & 255) as f32 / 255.0, (c >> 8 & 255) as f32 / 255.0, (c & 255) as f32 / 255.0);
    let rr = 1.0 / (r * r) as f32;
    // a table instead of sums for every dot
    let mut t = [[0i32; 3]; 17]; for (i, t) in t.iter_mut().enumerate() { let q = i as f32 / 12.0; *t = [(q * cr * 256.0) as i32, (q * cg * 256.0) as i32, (q * cb * 256.0) as i32] }
    for j in ((y - r).max(0) & !1..(y + r).min(TALL as i32)).step_by(2) { for i in ((x - r).max(0) & !1..(x + r).min(WIDE as i32)).step_by(2) {
        let d = 1.0 - ((i - x) * (i - x) + (j - y) * (j - y)) as f32 * rr; if d <= 0.0 { continue }
        // three rings of light, a pattern of dots between them
        let n = ((d * d * strong * 4.0 + B4[((j >> 1 & 3) << 2 | i >> 1 & 3) as usize] * 0.8) as usize) * 3; if n == 0 { continue }
        let t = &t[n.min(16)]; let o = j as usize * WIDE + i as usize;
        for o in [o, o + 1, o + WIDE, o + WIDE + 1] {
            let v = &mut p.dots[o]; let c = *v;
            let f = |s: u32, k: i32| { let a = (c >> s & 255) as i32; ((a + ((a + 14) * k >> 8)).min(255) as u32) << s };
            *v = c & 0xff000000 | f(16, t[0]) | f(8, t[1]) | f(0, t[2]);
        }
    } }
}
/// the beam of the lamp on Digger's helmet
pub fn beam(p: &mut Paper, x: i32, y: i32, side: i32) {
    for j in ((y - 74).max(0) & !1..(y + 90).min(TALL as i32)).step_by(2) { for k in (0..190).step_by(2) {
        let i = (x & !1) + side * k; if i < 0 || i >= WIDE as i32 - 1 { continue }
        let (u, v) = (k as f32, (j - y) as f32 - k as f32 * 0.10); let wide = 7.0 + u * 0.40;
        let e = 1.0 - (v / wide) * (v / wide); if e <= 0.0 { continue }
        // two steps of light with a pattern of dots at their ends
        let n = (e.min(0.7) * (1.0 - u / 190.0) * 3.2 + B4[((j >> 1 & 3) << 2 | i >> 1 & 3) as usize] * 0.7) as i32 * 2; if n <= 0 { continue }
        let o = j as usize * WIDE + i as usize;
        for o in [o, o + 1, o + WIDE, o + WIDE + 1] {
            let c = &mut p.dots[o]; let q = *c;
            let f = |s: u32, k: i32| { let a = (q >> s & 255) as i32; ((a + ((a + 8) * k * n >> 8)).min(255) as u32) << s };
            *c = q & 0xff000000 | f(16, 34) | f(8, 30) | f(0, 18);
        }
    } }
}
impl Life {
    pub fn load() -> Life {
        let (mut names, mut tint) = (HashMap::new(), vec![]);
        if let Some(mut r) = chapter(49) { for i in 0..r.u16() { let n = r.u8(); names.insert(String::from_utf8(r.take(n)).unwrap(), i); tint.push(r.u8() as u8) } }
        Life { sheets: sheets(48), tint, names, seed: 77, cave: 99, ..Default::default() }
    }
    fn dice(&mut self) -> f32 { self.seed ^= self.seed << 13; self.seed ^= self.seed >> 17; self.seed ^= self.seed << 5; (self.seed >> 8) as f32 / 16_777_216.0 }
    pub fn s(&self, n: &str) -> &Sheet { &self.sheets[self.names[n]] }
    pub fn dress(&mut self, cave: &Cave) {
        let ramps = cave.ramps();
        for (s, g) in self.sheets.iter_mut().zip(&self.tint) { let r = match g { 1 => ramps.0, 3 => ramps.1, 4 => ramps.2, _ => continue }; for i in 1..s.colours.len().min(14) { s.colours[i] = r[(i - 1) * r.len() / 13] } }
        self.cave = cave.number; self.bits.clear(); self.bats.clear();
        let n = [3, 4, 3, 3, 5, 0, 4, 5, 0][cave.number];
        for i in 0..n * 2 { let (x, y, v) = (self.dice() * cave.w as f32 * 64.0, self.dice() * cave.h as f32 * 64.0, self.dice()); self.bats.push(Bat { x, y, v: if v < 0.5 { -1.3 - v } else { 0.8 + v }, a: v * 40.0, far: i % 2 == 1 }) }
    }
    /// crumbs where something was taken away
    pub fn crumbs(&mut self, spots: &[(i32, i32, u32)]) {
        for &(x, y, c) in spots { let (a, b, d) = (self.dice(), self.dice(), self.dice()); self.bits.push(Bit { x: x as f32, y: y as f32, vx: (a - 0.5) * 3.2, vy: -b * 3.4, left: 26 + (d * 30.0) as i32, c, big: d > 0.55, heavy: 0.24 }) }
        let n = self.bits.len(); if n > 500 { self.bits.drain(..n - 500); }
    }
    pub fn sparks(&mut self, x: i32, y: i32, n: i32) {
        for _ in 0..n { let (a, b, d) = (self.dice() * 6.283, self.dice(), self.dice()); self.bits.push(Bit { x: x as f32, y: y as f32, vx: a.cos() * (1.0 + b * 4.5), vy: a.sin() * (1.0 + b * 4.0) - 1.0, left: 18 + (d * 26.0) as i32, c: [0xfffff0c0, 0xffffc040, 0xffff8020, 0xffd04010][(d * 3.99) as usize], big: b > 0.6, heavy: 0.12 }) }
    }
    /// what flies in the halls far behind
    pub fn distance(&mut self, p: &mut Paper, cave: &Cave, vx: i32, vy: i32, time: i32) {
        let (w, h) = (cave.w as f32 * 64.0, cave.h as f32 * 64.0);
        for b in &mut self.bats {
            b.x += b.v * if b.far { 0.6 } else { 1.0 }; b.a += 0.045 + b.v.abs() * 0.01; b.y += (b.a).sin() * 0.7 + (b.a * 0.37).cos() * 0.5;
            if b.x < -40.0 { b.x = w + 40.0 } if b.x > w + 40.0 { b.x = -40.0 } if b.y < 20.0 { b.y = 20.0 } if b.y > h - 20.0 { b.y = h - 20.0 }
        }
        for (i, b) in self.bats.iter().enumerate().filter(|b| b.1.far) {
            let (x, y) = ((b.x - vx as f32 * 0.45).rem_euclid(WIDE as f32 + 80.0) - 40.0, (b.y - vy as f32 * 0.45).rem_euclid(TALL as f32 + 40.0) - 20.0);
            p.put(self.s(&format!("bat_b{}", (time / 4 + i as i32 * 2) % 6)), x as i32, y as i32, b.v < 0.0);
        }
    }
    /// bats before the far wall, and what grows; all this lies behind the figures
    pub fn show(&mut self, p: &mut Paper, cave: &Cave, vx: i32, vy: i32, time: i32, digger: (i32, i32)) {
        for (i, b) in self.bats.iter().enumerate().filter(|b| !b.1.far) { p.lay(self.s(&format!("bat_a{}", (time / 4 + i as i32) % 6)), b.x as i32 - vx, b.y as i32 - vy, b.v < 0.0, true) }
        let k = self.cave; let t = time as f32;
        let mut glow = vec![];
        for cy in (vy >> 5) - 3..=(vy + TALL as i32 >> 5) + 1 { for cx in (vx >> 5) - 1..=(vx + WIDE as i32 >> 5) + 1 {
            let (gx, gy) = (cx * 16, cy * 16); // dots of the game
            if gy < 16 || gy >= cave.h * 32 - 16 { continue }
            let l = luck(cx, cy * 7 + 3); let x = gx + 4 + (luck(cx, cy + 900) * 8.0) as i32;
            // ground here?
            let air = |a: i32, b: i32| cave.stuff(a, b) == AIR;
            if air(x, gy + 15) && !air(x, gy + 16) && !air(x - 6, gy + 16) && !air(x + 6, gy + 16) && air(x - 5, gy + 11) && air(x + 5, gy + 11) && cave.empty(cx, cy) {
                let (mut a, mut done) = (l, false);
                for &(n, kinds, often) in UP[k] { if a < often { 
                    let s = self.s(&format!("{n}{}", (luck(cx, cy + 50) * kinds as f32) as i32));
                    let soft = n.ends_with("fern") || n.ends_with("tuft");
                    let away = if soft { let (dx, dy) = (x - digger.0, gy + 16 - digger.1); if dx.abs() < 14 && dy.abs() < 12 { (14 - dx.abs()) as f32 * dx.signum() as f32 * 0.45 } else { 0.0 } } else { 0.0 };
                    let sway = if soft { ((t * 0.045 + x as f32 * 0.05).sin() + (t * 0.021 + x as f32 * 0.11).sin()) * 1.3 + away } else { 0.0 };
                    p.bend(s, x * 2 - vx, (gy + 16) * 2 - vy, luck(cx, cy + 60) < 0.5, sway, false);
                    if n == "up_shroom_b" { glow.push((x * 2 - vx, (gy + 16) * 2 - vy - 14, 46, 0.55 + 0.2 * (t * 0.03 + x as f32).sin(), 0x60d8ff)) }
                    if n.starts_with("up_crystal") && (time / 7 + x * 3) % 50 < 5 { let q = (time / 7 + x * 3) / 50; let (u, v) = ((luck(q, x) * 24.0) as i32 - 12, (luck(q, x + 1) * 22.0) as i32); let r = 2 - ((time / 7 + x * 3) % 50 - 2).abs(); let (u, v) = (x * 2 - vx + u, (gy + 16) * 2 - vy - 5 - v); for d in -r..=r { p.dot(u + d, v, !0); p.dot(u, v + d, !0) } }
                    done = true; break } a -= often }
                if !done && a > 0.0 && l > 0.955 && air(x - 14, gy + 15) && air(x + 14, gy + 15) && !air(x - 14, gy + 16) && !air(x + 14, gy + 16) {
                    // a beetle on its way to and fro
                    let q = (time / 3 + x * 5).rem_euclid(120); let (d, back) = if q < 60 { (q, false) } else { (119 - q, true) }; let stop = (time / 200 + x) % 3 == 0;
                    let d = if stop { 30 } else { d };
                    p.put(self.s(&format!("beetle{}", if stop { 0 } else { time / 4 & 3 })), (x - 12) * 2 + d * 48 / 60 - vx, (gy + 16) * 2 - vy - 2, !back);
                }
            }
            // a ceiling?
            if !air(x, gy - 1) && !air(x - 6, gy - 1) && !air(x + 6, gy - 1) && air(x, gy) && air(x - 6, gy) && air(x + 6, gy) && air(x, gy + 22) && cave.empty(cx, cy) && cave.empty(cx, cy - 1) {
                let mut a = luck(cx, cy * 5 + 1); let mut tip = 0;
                for &(n, kinds, often) in DOWN[k] { if a < often {
                    let s = self.s(&format!("{n}{}", (luck(cx, cy + 51) * kinds as f32) as i32));
                    let soft = matches!(n, "down_vine" | "down_chain");
                    let sway = if soft { ((t * 0.032 + x as f32 * 0.04).sin() + (t * 0.017 + x as f32 * 0.09).sin()) * if n == "down_vine" { 1.9 } else { 1.2 } } else { 0.0 };
                    p.bend(s, x * 2 - vx, gy * 2 - vy, luck(cx, cy + 61) < 0.5, sway, true);
                    tip = s.h + s.oy; break } a -= often }
                // drops fall from some of them
                if tip > 0 && k != 7 && k != 8 && luck(cx, cy + 70) < 0.34 {
                    let every = 160 + (luck(cx, cy + 71) * 260.0) as i32; let q = (time + (luck(cx, cy + 72) * 400.0) as i32) % every;
                    let mut deep = 0; while deep < 190 && air(x, gy + tip / 2 + deep) { deep += 1 }
                    let (sx, sy) = (x * 2 - vx, gy * 2 - vy + tip - 2);
                    if deep < 190 && deep > 4 {
                        if q < 50 { p.lay(self.s(if q < 25 { "drop0" } else { "drop1" }), sx, sy + (q > 40) as i32, false, true) } else {
                            let f = (q - 50) as f32; let y = f * f * 0.11; let land = (deep as f32 * 2.0 / 0.11).sqrt();
                            if y < deep as f32 * 2.0 { p.lay(self.s("drop2"), sx, sy + y as i32, false, true) } else if f - land < 16.0 { p.lay(self.s(&format!("splash{}", ((f - land) / 4.0) as i32)), sx, sy + deep * 2, false, true) }
                        }
                    }
                } else if tip == 0 && luck(cx, cy + 80) < 0.05 && air(x, gy + 44) {
                    let d = 26 + ((t * 0.013 + x as f32).sin() * 22.0) as i32; let sx = x * 2 - vx + ((t * 0.03).sin() * 1.4) as i32;
                    for q in 0..d { p.dot(x * 2 - vx + ((t * 0.03).sin() * 1.4 * q as f32 / d as f32) as i32, gy * 2 - vy + q, 0xfe9a9aa6) }
                    p.put(self.s(&format!("spider{}", time / 9 & 1)), sx, gy * 2 - vy + d + 2, false);
                }
                if k == 7 && tip == 0 && luck(cx, cy + 81) < 0.10 { let left = !air(x - 16, gy + 4); if left || !air(x + 16, gy + 4) { let s = self.s("web0"); let e = if left { (gx - 0) * 2 } else { (gx + 16) * 2 }; p.lay(s, e - vx, gy * 2 - vy, !left, true) } }
            }
            // torches on the walls of the castle
            if k == 7 && cx % 7 == 3 && luck(cx, cy + 90) < 0.75 && (-1..2).all(|a| (-1..2).all(|b| air(x + a * 12, gy + b * 14) && cave.empty(cx + a, cy + b))) && air(x, gy + 32) && !air(x, gy + 48) {
                let (sx, sy) = (x * 2 - vx, gy * 2 - vy); p.put(self.s("torch"), sx, sy + 6, false); p.put(self.s(&format!("flame{}", (time / 4 + x) & 7)), sx, sy + 3, false);
                glow.push((sx, sy - 4, 110, 0.80 + 0.12 * (t * 0.31 + x as f32).sin() + 0.08 * (t * 0.77).sin(), 0xffa040));
            }
        } }
        for (x, y, r, s, c) in glow { shine(p, x, y, r, s, c) }
        // what floats in the air
        let (c, how) = AIRY[k];
        for i in 0..if how == 2 { 90 } else { 26 } {
            let (a, b) = (luck(i, 1) * 6.28, luck(i, 2)); let deep = if i % 3 == 0 { 0.7 } else { 1.0 };
            let (dx, dy) = match how { 2 => (t * (0.10 + b * 0.25) + (t * 0.02 + a).sin() * 9.0, t * (0.45 + b * 0.5)), 1 => (t * (b - 0.5) * 0.35 + (t * 0.008 + a).sin() * 14.0, (t * 0.006 + a * 2.0).sin() * 18.0 - t * 0.06), _ => ((t * 0.011 + a).sin() * 26.0 + (t * 0.027 + a).cos() * 9.0, (t * 0.014 + a * 1.7).sin() * 20.0) };
            let x = (luck(i, 3) * 830.0 + dx - vx as f32 * deep).rem_euclid(830.0) as i32 - 30; let y = (luck(i, 4) * 470.0 + dy - vy as f32 * deep).rem_euclid(470.0) as i32 - 20;
            let q = match how { 0 => ((t * 0.05 + a * 3.0).sin() * 1.6).clamp(0.0, 1.0), 1 => 0.30 + b * 0.35, _ => 0.55 + b * 0.45 };
            if q < 0.1 { continue }
            let mut d = |x: i32, y: i32, q: f32| if x >= 0 && y >= 0 && x < WIDE as i32 && y < TALL as i32 { let v = &mut p.dots[y as usize * WIDE + x as usize]; if *v >> 24 != 0xff { let o = *v; let m = |s: u32| ((o >> s & 255) as f32 * (1.0 - q) + (c >> s & 255) as f32 * q) as u32; *v = 0xfe000000 | m(16) << 16 | m(8) << 8 | m(0) } };
            d(x, y, q);
            if how == 0 { d(x + 1, y, q); d(x, y + 1, q); d(x + 1, y + 1, q); for (u, v) in [(-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)] { d(x + u, y + v, q * 0.35) } }
            if how == 2 && i % 2 == 0 { d(x + 1, y, q); d(x, y + 1, q * 0.8); d(x + 1, y + 1, q * 0.8) }
        }
    }
    pub fn fly(&mut self, p: &mut Paper, cave: &Cave, vx: i32, vy: i32) {
        self.bits.retain_mut(|b| {
            b.left -= 1; b.vy += b.heavy; b.x += b.vx; b.y += b.vy;
            let solid = |x: f32, y: f32| cave.stuff(x as i32 >> 1, y as i32 >> 1) != AIR;
            if b.vy > 0.0 && solid(b.x, b.y) { b.y -= b.vy; b.vy *= -0.35; b.vx *= 0.6; if b.vy.abs() < 0.5 { b.vy = 0.0; b.heavy = 0.0; b.vx = 0.0 } }
            if b.left <= 0 { return false }
            let (x, y) = (b.x as i32 - vx, b.y as i32 - vy);
            let small = b.left < 8 || !b.big;
            p.dot(x, y, b.c); if !small { p.dot(x + 1, y, b.c); p.dot(x, y + 1, b.c); p.dot(x + 1, y + 1, (b.c >> 1 & 0x7f7f7f) | 0xff000000) }
            true
        });
    }
}
