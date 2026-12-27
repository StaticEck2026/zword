# Star Wars (NES, 1991)

Takes apart a copy of the game that you supply and translates its 6502 code to Rust. The result runs on its own: no processor, no console, no cartridge.
No game code, art or sound is stored here.

Put the cartridge file in this folder as `sw.nes`, then:

    python3 take-apart/emu.py ; python3 take-apart/nestrace.py sw.nes trace.pkl    # follow the code (ram.bin: a program the game unpacks)
    (cd nes && cargo build --release)                                              # console model for the comparison
    mkdir cov; for j in 0 1 2 3; do python3 harvest.py $j & done; wait             # play every stage, note what runs and what is read
    sh mkr.sh                                                                      # data and routines into rs/game
    (cd rs && cargo build --release); rs/target/release/check 1 60                 # original beside the Rust game: seed, seconds, [stage]

The widescreen version (384 x 216, everything redrawn, figures shaded from the game's own frames):

    mkdir -p v dump art/out; python3 art/coll.py                                   # note how each screen outside the levels appears
    cd art; for f in desert town bay bar trench; do python3 $f.py; done                # levels; caves, crawler, ds, hangar and rooms take level numbers
    python3 hangar.py 13 23; python3 rooms.py 16 21 22                             # ... and so on
    for f in people portrait heavens cockpit stage hud pads tab; do python3 $f.py; done; python3 pack.py; cd ..            # figures, screens, shields and buttons -> rs/game/data/art.dat
    cd rs; cargo build --release -p star-wars; sh web/build.sh                     # desktop, one-file browser page
    sh android/build-lib.sh; (cd android; ANDROID_JAR=... JAVA_JAR=... sh build-apk.sh)

- `rs/game/src/wide.rs`, `land.rs`, `scene.rs`: the new picture; it only looks at the game's memory, so the game plays the same with it (`check` runs with it, too)
- `rs/game/src/sound.rs`: the sound maker; `rs/hear` writes it to a file; `dof.rs`: soft distance; `touch.rs`: touch controls and settings board
- `rs/desktop`, `rs/web`, `rs/android`: the three hosts; `rs/android/test`: tests for Robolectric; `rs/heap`: memory the Android version needs
- `nes/`: 6502, MMC3, picture and sound registers. `real` counts cycles; `ideal` lets every round of the game finish in time, which is what the native game does
- `gen_rs.py`, `flow.py`: one Rust function per routine; jumps become `if`, `loop` and labelled blocks
- `mkdata.py`: levels, graphics, animations and tunes without the program (the places the game also reads as numbers stay)
- `rs/check`: compares memory, screen memory, colours, figures, sound orders and the picture itself after every picture
- `take-apart/`: the earlier tools for graphics, characters, levels, text and sound; `overhaul/`: the redrawn cartridge
