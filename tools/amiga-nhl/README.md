# NHL '94 on a stock Amiga 1200

Builds a native Amiga game from a Mega Drive cartridge image that you supply.
No game code, art or sound is stored here. The scripts read them from your image.

The game's own 68000 logic runs directly on the Amiga's 68EC020, moved to new
addresses. Everything that touched the Mega Drive hardware is replaced by Amiga code:

- `match.c`, `low.S`: the rink screen (bitplanes, copper colours, blitter, sprites)
- `tile.c`: menus and title screens
- `sound.c`: Paula driver. `mksnd.py`, `songs.py`, `rec.py` prepare its data
- `host.c`: start-up, interrupts, joysticks, keyboard, palette fades
- `loader.c`, `loader.S`: the AmigaDOS program that loads the game
- `reloc.py`, `assets.py`, `build.py`: move the logic, convert the art, link it
- `fast.py`: lists what has to change so the game can run from an accelerator's fast memory
- `original/`: scripts that trace the cartridge's code and unpack its art
- `test/`: emulator runs, speed measurements and long soak runs

## Standard and accelerated machines

One program holds both versions. The loader asks for 2 MB of fast memory in one
piece. If it gets it, the game runs from there. If not, it runs in the 2 MB of
chip memory. It prints which one it chose.

Share of screen refreshes that show a new picture (emulator, random play):

| Machine | Open play | Stoppages |
|---|---|---|
| Standard A1200 | about 77% | about 78% |
| 68EC020 + fast memory | about 97% | about 89% |
| 68030 at 28 MHz + fast memory | nearly 100% | about 94% |

The moving spectators are painted into the scrolling rink when they change, not
drawn every picture. While the last picture is still on the screen, the lists
for the next one are written.

The per-player loop, skating, movement and replay recording of the game's logic are
rewritten in `low.S`. `test/det.sh 1600 "1 2" a "" b "-DOLDLOGIC"` plays the same
matches with the rewritten and the original routines and prints checksums of the
game state, which must be equal.

## Building

Set `NHL_WORK` to a folder whose `nhl/` subfolder holds `rom/nhl94.bin`, a copy
of `original/`, the trace results (`t4.pkl`) and the recorded instrument samples
(`snd/`). Then run `python3 build.py` here. It needs numpy, scipy, Pillow and the
`m68k-linux-gnu` tools, and writes `../out/game/NHL94` and `NHL94.dat`.

These are working tools for one cartridge image, not a general converter.
Tested in FS-UAE only, not on a real Amiga.
