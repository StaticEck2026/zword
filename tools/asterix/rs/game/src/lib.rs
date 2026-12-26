//! Asterix as a native game: no processor, no console, no cartridge.
//!
//! * `main_code`, `game_code`, `player`, `enemies`, `enemies_later`, `figures`, `music`: the rules of the game, one Rust function per routine
//! * `state`: the variables these functions work on
//! * `fixes`: mistakes of the original that are put right
//! * `screen`: draws the picture
//! * `wide`: draws the first level with new scenery
//! * `dof`: makes what is far away a very little softer
//! * `sound`: makes the sound
#![allow(clippy::all, unused_variables)]
#![no_std] // needs nothing from an operating system, so it runs anywhere
extern crate alloc;
use alloc::boxed::Box;
mod code;
mod game_code;
mod main_code;
mod music;
mod names;
mod enemies;
mod fixes;
mod enemies_later;
mod figures;
mod player;
mod screen;
mod sound;
mod state;
mod table_jumps;
mod dof;
mod land;
mod objects;
mod plates;
mod screens;
mod wide;
pub use plates::{button_colours, panel_at, BUTTONS, PANEL};
pub use dof::Dof;
pub use screen::{Screen, HEIGHT, MOST, WIDTH};
pub use sound::{Sound, Synth};
pub use state::{Game, Host, Input};

/// Runs the game. Only comes back if the host never asks for another picture.
pub fn play(host: Box<dyn Host>) {
    let mut g = Game::new(host);
    g.fixes = true;
    g.screen.all_figures = true;
    g.wide = Some(Box::new(wide::Wide::new()));
    main_code::reset(&mut g);
}

/// For the checks against the original: single routines by number, and the main loop.
#[doc(hidden)]
pub mod inside {
    pub use crate::code::*;
    pub use crate::state::DATA;
    pub use crate::wide::Wide;
}
