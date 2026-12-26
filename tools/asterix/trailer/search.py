"search.py WORLD.ROOM SEEDS FROM : tries runs through a room and keeps the ones worth filming"
import subprocess,sys,os,random,json,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
LEN=200
def script(R,n=330):
    L=[(0,2)];t=0;style=R.random()
    while t<n:
        k=R.random()
        if k<.42:q=[(8,R.randint(8,34))]
        elif k<.80:q=[(40,R.randint(10,26)),(8,R.randint(3,14))]
        elif k<.93:q=[(24,R.randint(4,7)),(8,R.randint(3,10))]
        elif k<.96:q=[(16,5),(8,6)]
        else:q=[(0,R.randint(4,12))]
        L+=q;t+=sum(b for a,b in q)
    return ",".join("%dx%d"%z for z in L)
def go(a):
    r,seed=a;R=random.Random("%s%d"%(r,seed));w,m=map(int,r.split("."));c,pl=ROOM[w,m];x=R.randint(3,max(4,c-16))*16+8;y=R.choice((40,60,80,100,120));pl=R.randint(0,1) if w>0 else pl
    s=script(R);f="tr%d_%s_%d"%(os.getpid(),r,seed)
    try:subprocess.run(["./ht",r,str(x),str(y),str(pl),"330","-",s,"free","lives:3"],capture_output=True,timeout=12,env=dict(os.environ,TRACE=f,ROOMS="rooms.bin"));b=np.fromfile(f,"u1");os.remove(f)
    except Exception:return None
    b=b[:len(b)//64*64].reshape(-1,64).astype(int)
    b=b[(b[:,0]==3)&(b[:,2]==m)]          # only what happens in this room
    if len(b)<LEN+20:return None
    cam=b[:,5]+256*b[:,6];X=cam+b[:,16+13];Y=b[:,16+11];sc=(b[:,8:15]*10**np.arange(7)).sum(1);best=None
    for i in range(12,len(b)-LEN,6):
        v=slice(i,i+LEN)
        if b[v,3].min()<b[i,3] or b[i+LEN-1,3]<1:continue
        d=np.diff(X[v]);go_=(d>0).mean();cm=cam[i+LEN-1]-cam[i];idle=np.convolve(d<=0,np.ones(25),"valid").max()
        if idle>=24 or np.ptp(Y[v])>150 or (Y[v]>180).any():continue
        z=cm/200+go_+min(3,len(set(sc[v].tolist()))-1)*.45+min(1,np.ptp(Y[v])/70)*.5
        if best is None or z>best[0]:best=(round(float(z),2),i+int(330-len(b)) if False else i)
    return best and dict(z=best[0],i=best[1],r=r,x=x,y=y,p=pl,s=s,hits=0)
ROOM={(int(l.split()[0]),int(l.split()[1])):(int(l.split()[5]),int(l.split()[4])) for l in open("../hd2/rooms.txt")}
if __name__=="__main__":
    J=[(r,s) for r in sys.argv[3:] for s in range(int(sys.argv[2]))];
    with E(3) as X:L=[q for q in X.map(go,J) if q]
    for r in sys.argv[3:]:
        G=sorted((q for q in L if q["r"]==r),key=lambda q:-q["z"])[:4];print(r,len([q for q in L if q["r"]==r]),[(q["z"],q["x"],q["p"]) for q in G]);json.dump(G,open("best_%s.json"%r,"w"))
