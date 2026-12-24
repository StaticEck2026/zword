#!/bin/bash
# one bootable floppy with the packed game: adf.sh [out.adf]   (needs xdftool from amitools, and the lz4 Python module)
A=$(realpath "${1:-NHL94.adf}"); cd "$(dirname "$0")"; export NHLOUT=${NHLOUT:-$PWD/../out/floppy/}; mkdir -p "$NHLOUT"
python3 build.py -DFLOPPY || exit 1
printf 'NHL94\n' > "$NHLOUT/ss"; rm -f "$A"
xdftool "$A" format NHL94 ffs + boot install + write "$NHLOUT/game/NHL94" + write "$NHLOUT/game/NHL94.dat" + makedir S + write "$NHLOUT/ss" S/Startup-Sequence
