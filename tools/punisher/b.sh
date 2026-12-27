# b.sh: build the desk; says what is wrong and fails if it does not build
P=.; cd $P/rs; CARGO_TARGET_DIR=$P/t/rs cargo build --profile ${PROF:-quick} -p desk --features trail > $P/b.txt 2>&1 || { grep -E "^error" -A9 $P/b.txt | head -50; exit 1; }
