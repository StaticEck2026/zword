#!/bin/bash
# m.sh secs "defs" seeds... : speed measurement with several seeds side by side
cd "$(dirname "$0")"; S=$1; D=$2; shift 2; P=""
rm -f q?.ser; for i in "$@"; do (L=300 ./t.sh q$i $S "-DSTATS -DAUTOPLAY=$i $D" | grep -i "CRASH\|error" | cut -c1-160 | head -3) & P="$P q$i"; done; wait; python3 spd.py $P
