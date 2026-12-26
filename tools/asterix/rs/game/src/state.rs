//! The variables of the game and the small operations its routines are made of.
use alloc::{boxed::Box, vec::Vec};
use crate::screen::Screen;
use crate::sound::Sound;

/// The levels, pictures, animations, texts and tunes. Where the cartridge had its program, this holds zeros.
pub static DATA: &[u8; 0x80000] = include_bytes!("../data/asterix.dat");

#[derive(Clone, Copy, Default)]
pub struct Input {
    pub up: bool,
    pub down: bool,
    pub left: bool,
    pub right: bool,
    /// button 1: hits
    pub one: bool,
    /// button 2: jumps
    pub two: bool,
    /// true for one picture when pause was pressed
    pub pause: bool,
    /// back to the title
    pub restart: bool,
}

/// The program around the game: window, loudspeaker, buttons.
pub trait Host {
    /// Called when a picture is finished; returns when the next one is due, with the buttons held at that moment.
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input;
    /// Where the game takes its luck from: 0 to 127.
    fn dice(&mut self) -> u8;
    /// A table named a routine that does not exist. The game never does this; the checks want to know.
    fn lost(&mut self, _place: u32) {}
    /// For the checks: a look at everything the game remembers, before each picture.
    fn look(&mut self, _memory: &mut [u8; 0x2000]) {}
}

pub struct Game {
    // working values
    pub a: u8,
    pub bc: u16,
    pub de: u16,
    pub hl: u16,
    /// usually the object being worked on
    pub ix: u16,
    pub iy: u16,
    /// the last result was zero / went over the edge / was negative
    pub zero: bool,
    pub carry: bool,
    pub minus: bool,
    /// a 16 bit subtraction went past the largest number with a sign
    pub overflow: bool,
    /// second set of working values
    pub other: [u16; 3],
    pub other_result: (u8, bool, bool, bool),
    /// more than 0: the routine that called this one has to stop as well
    pub stop_callers: u8,
    pub saved: Vec<u16>,
    /// 0xc000 to 0xdfff: everything the game remembers
    pub memory: [u8; 0x2000],
    pub data: &'static [u8; 0x80000],
    /// which part of the data is seen at 0x8000
    pub bank: u8,
    unused: u8,
    pub screen: Screen,
    pub sound: Sound,
    pub input: Input,
    pub host: Box<dyn Host>,
    /// put the original's mistakes right (see fixes.rs)
    pub fixes: bool,
    /// draws the first level anew (see wide.rs)
    pub wide: Option<Box<crate::wide::Wide>>,
}

impl Game {
    pub fn new(host: Box<dyn Host>) -> Game {
        Game {
            a: 0, bc: 0, de: 0, hl: 0, ix: 0, iy: 0,
            zero: false, carry: false, minus: false, overflow: false,
            other: [0; 3], other_result: (0, false, false, false),
            stop_callers: 0, saved: Vec::new(),
            memory: [0; 0x2000], data: DATA, bank: 2, unused: 0,
            screen: Screen::new(), sound: Sound::new(), input: Input::default(), host, fixes: false, wide: None,
        }
    }

    // ---- halves of the 16 bit values
    pub fn b(&self) -> u8 { (self.bc >> 8) as u8 }
    pub fn c(&self) -> u8 { self.bc as u8 }
    pub fn d(&self) -> u8 { (self.de >> 8) as u8 }
    pub fn e(&self) -> u8 { self.de as u8 }
    pub fn h(&self) -> u8 { (self.hl >> 8) as u8 }
    pub fn l(&self) -> u8 { self.hl as u8 }
    pub fn set_b(&mut self, v: u8) { self.bc = self.bc & 0x00ff | (v as u16) << 8 }
    pub fn set_c(&mut self, v: u8) { self.bc = self.bc & 0xff00 | v as u16 }
    pub fn set_d(&mut self, v: u8) { self.de = self.de & 0x00ff | (v as u16) << 8 }
    pub fn set_e(&mut self, v: u8) { self.de = self.de & 0xff00 | v as u16 }
    pub fn set_h(&mut self, v: u8) { self.hl = self.hl & 0x00ff | (v as u16) << 8 }
    pub fn set_l(&mut self, v: u8) { self.hl = self.hl & 0xff00 | v as u16 }
    /// counts b down and gives the new value
    pub fn dec_b(&mut self) -> u8 { self.bc = self.bc.wrapping_sub(0x100); self.b() }

