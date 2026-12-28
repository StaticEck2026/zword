cd ${BLADES:-.}/adl; run(){ TM=55 sh t.sh $1 > t_$1.log 2>&1; grep -E "^FAIL|^Caused|^pictures|^sound|Hz:| OK| FAILED|WARNING.*IntMethodA|^java|Assertion" t_$1.log | cut -c1-250 | head -12; }
for a in "$@"; do run $a & done; wait
