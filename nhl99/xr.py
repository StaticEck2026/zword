# who reads or writes an address (lui/addiu pairs inside one routine): xr.py ADDR...
import sys
from flow import *
want=[int(x,16) for x in sys.argv[1:]]
import bisect
for s in "mab":
    b=SEG[s][0]; F=sorted(STARTS[s]); hi={}
    for i,x in enumerate(W[s][:(END[s]-b)//4]):
        op=x>>26; rs=x>>21&31; rt=x>>16&31; im=x&0xffff; sim=im-65536 if im&32768 else im; a=b+4*i
        if a in STARTS[s]: hi={}
        if op==15: hi[rt]=im<<16
        elif op==0 and x&63==33 and (x>>11&31) in hi and hi.get(rs,hi.get(rt)) is not None and (x>>11&31) in(rs,rt): pass
        elif op in(32,33,34,35,36,37,38,40,41,42,43,46,49,57,53,61,9) and rs in hi:
            t=(hi[rs]+sim)&0xffffffff
            if t in want:
                j=bisect.bisect_right(F,a)-1; n={32:'lb',33:'lh',35:'lw',36:'lbu',37:'lhu',40:'sb',41:'sh',43:'sw',49:'lwc1',57:'swc1',9:'addr'}.get(op,op); print("%x %s %s at %x in %x"%(t,s,n,a,F[j]))
            if op==9: hi[rt]=t if rt!=rs or True else 0
            elif op<40 and rt in hi and op!=49: del hi[rt]
