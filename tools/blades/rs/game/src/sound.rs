//! The orders of the game's music and effects to the sound maker.
use alloc::vec::Vec;
const LENGTH: [u8; 32] = [10, 254, 20, 2, 40, 4, 80, 6, 160, 8, 60, 10, 14, 12, 26, 14, 12, 16, 24, 18, 48, 20, 96, 22, 192, 24, 72, 26, 16, 28, 32, 30];
#[derive(Clone)]
pub struct Sound {
    /// (what, value) since the last picture
    pub orders: Vec<(u8, u8)>,
    left: [u8; 4],
    held: [bool; 4],
    on: u8,
    /// what a voice just said: the loudspeaker's places one after the other, and how many clocks each one lasts
    pub voice: Option<(Vec<u8>, u32)>,
}
impl Sound {
    pub fn new() -> Sound { Sound { orders: Vec::new(), left: [0; 4], held: [false; 4], on: 0, voice: None } }
    pub fn order(&mut self, what: u8, v: u8) {
        self.orders.push((what, v));
        let i = (what >> 2) as usize;
        match what {
            0..=15 => match what & 3 { 0 => self.held[i] = v & if i == 2 { 0x80 } else { 0x20 } != 0, 3 => if self.on >> i & 1 != 0 { self.left[i] = LENGTH[v as usize >> 3] }, _ => {} },
            0x15 => { self.on = v; for i in 0..4 { if v >> i & 1 == 0 { self.left[i] = 0 } } }
            0x17 if v & 0x80 != 0 => self.half(),
            _ => {}
        }
    }
    /// which voices still sound
    pub fn playing(&self) -> u8 { (0..4).map(|i| ((self.left[i] > 0) as u8) << i).sum() }
    pub fn half(&mut self) { for i in 0..4 { if self.left[i] > 0 && !self.held[i] { self.left[i] -= 1 } } }
}

