#!/bin/bash
# flick.sh name display secs "extra conf" "defs" "keys" : build, record the screen at 60 pictures a second, list pictures that flash and vanish
cd "$(dirname "$0")"; mkdir -p flk; export NHLOUT=$PWD/../out/t_f$1/; mkdir -p $NHLOUT; (cd ../src; ${PYTHON:-python3} build.py $5 >../out/b_f$1.log 2>&1 || exit 1) || { grep rror ../out/b_f$1.log|head -4; exit 1; }
mkdir -p hd_f$1/S; printf 'NHL94\n' > hd_f$1/S/Startup-Sequence; cp $NHLOUT/game/* hd_f$1/
sed "s#hard_drive_0 = .*#hard_drive_0 = $PWD/hd_f$1#;s/warp_mode = 1/warp_mode = 0/" t.fs-uae > f_$1.fs-uae; printf "$4" >> f_$1.fs-uae
(KEYS="$6" timeout $(($3+8)) ${PYTHON:-python3} run.py f_$1.fs-uae :$2 flk/$1 $3 >/dev/null 2>&1)& sleep 2
ffmpeg -y -loglevel error -f x11grab -framerate 60 -video_size 960x720 -i :$2 -t $(($3-5)) -vf scale=480:360:flags=neighbor -c:v libx264 -preset ultrafast -qp 0 flk/$1.mkv; wait
sed "s#flk/v.mkv#flk/$1.mkv#" flash.py > flk/an_$1.py; echo "== $1"; ${PYTHON:-python3} flk/an_$1.py | awk 'NR==1||$3+0!=-1' | sed 's/np.float64//g' | head -40; strings flk/$1.ser | tail -1 | cut -c1-120
