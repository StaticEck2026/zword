# go.sh CODE? WORLDS…: packs and builds the bench
S=/tmp/claude-0/s/646528821162/scratchpad; cd $S/ast/hd2; if [ "$1" = code ]; then shift; fi
$S/pyenv/bin/python pack2.py "$@" 2>&1 | tail -4 && cd ../hdgame/rs && cargo build --release -p hdtest 2>&1 | grep -E "^(error|warning: unused)" -A9 | head -60; cp target/release/hdtest $S/ast/hd2/ht
