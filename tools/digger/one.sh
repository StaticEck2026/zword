# all parts at once, each its own process, then the picture file
cd $(dirname $0)/art; for n in "$@"; do ../../pyenv/bin/python -W ignore -c "import sys;sys.argv=['x'];import pack;pack.work('$n')" & done; wait; ../../pyenv/bin/python -W ignore pack.py | tail -1
cd ../rs && cargo build --release -p bench 2>&1 | grep -E "^error" -A9 | head -40; true
