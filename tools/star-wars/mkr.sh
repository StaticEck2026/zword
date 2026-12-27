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
mod wide;
mod scene;
mod land;
mod dof;
mod touch;
X
cat mods.txt; cat <<'X'

pub use screen::{Screen, HEIGHT, WIDTH};
pub use sound::{Sound, Synth};
pub use wide::{TALL, WIDE};
pub use dof::Dof;
pub use touch::{button_colours, panel_at, BUTTONS, PANEL};
pub use state::{Game, Host, Input};
/// Runs the game. Only comes back if the host never asks for another picture.
pub fn play(host: alloc::boxed::Box<dyn Host>) {
    let mut g = Game::new(host);
    g.fixes = true;
    g.wide = Some(alloc::boxed::Box::new(wide::Wide::new()));
    code::reset(&mut g);
}
#[doc(hidden)]
pub mod inside { pub fn new_look(g: &mut crate::Game) { g.wide = Some(alloc::boxed::Box::new(crate::wide::Wide::new())) } pub fn load(n: usize) -> Option<alloc::boxed::Box<crate::land::Land>> { crate::land::Land::load(n).map(alloc::boxed::Box::new) } pub use crate::code::*; pub use crate::state::DATA; pub use crate::wide::Wide; }
X
} > rs/game/src/lib.rs
