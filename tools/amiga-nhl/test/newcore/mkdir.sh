#!/bin/bash
# mkdir.sh name "defs" "conf lines": test build as a folder g_name for the browser core
cd "$(dirname "$0")"; PY=$PWD/../../pyenv/bin; export NHLOUT=$PWD/../out/p_$1/; mkdir -p $NHLOUT g_$1/S; (cd ../src; $PY/python build.py $2 >../out/b_p$1.log 2>&1)||{ grep rror ../out/b_p$1.log;exit 1; }
cp $NHLOUT/game/* g_$1/; printf 'NHL94\n' > g_$1/S/Startup-Sequence; printf "filesystem2=rw,DH0:HD:/hd,0\nfilesystem=rw,HD:/hd\n$3" > g_$1/g.uae
