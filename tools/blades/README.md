# Blades of Steel HD

A native Rust version of the NES game (Europe; no emulator) with a new widescreen picture. Work in progress. Needs your own copy of the game as `blades.nes`; no game data is kept here.

- `flow.py`, `gen_rs.py`, `names.py`, `mkdata.py`, `mkr.sh` turn the game's routines and data into Rust (`rs/game`).
- `rs/check` plays the Rust version and the original side by side and compares every picture and the whole memory.
- `rs/look` draws the new picture from what the game remembers; it never changes the game.
- `rs/look/src/moves.rs` watches what happens on the ice (who has the puck, shots, hits, goals) and shows a skater in one of twenty new movements where it fits.
- `art/moves.py` holds these twenty movements as poses. The jointed figure that wears them (`art/doll.py`) is put together from the game's own dots and is therefore not here.
- `art/` draws rink, people, boards and letters by code; `art/pack.py` writes it all into `rs/look/data/art.dat`.
- `rs/bench` plays with random keys and keeps pictures; `CROP=dir` keeps a strip of every new movement, `MOVES=1` lists them.

## Movement (0.3)

`hook.py` (after `gen_rs.py`) hands the skating of the ten men to `rs/game/src/skate.rs`: pushes, glide, edges and brakes
after measurements of a later hockey game; switched off, the game still equals the original. The figures are drawn while playing
by a jointed skater (`rs/look/src/doll.rs`, `body.rs`; keys from `art/poses.py`), and `layers.rs` keeps every picture in
parts with positions finer than a dot, which `Game.java` puts together for each picture of the screen (60, 90, 120 or 144 a second).

## Goalkeepers and turning (0.4)

`rs/game/src/keeper.rs` keeps goal for both sides: it stands between puck and net, reads a shot a little late, picks a save
that suits where the puck will cross, smothers loose pucks and passes on. Players no longer steer the goalkeeper; with the
smooth movement switched off the game still equals the original. `rs/look/src/keeper.rs` draws the figure and its saves.
`tr/keep.py` counts saves in matches, `tr/lab.py` on a shooting range, `tr/kstrip.py` shows the movements as strips.

## Arena, glass, puck and shots (0.5)
- `art/bowl.py`, `art/stands.py`: the stands follow the bend of the rink, the stairs slope with the view, glass all round; chapter 13 holds the stairs, chapter 14 which pane each dot belongs to and what is behind it.
- `rs/game/src/puck.rs`: height of the puck (bounce, bar, boards, glass), shots at nine places of the goal, passes to the mate the pad points at, body checks and hits at the boards as events for picture and sound. Only active in the smooth mode; with it switched off the game stays identical to the original.
- `rs/look/src/boards.rs`: trembling and breaking glass, a man who goes through it, a puck in the stands, shadow, aim marks.
- `tr/hits.py` counts such events per minute, `tr/rnd.py` plays with random buttons, `tr/ev.py` shows a piece of the rink over time.
