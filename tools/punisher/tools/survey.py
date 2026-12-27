import sys;sys.path.insert(0,"./tools")
import struct,zlib,collections,os
from concurrent.futures import ProcessPoolExecutor as E
from vpp import I
def entries(q):
    h=struct.unpack_from("<8I",I.read(q,0,32));n=h[2];d=I.read(q,2048,n*32);o=2048+(n*32+2047)//2048*2048;r=[]
    for i in range(n):
        name=d[i*32:i*32+24].split(b"\0")[0].decode("latin1");a,b=struct.unpack_from("<II",d,i*32+24);r.append((name,o,a,b));o+=(b+2047)//2048*2048
    return r,o
def one(q):
    r,e=entries(q);S=I.files[q][1];ok=bad=0;c=collections.Counter();z=collections.Counter()
    for name,o,a,b in r:
        x=name.rsplit(".",1)[-1].lower();c[x]+=1;z[x]+=a
        if a!=b:
            try:ok+=len(zlib.decompress(I.read(q,o,b)))==a
            except Exception as ex:bad+=1
    return q,len(r),e==S or e-S,ok,bad,c,z
if __name__=="__main__":
    def again():I.f=open(I.f.name,"rb",buffering=0)
    with E(4,initializer=again) as X:G=list(X.map(one,[q for q in I.files if q.endswith(".VPP")]))
    C=sum((g[5] for g in G),collections.Counter());Z=sum((g[6] for g in G),collections.Counter())
    print(len(G),"packages",sum(g[1] for g in G),"files; size wrong:",[(g[0][-14:],g[2]) for g in G if g[2] is not True][:6],"packed ok",sum(g[3] for g in G),"bad",sum(g[4] for g in G))
    print([(k,v,round(Z[k]/1e6,1)) for k,v in C.most_common()])
