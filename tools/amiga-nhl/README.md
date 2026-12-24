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
| Standard A1200 | about 82% | about 80% |
| 68EC020 + fast memory | about 99% | about 94% |
| 68030 at 28 MHz + fast memory | nearly 100% | about 97% |

The moving spectators are painted into the scrolling rink when they change, not
drawn every picture. While the last picture is still on the screen, the lists
for the next one are written.

Players are drawn from the top of the screen to the bottom, in the same direction as
the display. `race()` in `match.c` works out whether every blit still to come will be
over before the beam reaches its first line. If so, the picture goes up without waiting
for the blitter. Build with `-DCHKRACE` to measure every one of those blits against the
real beam position: the third number of each `RACES` line counts the late ones and must
be 0, and so must the first number after `strobe` (swaps too late for the copper).

`build.py` also clears what only the console needed: the cartridge header, its start-up
check, the licence line in the title credits, a developer's switch that nothing sets, and
drivers of the old picture and sound chips. A routine is only cleared if no other
code refers to it.

The per-player loop, steering, skating, movement and replay recording of the game's logic are
rewritten in `low.S`. `test/det.sh 1600 "1 2" a "" b "-DOLDLOGIC"` plays the same
matches with the rewritten and the original routines and prints checksums of the
game state, which must be equal.

## Building

Set `NHL_WORK` to a folder whose `nhl/` subfolder holds `rom/nhl94.bin`, a copy
of `original/`, the trace results (`t4.pkl`) and the recorded instrument samples
(`snd/`). Then run `python3 build.py` here. It needs numpy, scipy, Pillow and the
`m68k-linux-gnu` tools, and writes `../out/game/NHL94` and `NHL94.dat`.

`adf.sh` makes a single bootable floppy instead. The game is packed with LZ4 and the
loader (`unpack.h`) unpacks it while it reads, because a stock machine has no room for
both copies. A checksum catches a damaged disk. It also needs `amitools` and `lz4`.

These are working tools for one cartridge image, not a general converter.
Tested in FS-UAE only, not on a real Amiga.
