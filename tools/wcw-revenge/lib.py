# animation library: every motion as GIF (one picture per stored key, 100 ms), pairs together
import sys,csv
from mv import *
from PIL import Image
def mesh(c,k=0):
    a=attire(c["wid"],k);return Mesh(wrestler(c["wid"],a[0],a[1],15,a[2]))
WH=collections.defaultdict(list);PA={};RP={}
for c in CH:
    for i in range(279):
        v=c["sheet"][SO[i]:SO[i+1]]
        for m in v:
            if c not in WH[m]:WH[m].append(c)
        if len(v)==2 and v[0]:PA[v[0]]=v[1];RP[v[1]]=v[0]
PA={a:b for a,b in PA.items() if a and b and a!=b};RP={b:a for a,b in PA.items()}
BYS={c["slug"]:c for c in CH};BG=(38,52,84)
_m={}
def M_(c):
    if c["slug"] not in _m:
        if len(_m)>80:_m.clear()
        _m[c["slug"]]=(mesh(c),bscale(c["wid"]))
    return _m[c["slug"]]
def gif(path,acts,S=120,ms=100,yaw=215,step=2,colors=32):
    """acts: list of (char, file)"""
    L=[(M_(c),Anim(f)) for c,f in acts];n=max(a.keys for _,a in L);vm=view(yaw,10);P=[];lo=np.full(3,1e9);hi=-lo
    for k in range(n):
        r=[]
        for (me,sc),a in L:
            M,T=a.pose(min(2*k,2*(a.keys-1)));r.append((me,(M*sc,T*sc) if sc!=1 else (M,T)))
            q=(r[-1][1][1][1:20])@vm;lo=np.minimum(lo,q.min(0));hi=np.maximum(hi,q.max(0))
        P.append(r)
    w=max(hi[0]-lo[0]+55,hi[1]-lo[1]+55,150);sc=S/w;cx=S/2-(lo[0]+hi[0])/2*sc;cy=S/2+(lo[1]+hi[1])/2*sc+1
    F=[]
    for r in P:
        d=draw(r,S,S,sc,cx,cy,vm);im=d[...,:3].copy();im[d[...,3]==0]=BG;F.append(im)
    pick=F[::max(1,len(F)//6)][:7];pq=Image.fromarray(np.concatenate(pick)).quantize(colors,method=0)
    Q=[Image.fromarray(f).quantize(palette=pq,dither=0) for f in F]
    Q[0].save(path,save_all=True,append_images=Q[1:],duration=ms,loop=0,optimize=False);return n,round(float(w),1)
def actor(m):
    w=WH.get(m) or [];w=[c for c in w if c["group"] not in("Managers","Valets")] or w
    return w[0] if w else BYS["bret-hart"]
def jobs():
    J=[]
    for f in range(3641,7658):
        m=f-4363
        if m in RP and RP[m]!=m:continue
        if m in PA:J.append((f,PA[m]+4363))
        else:J.append((f,))
    return J
def name(j):return "%04d"%j[0]+("+%04d"%j[1] if len(j)>1 else "")
if __name__=="__main__":
    k,n=int(sys.argv[1]),int(sys.argv[2]);out="out/anim/";J=jobs()[k::n]
    import os
    for j in J:
        p=out+name(j)+".gif"
        if os.path.exists(p):continue
        m=j[0]-4363;a=actor(m) if m>0 else BYS["bret-hart"];ac=[(a,j[0])]
        if len(j)>1:ac.append((BYS["bret-hart"] if a["slug"]!="bret-hart" else BYS["goldberg"],j[1]))
        gif(p+".tmp.gif",ac);os.replace(p+".tmp.gif",p)
