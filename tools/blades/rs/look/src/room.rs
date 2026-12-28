//! The menus happen in the dressing room: what to play and against whom is written on the coach's board, the teams hang in their lockers.
//! The game's own menus run underneath; here one only looks at where its cursor stands.
use crate::prelude::*;
use crate::{art::{chapter, luck}, board::{Board, Canvas, TEAMS}, men::{Men, Paint, Sheet, TV}, view::{put, Moment}};
/// the two colours of every team, as the game puts them on
pub const SHIRTS: [(u8, u8); 8] = [(0x16, 0x12), (0, 0x16), (0x12, 0x28), (0x16, 0x27), (0x21, 0x1c), (0x28, 0x1a), (0x09, 0x17), (0x14, 0x37)];
const BOARD: i32 = 230; const LOCKERS: i32 = 660; const WIDE: i32 = 39; const INK: u32 = 0x2450c8; const RED: u32 = 0xd02c38;
pub struct Room { w: i32, h: i32, colours: Vec<u32>, dots: Vec<u8>, things: Vec<Sheet>, at: f32, open: bool, swing: [(f32, f32); 8], last: (u8, u8), since: i32, drops: [f32; 2] }
fn blend(a: u32, b: u32, k: u32) -> u32 { let f = |s: u32| ((a >> s & 255) * (256 - k) + (b >> s & 255) * k) >> 8 << s; f(16) | f(8) | f(0) }
/// letters twice as big; `ink`: written by hand, a little uneven
pub fn big(o: &mut Canvas, b: &Board, s: &str, mut x: i32, y: i32, c: u32, ink: bool) {
    for q in s.bytes() {
        let Some(l) = b.letter(q) else { x += 6; continue };
        for j in 0..10 { for i in 0..l.1 * 2 { if l.2[(j / 2 * l.1 + i / 2) as usize] != 0 { let k = if ink && (x + i) * 7 % 11 + (y + j) * 3 % 7 < 2 { blend(c, 0xffffff, 90) } else { c }; o.dot(x + i, y + j, k) } } }
        x += l.1 * 2 + 2;
    }
}
/// a strip of the cloth tape they wind round their sticks, torn off by hand
pub fn tape(o: &mut Canvas, x: i32, y: i32, w: i32, h: i32, seed: i32, dim: bool) {
    let (a, b, c) = if dim { (0x98a4b8, 0x8490a8, 0x5c6884) } else { (0xf0f3f8, 0xd4dbe6, 0xa0acc0) };
    for j in 0..h { let l = (luck(seed, j) * 4.0) as i32; let r = (luck(seed + 9, j) * 4.0) as i32; for i in l..w - r {
        let v = if j == h - 1 { c } else if (x + i + y + j) & 3 == 0 && (i ^ j) & 1 == 0 || i == l || i == w - r - 1 { b } else { a }; o.dot(x + i, y + j, v);
    } for i in l + 2..w - r + 2 { if j == h - 1 && (x + i) & 1 == 0 { let q = o.at(x + i, y + h); o.dot(x + i, y + h, blend(q, 0, 130)) } } }
}
fn line(o: &mut Canvas, (x, y): (f32, f32), (a, b): (f32, f32), c: u32) { let n = (a - x).abs().max((b - y).abs()).ceil().max(1.0) as i32; for k in 0..=n { let t = k as f32 / n as f32; let (p, q) = ((x + (a - x) * t) as i32, (y + (b - y) * t) as i32); o.dot(p, q, c); o.dot(p + 1, q, c); o.dot(p, q + 1, c) } }
/// round something with the pen, `t` 0 to 1 of the way, a bit further than once round
fn ring(o: &mut Canvas, x: f32, y: f32, rx: f32, ry: f32, t: f32, c: u32) { let n = 90; let mut was = None; for k in 0..(n as f32 * t) as i32 { let a = -2.4 + k as f32 / n as f32 * 6.9; let g = 1.0 + (a * 1.7).sin() * 0.05 + k as f32 / n as f32 * 0.09; let p = (x + a.cos() * rx * g, y + a.sin() * ry * g); if let Some(q) = was { line(o, q, p, c) } was = Some(p) } }
pub fn puck(o: &mut Canvas, x: i32, y: i32) { o.fill(x + 1, y, 10, 1, 0x4a5268); o.fill(x, y + 1, 12, 2, 0x343a4c); o.fill(x, y + 3, 12, 3, 0x161a26); o.fill(x + 1, y + 6, 10, 1, 0x0a0c14); o.fill(x + 3, y + 1, 4, 1, 0x6c7690) }
impl Room {
    pub fn load() -> Room {
        let mut r = chapter(18).unwrap(); let (w, h) = (r.u16() as i32, r.u16() as i32); let n = r.u8(); let colours = (0..n).map(|_| (r.u8() << 16 | r.u8() << 8 | r.u8()) as u32).collect(); let dots = r.take((w * h) as usize);
        let mut r = chapter(19).unwrap(); let things = (0..5).map(|_| Sheet::read(&mut r)).collect();
        Room { w, h, colours, dots, things, at: BOARD as f32, open: false, swing: [(0.0, 0.0); 8], last: (255, 255), since: 0, drops: [0.0; 2] }
    }
    pub fn leave(&mut self) { self.open = false }
    /// `out` already shows the rink: it is seen through the door
    pub fn paint(&mut self, out: &mut [u32], (w, h): (i32, i32), m: &Moment, b: &Board, men: &Men, now: i32) {
        let r = m.ram; let (page, step, cup) = (r[0x60], r[0x61], r[0x29] == 1); let top = (h - 240) / 2;
        let teams = page == 5 || page == 6 || page > 6 && !cup; let first = page < 6 || step < 2; let cur = (if first { r[0x2a] } else { r[0x2b] } & 7) as usize;
        let mut to = if teams { LOCKERS as f32 } else { BOARD as f32 }; if teams && w < 330 { to += (cur as f32 - 3.5) * (330 - w) as f32 / 7.0 }
        if !self.open { self.open = true; self.at = to; self.last = (255, 255) }
        self.at += (to - self.at) * 0.085; if (to - self.at).abs() < 0.6 { self.at = to }
        let vx = (self.at as i32 - w / 2).clamp(0, self.w - w);
        for y in 0..h { let q = y + 20 - top; if q < 0 || q >= self.h { continue } let a = &self.dots[(q * self.w + vx) as usize..][..w as usize]; for (d, c) in out[(y * w) as usize..][..w as usize].iter_mut().zip(a) { if *c != 0 { *d = self.colours[*c as usize] } } }
        let sel = if teams { cur as u8 | (step.min(3)) << 4 } else if page < 3 { r[0x29] } else if page < 5 { r[0x28] } else { r[0x7ea] };
        let group = if teams { 6 } else if page < 3 { 2 } else if page < 5 { 4 } else { 9 };
        if self.last != (group, sel) { if teams { self.swing[cur].1 += 0.16 } self.last = (group, sel); self.since = 0 } self.since += 1;
        let mut o = Canvas { dots: out, w, h };
        self.living(&mut o, b, vx, top, now);
        if BOARD - 130 < vx + w { self.board(&mut o, m, b, men, vx, top, group, cup, now) }
        if LOCKERS + 170 > vx && LOCKERS - 170 < vx + w { self.lockers(&mut o, m, b, men, vx, top, teams, step, cur, cup, now) }
    }
    /// a pipe that drips, breath of cold from the rink over the sill
    fn living(&mut self, o: &mut Canvas, b: &Board, vx: i32, top: i32, now: i32) {
        for (k, d) in self.drops.iter_mut().enumerate() { let x = [500, 90][k] - vx; let t = (now + k as i32 * 97) % 190; if t == 0 { *d = 0.0 } let y = top + 20; if t < 60 { o.fill(x, y, 1, 1 + t / 30, 0x8cc8f0) } else { *d += 0.13; let q = y as f32 + (t - 60) as f32 * *d * 0.5; let floor = top + 222; if (q as i32) < floor { o.fill(x, q as i32, 1, 2, 0xb0dcf8) } else if t < 150 { let e = t & 15; o.dot(x - 2 - e / 4, floor, 0x6c94b8); o.dot(x + 2 + e / 4, floor, 0x6c94b8) } } }
        let x0 = 437 - vx;
        for k in 0..26 { let t = ((now + k * 37) % 150) as f32 / 150.0; let a = luck(k, 5); let x = x0 as f32 + (a - 0.5) * (66.0 + t * 90.0) + (now as f32 * 0.03 + k as f32).sin() * 3.0; let y = top as f32 + 200.0 + luck(k, 8) * 26.0 - t * 14.0; if t < 0.8 && (x as i32 + y as i32) & 1 == 0 { for i in 0..5 { let (p, q) = (x as i32 + i * 2, y as i32 + (i & 1)); let c = o.at(p, q); o.dot(p, q, blend(c, 0xd8ecf8, (90.0 * (1.0 - t)) as u32)) } } }
        // the light over the door, humming
        let t = "TO THE ICE"; let on = !(now % 340 < 4 || (9..12).contains(&(now % 340))); b.text(o, t, 437 - vx - b.long(t) / 2, top + 18, if on { 0x9cffc0 } else { 0x2c7448 });
    }
    fn board(&mut self, o: &mut Canvas, m: &Moment, b: &Board, men: &Men, vx: i32, top: i32, group: u8, cup: bool, now: i32) {
        let r = m.ram; let (l, y0) = (BOARD - 124 - vx, top + 28); let t = if group == 6 { 1.0 } else { (self.since as f32 / 16.0).min(1.0) }; let p = men.paint(0x16, 0x12, false);
        let head = |o: &mut Canvas, s: &str| { let n = b.long(s) * 2; let x = l + 124 - n / 2; big(o, b, s, x, y0 + 10, INK, true); line(o, ((x - 4) as f32, (y0 + 24) as f32), ((x + n + 4) as f32, (y0 + 23) as f32), INK) };
        let list = |o: &mut Canvas, s: &[&str], cur: usize, gap: i32| { for (k, s) in s.iter().enumerate() { let (x, y) = (l + 44, y0 + 44 + k as i32 * gap); big(o, b, s, x, y, if k == cur { 0x18327c } else { 0x5c80dc }, true); if k == cur { let n = (b.long(s) * 2) as f32; ring(o, x as f32 + n / 2.0, y as f32 + 4.5, n / 2.0 + 9.0, 11.0, t, RED); puck(o, l + 14, y + 1 - ((self.since as f32 * 0.35).sin().abs() * 7.0 * (1.0 - (self.since as f32 / 26.0).min(1.0))) as i32) } } };
        match group {
            2 => {
                head(o, "SELECT GAME"); let c = (r[0x29] & 1) as usize; list(o, &["EXHIBITION", "TOURNAMENT"], c, 34);
                let (x, y) = (l + 196, y0 + 78);
                if c == 1 { let s = &self.things[3]; for j in 0..s.h * 2 { for i in 0..s.w * 2 { let v = s.dots[(j / 2 * s.w + i / 2) as usize]; if v != 0 { o.dot(x - s.w + i, y - s.h + j, p[v as usize]) } } } let k = now / 5 % 24; if k < 3 { o.fill(x - 7, y - 16 + k, 1, 5, 0xffffff); o.fill(x - 9, y - 14 + k, 5, 1, 0xffffff) } }
                else { for s in [-1.0f32, 1.0] { let (x, y) = (x as f32, y as f32); line(o, (x - s * 20.0, y - 26.0), (x + s * 14.0, y + 20.0), INK); line(o, (x + s * 14.0, y + 20.0), (x + s * 26.0, y + 21.0), INK) } puck(o, x - 6, y + 25) }
            }
            4 | 6 => {
                head(o, "SELECT LEAGUE"); let c = (r[0x28] as usize).min(2); list(o, &["JUNIOR", "COLLEGE", "PRO"], c, 26);
                // the harder it gets, the more pucks come at you
                for k in 0..=c as i32 { let (x, y) = (l + 176 + [0, 26, 10][k as usize], y0 + 84 - k * 17); let t = ((self.since + if group == 6 { 99 } else { 0 } - k * 5) as f32 / 8.0).clamp(0.0, 1.0); if t > 0.0 { let q = ((1.0 - t) * 40.0) as i32; puck(o, x + q, y); for j in 0..3 { o.fill(x + 16 + q + j, y + 1 + j * 2, 10 - j * 2, 1, INK) } } }
                b.text(o, if cup { "TOURNAMENT" } else { "EXHIBITION" }, l + 12, y0 + 128, 0x5c80dc);
            }
            _ => self.draw(o, m, b, &p, l, y0, now),
        }
    }
    /// who plays whom until one has the cup
    fn draw(&self, o: &mut Canvas, m: &Moment, b: &Board, p: &Paint, l: i32, y0: i32, now: i32) {
        let r = m.ram; let round = r[0x7ea].min(3) as usize; let bit = |a: usize| (r[a] & 1) as usize; let own = r[0x2a] & 7;
        let team = |k: usize| r[0x7ec + k] & 7; let one = |k: usize| 2 * k + bit(0x7f4 + k); let two = |k: usize| one(2 * k + bit(0x7f8 + k)); let top = two(bit(0x7fa));
        let s = ["JUNIOR", "COLLEGE", "PRO"][(r[0x28] as usize).min(2)]; let n = b.long(s) * 2 + 8 + b.long("TOURNAMENT") * 2; let x = l + 124 - n / 2; big(o, b, s, x, y0 + 6, INK, true); big(o, b, "TOURNAMENT", x + b.long(s) * 2 + 8, y0 + 6, INK, true);
        let y1 = |k: usize| y0 + 27 + k as i32 * 13; let mid = |k: usize| (y1(2 * k) + y1(2 * k + 1)) / 2; let half = |k: usize| (mid(2 * k) + mid(2 * k + 1)) / 2; let (a, c, e) = (l + 10, l + 82, l + 150);
        let say = |o: &mut Canvas, t: u8, x: i32, y: i32, out: bool| { let s = TEAMS[t as usize]; let c = if t == own { RED } else if t == r[0x2b] & 7 { 0x18327c } else { 0x3c64d0 }; b.text(o, s, x, y, if out { blend(c, 0xf0f4fa, 140) } else { c }); if out { o.fill(x - 1, y + 2, b.long(s) + 2, 1, 0x7088b8) } };
        let tie = |o: &mut Canvas, x: i32, y: i32, z: i32, w: i32| { o.fill(x, y, 5, 1, INK); o.fill(x, z, 5, 1, INK); o.fill(x + 5, y, 1, z - y + 1, INK); o.fill(x + 6, (y + z) / 2, w, 1, INK) };
        for k in 0..8 { say(o, team(k), a, y1(k), round > 0 && one(k / 2) != k) }
        for k in 0..4 { tie(o, l + 66, y1(2 * k) + 2, y1(2 * k + 1) + 2, 6); if round > 0 { say(o, team(one(k)), c, mid(k), round > 1 && bit(0x7f8 + k / 2) != k & 1) } }
        for k in 0..2 { tie(o, l + 138, mid(2 * k) + 2, mid(2 * k + 1) + 2, 4); if round > 1 { say(o, team(two(k)), e, half(k), round > 2 && bit(0x7fa) != k) } }
        tie(o, l + 200, half(0) + 2, half(1) + 2, 3);
        let s = &self.things[3]; let (x, y) = (l + 224, y0 + 76); for j in 0..s.h { for i in 0..s.w { let v = s.dots[(j * s.w + i) as usize]; if v != 0 { o.dot(x - s.w / 2 + i, y - s.h / 2 + j, p[v as usize]) } } } let k = now / 5 % 24; if k < 3 { o.fill(x - 5, y - 7 + k, 1, 3, 0xffffff); o.fill(x - 6, y - 6 + k, 3, 1, 0xffffff) }
        // next up
        let at = |t: u8| (0..8).find(|k| team(*k) == t).unwrap_or(0); let q = at(own);
        if round < 3 { let (x, y) = match round { 0 => (a, y1(q)), 1 => (c, mid(q / 2)), _ => (e, half(q / 4)) }; let n = b.long(TEAMS[own as usize]) as f32; ring(o, x as f32 + n / 2.0, y as f32 + 2.0, n / 2.0 + 6.0, 6.0, (self.since as f32 / 20.0).min(1.0), RED) } else { let n = b.long(TEAMS[team(top) as usize]); b.text(o, TEAMS[team(top) as usize], x - n / 2, y + 14, RED) }
    }
    fn lockers(&mut self, o: &mut Canvas, m: &Moment, b: &Board, men: &Men, vx: i32, top: i32, teams: bool, step: u8, cur: usize, cup: bool, now: i32) {
        let r = m.ram; let (w, h) = (o.w, o.h); let y0 = top - 20; let (own, foe) = ((r[0x2a] & 7) as usize, (r[0x2b] & 7) as usize); let page = r[0x60]; let both = teams && !cup && (page > 6 || step >= 3);
        for k in 0..8 {
            let q = &mut self.swing[k]; q.1 += -q.0 * 0.02 - q.1 * 0.035; q.0 += q.1; let breeze = (now as f32 * 0.02 + k as f32 * 0.9).sin() * 0.12; let turn = q.0 + breeze;
            let x = LOCKERS - 4 * WIDE + k as i32 * WIDE + WIDE / 2 - vx; if x < -40 || x > w + 40 { continue }
            let lit = teams && (k == cur || (k == own || !cup && k == foe && both) && page >= 6 && (step >= 2 || page > 6)); let c = SHIRTS[k]; let mut p = men.paint(c.0, c.1, false); if !lit && teams { for v in &mut p[2..] { *v = blend(*v, 0x140c0c, 104) } }
            put(o.dots, (w, h), &self.things[2], x, y0 + 216, false, &p, None);
            put(o.dots, (w, h), &self.things[1], x, y0 + 85 - (teams && k == cur && self.since < 12) as i32 * 2, false, &p, None);
            hang(o, &self.things[4], x, y0 + 147, turn, 44, &p); hang(o, &self.things[0], x, y0 + 103, turn, 0, &p);
            // a strip of tape says who took it
            let tag = if !teams { None } else if k == own && (page > 5) { Some("1P") } else if k == foe && !cup && (step >= 2 || page > 6) { Some(if r[0x1d] != 0 { "2P" } else { "COM" }) } else { None };
            if let Some(s) = tag { let open = k == cur && !both; if !open || now / 14 & 1 == 0 { let n = b.long(s); tape(o, x - n / 2 - 5, y0 + 187, n + 11, 11, k as i32 * 3, false); b.text(o, s, x - n / 2, y0 + 190, if s == "1P" { 0x2440a8 } else { 0xb01c28 }) } }
        }
        if !teams { return }
        // the sign that hangs from the pipe
        let mid = (LOCKERS - vx).clamp(w / 2 - 20, w / 2 + 20); let y = top + 11; let wide = 226;
        for s in [-1, 1] { for j in 0..8 { o.dot(mid + s * 90, y - 5 + j, if j & 1 == 0 { 0xb8c4d8 } else { 0x3c4460 }) } }
        o.plate(mid - wide / 2, y + 2, wide, 33, [0x262c48, 0xa8b4cc, 0x10121e]); o.fill(mid - wide / 2 + 3, y + 5, wide - 6, 27, 0x0c0e1a);
        for (p, q) in [(1, 3), (wide - 2, 3), (1, 33), (wide - 2, 33)] { o.dot(mid - wide / 2 + p, y + q, 0xdfe7f2) }
        let bright = |k: usize| { let (a, b) = SHIRTS[k]; let q = |c: u8| { let v = TV[c as usize]; (v >> 16 & 255) * 3 + (v >> 8 & 255) * 6 + (v & 255) * 2 }; let v = TV[if q(a) > q(b) { a } else { b } as usize]; blend(v, 0xffffff, 60) };
        let small = if both || cup && page == 6 && step >= 2 { "READY? DROP THE PUCK!" } else if step >= 2 && page == 6 { if r[0x1d] != 0 { "SECOND PLAYER, PICK YOUR SHIRT" } else { "WHO DO YOU WANT TO BEAT?" } } else { "PICK YOUR SHIRT" };
        b.text(o, small, mid - b.long(small) / 2, y + 7, 0x8cc8f0);
        if both { let (a, c) = (TEAMS[own], TEAMS[foe]); let n = b.long(a) * 2 + b.long(c) * 2 + 24; let x = mid - n / 2; big(o, b, a, x, y + 17, bright(own), false); b.text(o, "V", x + b.long(a) * 2 + 10, y + 21, 0xffffff); big(o, b, c, x + b.long(a) * 2 + 24, y + 17, bright(foe), false) }
        else { let s = TEAMS[cur]; big(o, b, s, mid - b.long(s), y + 17, bright(cur), false) }
    }
}
/// hangs from its hook `from` rows above: the lower, the further it swings
fn hang(o: &mut Canvas, s: &Sheet, x: i32, y: i32, turn: f32, from: i32, p: &Paint) { for j in 0..s.h { let d = (turn * (j + from) as f32 * 0.09).round() as i32; for i in 0..s.w { let v = s.dots[(j * s.w + i) as usize]; if v != 0 { o.dot(x + s.ox + i + d, y + s.oy + j, p[v as usize]) } } } }
