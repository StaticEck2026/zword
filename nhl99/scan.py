from mips import *
import re
# all jal targets, jalr/jr counts, cop0 / hardware touching functions
for s in "mab":
    w=words(s);b=SEG[s][0]
    last=max(i for i,x in enumerate(w) if x==0x03e00008)
    n=sum(1 for x in w[:last+2] if x>>26==0 and x&63==9);jr=[b+4*i for i,x in enumerate(w[:last+2]) if x>>26==0 and x&63==8 and x!=0x03e00008]
    c0=[b+4*i for i,x in enumerate(w[:last+2]) if x>>26==16]
    hw=[b+4*i for i,x in enumerate(w[:last+2]) if x>>26==15 and 0xa400<=(x&0xffff)<=0xa480]
    d=sum(1 for x in w[:last+2] if x>>26 in(24,25,26,27,44,45,55,63,52,60) or (x>>26==0 and (x&63) in (20,22,23,28,29,30,31,44,45,46,47,56,58,59,60,62,63)))
    print(s,hex(b),"text end",hex(b+4*last+8),"insns",last+2,"jalr",n,"jr",len(jr),"cop0",len(c0),"64bit",d)
    print(" cop0",[hex(x) for x in c0][:80]);print(" hw",[hex(x) for x in hw][:80])