    // ---- memory: below 0xc000 the game's data, above it the game's variables
    pub fn get(&self, address: u16) -> u8 {
        match address {
            0..=0x7fff => self.data[address as usize],
            0x8000..=0xbfff => self.data[self.bank as usize * 0x4000 + (address & 0x3fff) as usize],
            _ => self.memory[(address & 0x1fff) as usize],
        }
    }
    pub fn at(&mut self, address: u16) -> &mut u8 {
        if address >= 0xc000 {
            &mut self.memory[(address & 0x1fff) as usize]
        } else {
            self.unused = self.get(address);
            &mut self.unused
        }
    }
    pub fn set(&mut self, address: u16, v: u8) { *self.at(address) = v }
    pub fn get16(&self, address: u16) -> u16 { u16::from_le_bytes([self.get(address), self.get(address.wrapping_add(1))]) }
    pub fn set16(&mut self, address: u16, v: u16) {
        self.set(address, v as u8);
        self.set(address.wrapping_add(1), (v >> 8) as u8);
    }
    pub fn select_bank(&mut self, n: u8) {
        self.bank = n & 31;
        self.memory[0x1fff] = n;
    }

    // ---- putting values aside
    pub fn save(&mut self, v: u16) { self.saved.push(v) }
    pub fn unsave(&mut self) -> u16 { self.saved.pop().unwrap_or(0) }
    pub fn save_result(&mut self) {
        self.save((self.a as u16) << 8 | (self.minus as u16) << 7 | (self.zero as u16) << 6 | self.carry as u16)
    }
    pub fn unsave_result(&mut self) {
        let v = self.unsave();
        self.a = (v >> 8) as u8;
        self.minus = v & 0x80 != 0;
        self.zero = v & 0x40 != 0;
        self.carry = v & 1 != 0;
    }
    pub fn swap_hl_with_saved(&mut self) {
        let v = self.unsave();
        self.save(self.hl);
        self.hl = v;
    }
    pub fn swap_de_hl(&mut self) { core::mem::swap(&mut self.de, &mut self.hl) }
    pub fn swap_sets(&mut self) {
        core::mem::swap(&mut self.bc, &mut self.other[0]);
        core::mem::swap(&mut self.de, &mut self.other[1]);
        core::mem::swap(&mut self.hl, &mut self.other[2]);
    }
    pub fn swap_results(&mut self) {
        let t = (self.a, self.zero, self.carry, self.minus);
        (self.a, self.zero, self.carry, self.minus) = self.other_result;
        self.other_result = t;
    }

    // ---- copying: from hl to de, bc bytes
    pub fn copy_byte(&mut self) {
        self.set(self.de, self.get(self.hl));
        self.hl += 1;
        self.de += 1;
        self.bc -= 1;
    }
    pub fn copy_byte_down(&mut self) {
        self.set(self.de, self.get(self.hl));
        self.hl -= 1;
        self.de -= 1;
        self.bc -= 1;
    }
    pub fn copy_bytes(&mut self) {
        loop {
            self.copy_byte();
            if self.bc == 0 { break }
        }
    }
    pub fn copy_bytes_down(&mut self) {
        loop {
            self.copy_byte_down();
            if self.bc == 0 { break }
        }
    }
    /// n bytes from hl to the screen, counted down in b
    pub fn send_bytes(&mut self, n: u16) {
        for _ in 0..n {
            self.screen.put(self.get(self.hl));
            self.hl += 1;
        }
        self.set_b(self.b() - n as u8);
    }

