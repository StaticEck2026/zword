# NFL Challenge in Rust

Tools that turn the DOS program NFL.EXE (NFL Challenge, XOR Corporation; community update 5.00) into native Rust,
and an Android app round the result. Nothing is emulated in the finished app: every piece of the program becomes a Rust function.

**Not in here:** the game itself, its data, or any code made from it. You need your own copy.

| | |
|---|---|
| `conv/` | reads the program with its overlays and writes the Rust functions (`rs/src/gen`) |
| `units.py`, `patches.py`, `rd.py` | the parts of the program file, and what the update changes in them while it runs |
| `rs/src` | what the program ran on: memory, clock, screen, keyboard, speaker, files. `interp.rs` is only a yardstick for tests: with `--features reference` the original program runs step by step, and both must give the same result |
| `rs/android` | the app: pages, match panels, touch, controller (`ui.rs`), upright field with the men on it (`field.rs`), what the game's text screen says (`read.rs`, `scan.rs`), kicks and returns (`kick.rs`), scouting (`scout.rs`, `look.rs`), stadium sound (`sound.rs`, `ear.rs`), drawing (`gfx.rs`, `gles.rs`); fonts Barlow and Roboto Mono under the Open Font License |
| `season.rs`, `crew.rs`, `office.rs`, `leap.rs` (in `rs/android/src`) | the season mode: fixtures, tables, play-offs, statistics, injuries, line-ups, trades, draft, ageing, honours, records; the league's other games, played by the game itself in the background; the pages; the clean way out of a finished game |
| `rs/src/live.rs` | squads, line-ups and places on the field, taken from the running game's memory |
| `pack.py` | puts the files of the game into one for the app |

`rs/src/font.rs` (the letters of the text screen, `F8`, `F14`, `F16`, 256 letters each) is also left out; any console font of those sizes does.

`conv/gen.py` also wants `images.pkl` and `extra.txt`: the program as it lies in memory while running, and entry points seen there. Both come out of your own copy and are left out too.

The app: `rs/android/build-lib.sh`, then `rs/android/build-apk.sh`. `rs/android/desk` runs it on a computer by script.
