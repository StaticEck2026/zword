#!/bin/bash
cd "$(dirname "$0")"; rm -f v??.ser v??_f*.png
for b in $(seq 0 $(($1-1))); do for i in 1 2 3 4; do (./t.sh v$b$i $2 "$3 -DAUTOPLAY=$((${4:-61}+b*4+i))" >/dev/null)& done; wait; done 2>/dev/null
grep "error" ../out/b_v01.log|head -4; grep -a -A22 "BADH\|BADBL\|LISTL" v??.ser | cut -c1-300|head -60; grep -a " OUT\|BADS\|BADC\|BADV\|BADM\|BADD\|CRASH" v??.ser|cut -c1-300|head
