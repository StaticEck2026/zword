//! Castle of Illusion as a native game: no processor, no console, no cartridge.
//!
//! * `main_code`, `game_code`, `objects`, `slopes`, `music`: the rules of the game, one Rust function per routine
//! * `state`: the variables these functions work on
//! * `fixes`: mistakes of the original that are put right
//! * `screen`: draws the picture
//! * `sound`: makes the sound
#![allow(clippy::all, unused_variables)]
#![no_std] // needs nothing from an operating system, so it runs anywhere
extern crate alloc;
use alloc::boxed::Box;
mod code;
mod fixes;
mod game_code;
mod main_code;
mod music;
mod names;
mod objects;
mod screen;
mod slopes;
mod sound;
mod state;
mod table_jumps;
pub use screen::{Screen, HEIGHT, WIDTH};
pub use sound::{Sound, Synth};
pub use state::{Game, Host, Input};

/// Runs the game. Only comes back if the host never asks for another picture.
pub fn play(host: Box<dyn Host>) {
    let mut g = Game::new(host);
    g.fixes = true;
    main_code::reset(&mut g);
}

/// For the checks against the original: single routines by number, and the main loop.
#[doc(hidden)]
pub mod inside {
    pub use crate::code::*;
    pub use crate::state::DATA;
}
