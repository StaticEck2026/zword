python3 gen.py >/dev/null; cd rs && cargo build --release -p bench 2>&1 | grep -A7 -E "^error" | head -30