    // ---- arithmetic that carries on from the last result
    pub fn add_carry(&mut self, x: u8, y: u8) -> u8 {
        let t = x as u16 + y as u16 + self.carry as u16;
        self.carry = t > 0xff;
        t as u8
    }
    pub fn sub_carry(&mut self, x: u8, y: u8) -> u8 {
        let t = x as i16 - y as i16 - self.carry as i16;
        self.carry = t < 0;
        t as u8
    }
    fn result16(&mut self, t: i32) -> u16 {
        self.carry = !(0..=0xffff).contains(&t);
        self.zero = t as u16 == 0;
        self.minus = t & 0x8000 != 0;
        t as u16
    }
    pub fn add_carry16(&mut self, x: u16, y: u16) -> u16 { self.result16(x as i32 + y as i32 + self.carry as i32) }
    pub fn sub_carry16(&mut self, x: u16, y: u16) -> u16 {
        let r = self.result16(x as i32 - y as i32 - self.carry as i32);
        self.overflow = (x ^ y) & (x ^ r) & 0x8000 != 0;
        r
    }
    fn decimal(&mut self, t: i16, half: bool, minus: bool) -> u8 {
        let x = t as u8;
        self.carry = !(0..=0xff).contains(&t) || x > 0x99;
        let fix = if half || x & 15 > 9 { 6 } else { 0 } + if self.carry { 0x60 } else { 0 };
        let r = if minus { x - fix } else { x + fix };
        self.zero = r == 0;
        self.minus = r & 0x80 != 0;
        r
    }
    /// two decimal digits per byte, as the score has them
    pub fn add_decimal(&mut self, x: u8, y: u8, carry: bool) -> u8 {
        let t = x as i16 + y as i16 + carry as i16;
        self.decimal(t, (x ^ y ^ t as u8) & 16 != 0, false)
    }
    pub fn sub_decimal(&mut self, x: u8, y: u8, carry: bool) -> u8 {
        let t = x as i16 - y as i16 - carry as i16;
        self.decimal(t, (x ^ y ^ t as u8) & 16 != 0, true)
    }
    pub fn rotate_left_carry(&mut self, x: u8) -> u8 {
        let r = x << 1 | self.carry as u8;
        self.carry = x & 0x80 != 0;
        r
    }
    pub fn rotate_right_carry(&mut self, x: u8) -> u8 {
        let r = x >> 1 | (self.carry as u8) << 7;
        self.carry = x & 1 != 0;
        r
    }
    pub fn rotate_digits_left(&mut self) {
        let v = self.get(self.hl);
        self.set(self.hl, v << 4 | self.a & 15);
        self.a = self.a & 0xf0 | v >> 4;
    }

    pub fn rotate_digits_right(&mut self) {
        let v = self.get(self.hl);
        self.set(self.hl, self.a << 4 | v >> 4);
        self.a = self.a & 0xf0 | v & 15;
    }

    // ---- the outside world
    /// 0 to 127, never predictable
    pub fn dice(&mut self) -> u8 { self.host.dice() }
    pub fn show_picture(&mut self) {
        if let Some(w) = &mut self.wide {
            w.show(&self.memory, self.data, &self.screen);
            core::mem::swap(&mut self.screen.wide, &mut w.picture);
        }
        self.host.look(&mut self.memory);
        self.input = self.host.show(&mut self.screen, &mut self.sound);
    }
    fn held(&self) -> Input {
        let mut i = self.input;
        if self.fixes { crate::fixes::no_opposites(&mut i) }
        i
    }
    /// a button that is not pressed is a 1
    pub fn buttons_1(&self) -> u8 {
        let i = &self.held();
        !(i.up as u8 | (i.down as u8) << 1 | (i.left as u8) << 2 | (i.right as u8) << 3 | (i.one as u8) << 4 | (i.two as u8) << 5
            | (i.up as u8) << 6 | (i.down as u8) << 7)
    }
    /// Two players take turns and pass the controller on, so the second one's buttons are the same ones.
    pub fn buttons_2(&self) -> u8 {
        let i = &self.held();
        !(i.left as u8 | (i.right as u8) << 1 | (i.one as u8) << 2 | (i.two as u8) << 3 | (i.restart as u8) << 4)
    }
    pub fn unknown_place(&mut self, place: u32) {
        self.host.lost(place)
    }
}
