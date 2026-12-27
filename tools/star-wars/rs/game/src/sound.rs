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
}
impl Sound {
    pub fn new() -> Sound { Sound { orders: Vec::new(), left: [0; 4], held: [false; 4], on: 0 } }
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
