"search.py SEEDS WORLD.ROOM... : tries runs through a room and keeps the ones worth filming"
import subprocess,sys,os,random,json,numpy as np
from concurrent.futures import ThreadPoolExecutor as E
W={}
def width(r):
    if r not in W:
        sys.path.insert(0,"../hd");import blk;w,m=map(int,r.split("."));W[r]=len(blk.mapof(w,m))//10*16
    return W[r]
LEN=int(os.environ.get("LEN","220"))
def script(R,n=LEN+150):
    L=[(0,2)];t=0;swim=False
    while t<n:
        k=R.random();r=8 if R.random()<.93 else 4
        if k<.34:q=[(r,R.randint(8,40))]
        elif k<.62:q=[(r+32,R.randint(10,26)),(r,R.randint(3,16))]
        elif k<.86:q=[(r+32,R.randint(8,18)),(r,2),(r+16,R.randint(12,30))]      # jump, then bounce
        elif k<.93:q=[(r+16,4),(r,R.randint(6,18))]
        elif k<.96:q=[(1+r,R.randint(6,20))]
        else:q=[(0,R.randint(4,10))]
        L+=q;t+=sum(b for a,b in q)
    return ",".join("%dx%d"%z for z in L)
def go(a):
    r,seed=a;R=random.Random("%s/%d"%(r,seed));wide=width(r);x=R.randint(2,max(3,wide//16-14))*16+8;y=R.choice((40,60,80,100,120));s=script(R);f="/tmp/tr%d_%s_%d"%(os.getpid(),r,seed)
    try:subprocess.run(["./ht","%s@%d@%d"%(r,x,y),str(LEN+190),"-",s,"trace:"+f,"wait:1","plain","poke:0:c8:3","poke:0:c1:5","poke:1:bd:5"],capture_output=True,timeout=20);b=np.fromfile(f,"u1");os.remove(f)
    except Exception:return None
    b=b[:len(b)//64*64].reshape(-1,64).astype(int);m=int(r.split(".")[1]);ok=(b[:,0]==3)&(b[:,2]==m);n=len(b) if ok.all() else int(np.argmin(ok));b=b[:n]
    if n<LEN+20:return None
    cam=b[:,5]+256*b[:,6];s8=lambda v:np.where(v>127,v-256,v);X=cam+b[:,16+13]+256*s8(b[:,16+0x13]);Y=b[:,16+11]+256*s8(b[:,16+0x12]);sc=b[:,8]*65536+b[:,9]*256+b[:,10];hurt=(b[:,14]==0xa1)|(b[:,14]==0xaa)|(np.diff(b[:,3],prepend=b[0,3])<0)&(np.arange(len(b))>3);best=None
    for i in range(16,n-LEN,6):
        v=slice(i,i+LEN)
        if hurt[max(3,i-150):i+LEN+4].any() or b[v,4].min()<b[i,4] or b[i+LEN-1,3]<1:continue
        d=np.diff(X[v]);go_=(d>0).mean();cm=abs(cam[i+LEN-1]-cam[i]);idle=np.convolve(d==0,np.ones(26),"valid").max()
        if idle>=26 or (Y[v]>150).any() or (Y[v]<24).any():continue
        hits=len(set(sc[v].tolist()))-1;z=cm/200+go_+min(4,hits)*.5+min(1,np.ptp(Y[v])/70)*.5
        if best is None or z>best[0]:best=(round(float(z),2),i,hits)
    return best and dict(z=best[0],i=best[1],hits=best[2],r=r,x=x,y=y,s=s)
if __name__=="__main__":
    J=[(r,s) for r in sys.argv[2:] for s in range(int(sys.argv[1]))]
    for r in sys.argv[2:]:width(r)
    with E(4) as X:L=[q for q in X.map(go,J) if q]
    for r in sys.argv[2:]:
        G=sorted((q for q in L if q["r"]==r),key=lambda q:-q["z"])[:5];print(r,len([q for q in L if q["r"]==r]),[(q["z"],q["x"],q["hits"]) for q in G]);json.dump(G,open("best_%s%s.json"%(os.environ.get("TO",""),r),"w"))
