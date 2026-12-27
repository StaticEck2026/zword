# Digger T. Rock HD

A native Rust version of the NES game (no emulator) with a new widescreen picture. Work in progress. Needs your own copy of the game as `rom/digger.nes`; no game data is kept here.

- `flow.py`, `gen_rs.py`, `names.py`, `mkdata.py`, `mkr.sh` turn the game's routines and data into Rust (`rs/game`).
- `rs/check` plays the Rust version and the original side by side and compares every picture and the whole memory.
- `rs/look` draws the new picture from what the game remembers; it never changes the game.
- `art/` draws everything new by code. `eight.py` makes the figures: the game's own dots and lines with flat colours for each part, taken from the 64 of the 8-bit machines, and one dark line round them.
- `art/tex8.py` makes rock, earth, sand, ice and brick in five flat steps, `small.py` brings finely drawn things down to the dots of the game, `tiny.py` holds what is set dot by dot.
- `art/pack.py` writes it all into `rs/look/data/art.dat`; `shots.py`, `states.py`, `see.py` make pictures for checking.
