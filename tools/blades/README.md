# Blades of Steel HD

A native Rust version of the NES game (Europe; no emulator) with a new widescreen picture. Work in progress. Needs your own copy of the game as `blades.nes`; no game data is kept here.

- `flow.py`, `gen_rs.py`, `names.py`, `mkdata.py`, `mkr.sh` turn the game's routines and data into Rust (`rs/game`).
- `rs/check` plays the Rust version and the original side by side and compares every picture and the whole memory.
- `rs/look` draws the new picture from what the game remembers; it never changes the game.
- `rs/look/src/moves.rs` watches what happens on the ice (who has the puck, shots, hits, goals) and shows a skater in one of twenty new movements where it fits.
- `art/moves.py` holds these twenty movements as poses. The jointed figure that wears them (`art/doll.py`) is put together from the game's own dots and is therefore not here.
- `art/` draws rink, people, boards and letters by code; `art/pack.py` writes it all into `rs/look/data/art.dat`.
- `rs/bench` plays with random keys and keeps pictures; `CROP=dir` keeps a strip of every new movement, `MOVES=1` lists them.
