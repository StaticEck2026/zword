import numpy as np,pickle,glob,collections
I=pickle.load(open("trace.pkl","rb"));C=np.zeros(0x20000,"u1")
for f in glob.glob("cov/check*.bin"):C|=np.fromfile(f,"u1")[:0x20000]
for f in glob.glob("cov/h*.pkl"):C|=pickle.load(open(f,"rb"))[0][:0x20000]
off=lambda p:p[0]*0x8000+p[1]-0x8000
import gen_rs as G
if __name__=="__main__":
    run={p for p in G.I if C[off(p)]&1};print("instructions run",len(run),"of",len(G.I))
    miss=[(e,len(G.B[e])) for e in G.E_ if e not in run]
    print("routines never entered",len(miss),"of",len(G.E_));
    for b in range(4):print(b," ".join("%04X:%d"%(e[1],n) for e,n in miss if e[0]==b))
    for e in G.E_:
        if e in run:
            m=[p for p in sorted(G.B[e]) if p not in run]
            if len(m)>25:print("partly %d:%04X %d of %d, first %04X"%(e+(len(m),len(G.B[e]),m[0][1])))
