//! The sound: three tones and one noise.
use alloc::vec::Vec;

/// What the music and effects routines asked for since the last picture.
pub struct Sound { pub orders: Vec<u8> }
impl Default for Sound {
    fn default() -> Self { Sound::new() }
}
impl Sound {
    pub fn new() -> Sound { Sound { orders: Vec::with_capacity(256) } }
    pub fn send(&mut self, order: u8) { if self.orders.len() < 65536 { self.orders.push(order) } }
}

/// Turns the orders into samples.
pub struct Synth {
    length: [i32; 3],
    noise: u8,
    loudness: [usize; 4],
    left: [i32; 4],
    up: [bool; 4],
    register: u16,
    chosen: u8,
    volumes: [f32; 16],
    step: f64,
    phase: f64,
    last: f32,
    high: f32,
}
/// The tones are counted in this many steps per second.
const STEPS: f64 = 3546893.0 / 16.0;
impl Synth {
    pub fn new(rate: f64) -> Synth {
        let mut volumes = [0.0; 16];
        // each step is 2 decibels quieter; the last one is silence
        let mut v = 1.0f64;
        for i in 0..15 { volumes[i] = v as f32; v *= 0.794_328_234_724_281_5 }
        Synth { length: [0; 3], noise: 0, loudness: [15; 4], left: [0; 4], up: [true; 4], register: 0x8000, chosen: 0, volumes, step: STEPS / rate, phase: 0.0, last: 0.0, high: 0.0 }
    }
    pub fn order(&mut self, v: u8) {
        if v & 0x80 != 0 { self.chosen = v >> 4 & 7 }
        let c = (self.chosen >> 1) as usize;
        if self.chosen & 1 != 0 { self.loudness[c] = (v & 15) as usize }
        else if c == 3 { self.noise = v & 7; self.register = 0x8000 }
        else if v & 0x80 != 0 { self.length[c] = self.length[c] & 0x3f0 | (v & 15) as i32 }
        else { self.length[c] = self.length[c] & 15 | (v as i32 & 63) << 4 }
    }
    /// One sample, -1 to 1.
    pub fn sample(&mut self) -> f32 {
        self.phase += self.step;
        let n = self.phase as i32;
        self.phase -= n as f64;
        let mut sum = 0.0;
        for _ in 0..n {
            for c in 0..3 {
                if self.length[c] < 2 { self.up[c] = true }
                else {
                    self.left[c] -= 1;
                    if self.left[c] <= 0 { self.left[c] = self.length[c]; self.up[c] = !self.up[c] }
                }
                let v = self.volumes[self.loudness[c]];
                sum += if self.up[c] { v } else { -v };
            }
            self.left[3] -= 1;
            if self.left[3] <= 0 {
                self.left[3] = match self.noise & 3 { 3 => self.length[2].max(1), r => 16 << r };
                self.up[3] = !self.up[3];
                if self.up[3] {
                    let r = self.register;
                    let new = if self.noise & 4 != 0 { (r ^ r >> 3) & 1 } else { r & 1 };
                    self.register = r >> 1 | new << 15;
                }
            }
            let v = self.volumes[self.loudness[3]];
            sum += if self.register & 1 != 0 { v } else { -v };
        }
        if n > 0 { sum /= n as f32 }
        // takes away the constant part, as the console's output did
        self.high = sum - self.last + 0.9985 * self.high;
        self.last = sum;
        (self.high * 0.2).clamp(-1.0, 1.0)
    }
}
