# makes all scenery, packs it, builds the test bench
# WORK: folder with the analysis tools and the game, HD: this folder, GAME: the Rust source
cd "$WORK"; P=python3
if [ "$1" != code ]; then ($P $HD/scene.py | grep -v pieces | cut -c1-60) & $P $HD/cave.py >/dev/null & wait; $P $HD/pack.py && cp $HD/hd.dat $GAME/game/data/; fi
cd "$GAME" && cargo build --release -p hdtest 2>&1 | grep -E "^(error|warning: unused)" -A9
