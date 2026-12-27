set -e
cd $(dirname $0); PY=${PY:-../pyenv/bin/python}
$PY mkdata.py; $PY gen_rs.py
{ cat <<'X'
//! Digger T. Rock (NES, 1990) as a native game: no processor, no console, no cartridge.
#![allow(clippy::all, unused_variables, unused_assignments, unreachable_code)]
#![no_std]
extern crate alloc;
mod code;
mod clock;
mod names;
mod screen;
mod sound;
mod state;
mod table_jumps;
mod wider;
X
cat mods.txt; cat <<'X'

pub use screen::{Screen, HEIGHT, WIDTH};
pub use sound::{Sound, Synth};
pub use state::{Figure, Game, Host, Input};
/// Runs the game. Only comes back if the host never asks for another picture.
pub fn play(host: alloc::boxed::Box<dyn Host>) {
    let mut g = Game::new(host);
    g.fixes = true;
    run(&mut g)
}
/// Every picture has one round of the game; where it stands is a routine named in its memory.
pub fn run(g: &mut Game) {
    code::reset(g);
    let mut other = None;
    loop {
        code::next_picture(g);
        g.round_over = false;
        g.placed.clear();
        code::every_picture(g);
        wider::look_around(g, &mut other);
    }
}
#[doc(hidden)]
pub mod inside { pub use crate::code::*; pub use crate::state::DATA; }
X
} > rs/game/src/lib.rs
