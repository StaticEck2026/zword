# Castle of Illusion HD

The Rust version of the game with new widescreen scenery (320x180, the console's 64 colours). The rules are the same routines as in `../rust`; only the picture is drawn anew.
Neither the game's data nor the packed pictures nor the translated routines are in the repository.

First follow `../README.md` up to `mkr.sh`; copy the routines it writes (`main_code.rs`, `game_code.rs`, `objects.rs`, `music.rs`, `slopes.rs`, `names.rs`, `table_jumps.rs`, `check/src/list.rs`) and `castle.dat` to `rust/`.

- `c0.py` to `c5.py` draw the worlds, `c6.py` to `c9.py` the practice and boss rooms, `halls.py` the castle halls, story scenes and title; `base.py`, `draw.py`, `stuff.py`, `toys.py`, `sweets.py` are the brushes
- `obj.py` draws the things in the rooms, `head.py` the picture in the status bar, `cuts.py` takes lettering and figures out of pictures of the running game
- `pack.py 0 1 2 3 4 5` builds the rooms and writes `worlds.dat`; `go.sh` then builds the bench `ht`
- `see.py`, `shot.py`: pictures of any place; `same.sh`: the game's memory must be the same with the old and the new look
- `audit.py`: solid blocks that the new picture leaves empty; `pop.py`: where things come and go
- `rust/game/src`: `wide.rs` (picture), `land.rs` (rooms), `things.rs`, `hall.rs` (halls, story, title, menu, credits), `bar.rs` and `plates.rs` (status bar, buttons), `dof.rs`
- `../trailer`: how the trailer is made
- `build.sh`: Linux, Windows, browser and Android
