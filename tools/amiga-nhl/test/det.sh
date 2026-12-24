#!/bin/bash
# det.sh pictures "seeds" name1 "defs1" [name2 "defs2"...] : the same pictures in every build; lines per picture (262 = one frame). At most four at once.
cd "$(dirname "$0")"; N=$1; A=$2; shift 2; L=""
while [ $# -gt 1 ]; do for a in $A; do rm -f d$1$a.ser; (L=400 ./t.sh d$1$a ${SECS:-60} "-DDET=$N -DAUTOPLAY=$a $2" | grep -i "CRASH\|error" | cut -c1-300 | head -2)& L="$L $1$a"; done; shift 2; done; wait
python3 detsum.py $L
