# witch.sh OUT N SCRIPT words : script begins in the last tower room, below the ladder (picture 640)
o=$1; n=$2; s=$3; shift 3; ./ht boss:5 $n $o 0x640,$s trace:$o.t wait:1 log poke:0:c8:3 poke:200:23f:80 "$@"
