set -e
cd $(dirname $0); PY=${PY:-../pyenv/bin/python}
$PY mkdata.py; $PY gen_rs.py
{ cat <<'X'
//! Blades of Steel (NES, Europe, 1990) as a native game: no processor, no console, no cartridge.
#![allow(clippy::all, unused_variables, unused_assignments, unreachable_code)]
#![no_std]
extern crate alloc;
mod code;
mod clock;
mod names;
mod screen;
mod sound;
mod state;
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
        code::every_picture(g);
    }
}
#[doc(hidden)]
pub mod inside { pub use crate::code::*; pub use crate::state::DATA; }
X
} > rs/game/src/lib.rs
