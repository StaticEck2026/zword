cd "$(dirname "$0")"
one(){ a=$(./ht $1 $2 - seed:$3 god plain | grep -i "hash" | tail -1); r=$(./ht $1 $2 - seed:$3 god); b=$(echo "$r" | grep -i hash|tail -1); [ -n "$a" ] && [ "$a" = "$b" ] && e=SAME || e=DIFFERENT; echo "$1 $e $a $(echo "$r" | grep -i "slowest\|memory" | tr '\n' ' ') $(echo "$r" | grep "256x192" | tr '\n' ' ')"; }
export -f one; N=$1; shift
printf "%s\n" "$@" | xargs -P 3 -I{} bash -c "one {} $N ${SEED:-5}"
