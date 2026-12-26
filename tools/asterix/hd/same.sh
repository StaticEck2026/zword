# room x y player seed
a=$(./ht $1 $2 $3 $4 2500 - seed:$5 $6 log); b=$(./ht $1 $2 $3 $4 2500 - seed:$5 $6 plain)
[ "$(echo "$a" | grep hash)" = "$(echo "$b" | grep hash)" ] && r=same || r=DIFFERENT
echo "$r room $1 x $2 player $4 seed $5: $(echo "$a" | grep "^picture" | sed 's/energy.*//' | tr '\n' ';' | cut -c1-600)"
