//! Blades of Steel (NES, Europe, 1990) as a native game: no processor, no console, no cartridge.
#![allow(clippy::all, unused_variables, unused_assignments, unreachable_code)]
#![no_std]
extern crate alloc;
mod code;
mod clock;
mod names;
mod screen;
mod sound;
pub mod skate;
pub mod keeper;
pub mod puck;
pub mod brawl;
mod state;
mod course;
mod players;
mod scenes;
mod lists;
mod fights;
mod palettes;
mod music;
pub use puck::Event;
pub use screen::{Screen, HEIGHT, WIDTH};
pub use sound::{Sound, Synth};
pub use state::{Figure, Game, Host, Input};
/// Runs the game. Only comes back if the host never asks for another picture.
pub fn play(host: alloc::boxed::Box<dyn Host>) { play_as(host, true) }
/// With the skating of the old game or the new one.
pub fn play_as(host: alloc::boxed::Box<dyn Host>, smooth: bool) {
    let mut g = Game::new(host);
    g.fixes = true;
    g.smooth = smooth;
    run(&mut g)
}
/// Every picture has one round of the game.
pub fn run(g: &mut Game) {
    code::reset(g);
    loop {
        // in the middle of play a voice no longer holds up the game
        if g.fixes && matches!(g.ram[0x18], 2 | 5) && g.ram[0x30] == 7 { g.still = 0 }
        while g.still > 0 && g.fixes {
            g.still -= 1;
            g.host.show(&mut g.screen, &mut g.sound);
        }
        code::next_picture(g);
        g.placed.clear();
        g.screen.skaters = [[-1.0, 0.0, 0.0, -1.0]; 10];
        g.screen.wind = [(0.0, 0); 10];
        for k in g.keepers.iter_mut().chain(&mut g.screen.keepers) { k.on = false }
        code::every_picture(g);
        puck::tell(g);
        if g.ram[0x30] != 0x10 || g.ram[0x80] < 2 { g.brawl.on = false }
        g.screen.brawl = g.brawl;
    }
}
#[doc(hidden)]
pub mod inside { pub use crate::code::*; pub use crate::state::DATA; }
