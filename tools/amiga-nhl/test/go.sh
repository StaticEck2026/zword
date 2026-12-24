#!/bin/bash
# go.sh display prefix secs shots...
cd "$(dirname "$0")"; mkdir -p hd_$2/S; printf 'NHL94\n' > hd_$2/S/Startup-Sequence; cp ${NHLOUT:-../out/}game/* hd_$2/
sed "s#hard_drive_0 = .*#hard_drive_0 = $PWD/hd_$2#" t.fs-uae > t_$2.fs-uae; [ -n "$UAEX" ] && printf "$UAEX" >> t_$2.fs-uae
rm -f $2_f*.png; ${PYTHON:-python3} run.py t_$2.fs-uae "$@" >/dev/null 2>&1; grep -a -A200 "NHL loader" $2.ser | head -${L:-60}
