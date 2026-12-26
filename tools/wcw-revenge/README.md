# WCW/nWo Revenge (Nintendo 64, 1998)

Reads the code, graphics, 3D models, wrestlers, motions, arenas, music, sound and text out of a copy of the game that you supply.
No game code, art or sound is stored here.

Work in a copy of this folder. Put the USA cartridge file (16 MB, big-endian) there as `r.z64` and set `ZWORD` to the zword program. Then:

    gcc -O2 -shared -fPIC -o lz.so lz.c; gcc -O3 -march=native -shared -fPIC -o ras.so ras.c -lm
    mkdir -p out/complete
    python3 mkelf.py; python3 dcall.py; python3 code.py            # C-like code, assembly
    python3 dmake.py data; python3 txt.py; python3 gfx.py          # all 7657 files, text, pictures
    python3 smake.py lib; python3 smake.py cos                     # models, costumes
    for i in 0 1 2 3; do python3 wmake.py $i 4; done               # each wrestler with moves
    for i in 0 1 2 3; do python3 lib.py $i 4; done; python3 dmake.py ani   # all motions
    for i in 0 1 2 3; do python3 sx.py $i 4; done                  # music and sounds, in sndx/

Arenas are read from the running game (needs mupen64plus and xvfb):

    cd emu; gcc -O2 -I/usr/include/mupen64plus -o run run.c -ldl; gcc -O2 -shared -fPIC -I/usr/include/mupen64plus -o inp.so inp.c
    for i in 0 1 2 3 4 5; do bash go.sh ar$i; done; cd ..
    python3 smake.py scenes; python3 vmake.py                      # arenas, entrance stages, one self-contained viewer page

Everything else goes to `out/`. Needs numpy, Pillow, capstone, numba and ffmpeg.

- `fs.py`, `lz.c`: the file table and its packing
- `mips.py`, `mkelf.py`: the three code parts (main, menus, match) wrapped as ELF for zword; `xref.py`: who uses an address
- `w3.py`, `mv.py`, `wt.py`: models, skeleton, motions, wrestlers and their move sheets
- `inv.py`, `pairs.py`: what kind of file each number is, which palette belongs to which texture
- `scene.py`, `dl.py`, `arena.py`, `stage.py`: display lists, arenas, entrance stages
- `snd.py`: the game's music player and sample format
