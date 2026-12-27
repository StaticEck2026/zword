//! hear STAGE SECONDS OUT: goes to a stage (9999: from the start) and writes what one hears (16 bit, 48000 a second)
use sw_game::{Game, Host, Input, Screen, Sound, Synth};
struct E { f: u32, stage: usize, n: u32, phase: u8, at: u32, s: Synth, part: f64, out: Vec<u8>, file: String, orders: usize }
impl Host for E {
    fn look(&mut self, ram: &mut [u8; 0x800], _: &mut [u8; 0x2000]) {
        if self.stage == 9999 { self.phase = 2; return }
        if self.phase == 0 && ram[0x31c] == 1 && ram[0x1a] > 30 { ram[0x494] = 0x43; self.phase = 1 }
        else if self.phase == 1 && ram[0x300] == 6 { ram[0x300] = self.stage as u8; self.phase = 2; self.at = self.f }
    }
    fn show(&mut self, _: &mut Screen, sound: &mut Sound) -> Input {
        self.f += 1; self.orders += sound.orders.len();
        for o in sound.orders.drain(..) { self.s.order(o) }
        self.part += 48000.0 / 60.0988; let n = self.part as usize; self.part -= n as f64;
        for _ in 0..n { let v = self.s.sample(); if self.phase == 2 { self.out.extend(((v * 32000.0) as i16).to_le_bytes()) } }
        if self.phase == 2 && self.f - self.at > self.n * 60 { std::fs::write(&self.file, &self.out).unwrap(); eprintln!("{} orders", self.orders); std::process::exit(0) }
        Input { start: self.stage != 9999 && self.f % 40 < 3 && self.phase < 2 && self.f > 60 && self.phase == 0, ..Input::default() }
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let mut g = Box::new(Game::new(Box::new(E { f: 0, stage: a[1].parse().unwrap(), n: a[2].parse().unwrap(), phase: 0, at: 0, s: Synth::new(48000.0), part: 0.0, out: vec![], file: a[3].clone(), orders: 0 })));
    sw_game::inside::reset(&mut g);
}
