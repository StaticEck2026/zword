#!/bin/bash
# go.sh name  (uses name.txt -> out dir o_name)
mkdir -p o_$1/wcw_; rm -f o_$1/wcw_/*.png
INP=$PWD/inp.so timeout ${T:-55} xvfb-run -a -s "-screen 0 800x600x24" ./run ../r.z64 $1.txt o_$1 2>&1 | grep -v "video mode\|extension\|use_fbo\|done 0"
