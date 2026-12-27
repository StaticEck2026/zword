# Star Wars (NES, 1991)

Takes apart a copy of the game that you supply and translates its 6502 code to Rust. The result runs on its own: no processor, no console, no cartridge.
No game code, art or sound is stored here.

Put the cartridge file in this folder as `sw.nes`, then:

    python3 take-apart/emu.py ; python3 take-apart/nestrace.py sw.nes trace.pkl    # follow the code (ram.bin: a program the game unpacks)
    (cd nes && cargo build --release)                                              # console model for the comparison
    mkdir cov; for j in 0 1 2 3; do python3 harvest.py $j & done; wait             # play every stage, note what runs and what is read
    sh mkr.sh                                                                      # data and routines into rs/game
    (cd rs && cargo build --release); rs/target/release/check 1 60                 # original beside the Rust game: seed, seconds, [stage]

- `nes/`: 6502, MMC3, picture and sound registers. `real` counts cycles; `ideal` lets every round of the game finish in time, which is what the native game does
- `gen_rs.py`, `flow.py`: one Rust function per routine; jumps become `if`, `loop` and labelled blocks
- `mkdata.py`: levels, graphics, animations and tunes without the program (the places the game also reads as numbers stay)
- `rs/check`: compares memory, screen memory, colours, figures, sound orders and the picture itself after every picture
- `take-apart/`: the earlier tools for graphics, characters, levels, text and sound; `overhaul/`: the redrawn cartridge
