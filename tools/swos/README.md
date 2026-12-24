# Sensible World of Soccer (Amiga)

Reads the code, art, animations, sound and team data out of an SWOS 96/97 hard-disk folder that you supply.
No game code, art, sound or team data is stored here.

- `rnc.c`: unpacks the packed files
- `tr.py`, `d.py`: trace and list the 68000 programs `SWOS` and `SWOS2`
- `pic.py`, `gfx1.py`, `spr.py`, `anim.py`, `sh.py`: pictures, pitches, sprites, kits and animations
- `snd.py`, `sndrun.py`: play the music and effects with the game's own player
- `teams.py`: teams, players, kits, cups and prices
- `ex1.py`, `ex2.py`, `ex3.py`: write everything to `O/pkg/`
- `code.py`: C-like code with `zw`. It borrows a Mega Drive cartridge header (`../nhl/rom/nhl94.bin`) so that `zw`
  reads the program as 68000 code at its real address
- `viewer.py`, `viewer.tpl.html`: the animation viewer, one self-contained page

Work in a folder that holds the unpacked game files in `un/`, the original disk files in `disk/`, a `w/` folder and
these scripts. Run `tr.py` first. The addresses belong to one build of the game (the 2024/25 edition).
Needs numpy, Pillow, capstone, machine68k and ffmpeg.
