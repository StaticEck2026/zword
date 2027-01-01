# functions that touch the hardware or cop0, who calls them, first lines
from flow import *
from natives import N
import collections
call=collections.defaultdict(set)
S=sorted(STARTS["m"].values())
def own(s,a):
    import bisect
    F=sorted(STARTS[s]);i=bisect.bisect_right(F,a)-1;return F[i]
for s in "mab":
    b=SEG[s][0]
    for i,x in enumerate(W[s][:(END[s]-b)//4]):
        if x>>26==3:call[0x80000000|(x&0x3ffffff)<<2].add((s,own(s,b+4*i)))
if __name__=="__main__":
    for f in S:
        w=[W["m"][(a-SEG["m"][0])//4] for a in range(f[0],f[1],4)]
        hw=sorted({x&0xffff for x in w if x>>26==15 and 0xa400<=(x&0xffff)<=0xbfc0}); c0=any(x>>26==16 or x>>26==47 for x in w)
        if (hw or c0) and f[0] not in N:print("%x n%d %s %s <- %s"%(f[0],len(w),[hex(h) for h in hw],"cop0" if c0 else "",",".join("%s%x"%(s,a&0xffffff) for s,a in sorted(call[f[0]])[:8])))
