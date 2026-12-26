# shot.sh OUT ZOOM COLS W.A@x@y[@pictures] …   pictures of the running game
S=${S:?folder with the exported game data}; cd $S/ast/hd2; export ROOMS=rooms.bin; O=$1;Z=$2;C=$3; shift 3; L="";i=0
for a in "$@"; do IFS=@ read r x y n <<< "$a"; n=${n:-90}; i=$((i+1)); P=$(awk -v r="$r" '{if($1"."$2==r)print $5}' rooms.txt); ./ht $r $x $y $P $((n+1)) t$i.raw ${SC:-0x9999} god > t$i.txt 2>&1 & L="$L t$i.raw:$n"; [ $((i%4)) = 0 ] && wait; done; wait
grep -L "hash" t*.txt; $S/pyenv/bin/python sheet.py $O $Z $C $L; rm -f t*.raw t*.txt
