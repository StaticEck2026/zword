cd $(dirname $0)/.. ; (cd rs && cargo build --release -p blades_bench 2>&1 | grep -E "^error" -A9 | head -60)
PY=../pyenv/bin/python
N=8 $PY tr/kstrip.py v/s.png 5 0,0,0.3,0 0,1,0.3,0 1,1,0.2,0 2,1,0.2,0 2,-1,-0.2,0
N=8 $PY tr/kstrip.py v/s2.png 5 3,-1,-0.2,0 4,1,0.2,0 5,1,0.2,0 6,1,0.2,0 6,-1,-0.2,0
N=8 $PY tr/kstrip.py v/s3.png 5 7,1,0.2,0 7,-1,-0.2,0 8,0,0.2,0 9,1,0.2,0 12,0,0.1,0
