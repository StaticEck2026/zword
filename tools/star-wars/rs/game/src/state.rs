//! The variables of the game and the small operations its routines are made of.
use alloc::{boxed::Box, vec::Vec};
use crate::screen::Screen;
use crate::sound::Sound;

/// Levels, animations, texts and tunes; behind them (from 0x20000) the graphics. Where the cartridge had its program, this holds zeros.
pub static DATA: &[u8; 0x40000] = include_bytes!("../data/sw.dat");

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
    fn lost(&mut self, _bank: u8, _address: u16) {}
    /// For the checks: a look at everything the game remembers, before each picture.
    fn look(&mut self, _ram: &mut [u8; 0x800], _card: &mut [u8; 0x2000]) {}
}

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
    /// no line events at the moment
    pub hold_lines: bool,
    /// 0x0000 to 0x07ff and 0x6000 to 0x7fff: everything the game remembers
    pub ram: [u8; 0x800],
    pub card: [u8; 0x2000],
    pub data: &'static [u8; 0x40000],
    /// which parts of the data are seen at 0xa000 and 0xc000
    pub bank_a: u8,
    pub bank_c: u8,
    pub pads_read: u8,
    pads: [u8; 2],
    pub fixes: bool,
    /// the new picture, if it is wanted
    pub wide: Option<Box<crate::wide::Wide>>,
    pub screen: Screen,
    pub sound: Sound,
    pub input: Input,
    pub host: Box<dyn Host>,
    nothing: u8,
}

impl Game {
    pub fn new(host: Box<dyn Host>) -> Game {
        Game { a: 0, x: 0, y: 0, zero: false, minus: false, carry: false, saved: Vec::new(), hold_lines: true, ram: [0; 0x800], card: [0; 0x2000], data: DATA,
            bank_a: 0, bank_c: 0, pads_read: 0, pads: [0; 2], fixes: false, wide: None, screen: Screen::new(), sound: Sound::new(), input: Input::default(), host, nothing: 0 }
    }
    pub fn bank_of(&self, address: u16) -> u8 {
        match address >> 13 { 4 => 14, 5 => self.bank_a & 15, 6 => self.bank_c & 15, 7 => 15, _ => 16 }
    }
    pub fn get(&self, address: u16) -> u8 {
        match address {
            0..=0x1fff => self.ram[address as usize & 0x7ff],
            0x6000..=0x7fff => self.card[address as usize & 0x1fff],
            0x8000..=0xffff => self.data[self.bank_of(address) as usize * 0x2000 + (address as usize & 0x1fff)],
            _ => 0,
        }
    }
    /// a pointer from the first page
    pub fn get16(&self, address: u16) -> u16 { u16::from_le_bytes([self.get(address), self.get(address + 1)]) }
    pub fn at(&mut self, address: u16) -> &mut u8 {
        match address { 0..=0x1fff => &mut self.ram[address as usize & 0x7ff], 0x6000..=0x7fff => &mut self.card[address as usize & 0x1fff], _ => &mut self.nothing }
    }
    pub fn set(&mut self, address: u16, v: u8) {
        match address {
            0..=0x1fff => self.ram[address as usize & 0x7ff] = v,
            0x6000..=0x7fff => self.card[address as usize & 0x1fff] = v,
            0x2000..=0x3fff => self.screen.order(address as u8 & 7, v),
            0x4014 => for i in 0..256 { self.screen.figures[i] = self.get((v as u16) << 8 | i as u16) },
            0x4016 => if v & 1 != 0 { self.pads = [self.input.bits(), 0] },
            0x4000..=0x4017 => self.sound.order(address as u8 & 31, v),
            0x8000..=0xffff => match (address >> 13, address & 1) {
                (4, 0) => self.screen.choice = v,
                (4, _) => match self.screen.choice & 7 { 6 => self.bank_c = v, 7 => self.bank_a = v, k => self.screen.tiles[k as usize] = v },
                (5, 0) => self.screen.side_by_side = v & 1 == 0,
                (6, 0) => self.screen.line_wanted = v,
                (6, _) => self.screen.line_restart(),
                (7, 0) => { self.screen.line_on = false; self.screen.line_due = false }
                (7, _) => self.screen.line_on = true,
                _ => {}
            },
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
    pub fn unknown_place(&mut self, address: u16) { let b = self.bank_of(address); self.host.lost(b, address) }
}
