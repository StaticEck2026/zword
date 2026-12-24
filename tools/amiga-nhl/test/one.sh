#!/bin/bash
# one.sh name "extra conf" "defs" display secs shots... : build and run, pictures at the given times
cd "$(dirname "$0")"; export NHLOUT=$PWD/../out/t_$1/; mkdir -p $NHLOUT; (cd ../src; ${PYTHON:-python3} build.py $3 >../out/b_$1.log 2>&1)||{ grep rror ../out/b_$1.log; exit 1; }
UAEX="$2" timeout $(($5+30)) ./go.sh :$4 $1 $5 ${@:6} >$1.o
