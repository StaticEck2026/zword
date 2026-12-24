#!/bin/bash
# t.sh prefix secs "defs" : build with the given switches in a folder of its own and run
cd "$(dirname "$0")/.."; export NHLOUT=$PWD/../out/t_$1/; mkdir -p $NHLOUT
${PYTHON:-python3} build.py $3 >../out/b_$1.log 2>&1 || { echo BUILD error; grep -v warning ../out/b_$1.log | tail -20; exit 1; }
D=$((60 + $(printf "$1" | cksum | cut -d" " -f1) % 900)); timeout $(( $2 + 8 )) ../emu/go.sh :$D $1 $2 | ${PYTHON:-python3} ../emu/sym.py
