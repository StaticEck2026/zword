# bj.sh: the app's library for this computer
P=.; cd $P/rs; CARGO_TARGET_DIR=$P/t/rs cargo build --profile quick -p punisher_android --features punisher_android/desk > $P/bj.txt 2>&1 || { grep -E "^error" -A9 $P/bj.txt | head -40; exit 1; }
