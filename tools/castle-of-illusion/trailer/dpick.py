"dpick.py FROM TO : many throws from the platform, from one run that got there unhurt"
import json,random,subprocess,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
S=[q["s"] for q in json.load(open("ds_1000.json")) if q["seed"]==1238][0]
def cut(s,n):
    o=[];t=0
    for z in s.split(","):
        b,k=map(int,z.split("x"));k=min(k,n-t);o.append("%dx%d"%(b,k));t+=k
        if t>=n:return ",".join(o)
P=cut(S,1072)
def go(seed):
    R=random.Random(seed);r=R.randint;m=8*(R.random()<.8);q=[(0,r(1,60)),(m+32,r(4,26)),(m,r(0,12)+1),(m+16,3),(8*(R.random()<.4),r(4,30)),(0,r(4,20)),(4,r(1,8)),(0,60)]
    s=P+","+",".join("%dx%d"%z for z in q);f="/tmp/dp_%d"%seed
    subprocess.run(["./ht","boss:5","1330","-",s,"wait:1","poke:0:c8:3","plain","trace:"+f,"poke:0:c1:5","poke:1:bd:5"],capture_output=True,timeout=40)
    b=np.fromfile(f,"u1").reshape(-1,64).astype(int);os.remove(f)
    h=[int(i) for i in np.flatnonzero((b[:,13]>0)&(np.roll(b[:,13],1)==0)) if i>1072]
    if not h:return
    h=h[0];e=min(h+45,len(b));hurt=((b[1060:e,14]==0xa1)|(b[1060:e,16]>=40)&(b[1060:e,16]<=44)).any()
    if hurt or (np.diff(b[1060:e,3])<0).any():return
    y=b[h-55:h+25,16+11];return dict(z=int(y.min()),i=h-52,h=h,r="boss:5",s=s,seed=seed,real=1,low=int((y<44).sum()))
if __name__=="__main__":
    with E(4) as X:G=[q for q in X.map(go,range(int(sys.argv[1]),int(sys.argv[2]))) if q]
    G.sort(key=lambda q:-q["z"]);print(len(G),[(q["seed"],q["h"],q["z"],q["low"]) for q in G[:12]]);json.dump(G[:6],open("best_d.json","w"))
