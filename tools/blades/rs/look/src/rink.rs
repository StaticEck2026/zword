//! The rink with everything round it: ice that keeps the marks of the skates, people who follow the game, the board of lights.
use crate::art::{chapter, luck};
use crate::men::tones;
use crate::layers::near;
#[allow(unused_imports)] use crate::prelude::*;

pub const WIDE: i32 = 840;
pub const TALL: i32 = 290;
/// size of the places seen close
pub const CLOSE: (usize, usize) = (640, 280);
struct Seat { x: i32, y: i32, hair: usize, skin: usize, cloth: usize, kind: u8, cap: bool, /** rows from the light */ shade: u32 }
/// one place to look at
pub struct Place { pub w: i32, pub h: i32, pub ground: Vec<u8>,
    /// what a dot is: 1 stands, 2 stairs, 3 lights, 4 bench; 16 open ice
    pub what: Vec<u8>, over: Vec<u8>, seats: Vec<Seat>, near: bool }
pub struct Rink {
    pub colours: Vec<u32>,
    pub places: Vec<Place>,
    map: Vec<u8>,
    sure: Vec<u8>,
    marks: Vec<u8>, /** colours of the glass: dark, light */ glass: (u8, u8),
    people: Vec<u8>,
    close: Vec<u8>,
    /// foot of each stairs, and the way to the next row
    stairs: Vec<[f32; 4]>, haze: Vec<u8>,
    /// the panes of the glass (1.. behind the ice, 100.. on our side), what is behind them; for each its number, foot and way outwards
    pane: Vec<u8>, bare: Vec<u8>, behind: Vec<u8>, pub panes: Vec<(u8, [f32; 4])>, pub broken: Vec<u8>, pub shakes: Vec<Shake>, /** nobody sits here now: somebody has landed */ pub room: Option<(f32, f32)>, /** people who jump up: where, how long still, how far round */ pub stir: Vec<(f32, f32, i32, f32)>,
    hair: Vec<u32>, skin: Vec<u32>, cloth: Vec<u32>,
}
/// the glass trembles: how long already, how hard, from where
#[derive(Clone, Copy, Default)]
pub struct Shake { pub x: f32, pub y: f32, pub t: i32, pub force: f32, pub near: bool }
impl Shake { fn at(&self, gx: i32, gy: i32) -> (f32, f32) { let (dx, dy) = (gx as f32 - self.x, (gy as f32 - self.y) * 1.3); let d = (dx * dx + dy * dy).sqrt(); let r = 26.0 + self.force * 13.0; if d > r { return (0.0, d) } ((self.force * 0.75).min(2.6) * (1.0 - self.t as f32 / 44.0) * (1.0 - d / r * 0.7) * (self.t as f32 * 1.25 - d * 0.16).sin(), d) } }
/// how the people feel
#[derive(Clone, Copy, Default)]
pub struct Mood { pub home: u32, pub away: u32, /// 0..256: how many are on their feet, for each side
    pub joy: [i32; 2], pub now: i32 }
