# try.sh ARGS…: build and run
P=.; cd $P/rs; CARGO_TARGET_DIR=$P/t/rs timeout 300 cargo build --profile quick -p desk --features trail 2>&1 | grep -E "^error" -A7 | head -60
[ $? = 0 ]; cd $P; [ -n "$N" ] || timeout ${T:-40} $P/t/rs/quick/desk iso/game.iso saves "$@"
