from common import *
import os,csv,shutil,json,sys
O="O/lion-king-dos/"
fr={v for a,v in fix if frame(v)}
gotos={a for a,v in fix if a-2>=B and D[a-2-B]>=0x80 and D[a-1-B]==0}  # operand of 'go to' inside animations
ref=collections.defaultdict(set)
for a,v in fix: ref[v].add(a)
A={v for v in ref if B<=v and any(x not in gotos for x in ref[v]) and (q:=anim(v)) and any(x[0]=="frame" for x in q)}
def name(v):
    c=collections.Counter()
    for t,r,*_ in play(v)[0]:
        for q in frame(r)[1]: c[bank[q[5]]]+=t
    return c.most_common(1)[0][0]
nm=collections.defaultdict(list)
for v in sorted(A): nm[name(v)].append(v)
def parts(r):
    n=u(r);return n,[ (bank[D[r-B+19]],D[r-B+18])]
def comp(r):
    """hit box, origin, file, picture"""
    b=struct.unpack_from("<4h",D,r-B+2);at=struct.unpack_from("<2h",D,r-B+10);o=struct.unpack_from("<2h",D,r-B+14)
    return b,at,o,bank[D[r-B+19]],D[r-B+18]
if __name__=="__main__":
    print("animations",len(A),"files",len(nm),"n-values",collections.Counter(u(v) for v in fr))
    L=[len(play(v)[0]) for v in A];print("steps",sum(L),max(L),"one-picture",sum(x==1 for x in L));print("with sound",sum(any(s[6] for s in play(v)[0]) for v in A))
    print({n:len(v) for n,v in nm.items() if len(v)>6}); print([n for n in names if n not in nm and n not in FULL])
