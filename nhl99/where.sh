# where every thread of the game is after some seconds: sh where.sh seconds args...
T=$1; shift
timeout $((T+8)) "$@" > /dev/null 2>&1 & 
sleep $T; G=$(pgrep -x desk | tail -1)
timeout 6 gdb -p $G -batch -ex "thread apply all bt 14" 2>/dev/null | grep -E "^#|^Thread" | grep -o -E "^Thread.*|in (game|hockey::sys)::[a-z0-9_:]*" | awk '/^Thread/{printf "\n%s ",$NF;next}{printf "%s ",$2}'; echo
kill $G
