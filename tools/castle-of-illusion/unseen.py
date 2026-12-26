from otypes import *
from anims import sites,direct,d
seen={k[1] for k in OB}
OT={}
import bisect
# range of code belonging to each type
hs=sorted((a if a<0x8000 else a-0x8000+14*0x4000,i+1) for i,a in enumerate(w(0x50df+2*i) for i in range(0x81)))
def typ(p):
    c=[t for a,t in hs if a<=p];return c[-1] if c else 0
allp={}
for p,h,l,s in sites:
    if h:allp.setdefault(h,[]).append((p,l,s))
for p,v in direct:
    if (0x83c0<=v<0x9d00 or 0xa000<=v<0xa220) and (p>=0x38000 and p<0x3c000 or 0x4700<=p<0x6300):allp.setdefault(v,[]).append((p,None,None))
def istab(p):
    a,b=w(B7(p)),w(B7(p)+2);return okmap(a) and okmap(b) and abs(a-p)<0x800
if __name__=="__main__":
    print(len(allp),len(seen))
    for v in sorted(allp):
        if v not in seen:print("U",hex(v),istab(v),[(hex(q[0]),"type %02x"%typ(q[0]),q[1],q[2]) for q in allp[v]][:3])
