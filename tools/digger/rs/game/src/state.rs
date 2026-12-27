//! The variables of the game and the small operations its routines are made of.
use alloc::{boxed::Box, vec::Vec};
use crate::screen::Screen;
use crate::sound::Sound;

/// Caves, graphics, animations, texts and tunes in four parts. Where the cartridge had its program, this holds zeros.
pub static DATA: &[u8; 0x20000] = include_bytes!("../data/digger.dat");

#[derive(Clone, Copy, Default)]
pub struct Input { pub up: bool, pub down: bool, pub left: bool, pub right: bool, pub a: bool, pub b: bool, pub select: bool, pub start: bool }
impl Input {
    fn bits(&self) -> u8 {
        self.a as u8 | (self.b as u8) << 1 | (self.select as u8) << 2 | (self.start as u8) << 3 | (self.up as u8) << 4 | (self.down as u8) << 5 | (self.left as u8) << 6 | (self.right as u8) << 7
    }
}

/// The program around the game: window, loudspeaker, buttons.
pub trait Host {
    /// Called when a picture is finished; returns when the next one is due, with the buttons held at that moment.
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> Input;
    /// A table named a routine that does not exist. The game never does this; the checks want to know.
    /// how much of the cave the new picture shows, in the game's dots; nothing for the old picture
    fn view(&self) -> Option<(i32, i32)> { None }
    fn lost(&mut self, _bank: u8, _address: u16) {}
    /// For the checks: which figures were put where.
    fn figures(&mut self, _placed: &[Figure], _ram: &[u8; 0x800], _screen: &Screen) {}
    /// For the checks: a look at everything the game remembers, before each picture.
    fn look(&mut self, _ram: &mut [u8; 0x800]) {}
}

/// A figure the game has put on the screen: how it was drawn, its table (or Digger's frame), parts, first tile, colours and turn, place on the screen.
#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub struct Figure { pub kind: u8, pub table: u16, pub parts: u8, pub base: u8, pub look: u8, pub x: i16, pub y: i16 }

pub struct Game {
    // working values
    pub a: u8,
    pub x: u8,
    pub y: u8,
    /// the last result was zero / was negative / went over the edge
    pub zero: bool,
    pub minus: bool,
    pub carry: bool,
    pub saved: Vec<u8>,
    /// result of a test of two bits at once
    pub second: bool,
    /// everything the game remembers
    pub ram: [u8; 0x800],
    pub data: &'static [u8; 0x20000],
    /// which part of the data is seen
    pub bank: u8,
    pads: [u8; 2],
    pub fixes: bool,
    /// the figures of this round
    pub placed: Vec<Figure>,
    /// this picture's round of the game is finished: every routine returns at once
    pub round_over: bool,
    pub screen: Screen,
    pub sound: Sound,
    pub input: Input,
    pub host: Box<dyn Host>,
    /// somebody shows more of the cave than the console did: then the figures there are looked for too
    pub wider: bool,
    /// what the game remembered before it moved and drew its figures
    pub before: Vec<u8>,
    nothing: u8,
}

impl Game {
    pub fn new(host: Box<dyn Host>) -> Game {
        Game { a: 0, x: 0, y: 0, zero: false, minus: false, carry: false, saved: Vec::new(), second: false, ram: [0; 0x800], data: DATA,
            bank: 0, pads: [0; 2], fixes: false, placed: Vec::new(), round_over: false, screen: Screen::new(), sound: Sound::new(), input: Input::default(), host, wider: false, before: Vec::new(), nothing: 0 }
    }
    pub fn get(&self, address: u16) -> u8 {
        match address {
            0..=0x1fff => self.ram[address as usize & 0x7ff],
            0x8000..=0xffff => self.data[self.bank as usize * 0x8000 + (address as usize & 0x7fff)],
            _ => 0,
        }
    }
    /// a pointer from the first page
    pub fn get16(&self, address: u16) -> u16 { u16::from_le_bytes([self.get(address), self.get(address + 1)]) }
    pub fn at(&mut self, address: u16) -> &mut u8 {
        match address { 0..=0x1fff => &mut self.ram[address as usize & 0x7ff], _ => &mut self.nothing }
    }
    pub fn set(&mut self, address: u16, v: u8) {
        match address {
            0..=0x1fff => self.ram[address as usize & 0x7ff] = v,
            0x2000..=0x3fff => self.screen.order(address as u8 & 7, v),
            0x4014 => for i in 0..256 { self.screen.figures[i] = self.get((v as u16) << 8 | i as u16) },
            0x4016 => if v & 1 != 0 { self.pads = [self.input.bits(), 0] },
            0x4000..=0x4017 => self.sound.order(address as u8 & 31, v),
            0x8000..=0xffff => { self.bank = v & 3; self.screen.panel = v & 16 != 0 }
            _ => {}
        }
    }
    /// places that change when they are read
    pub fn read(&mut self, address: u16) -> u8 {
        match address {
            0x2002 => self.screen.state(),
            0x2007 => self.screen.read(),
            0x4015 => self.sound.playing(),
            0x4016 | 0x4017 => { let p = &mut self.pads[address as usize & 1]; let r = *p & 1; *p = *p >> 1 | 0x80; r | 0x40 }
            _ => 0,
        }
    }
    pub fn save(&mut self, v: u8) { self.saved.push(v) }
    pub fn unsave(&mut self) -> u8 { self.saved.pop().unwrap_or(0) }
    // ---- arithmetic that carries on from the last result
    pub fn add(&mut self, v: u8) -> u8 { let t = self.a as u16 + v as u16 + self.carry as u16; self.carry = t > 0xff; t as u8 }
    pub fn sub(&mut self, v: u8) -> u8 { self.add(!v) }
    pub fn roll_left(&mut self, v: u8) -> u8 { let r = v << 1 | self.carry as u8; self.carry = v & 0x80 != 0; r }
    pub fn roll_right(&mut self, v: u8) -> u8 { let r = v >> 1 | (self.carry as u8) << 7; self.carry = v & 1 != 0; r }
    pub fn unknown_place(&mut self, address: u16) { self.host.lost(self.bank, address) }
    pub fn keep_moment(&mut self) { if self.wider { self.before.clear(); self.before.extend_from_slice(&self.ram) } }
    pub fn note_figure(&mut self, kind: u8) {
        let r = &self.ram;
        let two = |a: usize| u16::from_le_bytes([r[a], r[a + 1]]);
        let f = match kind {
            0 => { let p = two(0xe4); Figure { kind, table: self.get(p) as u16, parts: 0, base: 0, look: r[0xfa], x: r[0xfc] as i16, y: r[0xfd] as i16 } }
            1 => Figure { kind, table: two(0xf1), parts: self.x, base: 0, look: 0, x: r[0xfc] as i16, y: r[0xfd] as i16 },
            2 => Figure { kind, table: two(0xf0), parts: self.x, base: r[0xf9], look: r[0xfa], x: two(0xf6) as i16, y: r[0xf8] as i16 },
            3 => Figure { kind, table: two(0xf0), parts: 4, base: 0, look: 0, x: i16::from_le_bytes([r[0xfc], r[0xfe]]), y: r[0xfd] as i16 },
            4 => Figure { kind, table: two(0xf0), parts: 4, base: 0, look: r[0xfa], x: i16::from_le_bytes([r[0xfc], r[0xfe]]), y: r[0xfd] as i16 },
            _ => Figure { kind, table: two(0xf0), parts: self.x, base: 0, look: r[0xfa], x: r[0xfc] as i16, y: r[0xfd] as i16 },
        };
        self.placed.push(f)
    }
}
