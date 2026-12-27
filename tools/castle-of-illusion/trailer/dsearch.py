"dsearch.py FROM TO : the dragon in its own hall: down through the floor, barrel, platform, throw at it; keeps the runs in which it is hit and Mickey is not"
import subprocess,random,json,os,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
J="32x14,0x2,16x26,0x6";IN="0x60,4x44,36x16,4x44,0x4,%s,0x30,8x30,%s,0x20,2x30"%(",".join([J]*3),",".join([J]*3))
def go(seed):
    R=random.Random(seed);r=R.randint;q=[(0,r(60,150)),(8,r(64,76)),(0,r(2,8)),(16,4),(0,r(26,34))]
    for _ in range(5):
        k=R.random()
        if k<.25:q+=[(8,r(1,8)),(40,r(10,24)),(24,3),(8*(R.random()<.5),r(6,30))]                             # a jump from the ground and a throw
        elif k<.4:q+=[(32,r(10,24)),(16,3),(0,r(6,30))]
        else:
            q+=[(4,r(2,50)),(36,r(14,26)),(4,r(0,24)+1),(0,r(1,24)),(8,r(1,8))]                                 # to the platform
            q+=[(16,3),(0,r(4,30))] if R.random()<.35 else [(40,r(8,24)),(24,3),(8*(R.random()<.5),r(6,30))]
        q+=[(4 if R.random()<.5 else 8,r(4,40)),(0,r(1,30)),(8,r(50,90)),(0,r(2,8)),(16,4),(0,r(26,34))]
    s=IN+","+",".join("%dx%d"%z for z in q);f="/tmp/ds_%d"%seed
    subprocess.run(["./ht","boss:5","1750","-",s,"wait:1","poke:0:c8:3","plain","trace:"+f,"poke:0:c1:5","poke:1:bd:5"],capture_output=True,timeout=40)
    b=np.fromfile(f,"u1").reshape(-1,64).astype(int);os.remove(f);n=b[:,14];e=lambda v:[int(i) for i in np.flatnonzero((n==v)&(np.roll(n,1)!=v))]
    lost=[int(i) for i in np.flatnonzero(np.diff(b[:,3])<0)]
    return dict(seed=seed,s=s,hit=[int(i) for i in np.flatnonzero((b[:,13]>0)&(np.roll(b[:,13],1)==0)) if i>620],hurt=e(0xa1),lost=lost,throw=e(0xa6))
if __name__=="__main__":
    with E(4) as X:G=list(X.map(go,range(int(sys.argv[1]),int(sys.argv[2]))))
    print(len(G),"throws",sum(len(q["throw"]) for q in G));A=[q for q in G if q["hit"]];json.dump(A,open("ds_%s.json"%sys.argv[1],"w"))
    for q in A:print(q["seed"],"hit",q["hit"],"hurt",q["hurt"],q["lost"])
