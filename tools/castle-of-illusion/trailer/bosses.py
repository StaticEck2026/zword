"bosses.py : tries fights and keeps the ones in which the boss is hit and Mickey is not"
import sys,subprocess,random,json,os,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
def go(a):
    L,seed=a;R=random.Random("%d/%d"%(L,seed));q=[(0,R.randint(20,90))];t=0
    while t<620:
        d=R.choice((4,8));k=R.random()
        if k<.55:z=[(d+32,R.randint(9,18)),(d*(R.random()<.6),2),((d if R.random()<.6 else 0)+16,R.randint(16,34)),(0,R.randint(1,8))]
        elif k<.8:z=[(d,R.randint(6,30))]
        elif k<.9:z=[(d+16,4),(0,8)]
        else:z=[(0,R.randint(5,25))]
        q+=z;t+=sum(n for _,n in z)
    s=",".join("%dx%d"%z for z in q);f="/tmp/bo_%d_%d"%a
    subprocess.run(["./ht","boss:%d"%L,"700","-",s,"plain","wait:1","trace:"+f,"poke:1:bd:5","poke:0:c8:3"],capture_output=True,timeout=30);b=np.fromfile(f,"u1").reshape(-1,64).astype(int);os.remove(f)
    if len(b)<700:return None
    hit=np.flatnonzero((b[:,14]==0xb2)|((L==2)&(b[:,14]==0xa8)));hurt=(b[:,14]==0xa1)|(b[:,14]==0xaa)
    best=None
    for h in hit:
        if h<150 or h>620:continue
        i=max(100,h-70);
        if b[i:i+110,0].min()!=3 or b[i:i+110,0].max()!=3 or hurt[max(0,i-50):i+115].any() or b[i:i+110,27].max()>150:continue
        n=((hit>i)&(hit<i+110)).sum();mv=np.ptp(b[i:i+110,29])/80;z=n+min(1,mv)
        if best is None or z>best[0]:best=(float(z),int(i),int(h))
    return best and dict(z=round(best[0],2),i=best[1],h=best[2],r="boss:%d"%L,s=s)
if __name__=="__main__":
    WH=list(map(int,sys.argv[3:]));A,B=int(sys.argv[1]),int(sys.argv[2])
    with E(4) as X:G=[q for q in X.map(go,[(L,s) for L in WH for s in range(A,B)]) if q]
    for L in WH:
        g=sorted((q for q in G if q["r"]=="boss:%d"%L),key=lambda q:-q["z"])[:4];print(L,len([q for q in G if q["r"]=="boss:%d"%L]),[(q["z"],q["i"],q["h"]) for q in g]);json.dump(g,open("best_b%d.json"%L,"w"))
