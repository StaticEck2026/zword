#!/bin/bash
# acc.sh secs "defs" mult seeds.. : speed on a 68030 with fast memory (multiplier 16 is about 56 MHz), exact timing
cd "$(dirname "$0")"; S=$1;D=$2;M=$3;shift 3
for i in "$@"; do (UAEX="\nfast_memory = 8192\nuae_cpu_model = 68030\nuae_cpu_cycle_exact = true\nuae_cpu_memory_cycle_exact = true\nuae_cpu_multiplier = $M\n" L=300 ./t.sh k$i $S "-DSTATS -DAUTOPLAY=$i $D" >k$i.o; grep -A5 "CRASH\|rror" k$i.o | cut -c1-400)& done; wait
P=""; for i in "$@"; do P="$P k$i"; done; python3 spd.py $P
