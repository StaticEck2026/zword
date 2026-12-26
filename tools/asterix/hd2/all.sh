# all.sh OUT PICTURES SEEDS…: every room, played at random, with and without the new look
S=${S:?folder with the exported game data}; O=$1; N=$2; shift 2; export ROOMS=rooms.bin; : > $O
one(){ q=$1; s=$2; N=$3; r=${q%%@*}; x=${q#*@}; y=${x#*@}; x=${x%%@*}; p=$((s%2)); a=$(timeout 100 ./ht $r $x $y $p $N - seed:$s god free 2>&1); b=$(timeout 100 ./ht $r $x $y $p $N - seed:$s god free plain 2>&1); ha=$(echo "$a"|grep ^hash); hb=$(echo "$b"|grep ^hash); z=no; [ -n "$ha" ] && [ "$ha" = "$hb" ] && z=same; [ -z "$ha" ] && [ -z "$hb" ] && z=notin
echo "$r $x $y s$s $z $(echo "$a"|grep slowest|tr -dc '0-9 ')us $(echo "$a"|grep memory) | $(echo "$a"|grep 'state 03.*256x192'|sed 's/state 03 world//'|tr -s ' '|tr '\n' ';') $(echo "$a"|grep -i panick)"; }
export -f one
$S/pyenv/bin/python - $@ <<'P' | xargs -P4 -L1 bash -c 'one $0 $1 '$N >> $O
import sys,random
cols={}
for l in open("rooms.txt"):q=l.split();cols[int(q[0]),int(q[1])]=int(q[5])
for s in map(int,sys.argv[1:]):
    r=random.Random(s)
    for (W,A),n in cols.items():
        w=n*16;print("%d.%d@%d@%d %d"%(W,A,r.randrange(40,w-40),r.choice([40,60,80,100]),s))
P
awk '{print $5}' $O | sort | uniq -c
