//! What the game has told the screen: tiles, colours, figures, scroll position.
use alloc::{boxed::Box, vec};
pub const WIDTH: usize = 256;
pub const HEIGHT: usize = 240;
#[derive(Clone)]
pub struct Screen {
    /// two screens of tile numbers with their colour numbers, side by side
    pub map: [u8; 0x800],
    /// the tiles themselves: figures, then scenery
    pub tiles: [u8; 0x2000],
    pub colours: [u8; 32],
    pub figures: [u8; 256],
    pub settings: u8,
    pub shown: u8,
    pub place: u16,
    pub scroll: u16,
    pub fine: u8,
    pub second: bool,
    kept: u8,
    pub over: bool,
    /// lines of this picture that are finished
    pub drawn: usize,
    /// line at which the first figure was touched, 240 if there was none
    pub marked: usize,
    /// the picture in the old size as colour numbers; only drawn if somebody wants it
    pub old: Option<Box<[u8]>>,
    /// for each of the ten skaters: the way he looks in eighths of a turn, whether he brakes (and turns right or left), whether he sprints, where he wants to go (-1: nowhere); -1: only the game's own eighths count
    pub skaters: [[f32; 4]; 10],
    /// the two goalkeepers: what they do
    pub keepers: [crate::keeper::Keeper; 2],
    /// height of the puck; the goal (0 left, 1 right), column and row somebody aims at, -1: nobody
    pub air: f32, pub aim: [i8; 3],
    /// for each skater who swings at the puck: how far he is, 0 to 1, and how: 1 a quick wrist, 2 a slap shot, 3 at once off a pass; 0: he does not
    pub wind: [(f32, u8); 10],
    /// the fight seen close
    pub brawl: crate::brawl::Brawl,
    /// what happened at the boards: the newest is `events[(count - 1) % 8]`
    pub events: [crate::puck::Event; 8], pub count: u32,
    /// figures beyond the old picture, placed from its corner
    pub around: alloc::vec::Vec<crate::state::Figure>,
}
impl Screen {
    pub fn new() -> Screen {
        Screen { map: [0; 0x800], tiles: [0; 0x2000], colours: [0; 32], figures: [0; 256], settings: 0, shown: 0, place: 0, scroll: 0, fine: 0, second: false, kept: 0,
            over: false, drawn: 0, marked: 240, old: None, skaters: [[-1.0, 0.0, 0.0, -1.0]; 10], brawl: Default::default(), around: alloc::vec::Vec::new(), keepers: [Default::default(); 2], air: 0.0, aim: [-1; 3], wind: [(0.0, 0); 10], events: [Default::default(); 8], count: 0 }
    }
    pub fn keep_old(&mut self) { self.old = Some(vec![15; WIDTH * HEIGHT].into_boxed_slice()) }
    fn spot(&self, a: u16) -> usize { a as usize & 0x7ff }
    pub fn order(&mut self, what: u8, v: u8) {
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
                if a >= 0x3f00 { let i = a as usize & 31; self.colours[if i & 3 == 0 { i & 15 } else { i }] = v & 63 } else if a >= 0x2000 { let i = self.spot(a); self.map[i] = v } else { self.tiles[a as usize] = v }
                self.step()
            }
            _ => {}
        }
    }
    fn step(&mut self) { self.place = self.place.wrapping_add(if self.settings & 4 != 0 { 32 } else { 1 }) }
    /// reading back what is on the screen: comes one step late
    pub fn read(&mut self) -> u8 {
        let a = self.place & 0x3fff;
        let v = if a >= 0x3f00 { let i = a as usize & 31; self.colours[if i & 3 == 0 { i & 15 } else { i }] } else if a >= 0x2000 { self.map[self.spot(a)] } else { self.tiles[a as usize] };
        let r = if a >= 0x3f00 { v } else { self.kept };
        self.kept = v;
        self.step();
        r
    }
    /// is the picture over?
    pub fn state(&mut self) -> u8 { let r = (self.over as u8) << 7; self.over = false; self.second = false; r }
    fn on(&self) -> bool { self.shown & 0x18 != 0 }
    pub fn begin(&mut self) { self.over = true; self.drawn = 0; self.marked = 240 }
    pub fn finish(&mut self) { while self.drawn < 240 { self.line(); } }
    pub fn to_mark(&mut self) { while self.drawn < 240 { if self.line() { break } } self.marked = self.drawn; self.second = false }
    /// some lines more with what is set now
    pub fn lines(&mut self, n: u32) { for _ in 0..n { if self.drawn < 240 { self.line(); } } }
    /// draws a line; true if the first figure touched the scenery there
    fn line(&mut self) -> bool {
        let l = self.drawn;
        if l == 0 && self.on() { self.place = self.scroll }
        let mut touched = false;
        if self.old.is_some() || self.marked == 240 && self.shown & 0x18 == 0x18 && (self.figures[0] as usize + 1..self.figures[0] as usize + 17).contains(&l) {
            let mut o = [0; WIDTH];
            touched = self.draw(l, &mut o);
            if let Some(p) = &mut self.old { p[l * WIDTH..l * WIDTH + WIDTH].copy_from_slice(&o) }
        }
        if self.on() {
            let v = &mut self.place;
            if *v & 0x7000 != 0x7000 { *v += 0x1000 } else { *v &= 0xfff; match *v >> 5 & 31 { 29 => *v = *v & !0x3e0 ^ 0x800, 31 => *v &= !0x3e0, _ => *v += 32 } }
            *v = *v & 0x7be0 | self.scroll & 0x41f;
        }
        self.drawn += 1;
        touched
    }
    fn draw(&self, l: usize, out: &mut [u8]) -> bool {
        let mut back = [0u8; WIDTH];
        if self.shown & 8 != 0 {
            let mut v = self.place;
            let mut x = -(self.fine as i32);
            for _ in 0..33 {
                let n = self.map[self.spot(0x2000 | v & 0xfff)] as u16;
                let c = self.map[self.spot(0x23c0 | v & 0xc00 | v >> 4 & 0x38 | v >> 2 & 7)] >> (v >> 4 & 4 | v & 2) & 3;
                let t = ((self.settings as u16 & 0x10) << 8 | n * 16 | v >> 12 & 7) as usize;
                for i in 0..8 {
                    let k = self.tiles[t] >> (7 - i) & 1 | (self.tiles[t + 8] >> (7 - i) & 1) << 1;
                    let q = x + i;
                    if (0..256).contains(&q) && k != 0 && (self.shown & 2 != 0 || q >= 8) { back[q as usize] = c << 2 | k }
                }
                x += 8;
                if v & 31 == 31 { v = v & !31 ^ 0x400 } else { v += 1 }
            }
        }
        for x in 0..WIDTH { out[x] = self.colours[back[x] as usize] }
        if self.shown & 16 == 0 { return false }
        let h = if self.settings & 0x20 != 0 { 16 } else { 8 };
        let mut done = [false; WIDTH];
        let mut n = 0;
        let mut touched = false;
        for (i, f) in self.figures.chunks(4).enumerate() {
            let d = l as i32 - f[0] as i32 - 1;
            if d < 0 || d >= h { continue }
            n += 1;
            if n > 8 { break }
            let d = if f[2] & 0x80 != 0 { h - 1 - d } else { d } as u16;
            let t = (if h == 16 { (f[1] as u16 & 1) << 12 | (f[1] as u16 & 0xfe) << 4 | (d & 8) << 1 | d & 7 } else { (self.settings as u16 & 8) << 9 | (f[1] as u16) << 4 | d }) as usize;
            for j in 0..8 {
                let b = if f[2] & 0x40 != 0 { j } else { 7 - j };
                let k = self.tiles[t] >> b & 1 | (self.tiles[t + 8] >> b & 1) << 1;
                let x = f[3] as usize + j;
                if k == 0 || x > 255 || done[x] || self.shown & 4 == 0 && x < 8 { continue }
                done[x] = true;
                if i == 0 && back[x] != 0 && x < 255 { touched = true }
                if f[2] & 0x20 == 0 || back[x] == 0 { out[x] = self.colours[(0x10 | (f[2] & 3) << 2 | k) as usize] }
            }
        }
        touched
    }
}
