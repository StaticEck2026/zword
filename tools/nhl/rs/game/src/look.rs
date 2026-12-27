// The new rink: painted ice, boards and stands in place of the game's own, with skate marks,
// spray, reflections, camera flashes and a moving crowd. It only reads the game, never changes it.
use crate::machine::M; use crate::led::{Boards, Match, EACH, LONG};
use alloc::{vec, vec::Vec};
const W: usize = 384; const H: usize = 680; const CELLS: usize = 48 * 85;
struct Side { map: Vec<u16>, dots: Vec<[u8; 4]>, led: Vec<u16> }
#[derive(Clone, Copy)] struct Grain { x: f32, y: f32, z: f32, vx: f32, vy: f32, vz: f32, left: u8 }
#[derive(Clone, Copy, Default)] struct Skater { x: f32, y: f32, vx: f32, vy: f32, known: bool, rest: u8, bite: [i8; 2] }
pub struct Look { side: [Side; 2], normal: [u32; 3], worn: Vec<u8>, grains: Vec<Grain>, men: [Skater; 12], flash: Vec<(i32, i32, u8)>, dice: u32, t: u32, period: u8, score: u32, cheer: u32, fig: Vec<u16>, pub on: bool, pub seen: bool, turned: bool, boards: Boards, goals: [u8; 2], scorer: u8 }
fn root(v: f32) -> f32 { if v <= 0.0 { return 0.0; } let mut r = f32::from_bits((v.to_bits() >> 1) + 0x1fbd_1df5); for _ in 0..3 { r = 0.5 * (r + v / r); } r }
fn mix(a: [i32; 3], b: [i32; 3], k: i32) -> [i32; 3] { let f = |i: usize| a[i] + (b[i] - a[i]) * k / 256; [f(0), f(1), f(2)] }
impl Look {
    pub fn new(d: &[u8]) -> Look {
        let n = CELLS * 2 + W * H * 6;
        let side = |k: usize| { let p = &d[k * n..]; Side { map: (0..CELLS).map(|i| (p[i * 2] as u16) << 8 | p[i * 2 + 1] as u16).collect(), dots: p[CELLS * 2..CELLS * 2 + W * H * 4].chunks(4).map(|c| [c[0], c[1], c[2], c[3]]).collect(), led: p[CELLS * 2 + W * H * 4..n].chunks(2).map(|c| (c[0] as u16) << 8 | c[1] as u16).collect() } };
        let mut normal = [0; 3]; for (i, v) in d[2 * n..2 * n + 48].iter().enumerate() { normal[i % 3] += *v as u32; }
        Look { side: [side(0), side(1)], normal, worn: vec![0; W * H], grains: vec![], men: [Skater::default(); 12], flash: vec![], dice: 0x2545_f491, t: 0, period: 255, score: 0, cheer: 0, fig: vec![0; 256 * 224], on: true, seen: false, turned: false, boards: Boards::new(&d[2 * n + 48..]), goals: [0; 2], scorer: 0 }
    }
    fn roll(&mut self, n: u32) -> u32 { let mut d = self.dice; d ^= d << 13; d ^= d >> 17; d ^= d << 5; self.dice = d; (d >> 8) % n }
    fn part(&mut self) -> f32 { self.roll(1024) as f32 / 1024.0 }

