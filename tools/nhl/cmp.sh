# compares with the original: seeds, pictures
n=$1; shift
one(){ python3 monkey.py $1 $2 out/k$1.txt; rm -f out/r$1.bin; mkfifo out/r$1.bin; timeout 58 ./rs/target/release/bench rom.bin $2 out/k$1.txt out/r$1.bin > out/b$1.txt 2>&1 &  COV=1 MAX=3 timeout 50 ../pyenv/bin/python ref.py $2 out/k$1.txt out/r$1.bin > out/l$1.txt 2>&1; grep -A1 panicked out/b$1.txt | grep -v 'Broken\|panicked'; rm -f out/r$1.bin; echo "seed $1: $(tail -4 out/l$1.txt | cut -c1-230)"; }
export -f one; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c "one {} $n"
