//! What the game has told the screen: tiles, colours, figures, scroll position.
use alloc::{boxed::Box, vec};
pub const WIDTH: usize = 256;
pub const HEIGHT: usize = 240;
#[derive(Clone)]
pub struct Screen {
    /// two screens of tile numbers with their colour numbers
    pub map: [u8; 0x800],
    pub colours: [u8; 32],
    pub figures: [u8; 256],
    pub settings: u8,
    pub shown: u8,
    /// graphics parts in use: 2 of 2 KB for the scenery, 4 of 1 KB for the figures
    pub tiles: [u8; 6],
    pub choice: u8,
    pub side_by_side: bool,
    pub place: u16,
    pub scroll: u16,
    pub fine: u8,
    pub second: bool,
    kept: u8,
    pub over: bool,
    pub asked: bool,
    // events at a line
    pub line_wanted: u8,
    pub line_on: bool,
    pub line_due: bool,
    count: u8,
    restart: bool,
    /// the picture in the old size as colour numbers; only drawn if somebody wants it
    pub old: Option<Box<[u8]>>,
    /// the new picture (see `wide`), empty if there is none
    pub wide: alloc::vec::Vec<u32>,
    /// how each line was set up: scroll place, fine scroll, what is shown, settings
    pub lines: [(u16, u8, u8, u8); 240],
}
impl Screen {
    pub fn new() -> Screen {
        Screen { map: [0; 0x800], colours: [0; 32], figures: [0; 256], settings: 0, shown: 0, tiles: [0, 2, 4, 5, 6, 7], choice: 0, side_by_side: true, place: 0, scroll: 0, fine: 0, second: false, kept: 0,
            over: false, asked: false, line_wanted: 0, line_on: false, line_due: false, count: 0, restart: false, old: None, wide: alloc::vec::Vec::new(), lines: [(0, 0, 0, 0); 240] }
    }
    pub fn keep_old(&mut self) { self.old = Some(vec![0; WIDTH * HEIGHT].into_boxed_slice()) }
    pub fn spot(&self, a: u16) -> usize { let a = a as usize & 0xfff; if self.side_by_side { a & 0x7ff } else { a & 0x3ff | (a >> 1) & 0x400 } }
    pub fn order(&mut self, what: u8, v: u8) {
        let step = if self.settings & 4 != 0 { 32 } else { 1 };
        match what {
            0 => { self.settings = v; self.scroll = self.scroll & 0x73ff | (v as u16 & 3) << 10 }
            1 => self.shown = v,
            5 => {
                if !self.second { self.scroll = self.scroll & 0x7fe0 | v as u16 >> 3; self.fine = v & 7 } else { self.scroll = self.scroll & 0xc1f | (v as u16 & 0xf8) << 2 | (v as u16 & 7) << 12 }
                self.second = !self.second
            }
            6 => {
                if !self.second { self.scroll = self.scroll & 0xff | (v as u16 & 0x3f) << 8 } else { self.scroll = self.scroll & 0x7f00 | v as u16; self.place = self.scroll }
                self.second = !self.second
            }
            7 => {
                let a = self.place & 0x3fff;
                if a >= 0x3f00 { let i = a as usize & 31; self.colours[if i & 3 == 0 { i & 15 } else { i }] = v & 63 } else if a >= 0x2000 { let i = self.spot(a); self.map[i] = v }
                self.place = self.place.wrapping_add(step)
            }
            _ => {}
        }
    }
    /// reading back what is on the screen: comes one step late
    pub fn read(&mut self) -> u8 {
        let a = self.place & 0x3fff;
        let v = if a >= 0x3f00 { let i = a as usize & 31; self.colours[if i & 3 == 0 { i & 15 } else { i }] } else if a >= 0x2000 { self.map[self.spot(a)] } else { crate::state::DATA[self.tile_at(a)] };
        let r = if a >= 0x3f00 { v } else { self.kept };
        self.kept = v;
        self.place = self.place.wrapping_add(if self.settings & 4 != 0 { 32 } else { 1 });
        r
    }
    /// is the picture over?
    pub fn state(&mut self) -> u8 { let r = (self.over as u8) << 7; self.asked = !self.over; self.over = false; self.second = false; r }
    fn on(&self) -> bool { self.shown & 0x18 != 0 }
    pub fn begin(&mut self) { if self.on() { self.place = self.scroll } }
    pub fn line_restart(&mut self) { self.restart = true; self.count = 0 }
    pub fn line_event(&mut self) -> bool {
        if self.on() {
            if self.count == 0 || self.restart { self.count = self.line_wanted; self.restart = false } else { self.count -= 1 }
            if self.count == 0 && self.line_on { self.line_due = true }
        }
        self.line_due
    }
    /// place in the data of a row of tile pixels
    pub fn tile_at(&self, a: u16) -> usize {
        let a = if self.choice & 0x80 != 0 { a ^ 0x1000 } else { a } as usize;
        let b = match a >> 10 { 0 => self.tiles[0] as usize & 254, 1 => self.tiles[0] as usize | 1, 2 => self.tiles[1] as usize & 254, 3 => self.tiles[1] as usize | 1, k => self.tiles[k - 2] as usize };
        0x20000 + (b * 1024 + (a & 1023)) % 0x20000
    }
    pub fn line(&mut self, l: usize) {
        self.lines[l] = (self.place, self.fine, self.shown, self.settings);
        if let Some(mut o) = self.old.take() { self.draw(l, &mut o[l * WIDTH..l * WIDTH + WIDTH]); self.old = Some(o) }
        if self.on() {
            let v = &mut self.place;
            if *v & 0x7000 != 0x7000 { *v += 0x1000 } else { *v &= 0xfff; match *v >> 5 & 31 { 29 => *v = *v & !0x3e0 ^ 0x800, 31 => *v &= !0x3e0, _ => *v += 32 } }
            *v = *v & 0x7be0 | self.scroll & 0x41f;
        }
    }
    fn draw(&self, l: usize, out: &mut [u8]) {
        let data = crate::state::DATA;
        let mut back = [0u8; WIDTH];
        if self.shown & 8 != 0 {
            let mut v = self.place;
            let mut x = -(self.fine as i32);
            for _ in 0..33 {
                let n = self.map[self.spot(0x2000 | v & 0xfff)] as u16;
                let c = self.map[self.spot(0x23c0 | v & 0xc00 | v >> 4 & 0x38 | v >> 2 & 7)] >> (v >> 4 & 4 | v & 2) & 3;
                let t = self.tile_at((self.settings as u16 & 0x10) << 8 | n * 16 | v >> 12 & 7);
                for i in 0..8 {
                    let k = data[t] >> (7 - i) & 1 | (data[t + 8] >> (7 - i) & 1) << 1;
                    let q = x + i;
                    if (0..256).contains(&q) && k != 0 && (self.shown & 2 != 0 || q >= 8) { back[q as usize] = c << 2 | k }
                }
                x += 8;
                if v & 31 == 31 { v = v & !31 ^ 0x400 } else { v += 1 }
            }
        }
        for x in 0..WIDTH { out[x] = self.colours[back[x] as usize] }
        if self.shown & 16 == 0 { return }
        let h = if self.settings & 0x20 != 0 { 16 } else { 8 };
        let mut done = [false; WIDTH];
        let mut n = 0;
        for f in self.figures.chunks(4) {
            let d = l as i32 - f[0] as i32 - 1;
            if d < 0 || d >= h { continue }
            n += 1;
            if n > 8 { break }
            let d = if f[2] & 0x80 != 0 { h - 1 - d } else { d } as u16;
            let t = self.tile_at(if h == 16 { (f[1] as u16 & 1) << 12 | (f[1] as u16 & 0xfe) << 4 | (d & 8) << 1 | d & 7 } else { (self.settings as u16 & 8) << 9 | (f[1] as u16) << 4 | d });
            for j in 0..8 {
                let b = if f[2] & 0x40 != 0 { j } else { 7 - j };
                let k = data[t] >> b & 1 | (data[t + 8] >> b & 1) << 1;
                let x = f[3] as usize + j;
                if k == 0 || x > 255 || done[x] || self.shown & 4 == 0 && x < 8 { continue }
                done[x] = true;
                if f[2] & 0x20 == 0 || back[x] == 0 { out[x] = self.colours[(0x10 | (f[2] & 3) << 2 | k) as usize] }
            }
        }
    }
}