    /// Follows the skaters: marks in the ice, spray when they stop hard. Once for every picture.
    pub fn step(&mut self, m: &M) {
        self.t = self.t.wrapping_add(1);
        let w = |a: usize| (m.ram[a] as i16) << 8 | m.ram[a + 1] as i16; let fine = |a: usize| w(a) as f32 + (w(a + 2) as u16) as f32 / 65536.0;
        let period = m.ram[0xc467]; if period != self.period { self.period = period; self.worn.fill(0); self.grains.clear(); }
        let score = m.ram[0xc6d5] as u32 + m.ram[0xca3f] as u32; if score > self.score { self.cheer = 420; } self.score = score; self.cheer = self.cheer.saturating_sub(1);
        let goals = [m.ram[0xc6d5], m.ram[0xca3f]]; if goals[0] > self.goals[0] { self.scorer = 0; } else if goals[1] > self.goals[1] { self.scorer = 1; } self.goals = goals;
        let at = |a: usize| (w(a) as u16 as u32) << 16 | w(a + 2) as u16 as u32;
        self.boards.step(Match { home: at(0xc6ec), away: at(0xca50), goals, scorer: self.scorer, cheer: self.cheer });
        self.turned = m.ram[0xc2f4] & 16 != 0;
        for i in 0..12 {
            let a = 0xb04a + i * 0x80; let (x, y) = (192.0 + fine(a), 368.0 - fine(a + 0x14)); let s = self.men[i];
            let (dx, dy) = (x - s.x, y - s.y); let mut n = Skater { x, y, vx: s.vx, vy: s.vy, known: true, rest: s.rest.saturating_sub(1), bite: s.bite };
            if !s.known || dx * dx + dy * dy > 64.0 { n.vx = 0.0; n.vy = 0.0; self.men[i] = n; continue; }
            n.vx += (dx - n.vx) * 0.16; n.vy += (dy - n.vy) * 0.16;
            let (before, now) = (root(n.vx * n.vx + n.vy * n.vy), root(dx * dx + dy * dy));
            if before > 0.75 && n.rest == 0 && (dx - n.vx) * (dx - n.vx) + (dy - n.vy) * (dy - n.vy) > 0.25 && now < before + 0.2 {
                n.rest = 14;
                for _ in 0..9 { let (p, q, r, u) = (self.part(), self.part(), self.part(), self.part()); if self.grains.len() < 240 {
                    self.grains.push(Grain { x: x + p * 8.0 - 4.0, y: y + q * 3.0 - 1.0, z: 0.5, vx: n.vx * (0.5 + r) + p * 1.0 - 0.5, vy: n.vy * (0.4 + r * 0.7) + q * 0.6 - 0.3, vz: 0.35 + u * 0.95, left: 16 + (q * 14.0) as u8 }); } }
            }
            // two blades, each biting for a while and then gliding
            if now > 0.35 { for k in 0..2 {
                n.bite[k] -= 1; if n.bite[k] < -40 { n.bite[k] = 12 + self.roll(34) as i8; } if n.bite[k] < 0 { if self.roll(24) == 0 { n.bite[k] = -40; } continue; }
                let foot = if k == 0 { -3.0f32 } else { 3.0 }; let (lx, ly) = (-dy / now * foot, dx / now * foot * 0.6); let far = dx.abs().max(dy.abs()) as i32 + 1;
                for q in 0..far { let r = q as f32 / far as f32; let (px, py) = ((s.x + dx * r + lx) as usize, (s.y + dy * r + ly) as usize); if px < W && py < H { let p = &mut self.worn[py * W + px]; *p = p.saturating_add(1).min(3); } }
            } }
            self.men[i] = n;
        }
        for _ in 0..110 { let p = self.roll((W * H) as u32) as usize; self.worn[p] = self.worn[p].saturating_sub(1); }
        for g in &mut self.grains { g.x += g.vx; g.y += g.vy; g.z += g.vz; g.vz -= 0.085; g.vx *= 0.94; g.vy *= 0.94; if g.z < 0.0 { g.z = 0.0; g.vz = 0.0; g.vx *= 0.6; g.vy *= 0.6; } g.left -= 1; }
        self.grains.retain(|g| g.left > 0);
        for f in &mut self.flash { f.2 -= 1; } self.flash.retain(|f| f.2 > 0);
        let often = if self.cheer > 0 { 4 } else { 34 };
        if self.roll(often) == 0 { for _ in 0..12 { let (x, y) = (self.roll(W as u32) as usize, self.roll(H as u32) as usize); if self.side[self.turned as usize].dots[y * W + x][3] & 15 == 2 { self.flash.push((x as i32, y as i32, 6)); break; } } }
    }
    /// The close views of the ice, as behind the score board, get the new ice's colours.
    fn close(&self, m: &M, out: &mut [u32], wide: usize) {
        let c = m.video.col[m.video.set[7] as usize & 63]; let (r, g, b) = ((c >> 1 & 7) as u32, (c >> 5 & 7) as u32, (c >> 9 & 7) as u32);
        if g < 2 || r > g.min(4) || (r == g && g == b) { return; } // the colours come one after the other when a picture fades in
        let old = (r * 255 / 7) << 16 | (g * 255 / 7) << 8 | b * 255 / 7;
        const TONE: [[u32; 3]; 5] = [[130, 186, 218], [156, 206, 230], [182, 224, 241], [208, 240, 250], [236, 252, 255]]; const DOT: [i32; 16] = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
        for y in 0..224usize { for x in 0..wide { let p = &mut out[y * wide + x]; if *p != old { continue; }
            let (dx, dy) = ((x as i32 % 128 - 64).abs(), (y as i32 % 64 - 40).abs()); let l = (330 - dx * 3 - dy * 5).clamp(90, 330) + (x as i32 * 3 + y as i32 * 7) % 61 / 6;
            let t = TONE[(((l + DOT[y % 4 * 4 + x % 4] * 5 - 38) / 100).clamp(0, 4)) as usize];
            *p = (t[0] * r / 4) << 16 | (t[1] * g / 7) << 8 | t[2] * b / 7; } }
    }
    /// Draws one picture; the size it returns is its width.
    pub fn draw(&mut self, m: &M, out: &mut [u32]) -> usize {
        let v = &m.video; self.seen = false;
        if !self.on || v.set[12] & 1 != 0 || v.set[1] & 0x40 == 0 || v.set[16] != 1 || v.set[11] & 7 != 0 { return v.draw(out); }
        let base = (v.set[4] as usize & 7) << 13; let hs = (v.set[13] as usize & 0x3f) << 10;
        let left = 0usize.wrapping_sub(v.word(hs + 2)) & 511; let top = v.vs[1] as usize & 255;
        // which stretch of the rink is on show, and from which end it is seen
        let mut best = (0, 0, 0);
        for s in 0..2 { for k in 0..3 { let mut n = 0;
            for r in 0..28 { let y = top / 8 + r + k * 32; if y >= 85 { break; } for c in 0..32 { let x = (left / 8 + c) & 63; if x < 48 && v.word(base + ((y & 31) * 64 + x) * 2) as u16 == self.side[s].map[y * 48 + x] { n += 1; } } }
            if n > best.0 { best = (n, s, k); }
        } }
        if best.0 < 300 { let w = v.draw(out); self.close(m, out, w); return w; }
        self.seen = true; let (side, up) = (&self.side[best.1], best.2 * 256 + top);
        let pal: Vec<[i32; 3]> = v.col.iter().map(|c| { let f = |v: u16| (v & 7) as i32 * 255 / 7; [f(c >> 1), f(c >> 5), f(c >> 9)] }).collect();
        // the new picture fades in and out with the game's own colours
        let mut sum = [0i32; 3]; for c in &pal[..16] { for i in 0..3 { sum[i] += c[i]; } }
        let fade = [0, 1, 2].map(|i| (sum[i] * 256 / self.normal[i].max(1) as i32).min(290)); let plain = fade.iter().all(|f| (250..262).contains(f));
        let (aset, wn) = ((v.set[2] as usize & 0x38) << 10, (v.set[3] as usize & 0x3e) << 10); let ha = v.word(hs); let va = v.vs[0] as usize;
        let sp = (v.set[5] as usize & 0x7f) << 9;
        self.fig.fill(0); let mut line = [0u16; 320];
        for y in 0..224 { line.fill(0); v.figures(sp, y, 256, &mut line); self.fig[y * 256..y * 256 + 256].copy_from_slice(&line[..256]); }
        // what the ice mirrors: every skater, upside down under the skates
        let place = |x: f32, y: f32| { let (x, y) = if best.1 == 1 { (384.0 - x, 736.0 - y) } else { (x, y) }; (x as i32 - left as i32, y as i32 - up as i32) };
        let mut mirror = vec![0u16; 256 * 224]; let mut dark = vec![0u8; 256 * 224];
        for s in &self.men { let (x, y) = place(s.x, s.y); let y = y + 1;
            for i in 0..20i32 { let d = y + i; let f = y - 1 - i * 3 / 2; if !(0..224).contains(&d) || !(0..224).contains(&f) { continue; }
                for k in -16..=16i32 { let px = x + k + if i > 4 && (i / 2 + self.t as i32 / 12) % 4 == 0 { 1 } else { 0 }; if !(0..256).contains(&px) || !(0..256).contains(&(x + k)) { continue; } let c = self.fig[f as usize * 256 + (x + k) as usize]; if c & 63 >= 32 { let p = d as usize * 256 + px as usize; mirror[p] = c | ((20 - i) as u16) << 9; } } }
            for j in -3..=3i32 { for k in -9..=9i32 { if k * k + j * j * 9 <= 81 { let (px, py) = (x + k, y + j); if (0..256).contains(&px) && (0..224).contains(&py) { dark[py as usize * 256 + px as usize] = 1; } } } }
        }
        let lit: Vec<Vec<[u8; 3]>> = (0..EACH).map(|b| self.boards.show(best.1, b)).collect();
        let wv = v.set[18] as usize & 31; let wh = (v.set[17] as usize & 31) * 16;
        for y in 0..224usize {
            let wy = if v.set[18] & 128 != 0 { y / 8 >= wv } else { y / 8 < wv };
            for x in 0..256usize {
                let win = wy || if v.set[17] & 128 != 0 { x >= wh } else { x < wh };
                let (ta, da) = if win { let t = v.word(wn + (y / 8 * 32 + x / 8) * 2); (t, v.dot(t, x & 7, y & 7)) } else { let (px, py) = (x.wrapping_sub(ha) & 511, (y + va) & 255); let t = v.word(aset + (py / 8 * 64 + px / 8) * 2); (t, v.dot(t, px & 7, py & 7)) };
                let (rx, ry) = ((x + left) & 511, y + up); let tb = v.word(base + ((ry / 8 & 31) * 64 + rx / 8) * 2); let db = v.dot(tb, rx & 7, ry & 7);
                let f = self.fig[y * 256 + x]; let (hi_a, hi_b) = (ta & 0x8000 != 0 && da != 0, tb & 0x8000 != 0 && db != 0);
                let pick = if f & 256 != 0 { Some(f as usize & 63) } else if hi_a { Some(ta >> 9 & 48 | da as usize) } else if hi_b { None } else if f != 0 { Some(f as usize & 63) } else if da != 0 { Some(ta >> 9 & 48 | da as usize) } else { None };
                let c = if let Some(c) = pick { pal[c] } else if rx >= W || ry >= H || side.map[ry / 8 * 48 + rx / 8] != tb as u16 { pal[if db != 0 { tb >> 9 & 48 | db as usize } else { v.set[7] as usize & 63 }] } else {
                    let mut d = side.dots[ry * W + rx];
                    if tb & 0x4000 != 0 && db != 0 { pal[tb >> 9 & 48 | db as usize] } else { // the badge in the middle and the teams on their benches
                        if d[3] & 15 == 2 && ry > 0 { // somebody gets up
                            let who = (rx / 10) as u32 * 7919 + (ry / 11) as u32 * 104729; let beat = (self.t + (who >> 3) % 97) / if self.cheer > 0 { 9 } else { 26 };
                            if (who ^ beat.wrapping_mul(2654435761)) >> 7 & 15 < if self.cheer > 0 { 9 } else { 1 } && ry + 1 < H { let e = side.dots[(ry + 1) * W + rx]; if e[3] & 15 == 2 { d = [e[0], e[1], e[2], 2]; } }
                        }
                        let mut c = [d[0] as i32, d[1] as i32, d[2] as i32];
                        let e = side.led[ry * W + rx] as usize; // a dot of a board of lights, or its shine on the ice
                        if e != 0 { let l = lit[(e >> 13) - 1][(e >> 9 & 15) * LONG + (e & 255)]; if l != [0; 3] { let l = [l[0] as i32, l[1] as i32, l[2] as i32]; c = if d[3] & 15 == 1 { mix(c, l, (d[3] >> 4) as i32 * 26) } else { l }; } }
                        if d[3] & 15 == 1 {
                            let (wx, wy) = if best.1 == 1 { (W - 1 - rx, (736 - ry as i32).clamp(0, H as i32 - 1) as usize) } else { (rx, ry) };
                            match self.worn[wy * W + wx] { 0 => (), 1 => c = mix(c, [240, 252, 255], 78), 2 => c = mix(c, [246, 254, 255], 118), _ => c = mix(c, [252, 255, 255], 160) }
                            // a gleam that slides over the ice as the view moves
                            let g = (rx + ry + 1024 - (left & 511) / 2 - up / 2) % 210; if (g < 15 || (g > 21 && g < 26)) && (g & 1 == ry & 1 || (3..12).contains(&g)) { c = mix(c, [255, 255, 255], 44); }
                            let r = mirror[y * 256 + x]; let near = dark[y * 256 + x] != 0;
                            if r != 0 { c = mix(c, pal[r as usize & 63], 26 + (r >> 9) as i32 * 5); } else if near { c = mix(c, [40, 84, 132], 58); }
                        }
                        if plain { c } else { [c[0] * fade[0] / 256, c[1] * fade[1] / 256, c[2] * fade[2] / 256] }
                    }
                };
                // through the near glass everybody stays visible
                let c = if hi_b && !hi_a && f & 319 != 0 && f & 256 == 0 && (db == 1 || db == 2) && pick.is_none() { mix(c, pal[f as usize & 63], 170) } else { c };
                out[y * 256 + x] = (c[0].clamp(0, 255) as u32) << 16 | (c[1].clamp(0, 255) as u32) << 8 | c[2].clamp(0, 255) as u32;
            }
        }
        let clear = |x: i32, y: i32| -> bool { // nothing of the score boards in the way
            if !(0..256).contains(&x) || !(0..224).contains(&y) { return false; } let (x, y) = (x as usize, y as usize);
            let win = (if v.set[18] & 128 != 0 { y / 8 >= wv } else { y / 8 < wv }) || if v.set[17] & 128 != 0 { x >= wh } else { x < wh };
            let (t, d) = if win { let t = v.word(wn + (y / 8 * 32 + x / 8) * 2); (t, v.dot(t, x & 7, y & 7)) } else { let (px, py) = (x.wrapping_sub(ha) & 511, (y + va) & 255); let t = v.word(aset + (py / 8 * 64 + px / 8) * 2); (t, v.dot(t, px & 7, py & 7)) };
            let _ = t; d == 0
        };
        if plain {
            for g in &self.grains { let (x, y) = place(g.x, g.y); let q = y - g.z as i32; let c = if g.left > 12 { 0xffffff } else { 0xdcf4ff };
                if clear(x, q) { out[q as usize * 256 + x as usize] = c; } if g.left > 18 && clear(x + 1, q) { out[q as usize * 256 + x as usize + 1] = 0xe8f8ff; } }
            for f in &self.flash { let (x, y) = (f.0 - left as i32, f.1 - up as i32); let far: i32 = match f.2 { 6 => 1, 5 | 4 => 3, 3 => 2, _ => 1 };
                for j in -far..=far { for i in -far..=far { if (i == 0 || j == 0 || i.abs() + j.abs() <= far / 2 + 1) && clear(x + i, y + j) { out[(y + j) as usize * 256 + (x + i) as usize] = if i.abs() + j.abs() <= 1 { 0xffffff } else { 0xcfe6ff }; } } } }
        }
        256
    }
}
