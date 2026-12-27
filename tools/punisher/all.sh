# all.sh TAG FRAMES EXTRA...: every part of every mission (or those in LIST), three at a time
P=.; cd $P; . ./keys.sh; TAG=$1; FR=$2; shift 2; X="$*"; T=150; export M TAG FR X T
xargs -P ${N:-3} -I{} sh -c 'sh run.sh $TAG-$(echo {} | tr -d :+) level={} frames=$FR log $X keys=$M,1310:b0:3,1420:28:4 > /dev/null 2>&1; echo "{} $(grep -cE "^\[" r/$TAG-$(echo {} | tr -d :+).txt) $(grep -hE "STOPPED|pictures in" r/$TAG-$(echo {} | tr -d :+).txt | head -1 | cut -c1-160)"' < ${LIST:-parts.txt} > r/$TAG.sum
