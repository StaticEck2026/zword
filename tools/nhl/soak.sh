# many robots at once: only crashes are told
mkdir -p out/soak; seq $1 $2 | xargs -P4 -I{} sh -c 'python3 monkey.py {} 16000 out/soak/{}.txt; r=$(timeout 20 ./rs/target/release/bench rom.bin 16000 out/soak/{}.txt - 2>&1); case "$r" in *pictures*) rm out/soak/{}.txt;; *) echo "{}: $(echo "$r" | grep -A1 panicked | tail -1 | cut -c1-150)";; esac'; echo "robots $1 to $2 done"
