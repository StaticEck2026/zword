# The Mystery Project

NHL '94 for the Mega Drive as a native Android game in Rust (no emulator), with a newly drawn rink. Needs your own copy of the game as `rom.bin`; no game data is kept here.

- `parts.py` and `gen.py` turn the traced routines (`t4.pkl`, made with zword) into Rust (`rs/game/src/p0.rs` to `p7.rs`, `calls.rs`).
- `rs/game` holds the machine around them: picture, pads and sound, and `look.rs`, which draws the new rink without changing the game, and `led.rs`, the boards of lights with their messages.
- `cmp.sh` plays the Rust version and the original side by side and compares every picture; `soak.sh` lets many robots play and tells crashes only; `miss.py` looks for routines that were never translated; `snd.py` compares the sounds.
- `art/` draws the rink, the boards with their made-up firms, the stands and the buttons by code, and writes `rink.dat` and `ui.dat`. `icon.py` draws the app's icon.
- `rs/android` is the app: `build-lib.sh`, then `build-apk.sh` (`SIGN_PASS` is the password for the signing key).
