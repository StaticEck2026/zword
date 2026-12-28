import numpy as np,pickle,glob
C=np.zeros(0x42000,"u1")
for f in glob.glob("cov/check*.bin"):C|=np.fromfile(f,"u1")
for f in glob.glob("cov/h*.pkl"):C|=pickle.load(open(f,"rb"))[0]
off=lambda p:p[0]*0x8000+p[1]-0x8000
import gen_rs as G
run={p for p in G.I if C[off(p)]&1 or G.I[p][0]=="NAT"}
use=set().union(*G.B.values());print("instructions run",len(run&use),"of",len(use))
miss=[(e,len(G.B[e])) for e in G.E_ if e not in run]
print("routines never entered",len(miss),"of",len(G.E_))
for b in range(8):print(b," ".join("%04X:%d"%(e[1],n) for e,n in miss if e[0]==b))
for e in G.E_:
    if e in run:
        m=[p for p in sorted(G.B[e]) if p not in run]
        if len(m)>12:print("partly %d:%04X %d of %d, first %04X"%(e+(len(m),len(G.B[e]),m[0][1])))
