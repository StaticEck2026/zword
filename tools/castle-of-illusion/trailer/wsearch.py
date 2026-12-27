"tries the dragon and the witch"
import subprocess,random,json,os,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
def go(seed):
    R=random.Random(seed);q=[(8,14),(1,270),(40,R.randint(20,40)),(8,R.randint(120,260)),(1,40)];t=0
    q=[(8,14),(1,270),(40,30),(8,260),(1,40)] if seed%2 else q
    while t<650:
        d=R.choice((4,8));k=R.random()
        if k<.6:z=[(d+32,R.randint(9,18)),(d*(R.random()<.6),2),((d if R.random()<.6 else 0)+16,R.randint(16,34)),(0,R.randint(1,8))]
        elif k<.85:z=[(d,R.randint(6,40))]
        else:z=[(0,R.randint(5,40))]
        q+=z;t+=sum(n for _,n in z)
    s=",".join("%dx%d"%z for z in q);f="/tmp/ws_%d"%seed
    subprocess.run(["./ht","boss:5","1720","-","0x640,"+s,"wait:1","log","poke:0:c8:3","poke:200:23f:80","plain","trace:"+f,"poke:0:c1:5","poke:1:bd:5"],capture_output=True,timeout=40)
    b=np.fromfile(f,"u1").reshape(-1,64).astype(int);os.remove(f);S={}
    for i in np.flatnonzero(b[:,14]):S.setdefault(b[i,14],[]).append(int(i))
    return seed,s,S,int((b[:,7]>0).sum()),len(b)
if __name__=="__main__":
    with E(4) as X:G=list(X.map(go,range(int(sys.argv[1]),int(sys.argv[2]))))
    json.dump([(a,b,{str(k):v for k,v in c.items()}) for a,b,c,_,_ in G],open("ws_"+sys.argv[1]+".json","w"))
    for a,b,c,w,n in G:
        r=[(k,[i for i in v if i>850]) for k,v in c.items()];print(a,w,n,{hex(k):v for k,v in r if v})
