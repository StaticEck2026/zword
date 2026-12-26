cd "$(dirname "$0")"
python3 gen_c.py cout || exit 1
python3 - <<'P'
import pickle;from z2c import *
o=['#include "asterix.h"',"typedef void(*fn)(void);"]
o.append("fn ftab[]={%s};"%",".join(nm(e) for e in E_));o.append("u32 faddr[]={%s};"%",".join(map(str,E_)));o.append("int fcount=%d;"%len(E_))
o.append("u8 fmask[]={%s};"%",".join(str(sum({"z":1,"c":2,"s":4,"p":8}[x] for x in LRET[e])) for e in E_))
o.append("u8 dropped[]={%s};"%",".join(str(int(any(I[p][1].startswith("pop af") or I[p][2] in('call','callc') and tgt(p) in SKIPS for p in BODY[e]))) for e in E_))
import numpy;cm=numpy.zeros(0x80000,'u1');cm[list(I)]=1;cm[0x100:0x600]=1;cm[list(RUN)]=2;cm.tofile('codemap.bin')
open("cout/zz_ftab.c","w").write("\n".join(o))
P
mkdir -p cobj; cp cout/* cobj/; mv cout/zz_ftab.c cobj/ ; cd cobj; for f in *.c; do gcc -O1 -g -fPIC -Drom=grom -Wall -Wno-unused-label -Wno-parentheses -Wno-unused-variable -c -std=gnu99 $f -o ${f%.c}.o 2>&1 | grep -E "error|warning" | head -8 & done; wait
gcc -O2 -g -fPIC -w -Dreset=emu_reset -c -std=gnu99 ../cmp.c -o cmp.o && gcc -shared -o ../libcmp.so *.o && ls -la ../libcmp.so
