//! The variables of the game and the small operations its routines are made of.
use alloc::{boxed::Box, vec::Vec};
use crate::screen::Screen;
use crate::sound::Sound;

/// Rink, graphics, animations, texts, tunes and voices in eight parts of 16 KB. Where the cartridge had its program, this holds zeros.
pub static DATA: &[u8; 0x20000] = include_bytes!("../data/blades.dat");

#[derive(Clone, Copy, Default)]
pub struct Input { pub up: bool, pub down: bool, pub left: bool, pub right: bool, pub a: bool, pub b: bool, pub select: bool, pub start: bool, /** a thumb or a stick can say more than eight ways: 1 to 128 clockwise from the right, 0: only the eight */ pub aim: u8 }
impl Input {
    pub fn bits(&self) -> u8 {
        self.a as u8 | (self.b as u8) << 1 | (self.select as u8) << 2 | (self.start as u8) << 3 | (self.up as u8) << 4 | (self.down as u8) << 5 | (self.left as u8) << 6 | (self.right as u8) << 7
    }
}

/// The program around the game: window, loudspeaker, buttons.
pub trait Host {
    /// Called when a picture is finished; returns when the next one is due, with the buttons held at that moment.
    fn show(&mut self, screen: &mut Screen, sound: &mut Sound) -> [Input; 2];
    /// A table named a routine that does not exist. The game never does this; the checks want to know.
    /// how much of the rink the new picture shows, in the game's dots; nothing for the old picture
    fn view(&self) -> Option<(i32, i32)> { None }
    /// For the checks: throws the puck up with this speed
    fn toss(&mut self) -> Option<f32> { None }
    /// For the checks: what the game's luck shall be
    fn luck(&mut self) -> Option<u8> { None }
    fn lost(&mut self, _bank: u8, _address: u16) {}
    /// For the checks: which figures were put where.
    fn figures(&mut self, _placed: &[Figure], _ram: &[u8; 0x800], _screen: &Screen) {}
    /// For the checks: a look at everything the game remembers, before each picture.
    fn look(&mut self, _ram: &mut [u8; 0x800]) {}
}

/// A figure the game has put on the screen: 0 on the rink, 1 in other scenes, 2 on the rink outside the old picture;
/// its place in the game's list, picture, colours and turn, place on the screen.
#[derive(Clone, Copy, PartialEq, Debug, Default)]
pub struct Figure { pub kind: u8, pub slot: u8, pub id: u8, pub look: u8, pub x: i16, pub y: i16 }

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
    /// skating in curves, as on real ice
    pub smooth: bool,
    pub skate: [crate::skate::Skate; 10],
    pub keepers: [crate::keeper::Keeper; 2],
    pub puck: crate::puck::Puck,
    pub brawl: crate::brawl::Brawl,
    /// the figures of this round
    pub placed: Vec<Figure>,
    /// this picture's round of the game is finished: every routine returns at once
    pub round_over: bool,
    pub screen: Screen,
    pub sound: Sound,
    pub input: [Input; 2],
    pub host: Box<dyn Host>,
    /// somebody shows more of the cave than the console did: then the figures there are looked for too
    pub wider: bool,
    /// what the game remembered before it moved and drew its figures
    pub before: Vec<u8>,
    /// pictures the game stands still while a voice speaks
    pub still: u32,
    /// for the game's luck: the console counted while it waited, nobody knew how far
    pub luck: u32,
    nothing: u8,
}

impl Game {
    pub fn new(host: Box<dyn Host>) -> Game {
        Game { a: 0, x: 0, y: 0, zero: false, minus: false, carry: false, saved: Vec::new(), second: false, ram: [0; 0x800], data: DATA,
            bank: 0, pads: [0; 2], fixes: false, smooth: false, skate: [Default::default(); 10], keepers: [Default::default(); 2], puck: Default::default(), brawl: Default::default(), placed: Vec::new(), round_over: false, screen: Screen::new(), sound: Sound::new(), input: Default::default(), host, wider: false, before: Vec::new(), still: 0, luck: 0x1357_9bdf, nothing: 0 }
    }
    pub fn get(&self, address: u16) -> u8 {
        match address {
            0..=0x1fff => self.ram[address as usize & 0x7ff],
            0x8000..=0xbfff => self.data[self.bank as usize * 0x4000 + (address as usize & 0x3fff)],
            0xc000..=0xffff => self.data[0x1c000 + (address as usize & 0x3fff)],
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
            0x4016 => if v & 1 != 0 { self.pads = [self.input[0].bits(), self.input[1].bits()] },
            0x4000..=0x4017 => self.sound.order(address as u8 & 31, v),
            0x8000..=0xffff => self.bank = v & 7,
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
    pub fn note_figure(&mut self, kind: u8, slot: u8) {
        let r = &self.ram;
        self.placed.push(Figure { kind, slot, id: self.a, look: r[0], x: r[2] as i16, y: r[1] as i16 })
    }
    /// a player outside the old picture: the game takes him out of its list here
    pub fn note_away(&mut self) {
        let (r, i) = (&self.ram, self.x as usize);
        let x = i16::from_le_bytes([r[0x3a8 + i], r[0x3b5 + i]]) - i16::from_le_bytes([r[0x40], r[0x41]]);
        self.placed.push(Figure { kind: 2, slot: self.x + 1, id: r[0x301 + i], look: r[0x337 + i], x, y: r[0x3cf + i] as i16 - r[0x42] as i16 })
    }
    pub fn unknown_place(&mut self, address: u16) { self.host.lost(self.bank, address) }
    pub fn save_flags(&mut self) { let v = self.zero as u8 | (self.minus as u8) << 1 | (self.carry as u8) << 2 | (self.second as u8) << 3; self.saved.push(v) }
    pub fn unsave_flags(&mut self) { let v = self.unsave(); self.zero = v & 1 != 0; self.minus = v & 2 != 0; self.carry = v & 4 != 0; self.second = v & 8 != 0 }
}
