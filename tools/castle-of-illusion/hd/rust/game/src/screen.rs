//! The picture: a map of 32 x 28 tiles, up to 64 sprites, 32 colours out of 64.
use alloc::vec::Vec;

pub const WIDTH: usize = 256;
pub const HEIGHT: usize = 192;

/// What the next bytes are for.
#[derive(Clone, Copy, PartialEq)]
enum Place { Pictures, Colours }

pub struct Screen {
    /// 448 tiles of 32 bytes, then the map (0x3800) and the sprites (0x3f00)
    pub memory: [u8; 0x4000],
    pub colours: [u8; 32],
    /// 0: which parts stand still; 1: shown or black, tall sprites; 8: moved right; 9: moved up; 10: status bar stands still
    pub settings: [u8; 16],
    place: Place,
    at: u16,
    next: u8,
    /// positions for every 8 lines, used by the scenes that scroll in strips
    pub strips: [u8; 24],
    pub in_strips: bool,
    /// the status bar at the bottom stands still in this picture
    pub bar: bool,
    /// show every figure; the console left out what came after the eighth sprite in a line, and figures flickered
    pub all_figures: bool,
    /// the new, wide picture (320 x 180), empty where there is none; the two upper bits of a dot say how far away it is
    pub wide: Vec<u8>,
}
/// room for the larger of the two kinds of picture
pub const MOST: usize = 320 * 192;

impl Default for Screen {
    fn default() -> Self { Screen::new() }
}

impl Screen {
    pub fn new() -> Screen {
        Screen { memory: [0; 0x4000], colours: [0; 32], settings: [0; 16], place: Place::Pictures, at: 0, next: 0, strips: [0; 24], in_strips: false, bar: false, all_figures: false, wide: Vec::new() }
    }

    /// Says where the next bytes go, or changes a setting.
    pub fn go_to(&mut self, low: u8, high: u8) {
        self.at = (high as u16 & 0x3f) << 8 | low as u16;
        match high >> 6 {
            3 => self.place = Place::Colours,
            2 => {
                self.settings[(high & 15) as usize] = low;
                if high & 15 == 10 { self.bar = low == 0x9f }
                self.place = Place::Pictures
            }
            1 => self.place = Place::Pictures,
            // for reading: the first byte is fetched at once. One place in the game writes after this, one byte further on.
            _ => { self.place = Place::Pictures; self.get(); }
        }
    }
    pub fn put(&mut self, v: u8) {
        match self.place {
            Place::Colours => self.colours[(self.at & 31) as usize] = v,
            Place::Pictures => self.memory[(self.at & 0x3fff) as usize] = v,
        }
        self.at = (self.at + 1) & 0x3fff;
    }
    pub fn get(&mut self) -> u8 {
        let v = core::mem::replace(&mut self.next, self.memory[(self.at & 0x3fff) as usize]);
        self.at = (self.at + 1) & 0x3fff;
        v
    }

    fn moved_right(&self, line: usize) -> u8 {
        // the credits scroll as one piece
        if line < 16 && self.settings[0] & 0x40 != 0 { return 0 }
        if self.settings[0] & 0x10 == 0 { return self.settings[8] }
        if self.in_strips { return if line < 8 { self.settings[8] } else { self.strips[line / 8] } }
        if self.bar && line >= 160 { 0 } else { self.settings[8] }
    }

    /// Draws whichever picture is due and gives its size: 320 x 180 for the new look, else 256 x 192.
    pub fn paint(&self, picture: &mut [u8; MOST]) -> (usize, usize) {
        if !self.wide.is_empty() {
            for (p, w) in picture.iter_mut().zip(&self.wide) { *p = w & 63 }
            return (320, 180);
        }
        self.draw((&mut picture[..WIDTH * HEIGHT]).try_into().unwrap());
        (WIDTH, HEIGHT)
    }

    /// The same, but the two upper bits of each dot say how far away it is: 0 (sharp) to 3, see `Dof`.
    pub fn paint_deep(&self, picture: &mut [u8; MOST]) -> (usize, usize) {
        let size = self.paint(picture);
        if size.0 == 320 { picture[..self.wide.len()].copy_from_slice(&self.wide) }
        size
    }

    /// Draws the picture: one colour number (0 to 63: two bits each of red, green, blue) per dot.
    pub fn draw(&self, picture: &mut [u8; WIDTH * HEIGHT]) {
        let s = &self.settings;
        let border = self.colours[16 + (s[7] & 15) as usize];
        if s[1] & 0x40 == 0 { picture.fill(border); return }
        let map = (s[2] as usize & 0x0e) << 10;
        let list = (s[5] as usize & 0x7e) << 7;
        let height = if s[1] & 2 != 0 { 16 } else { 8 };
        for (line, row) in picture.chunks_exact_mut(WIDTH).enumerate() {
            let mut in_front = [false; WIDTH];
            let right = self.moved_right(line);
            let up = (line + s[9] as usize) % 224;
            // in the credits the right quarter stands still while the text moves up
            let right_part = s[0] & 0x80 != 0;
            for x in 0..WIDTH {
                let y = if right_part && x >= 192 { line } else { up };
                let column = (x as u8).wrapping_sub(right) as usize;
                let e = map + (y >> 3) * 64 + (column >> 3) * 2;
                let (low, how) = (self.memory[e] as usize, self.memory[e + 1]);
                let ty = if how & 4 != 0 { 7 - (y & 7) } else { y & 7 };
                let bit = if how & 2 != 0 { column & 7 } else { 7 - (column & 7) };
                let c = self.dot((low | (how as usize & 1) << 8) * 32 + ty * 4, bit);
                in_front[x] = how & 0x10 != 0 && c != 0;
                row[x] = self.colours[c + if how & 8 != 0 { 16 } else { 0 }];
            }
            let mut taken = [false; WIDTH];
            let mut count = 0;
            for k in 0..64 {
                let top = self.memory[list + k];
                if top == 0xd0 { break }
                let mut top = top as i32 + 1;
                if top > 240 { top -= 256 }
                let ty = line as i32 - top;
                if ty < 0 || ty >= height { continue }
                count += 1;
                if count > 8 && !self.all_figures { break }
                let left = self.memory[list + 128 + k * 2] as i32 - if s[0] & 8 != 0 { 8 } else { 0 };
                let mut t = self.memory[list + 129 + k * 2] as usize | if s[6] & 4 != 0 { 256 } else { 0 };
                if height == 16 { t &= !1 }
                for i in 0..8 {
                    let x = left + i;
                    if !(0..WIDTH as i32).contains(&x) { continue }
                    let c = self.dot((t * 32 + ty as usize * 4) & 0x3fff, 7 - i as usize);
                    let x = x as usize;
                    if c == 0 || taken[x] { continue }
                    taken[x] = true;
                    if !in_front[x] { row[x] = self.colours[16 + c] }
                }
            }
            if s[0] & 0x20 != 0 { row[..8].fill(border) }
        }
    }
    pub(crate) fn dot_of(&self, at: usize, bit: usize) -> usize { self.dot(at, bit) }
    fn dot(&self, at: usize, bit: usize) -> usize {
        let m = |i: usize| (self.memory[at + i] >> bit & 1) as usize;
        m(0) | m(1) << 1 | m(2) << 2 | m(3) << 3
    }
}
