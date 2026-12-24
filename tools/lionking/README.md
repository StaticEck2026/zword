# The Lion King (DOS, 1994)

Reads the art, animations, levels, sound, music, text and code out of a copy of the game that you supply.
No game code, art or sound is stored here.

Work in a new folder that holds these scripts and the game's files in `in/lionking/`, with `ZWORD` set to the zword program:

    python un.py                       # unpack LIONKING.EPF to raw/
    python le.py; python disasm.py     # load LIONKING.EXE and list its code
    python elf.py; mkdir st; "$ZWORD" import w.elf --store st > imp.json; python dec.py   # C-like code
    python ex2.py sprites; python ex2.py anims_
    for i in 0 1 2 3 4 5 6 7 8 9 10 11; do python ex3.py $i; done
    python ex4.py sound; python ex4.py music
    for p in blk rest code data; do python ex5.py $p; done
    python viewer.py                   # one self-contained page

Everything goes to `O/`. Needs numpy, Pillow, capstone, and ffmpeg built with libopenmpt.

- `lz.py`: EPFS archive and its LZW packing
- `spr.py`, `mp.py`, `rmap.py`, `lv.py`: sprites and level maps
- `banks.py`, `anims.py`, `common.py`: sprite banks, frame records, animation data, names and colours
- `elf.py`: wraps the relocated 32-bit program in an ELF so that zword can read it

The addresses belong to the one build that was read. The game's start-up question is not bypassed, and the
code and data behind it are left out of the listings.
