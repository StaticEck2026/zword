#!/bin/bash
# pr.sh "defs" : where the time goes, same pictures every time (seeds 1 and 2)
cd "$(dirname "$0")"; for i in 1 2; do (NHLG=1 L=5 timeout 100 ./t.sh h$i 85 "-DPROFILE -DDET=9000 -DPROFN=9000 -DAUTOPLAY=$i $1" >/dev/null 2>&1)& (L=5 timeout 100 ./t.sh g$i 85 "-DPROFILE -DPROFG -DDET=9000 -DPROFN=9000 -DAUTOPLAY=$i $1" >/dev/null 2>&1)& done; wait; grep -c DONE h1.ser h2.ser g1.ser g2.ser | tr '\n' ' '
python3 lprof.py h1 h2 | head -${2:-45}; python3 gprof.py g1 g2 | cut -c1-90 | head -${3:-14}
