# Castle of Illusion (Master System, 1990)

Reads the art, animations, levels, sound and code out of a copy of the game that you supply, and translates its Z80 code to C and to Rust. The Rust version is a game that runs on its own (Windows, Linux, browser).
No game code, art or sound is stored here.

Put the cartridge file in this folder as `coi.sms`, then:

    sh build.sh                                              # tracing Master System, sound chip
    for j in 0 1 2 3 4 5 6 7; do python3 harvest.py $j; done  # play every room, note what runs and what is drawn
    cp covh0.npy cov.npy; python3 covchk.py; python3 ana.py > o.txt   # disassembly in all.txt
    sh mk.sh                                                 # C in cout/, and a library that holds C and original together
    for j in 0 1 2 3; do FZ=1 FE=400 SH=1 python3 cmpt.py $j; done; python3 cmps.py   # each routine: C against original
    for j in 0 1 2 3; do python3 whole2.py $j; done          # the whole game: C against original, picture by picture
    for j in 0 1 2 3; do python3 rdp.py $j; done             # which routine reads which data

Then the exports, each with an output folder: `h10.py`, `exp_spr.py`, `unm2.py`, `exp_lev.py`, `exp_snd.py OUT 0..3`, `exp_scr.py OUT 0..3`, `tset.py`, `exp_tiles.py`, `gen_c.py OUT/code/c`, `exp_code.py OUT`.
`exp_code.py` expects the results of `cmpt.py` and `rdp.py`.

Needs gcc, numpy and Pillow, and ffmpeg for MP3.

- `sms.c`, `sms.py`: Z80, video chip and sound log; the whole state is one struct
- `zdis.py`, `ana.py`: disassembler that follows code, tables and bank switches
- `z2c.py`, `gen_c.py`: Z80 to C (which flags are needed, `if`/loops, routines that leave their caller)
- `cmp.c`, `cmpt.py`, `whole2.py`: comparison of the C with the original
- `lev.py`, `rooms.py`, `obj.py`, `fmt.py`: levels, objects and packing
- `medst.sh`, `medmk.py`, `medgo.sh`, `medcmp.py`: picture comparison with mednafen, through its save states

## The native game in Rust

After the steps above:

    sh mkr.sh                                                # game data and Rust routines in rust/, and a library for the comparison
    export CMPLIB=libcmpr                                    # compare the Rust version from here on
    for j in 0 1 2 3; do SH=1 python3 cmpt.py $j; done; python3 cmps.py
    for j in 0 1 2 3; do python3 whole2.py $j; done          # rooms, bosses and scenes
    for j in 0 1 2 3; do python3 bootr.py $j; done           # from switching on
    for j in 0 1 2 3; do python3 pic.py $j; done             # pictures; syn.py: sound
    cd rust && cargo build --release                         # the game for this computer
    sh web/build.sh                                          # one HTML file with touch controls (needs wasm-opt)

- `gen_rs.py`: writes the routines as Rust; jumps that do not fit `if` and `loop` become labelled blocks
- `mkdata.py`: levels, pictures and tunes without the program (it keeps the places the game also reads as numbers)
- `rust/android`: the Android app, built without Google's SDK or NDK: `build-lib.sh`, then `build-apk.sh`. `test/AppTest.java` runs it with Robolectric (native graphics, `standins` replaces the androidx.test library), `test/load.c` loads the library for each processor (qemu)
- `rust/game/src/fixes.rs`: two mistakes of the original that the game puts right; `python3 fixcheck.py` shows them, `FIXES=1 python3 fixcheck.py` shows them gone. The comparisons run without the fixes unless `FIXES=1` is set
- `rust/game`: state, screen and sound; `rust/desktop`: SDL2 window; `rust/web`: the page; `rust/check`: ties the routines to `cmpr.c`

`FZ=1` tests with made-up values; set `WHOLE=1` with it, since those also read the program's own bytes.

## HD

`hd/` holds the widescreen version with redrawn scenery; see `hd/README.md`.
