# . tools/env.sh BUILD_DIR: addresses the MAME script reads and writes
nm_() { m68k-linux-gnu-nm "$1/game.elf" | awk -v s=$2 '$3==s{print substr($1,3)}'; }
D_=$(nm_ $1 dbg); a_() { printf "%x" $((0x$D_+$1*2)); }
export VARS="lag=$(nm_ $1 lagged) fr=$(nm_ $1 frames) n=$(a_ 0) min=$(a_ 1) h=$(a_ 2) a=$(a_ 3) mode=$(a_ 4) kind=$(a_ 5) foul=$(a_ 6) corn=$(a_ 7) post=$(a_ 8) turn=$(a_ 9) save=$(a_ 10) x=$(a_ 11) y=$(a_ 12) sh=$(a_ 13) sa=$(a_ 14) tip=$(a_ 15)"
export M_=$(nm_ $1 M)
