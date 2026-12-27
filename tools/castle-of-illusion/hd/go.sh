# go.sh: builds the bench
H="$(cd "$(dirname "$0")" && pwd)"; cd "$H/rust" && cargo build --release -p hdtest 2>&1 | grep -E "^error" -A12 | head -${1:-60}; cp target/release/hdtest "$H/ht"
