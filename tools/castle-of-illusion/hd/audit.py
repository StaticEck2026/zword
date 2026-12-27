"solid blocks which the new picture of a room leaves empty"
import importlib,struct,zlib,blk,numpy as np
from collections import defaultdict
for W in range(9):
    w=importlib.import_module("c%d"%W);K=blk.kinds(W)
    for r in range(blk.NR[W]):
        d=zlib.decompress(open("parts/r%d_%d"%(W,r),"rb").read());s,_,wd,pad,nb=struct.unpack_from("<BBHHB",d);o=7+nb
        lv=np.frombuffer(d,"u1",wd*180,o).reshape(180,wd)
        st=w.style(r);m=np.frombuffer(blk.mapof(W,r),"u1").reshape(-1,10);E=defaultdict(list)
        for x,y in zip(*np.nonzero(m>=0)):
            b=int(m[x,y]);k=int(K[b][0])
            if k in(0,7):continue
            c=lv[20+y*16:36+y*16,pad+x*16:pad+x*16+16]
            if (c!=lv.max()).mean()<.2 and b not in st.live:E[b,k].append((int(x)*16,int(y)*16))
        for (b,k),v in sorted(E.items()):print("room %d.%d block %d kind %d: %d times"%(W,r,b,k,len(v)),v[:3])