fn dim(c: u32, f: u32) -> u32 { ((c & 0xff00ff) * f >> 8) & 0xff00ff | ((c & 0xff00) * f >> 8) & 0xff00 }
impl Rink {
    pub fn load() -> Rink {
        let mut r = chapter(0).unwrap();
        let n = r.u16() * r.u16();
        let colours = r.colours().iter().map(|c| c & 0xffffff).collect();
        let (ground, what, over, map, sure) = (r.take(n), r.take(n), r.take(n), r.take(105 * 30), r.take(105 * 30));
        let seats = |s: &mut crate::art::Reader| (0..s.u16()).map(|_| { let (x, y, hair, skin, cloth, k) = (s.i16(), s.i16(), s.u8(), s.u8(), s.u8(), s.u8()); Seat { x, y, hair, skin, cloth, kind: k as u8 & 3, cap: k >> 4 & 1 != 0, shade: k as u32 >> 5 } }).collect::<Vec<Seat>>();
        let mut places = vec![Place { w: WIDE, h: TALL, ground, what, over, seats: seats(&mut chapter(1).unwrap()), near: false }];
        for (c, near) in [(6, false), (7, true)] {
            let mut r = chapter(c).unwrap();
            let (w, h) = (r.i16(), r.i16());
            let n = (w * h) as usize;
            places.push(Place { w, h, ground: r.take(n), what: r.take(n), over: Vec::new(), seats: seats(&mut r), near })
        }
        let close = chapter(9).unwrap().take(5 * 208);
        let mut p = chapter(2).unwrap();
        let people = p.take(819);
        let mut row = |n| (0..n).map(|_| (p.u8() << 16 | p.u8() << 8 | p.u8()) as u32).collect::<Vec<u32>>();
        let (hair, skin, cloth) = (row(6), row(4), row(9));
        let mut s = chapter(13).unwrap();
        let stairs = (0..s.u8()).map(|_| [(); 4].map(|_| f32::from_le_bytes([(); 4].map(|_| s.u8() as u8)))).collect();
        // slow waves for the cold air, 128 by 64, without a seam
        let spot = |x: i32, y: i32, n: i32| luck((x & (127 / n)) * 31 + (y & (63 / n)) * 977 + n * 5000, 77);
        let haze = (0..128 * 64).map(|i| { let (x, y) = (i & 127, i >> 7); let mut v = 0.0;
            for (n, a) in [(32, 0.55), (16, 0.3), (8, 0.15)] { let (p, q) = ((x % n) as f32 / n as f32, (y % n) as f32 / n as f32); let (p, q) = (p * p * (3.0 - 2.0 * p), q * q * (3.0 - 2.0 * q)); let (c, d) = (x / n, y / n);
                v += a * ((spot(c, d, n) * (1.0 - p) + spot(c + 1, d, n) * p) * (1.0 - q) + (spot(c, d + 1, n) * (1.0 - p) + spot(c + 1, d + 1, n) * p) * q) }
            (v * 255.0) as u8 }).collect();
        let mut s = chapter(14).unwrap(); let (pane, bare, behind) = (s.take(n), s.take(n), s.take(n));
        let panes = (0..s.u8()).map(|_| (s.u8() as u8, [(); 4].map(|_| f32::from_le_bytes([(); 4].map(|_| s.u8() as u8))))).collect();
        Rink { pane, bare, behind, panes, broken: Vec::new(), shakes: Vec::new(), room: None, stir: Vec::new(), glass: (25, 26), stairs, haze, colours, places, map, sure, marks: vec![0; n], people, close, hair, skin, cloth }
    }
    /// Is this the rink that the game shows now? How much of the middle is covered by the big screen, 0..=20 rows
    pub fn shown(&self, map: &[u8; 0x800], x: i32) -> (bool, i32) {
        let tile = |c: i32, r: i32| map[((c >> 5 & 1) * 0x400 + r * 32 + (c & 31)) as usize];
        let (mut same, mut all, mut rows) = (0, 0, 0);
        for r in 4..29 {
            let mut other = 0;
            for c in x / 8 + 1..(x / 8 + 31).min(102) {
                let i = (r * 105 + c) as usize;
                if self.sure[i] == 0 { continue }
                let e = tile(c, r) == self.map[i];
                if (40..64).contains(&c) && (8..28).contains(&r) { if !e { other += 1 } } else { all += 1; same += e as i32 }
            }
            if other > 14 { rows += 1 }
        }
        (all > 60 && same * 10 > all * 8, rows)
    }
    /// is this tile of the map the rink's own?
    pub fn own(&self, map: &[u8; 0x800], c: i32, r: i32) -> bool {
        if !(0..105).contains(&c) || !(0..30).contains(&r) { return false }
        map[((c >> 5 & 1) * 0x400 + r * 32 + (c & 31)) as usize] == self.map[(r * 105 + c) as usize]
    }
    /// old marks freeze over, a few dots at a time
    pub fn freeze(&mut self, now: i32) { let mut i = (now as usize * 701) % 1999; while i < self.marks.len() { self.marks[i] = 0; i += 1999 } }
    pub fn fresh(&mut self) { self.marks.fill(0) }
    pub fn mark(&mut self, x: i32, y: i32) { if (0..WIDE).contains(&x) && (0..TALL).contains(&y) { self.marks[(y * WIDE + x) as usize] = 1 } }
    /// the pane next to a place on the ice
    pub fn next_pane(&self, x: f32, y: f32) -> usize { let d = |p: &(u8, [f32; 4])| { let (a, b) = (p.1[0] - x, (p.1[1] - y) * 1.3); a * a + b * b }; (0..self.panes.len()).min_by(|a, b| d(&self.panes[*a]).total_cmp(&d(&self.panes[*b]))).unwrap_or(0) }
    pub fn pane_at(&self, x: i32, y: i32) -> u8 { if (0..WIDE).contains(&x) && (0..TALL).contains(&y) { self.pane[(y * WIDE + x) as usize] } else { 0 } }
    fn pane_wide(&self, p: u8) -> bool { self.panes.iter().any(|q| q.0 == p && q.1[3].abs() > q.1[2].abs()) }
    /// a hole in the glass; its teeth stay in the frame
    fn hole(&self, x: i32, y: i32) -> bool {
        let p = self.pane_at(x, y); if p == 0 || !self.broken.contains(&p) { return false }
        let n = |v: i32| (v.wrapping_mul(73) ^ v.wrapping_mul(31) >> 3) & 7; 
        // long and short splinters by turns, pointing into the hole
        let saw = |v: i32, k: i32| { let (q, r) = (v.div_euclid(5), v.rem_euclid(5)); let top = 2 + n(q * 3 + k); (top - (r - 2).abs() * 2).max(1) };
        let down = saw(x, 5); let side = if p >= 100 || self.pane_wide(p) { saw(y, 11) * 3 / 4 + 1 } else { 1 }; let up = saw(x, 77) / 2;
        self.pane_at(x, y + down) == p && self.pane_at(x + side, y) == p && self.pane_at(x - side, y) == p && (up == 0 || self.pane_at(x, y - up) == p)
    }
    /// The glass behind the ice trembles with everything one sees through it.
    pub fn shiver(&self, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32) {
        for s in self.shakes.iter().filter(|s| !s.near) {
            let r = 26 + (s.force * 13.0) as i32; let (x0, x1, y0, y1) = ((s.x as i32 - r - vx).max(3), (s.x as i32 + r - vx).min(w - 3), (s.y as i32 - r - vy).max(0), (s.y as i32 + r - vy).min(h));
            for y in y0..y1 { if x1 <= x0 { break } let row: Vec<u32> = out[(y * w + x0 - 3) as usize..(y * w + x1 + 3) as usize].to_vec();
                for x in x0..x1 { let (gx, gy) = (vx + x, vy + y); let p = self.pane_at(gx, gy); if p == 0 || p >= 100 || self.hole(gx, gy) { continue }
                    let (o, d) = s.at(gx, gy); let mut c = row[(x - x0 + 3 + near(o).clamp(-3, 3)) as usize];
                    // a ring of light runs outwards
                    let e = d - s.t as f32 * 2.2; if s.force > 1.9 && s.t < 22 && e > -1.4 && e < 1.4 && (gx + gy) & 1 == 0 { c = 0xe4f2ff }
                    out[(y * w + x) as usize] = c } } }
    }
    /// the ground of a view with its corner at vx, vy; and the people
    pub fn ground(&self, k: usize, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32) {
        let p = &self.places[k];
        for y in 0..h {
            let q = ((vy + y).clamp(0, p.h - 1) * p.w) as usize;
            for x in 0..w {
                let i = q + (vx + x).clamp(0, p.w - 1) as usize;
                let mut c = p.ground[i];
                if k == 0 && self.marks[i] != 0 && (c == 1 || c == 2) { c = 3 }
                if k == 0 && !self.broken.is_empty() && self.pane[i] > 0 && self.pane[i] < 100 && self.broken.contains(&self.pane[i]) { let (a, b) = ((vx + x).clamp(0, p.w - 1), (vy + y).clamp(0, p.h - 1)); c = if self.hole(a, b) { self.bare[i] } else if self.hole(a + 1, b) || self.hole(a - 1, b) || self.hole(a, b + 1) || self.hole(a, b - 1) { 4 } else { self.glass.1 } }
                out[(y * w + x) as usize] = self.colours[c as usize];
            }
        }
    }
    /// cold air drifting low over the ice, and now and then a glint
    pub fn cold(&self, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32, now: i32) {
        let p = &self.places[0];
        for y in 0..h { let gy = vy + y; if !(0..TALL).contains(&gy) { continue }
            let (a, b) = ((gy * 2 + now / 40 & 63) << 7, (gy * 2 + 23 - now / 60 & 63) << 7);
            for x in 0..w { let gx = vx + x; if !(0..WIDE).contains(&gx) || p.what[(gy * WIDE + gx) as usize] & 16 == 0 { continue }
                let v = self.haze[(a + (gx + now / 5 & 127)) as usize] as i32 + self.haze[(b + (gx * 3 / 4 - now / 8 & 127)) as usize] as i32;
                if v < 292 || !matches!(p.ground[(gy * WIDE + gx) as usize], 1 | 2) { continue }
                let grain = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5][((gy & 3) * 4 + (gx & 3)) as usize];
                if (v - 292) / 6 > grain { let c = &mut out[(y * w + x) as usize]; *c = (*c & 0xfefefe) / 2 + 0x7a7d7f }
            } }
        for k in 0..7 { let t = now + k * 41; let (n, a) = (t / 90, t % 90); if a > 17 { continue }
            let (gx, gy) = ((luck(n, k + 60) * w as f32) as i32 + vx, (luck(n, k + 70) * h as f32) as i32 + vy); let r = [0, 1, 2, 2, 1, 0][(a / 3) as usize];
            for i in -r..=r { for (x, y) in [(gx + i, gy), (gx, gy + i)] { let (x0, y0) = (x - vx, y - vy);
                if (0..WIDE).contains(&x) && (0..TALL).contains(&y) && x0 >= 0 && y0 >= 0 && x0 < w && y0 < h && p.what[(y * WIDE + x) as usize] & 16 != 0 { out[(y0 * w + x0) as usize] = if i.abs() == 2 { 0xeef8ff } else { 0xffffff } } } } }
    }
    /// somebody on the stairs: a seller with his tray, or people coming back to their seats
    fn walkers(&self, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32, now: i32) {
        const MAN: [[&[u8; 7]; 11]; 4] = [ // down (tray), down, up, up
            [b"..www..", b".wwwww.", b".sssss.", b".seses.", b"..sss..", b".ccccc.", b"srrrrrs", b".ryryr.", b".ddddd.", b".dd.dd.", b".kk...."],
            [b"..hhh..", b".hhhhh.", b".hsssh.", b".seses.", b"..sss..", b".ccccc.", b"ccccccc", b"scccccs", b".ddddd.", b".dd.dd.", b".kk...."],
            [b"..www..", b".wwwww.", b".wwwww.", b".hhhhh.", b"..hhh..", b".ccccc.", b"ccccccc", b"scccccs", b".ddddd.", b".dd.dd.", b".kk...."],
            [b"..hhh..", b".hhhhh.", b".hhhhh.", b".hhhhh.", b"..hhh..", b".ccccc.", b"ccccccc", b"scccccs", b".ddddd.", b".dd.dd.", b".kk...."]];
        let p = &self.places[0];
        for (n, s) in self.stairs.iter().enumerate() {
            let n = n as i32; let long = 1500 + n * 97; let t = now + n * 613; let (trip, at) = (t / long, t % long); let u = at as f32 / long as f32;
            if luck(trip, n + 300) < 0.35 { continue }
            let sells = luck(trip, n + 310) < 0.55; let down = u < 0.5; let top = if s[3].abs() > 3.0 { 7.0 } else { 14.0 }; let v = if down { 1.0 - u * 2.0 } else { u * 2.0 - 1.0 };
            // he stops at some rows
            let row = v * top; let row = { let f = row - row.floor(); row.floor() + (f * 1.6).min(1.0) }; let walks = (v * top).fract() * 1.6 < 1.0;
            let (x, y) = ((s[0] + s[2] * row).round() as i32, (s[1] + s[3] * row).round() as i32); let m = MAN[if down { !sells as usize } else { 2 + !sells as usize }]; let flip = walks && now / 9 & 1 != 0;
            let cloth = if sells { [0xf0f0f8, 0x303848, 0x101018] } else { let c = self.cloth[((trip * 5 + n) % 9) as usize]; [c, 0x283048, 0x101018] };
            let f = 256 - (row as u32 * 14).min(130);
            for (j, l) in m.iter().enumerate() { for i in 0..7 {
                let c = match l[if flip && j > 8 { 6 - i } else { i }] { b'h' => self.hair[(n + trip) as usize % 5], b's' => self.skin[(n + trip) as usize % 4], b'e' => 0x302018, b'c' => cloth[0], b'd' => cloth[1], b'k' => cloth[2], b'w' => 0xf0f0f8, b'r' => 0xc02838, b'y' => 0xf8d060, _ => continue };
                let (gx, gy) = (x - 3 + i as i32, y - 10 + j as i32); let (a, b) = (gx - vx, gy - vy);
                if a < 0 || b < 0 || a >= w || b >= h || !(0..WIDE).contains(&gx) || !(0..TALL).contains(&gy) { continue }
                match p.what[(gy * WIDE + gx) as usize] { 1 | 2 => out[(b * w + a) as usize] = dim(c, f), 5 => out[(b * w + a) as usize] = dim(c, f * 205 >> 8) + 0x181e24, _ => {} }
            } }
        }
    }
    pub fn people(&self, k: usize, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32, m: &Mood) {
        let pl = &self.places[k];
        let (pw, ph) = if pl.near { (13, 16) } else { (7, 9) };
        let (home, away) = (tones(m.home), tones(m.away));
        if k == 0 { self.walkers(out, w, h, vx, vy, m.now) }
        for (n, s) in pl.seats.iter().enumerate() {
            let (x, y) = (s.x - vx, s.y - vy);
            if x <= -pw || x >= w || y <= -ph || y >= h { continue }
            if k == 0 && self.room.is_some_and(|r| ((s.x + 3) as f32 - r.0).abs() < 13.0 && ((s.y + 5) as f32 - r.1).abs() < 13.0) { continue }
            let n = n as i32;
            // everybody has a pace of his own
            let step = (m.now + n * 37) / (13 + n % 9);
            let q = luck(n, step);
            let joy = (m.joy[(s.x > pl.w / 2) as usize] as f32) / 256.0;
            let joy = if k == 0 && self.stir.iter().any(|t| { let (a, b) = (s.x as f32 + 3.0 - t.0, s.y as f32 + 5.0 - t.1); a * a + b * b < t.3 * t.3 }) { 0.95 } else { joy };
            let mut up = 0;
            let kind = match s.kind {
                _ if pl.near => if q < joy * 0.7 + 0.05 { up = -((m.now / 7 + n) & 1); 1 } else if q < joy + 0.16 { 2 } else if q < joy + 0.24 { 3 } else if s.cap { 4 } else { 0 },
                1 => { if joy > 0.3 && q < joy * 0.5 { up = -((m.now / 6 + n) & 1) } 8 }
                3 => if q < joy * 0.8 + 0.012 { up = -((m.now / 7 + n) & 1); 11 } else if q < joy + 0.05 || q > 0.94 { 12 } else { 10 },
                2 => if q < joy { up = -((m.now / 7 + n) & 1); 7 } else { 6 },
                _ => {
                    if q < joy * 0.8 + 0.012 { up = -((m.now / 7 + n) & 1); if luck(n, 3) < 0.12 { 9 } else { 2 } }
                    else if q < joy + 0.04 { 3 } else if s.cap { 5 } else if q > 0.8 { 1 } else if q < 0.12 + joy { 4 } else { 0 }
                }
            };
            let c = match s.cloth { 9 => home, 10 => away, c => tones(self.cloth[c]) };
            // back rows sit in the dark
            let f = if pl.near { (150 + s.y).min(256) as u32 } else if k == 1 { if s.y < 7 { 200 } else { 256 } } else { 256 - s.shade * 22 }; let turned = s.kind == 3 && s.x > pl.w / 2;
            let skin = self.skin[s.skin];
            let hair = if s.kind == 1 { c[1] } else { self.hair[s.hair] };
            let p = [0, hair, skin, c[0], c[0], c[1], 0x302018, 0x802020, 0xf0f0f8, c[0], 0xe8e8f0].map(|v| dim(v, f));
            for j in 0..ph {
                let yy = y + j + up;
                if yy < 0 || yy >= h { continue }
                for i in 0..pw {
                    let v = if pl.near { self.close[(kind * 208 + j * 13 + i) as usize] } else { self.people[(kind * 63 + j * 7 + if turned { 6 - i } else { i }) as usize] };
                    let xx = x + i;
                    if v == 0 || xx < 0 || xx >= w { continue }
                    let (gx, gy) = (vx + xx, vy + yy);
                    if gx < 0 || gx >= pl.w || gy < 0 || gy >= pl.h { continue }
                    match if k == 0 && !self.broken.is_empty() && self.hole(gx, gy) { self.behind[(gy * WIDE + gx) as usize] } else { pl.what[(gy * pl.w + gx) as usize] } { 1 | 4 => out[(yy * w + xx) as usize] = p[v as usize], 5 => out[(yy * w + xx) as usize] = dim(p[v as usize], 205) + 0x181e24, _ => {} }
                }
            }
        }
        // a camera now and then, many after a goal
        let joy = m.joy[0].max(m.joy[1]);
        for k in 0..if joy > 60 { 5 } else { 1 } {
            let t = m.now / 5;
            if luck(t, k + 500) > if joy > 60 { 0.6 } else { 0.05 } { continue }
            let s = &pl.seats[(luck(t, k + 900) * pl.seats.len() as f32) as usize % pl.seats.len()];
            if s.kind & 1 != 0 && s.kind != 3 || m.now % 5 > 2 { continue }
            for (a, b) in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)] {
                let (x, y) = (s.x + pw / 2 + a, s.y + ph / 2 + b);
                if (0..pl.w).contains(&x) && (0..pl.h).contains(&y) && matches!(pl.what[(y * pl.w + x) as usize], 1 | 5) && (0..w).contains(&(x - vx)) && (0..h).contains(&(y - vy)) { out[((y - vy) * w + x - vx) as usize] = 0xffffff }
            }
        }
    }
    /// glass before the players
    /// `ice`: the edges of the glass over the ice, which lie under the players; else what stands in front of them
    pub fn over(&self, out: &mut [u32], w: i32, h: i32, vx: i32, vy: i32, ice: bool) {
        for y in 0..h { for x in 0..w {
            let (gx, gy) = (vx + x, vy + y);
            if gx < 0 || gx >= WIDE || gy < 0 || gy >= TALL { continue }
            let mut c = self.places[0].over[(gy * WIDE + gx) as usize]; let p = self.pane[(gy * WIDE + gx) as usize];
            if p >= 100 {
                for s in self.shakes.iter().filter(|s| s.near) { let (o, d) = s.at(gx, gy); let at = (gx + near(o)).clamp(0, WIDE - 1); c = self.places[0].over[(gy * WIDE + at) as usize]; let e = d - s.t as f32 * 2.2; if s.force > 1.9 && s.t < 22 && e > -1.2 && e < 1.2 && (gx + gy) & 1 == 0 { c = self.glass.1 } }
                if self.broken.contains(&p) { c = if self.hole(gx, gy) { 0 } else if self.hole(gx + 1, gy) || self.hole(gx - 1, gy) || self.hole(gx, gy + 1) || self.hole(gx, gy - 1) { self.glass.0 } else { self.glass.1 } }
            }
            if c != 0 && (self.places[0].what[(gy * WIDE + gx) as usize] & 16 != 0) == ice { out[(y * w + x) as usize] = self.colours[c as usize] }
        } }
    }
}