/// The console's sound maker: two square tones, a triangle, noise. Turns the orders into samples.
pub struct Synth {
    r: [u8; 24],
    on: u8,
    left: [u8; 4],
    /// envelopes of the squares and the noise: begin again, place, waiting
    env: [(bool, u8, u8); 4],
    /// the slides of the two squares: begin again, waiting
    slide: [(bool, u8); 2],
    period: [u16; 2],
    /// how long the triangle still sounds, begin again
    line: (u8, bool),
    place: [f32; 4],
    register: u16,
    step: f32,
    rate: f64,
    quarter: f64,
    turn: u8,
    low: f32,
    last: [f32; 2],
    high: [f32; 2],
    /// recorded sounds: place in the data, bytes left, byte, bits left, time
    note: (usize, u32, u8, u8, f32),
    level: i32,
    voice: Vec<u8>,
    spoken: f64,
    pace: f64,
    /// sounds of this version beside the game's: which, how long already in samples, how loud
    more: [(u8, u32, f32); 4], grain: u32, hiss: f32,
}
/// thud on the boards, rattle of the glass, glass breaks, the bar rings
pub const THUD: u8 = 40; pub const RATTLE: u8 = 41; pub const CRASH: u8 = 42; pub const CLANG: u8 = 43;
const DUTY: [u8; 4] = [0b0000_0010, 0b0000_0110, 0b0001_1110, 0b1111_1001];
const HISS: [u16; 16] = [4, 8, 14, 30, 60, 88, 118, 148, 188, 236, 354, 472, 708, 944, 1890, 3778];
const FINE: usize = 8;
const BEAT: [u16; 16] = [398, 354, 316, 298, 276, 236, 210, 198, 176, 148, 132, 118, 98, 78, 66, 50];
impl Synth {
    pub fn new(rate: f64) -> Synth {
        Synth { r: [0; 24], on: 0, left: [0; 4], env: [(false, 0, 0); 4], slide: [(false, 0); 2], period: [0; 2], line: (0, false), place: [0.0; 4], register: 1,
            step: (1_662_607.0 / rate / FINE as f64) as f32, rate, quarter: 0.0, turn: 0, low: 0.0, last: [0.0; 2], high: [0.0; 2], note: (0, 0, 0, 0, 0.0), level: 0, voice: Vec::new(), spoken: 0.0, pace: 0.0, more: [(0, 0, 0.0); 4], grain: 0x9d2c, hiss: 0.0 }
    }
    /// a voice begins
    pub fn speak(&mut self, voice: Vec<u8>, clocks: u32) { self.voice = voice; self.spoken = 0.0; self.pace = 1_662_607.0 / clocks as f64 / self.rate }
    pub fn order(&mut self, (what, v): (u8, u8)) {
        if what >= THUD { let k = (0..4).min_by_key(|k| if self.more[*k].0 == 0 { 0 } else { 1 + u32::MAX / 2 - self.more[*k].1.min(1 << 20) }).unwrap_or(0); self.more[k] = (what, 0, v as f32 / 255.0); return }
        if what > 23 { return }
        self.r[what as usize] = v;
        let i = (what >> 2) as usize;
        match what {
            0..=15 => match (i, what & 3) {
                (0 | 1, 1) => self.slide[i].0 = true,
                (0 | 1, 2) => self.period[i] = self.period[i] & 0x700 | v as u16,
                (_, 3) => {
                    if self.on >> i & 1 != 0 { self.left[i] = LENGTH[v as usize >> 3] }
                    if i < 2 { self.period[i] = self.period[i] & 0xff | (v as u16 & 7) << 8; self.place[i] = 0.0 }
                    if i == 2 { self.line.1 = true } else { self.env[i].0 = true }
                }
                _ => {}
            },
            0x11 => self.level = v as i32 & 127,
            0x15 => {
                self.on = v;
                for i in 0..4 { if v >> i & 1 == 0 { self.left[i] = 0 } }
                if v & 16 == 0 { self.note.1 = 0 } else if self.note.1 == 0 { self.note.0 = 0x1c000 + self.r[18] as usize * 64; self.note.1 = self.r[19] as u32 * 16 + 1 }
            }
            0x17 => { self.turn = 0; self.quarter = 0.0; if v & 0x80 != 0 { self.tick(true) } }
            _ => {}
        }
    }
    /// where a slide would take this square; above 0x7ff it is silent
    fn target(&self, i: usize) -> u16 {
        let (s, p) = (self.r[i * 4 + 1], self.period[i]);
        let d = p >> (s & 7);
        if s & 8 != 0 { p.saturating_sub(d + (i == 0) as u16) } else { p + d }
    }
    fn tick(&mut self, half: bool) {
        for i in [0, 1, 3] {
            let c = self.r[i * 4]; let e = &mut self.env[i];
            if e.0 { *e = (false, 15, c & 15) } else if e.2 > 0 { e.2 -= 1 } else { e.2 = c & 15; if e.1 > 0 { e.1 -= 1 } else if c & 0x20 != 0 { e.1 = 15 } }
        }
        if self.line.1 { self.line.0 = self.r[8] & 0x7f } else if self.line.0 > 0 { self.line.0 -= 1 }
        if self.r[8] & 0x80 == 0 { self.line.1 = false }
        if !half { return }
        for i in 0..4 { if self.left[i] > 0 && self.r[i * 4] & if i == 2 { 0x80 } else { 0x20 } == 0 { self.left[i] -= 1 } }
        for i in 0..2 {
            let s = self.r[i * 4 + 1];
            if self.slide[i].1 == 0 && s & 0x80 != 0 && s & 7 != 0 && self.period[i] >= 8 { let t = self.target(i); if t <= 0x7ff { self.period[i] = t } }
            if self.slide[i].1 == 0 || self.slide[i].0 { self.slide[i] = (false, s >> 4 & 7) } else { self.slide[i].1 -= 1 }
        }
    }
    /// the sounds of this version, square and noisy like the rest
    fn extra(&mut self) -> f32 {
        let mut o = 0.0; let rate = self.rate as f32;
        for k in 0..4 { let (what, n, loud) = self.more[k]; if what == 0 { continue }
            let t = n as f32 / rate; self.more[k].1 += 1;
            if n % ((rate / 11000.0) as u32).max(1) == 0 { let mut d = self.grain; d ^= d << 13; d ^= d >> 17; d ^= d << 5; self.grain = d; self.hiss = if d & 256 != 0 { 1.0 } else { -1.0 } }
            let tone = |f: f32| { let p = t * f; if p - (p as i32) as f32 > 0.5 { 1.0 } else { -1.0 } };
            // steps, as the console's own envelopes have them
            let fade = |long: f32| ((1.0 - t / long).max(0.0) * 15.0) as i32 as f32 / 15.0;
            let (v, long) = match what {
                THUD => (tone(110.0 - 380.0 * t.min(0.16)) * 0.55 * fade(0.16) + self.hiss * 0.35 * fade(0.05), 0.16),
                RATTLE => { let q = t * 26.0; let q = q - (q as i32) as f32; (self.hiss * 0.4 * fade(0.3) * if q < 0.45 { 1.0 } else { 0.25 } + tone(2350.0) * 0.12 * fade(0.2), 0.3) }
                CRASH => { let g = (t * 34.0) as u32; let f = 1900.0 + (g.wrapping_mul(2654435761) >> 22) as f32 * 2.6; let q = t * 34.0 - g as f32; (self.hiss * 0.6 * fade(0.35) + tone(f) * 0.24 * fade(1.0) * (1.0 - q), 1.0) }
                _ => ((tone(1318.0) + tone(1976.0) * 0.6) * 0.3 * fade(0.45), 0.45),
            };
            if t > long { self.more[k].0 = 0 } else { o += v * loud }
        }
        o * 0.42
    }
    fn loud(&self, i: usize) -> f32 { let c = self.r[i * 4]; if self.left[i] == 0 { 0.0 } else if c & 0x10 != 0 { (c & 15) as f32 } else { self.env[i].1 as f32 } }
    /// One sample, -1 to 1.
    pub fn sample(&mut self) -> f32 {
        self.quarter += 200.0;
        if self.quarter >= self.rate {
            self.quarter -= self.rate;
            let five = self.r[23] & 0x80 != 0;
            self.turn = (self.turn + 1) % if five { 5 } else { 4 };
            if five { if self.turn != 4 { self.tick(self.turn == 2 || self.turn == 0) } } else { self.tick(self.turn & 1 == 0) }
        }
        let mut v = [0.0f32; 4];
        let mut pace = [0.0f32; 4];
        for i in 0..2 { if self.period[i] >= 8 && self.target(i) <= 0x7ff { v[i] = self.loud(i) } pace[i] = self.step / (2.0 * (self.period[i] as f32 + 1.0)) }
        let three = self.r[10] as u16 | (self.r[11] as u16 & 7) << 8;
        // so high that nobody can hear it: it stands still instead of whistling
        if self.left[2] > 0 && self.line.0 > 0 && three >= 2 { pace[2] = self.step / (three as f32 + 1.0) }
        v[3] = self.loud(3);
        pace[3] = self.step / HISS[(self.r[14] & 15) as usize] as f32;
        if self.spoken < self.voice.len() as f64 { self.level = self.voice[self.spoken as usize] as i32; self.spoken += self.pace; if self.spoken >= self.voice.len() as f64 { self.voice.clear() } }
        self.note.4 += self.step * FINE as f32 / BEAT[(self.r[16] & 15) as usize] as f32;
        while self.note.4 >= 1.0 {
            self.note.4 -= 1.0;
            let n = &mut self.note;
            if n.3 == 0 && n.1 > 0 { n.2 = crate::state::DATA[n.0]; n.0 = if n.0 == 0x1ffff { 0x18000 } else { n.0 + 1 }; n.1 -= 1; n.3 = 8 }
            if n.3 > 0 { let l = self.level + if n.2 & 1 != 0 { 2 } else { -2 }; if (0..128).contains(&l) { self.level = l } n.2 >>= 1; n.3 -= 1 }
        }
        let recorded = self.level as f32 / 22638.0;
        let mut sum = 0.0;
        for _ in 0..FINE {
            let mut o = [0.0f32; 4];
            for i in 0..2 {
                self.place[i] += pace[i]; if self.place[i] >= 8.0 { self.place[i] -= 8.0 * ((self.place[i] / 8.0) as i32) as f32 }
                if DUTY[(self.r[i * 4] >> 6) as usize] >> (self.place[i] as u32 & 7) & 1 != 0 { o[i] = v[i] }
            }
            self.place[2] += pace[2]; if self.place[2] >= 32.0 { self.place[2] -= 32.0 * ((self.place[2] / 32.0) as i32) as f32 }
            let t = self.place[2] as i32 & 31;
            o[2] = if t < 16 { 15 - t } else { t - 16 } as f32;
            self.place[3] += pace[3];
            while self.place[3] >= 1.0 {
                self.place[3] -= 1.0;
                let r = self.register; let n = (r ^ r >> if self.r[14] & 0x80 != 0 { 6 } else { 1 }) & 1;
                self.register = r >> 1 | n << 14;
            }
            if self.register & 1 == 0 { o[3] = v[3] }
            let (a, b) = (o[0] + o[1], o[2] / 8227.0 + o[3] / 12241.0 + recorded);
            sum += if a > 0.0 { 95.88 / (8128.0 / a + 100.0) } else { 0.0 } + if b > 0.0 { 159.79 / (1.0 / b + 100.0) } else { 0.0 };
        }
        // the console let neither the very high nor the constant part through
        self.low += (sum / FINE as f32 - self.low) * 0.82;
        let mut s = self.low;
        for (i, k) in [0.9951f32, 0.9988].into_iter().enumerate() { let h = s - self.last[i] + k * self.high[i]; self.last[i] = s; self.high[i] = h; s = h }
        let e = if self.more.iter().any(|m| m.0 != 0) { self.extra() } else { 0.0 }; (s * 1.5 + e).clamp(-1.0, 1.0)
    }
}
