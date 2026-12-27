# go.sh PROFILE PACKAGE: turn over, build
P=.; (cd $P/lift; CARGO_TARGET_DIR=$P/t/lift cargo build --release 2>&1 | grep -E "^error" -A7); $P/t/lift/release/lift $P/exe/PUN.EXE $P/rs/gen $P/extra.txt | cut -c1-200
cd $P/rs; CARGO_TARGET_DIR=$P/t/rs timeout 595 cargo build --profile $1 -p $2 2>&1 | grep -E "^error|Finished" -A6 | cut -c1-300 | head -${3:-60}
