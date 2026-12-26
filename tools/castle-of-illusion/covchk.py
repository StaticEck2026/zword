import sys,glob;sys.path.insert(0,".")
import numpy as np
c=np.zeros(0x40000,"u1")
for f in glob.glob("covh?.npy")+glob.glob("covs*.npy"):c|=np.load(f)
np.save("covall.npy",c);print((c&1).sum(),np.bincount(c)[:16])
from anims import *
print(len(d.ins),sum(v[0] for v in d.ins.values()),len(sites))
c[0x770b:0x8000]&=6
ex=np.nonzero(c&1)[0]
inside=set()
for p,v in d.ins.items():
    for q in range(1,v[0]):inside.add(p+q)
miss=[hex(p) for p in ex if p not in d.ins and not(p-1 in d.ins and rom[p-1] in(0xdd,0xfd,0xed,0xcb))];con=[hex(p) for p in d.ins if p in inside]
print("executed",len(ex),"not in listing",len(miss),miss[:20],"overlaps",len(con),con[:20])
od=np.nonzero(c&4)[0];bad=[p for p in od if (p in d.ins or p in inside) and not c[p]&3];print("data reads falling in code",len(bad),[hex(p) for p in bad][:20])
