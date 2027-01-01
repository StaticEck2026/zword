# NHL 99, natively

Tools that turn your own copy of the N64 game NHL 99 (USA) into a native Rust program, without an emulator, and an Android app around it. Nothing of the game is in here: bring your own `rom/r.z64`.

- `*.py`: the converter. `ovl.py` unpacks the program parts, `reach.py`/`flow.py` find the routines, `taint.py` works out which values need 64 bits, `emit.py` writes one Rust function per routine to `rs/game/src/gen`.
- `rs/src`: what the machine did, rewritten: threads, pads, saves (`sys.rs`), drawing lists to OpenGL ES 3 (`gfx.rs`, `gl.rs`), sound (`snd.rs`).
- `rs/desk`: runs the game without a screen for tests; `talk` unpacks speech.
- `rs/android`: the app with touch controls and controller support, built without Gradle.
- `unpack`: makes the game's files readable: pictures (`tex.py`), models (`mod.py`), moves as animated glb (`ani.py`, `pose.py`, `glb.py`), sounds (`wav.py`), music (`midi.py`, `song.py`), fonts (`fnt.py`), text (`txt.py`), rosters and statistics (`ros.py`).

    python3 emit.py rs/game/src/gen && cd rs && cargo build --release

## Remix: sixty pictures a second

The menus already bring sixty pictures a second, the match brings thirty, and its rules go one step per picture. So the rules
are left alone and a picture is put between every two: every limb, the puck, the camera and the names stand halfway
(`rs/src/gfx.rs`, `halfway`), and `rs/src/screen.rs` decides which picture is on the screen in which beat. A cut to another
camera gets no picture in between. The steps of time are all the same length (`EVEN` in `emit.py`).
`smooth.py` measures how evenly things move over the screen. `THIRTY=1` gives the old way for comparison.
