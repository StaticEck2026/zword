#!/bin/bash
# quick build only, shows errors
cd "$(dirname "$0")/../src"; export NHLOUT=$PWD/../out/t_bt/; mkdir -p $NHLOUT; ${PYTHON:-python3} build.py $1 2>&1 | grep -i "error\|assert\|undefined\|variables end\|host " | head -${2:-15}
