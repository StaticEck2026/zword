# KEYS from to [K]: one piece of film
o=v/s6_$2.mp4; n=$(($3-$2+1)); [ -n "$4" ] && export K=$4
Z=3 rs/target/release/blades_bench 426x240 - "$1" $(seq -s, $2 $3) 2>/dev/null | head -c $((n*1278*720*3)) | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1278x720 -r 60 -i - -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p $o
