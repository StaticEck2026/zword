# Asterix (Master System, 1991)

Reads the art, animations, rooms, sound and code out of a copy of the game that you supply, and translates its Z80 code to C and to Rust. The Rust version is a game that runs on its own (Windows, Linux, browser, Android).
No game code, art, sound or story text is stored here.

Put the cartridge file (512 KB, revision A) in this folder as `ast.sms`, then:

    sh build.sh                                                   # tracing Master System, sound chip
    for j in 0 1 2 3; do python3 harvest.py $j; done               # play every room, note what runs and what is drawn
    for j in 0 1 2 3; do python3 harvest2.py $j 4 1 600; done      # go to every object and every door
    python3 merge.py; python3 ana.py                               # disassembly in all.txt
    sh mk.sh                                                      # C, and a library that holds C and original together
    for j in 0 1 2 3; do python3 cmpt.py $j 4 11 600; done; python3 cmps.py   # each routine: C against original
    for j in 0 1 2 3; do python3 whole2.py $j 4 12 600; done       # the whole game: C against original, picture by picture
    for j in 0 1 2 3; do python3 rdp.py $j 4 31 600; done          # which routine reads which data

The numbers are: part, parts, seed, seconds. Exports: `exp_spr.py`, `exp_lev.py`, `exp_scr.py`, `exp_tiles.py`, `exp_snd.py`, `gen_c.py OUT/code/c`, `exp_code.py OUT` (expects the results of `cmpt.py` and `rdp.py`), `readme.py`.
Needs gcc, numpy and Pillow, and ffmpeg for MP3.

## The native game in Rust

    python3 mkdata.py; sh mkr.sh                                  # game data and Rust routines in rs/, and a library for the comparison
    export CMPLIB=libcmpr WHOLE=1                                 # compare the Rust version from here on
    for j in 0 1 2 3; do python3 cmpt.py $j 4 13 600; done; python3 cmps.py
    for j in 0 1 2 3; do python3 whole2.py $j 4 15 600; done
    for j in 0 1 2 3; do python3 bootr.py $j 600; done             # from switching on
    for j in 0 1 2 3; do python3 pic.py $j 4 16 600; done          # pictures; syn.py: sound
    cd rs && cargo build --release                                # the game for this computer
    sh web/build.sh                                               # one HTML file with touch controls (needs wasm-opt)
    sh android/build-lib.sh; sh android/build-apk.sh              # Android; brings its own key if there is none

- `gen_rs.py`: writes the routines as Rust, and hooks in the fixes (`FIX`)
- `rs/game/src/fixes.rs`: mistakes of the original that the game puts right. `fixcheck.py` (wells), `ladder.py` and `slope3.py` show them, with `FIXES=1` they are gone. `same.py` plays original and fixed version with the same buttons and lists where they part. They use `libfix.so`, a copy of `libcmpr.so`
- `lag.py`: how often the original needs more than its time for a step (with `libsmslag.so` from `build.sh`)
- `rs/check`: ties the routines to `cmpr.c`
- `rs/android/test`: `AppTest.java` runs the app with Robolectric, `load.c` loads the library for each processor (qemu)

`FZ=400` tests `cmpt.py` with made-up values.
