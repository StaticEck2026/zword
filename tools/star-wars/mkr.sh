set -e
cd $(dirname $0); PY=${PY:-python3}
$PY mkdata.py; $PY gen_rs.py
{ cat <<'X'
//! Star Wars (NES, 1991) as a native game: no processor, no console, no cartridge.
#![allow(clippy::all, unused_variables, unused_assignments, unreachable_code)]
#![no_std]
extern crate alloc;
mod code;
mod clock;
mod fixes;
mod names;
mod screen;
mod sound;
mod state;
mod table_jumps;
X
cat mods.txt; cat <<'X'

pub use screen::{Screen, HEIGHT, WIDTH};
pub use sound::Sound;
pub use state::{Game, Host, Input};
/// Runs the game. Only comes back if the host never asks for another picture.
pub fn play(host: alloc::boxed::Box<dyn Host>) {
    let mut g = Game::new(host);
    g.fixes = true;
    code::reset(&mut g);
}
#[doc(hidden)]
pub mod inside { pub use crate::code::*; pub use crate::state::DATA; }
X
} > rs/game/src/lib.rs
