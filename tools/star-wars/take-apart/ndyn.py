import sys,random,json;from nchk import *;from nw import *;from collections import defaultdict
K=["left","right","up","down","y","b","a"];part=int(sys.argv[1]);LV=[l for l in range(1,40) if l not in(7,20)][part::4]
sp=defaultdict(lambda:defaultdict(int));hit=defaultdict(int);mis=defaultdict(int);ex={}
imc={}
def tpl(ty,f):
    if (ty,f) not in imc:
        d=TY[ty]["fr"][f];q=pix(d);imc[ty,f]=(q,PALN[np.array(TY[ty]["pal"])][q].astype(int)) if d else None
    return imc[ty,f]
def find(a,ty,f):
    e=tpl(ty,f)
    if e is None:return None
    q,c=e;ys,xs=np.nonzero(q)
    if len(ys)<20:return None
    H,W=a.shape[0]-q.shape[0]+1,a.shape[1]-q.shape[1]+1;ok=np.ones((H,W),bool)
    for i in np.linspace(0,len(ys)-1,40).astype(int):
        y,x=ys[i],xs[i];ok&=np.abs(a[y:y+H,x:x+W]-c[y,x]).max(2)<14
        if not ok.any():return False
    return True
import time
for l in LV:
    random.seed(l);t0=time.time()
    try:_,_,c=run(l)
    except Exception as e:print("lvl",l,repr(e));continue
    r=c.mem(2)
    try:wr_=c.wram
    except Exception:wr_=c.mem(0)
    keys=("right",);g=0
    while time.time()-t0<5.5:
        if g%12==0:keys=tuple({random.choice(K),random.choice(["right","right","left","b","a"])})
        c.run(1,keys);g+=1
        for x in range(0x25):
            ty=int(wr_[0x1ac8+x])
            if ty in TY and ty:
                st=int(r[0x83+x]);sp[ty,st][int(wr_[0x1b5c+x])]+=1
        if g%40==0:
            a=c.img().astype(int)
            for x in range(0x25):
                ty=int(wr_[0x1ac8+x]);f=int(wr_[0x1ba6+x])
                if ty in TY and f<len(TY[ty]["fr"]):
                    q=find(a,ty,f)
                    if q is True:hit[ty]+=1
                    elif q is False:mis[ty]+=1
json.dump([[list(k),dict(v)] for k,v in sp.items()],open("nd%d.json"%part,"w"));json.dump([dict(hit),dict(mis)],open("nh%d.json"%part,"w"))
