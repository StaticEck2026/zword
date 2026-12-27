"""What every world starts from: the painting tools of Asterix HD, fed with the rooms of the Castle."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import blk
_here=os.getcwd();os.chdir(HERE+"/../../asterix/hd2");sys.path.insert(1,os.getcwd());sys.path.insert(2,os.path.abspath("../hd"))
import kit
from living import *;import living as L
import back1,back2
from back1 import FW,DAY
from back2 import forest,mist
os.chdir(_here)
from blk import mapof,full,pal32
KStyle=Style
class Style(KStyle):
    def __init__(s,W,r=0,**k):
        KStyle.__init__(s,W,r,**k);s.pal=rgb(pal32(W))
def cells(c,mask):return mask.repeat(16,0).repeat(16,1)
def groups(m,ids):
    "groups of touching cells of these kinds: (mask, x, y, w, h) in cells"
    lab,_=label(np.isin(m,ids))
    for i,o in enumerate(find_objects(lab),1):yield lab[o]==i,o[1].start,o[0].start,o[1].stop-o[1].start,o[0].stop-o[0].start
def up(a,n):return a[:,::-1] if n else a
def ladder(a,x,y,w,h,r,side=("550000","AA5500","FFAA55"),rung=("550000","AA5500","FFAA55","FFFFAA"),step=8,back=None,rope=None):
    "a ladder: two poles, rungs let into them; x y upper left"
    x,y=int(x),int(y);n=noise((h+40,1),r,(3,0))[:,0]
    for j in range(h):
        for s,q in((0,x+1),(1,x+w-4)):
            d=int(round(n[j+s*20]*.35))
            for k in range(3):
                if 0<=y+j<PH and 0<=q+k+d<a.shape[1]:a[y+j,q+k+d]=[*H(side[2-k] if r.random()>.08 else side[1]),255]
    for j in range(3,h,step):
        t=int(r.integers(-1,2)) if r.random()<.4 else 0
        for i in range(x,x+w):
            yy=y+j+(t if i>x+w//2 else 0)
            for k,c in enumerate((rung[3] if r.random()<.35 else rung[2],rung[1],rung[0])):
                if 0<=yy+k<PH:a[yy+k,i]=[*H(c),255]
    for j in range(0,h,step*3):                       # rope around the joints
        for q in(x,x+w-5):
            for k in range(3):
                yy=y+j+3+k
                if 0<=yy<PH and r.random()<.9:a[yy,q+k:q+k+3]=[*H("FFFFAA" if k==1 else "AAAA55"),255]
SKYBIRDS=lambda c,n=5,name="bird",y=(30,66),slot=2:c.movers.extend([mover(name,0,slot,1.3,60+i*9+(i%2)*4,y[0]+(i*7)%(y[1]-y[0]),2.0,1400,5,.045,i,ticks=5) for i in range(n)])
def runners(c,name,p,v,names=None,long=(60,150),every=(500,1100),way=4,slot=1,dy=None,clear=16):
    "small beasts that run along the ground now and then"
    T=tops(c.S,clear);H_={}
    for x,y in T:H_.setdefault(y,[]).append(x)
    h=SP[name][0].shape[0]
    for y,xs in H_.items():
        xs=np.array(xs)
        for r in np.split(xs,np.flatnonzero(np.diff(xs)>1)+1):
            if len(r)<long[0]:continue
            if names and c.st.solid.get(int(c.m[min(9,(y+2-TOP)//16),r[len(r)//2]//16]),"").rstrip("~") not in names:continue
            for k in range(max(1,int(len(r)/200))):
                if c.rng.random()>p:continue
                n=min(len(r)-20,c.rng.uniform(*long));x=r[0]+c.rng.uniform(0,len(r)-n-16);s=1 if c.rng.random()<.5 else -1
                c.movers.append(mover(name,way,slot,1.,x,y-h+(0 if dy is None else dy),v*s if way==4 else v,n,0,.05,c.rng.uniform(0,900) if way==4 else c.rng.uniform(0,2),c.rng.uniform(*every),ticks=5,turned=2))
def ends(c):
    "torches get their flame and their holder"
    c.items=[(i[0],i[1],i[2],i[3],num("torch") if i[3]!=1 else num("campfire"),num("stand") if i[3]==0 else 0) if i[0]=="torch" else i for i in c.items]

import stuff;stuff.fill_stuff(globals());L.number()
def alias(st,W,T={},number=None):
    "the same style for the block numbers of another world (T: number there -> number here)"
    import copy
    s=copy.copy(st);s.W=W;s.pix,_=blkpix(W,0);s.pal=rgb(pal32(W));f=lambda b:T.get(b,b)
    for n in("sky","water","void"):setattr(s,n,{b for b in range(128) if f(b) in getattr(st,n)})
    for n in("wall","solid","deco","live","ledge"):d=getattr(st,n);setattr(s,n,{b:d[f(b)] for b in range(128) if f(b) in d})
    if number is not None:s.number=number
    return s
def other(W,A,T):return np.array([[T.get(int(b),int(b)) for b in r] for r in np.frombuffer(mapof(W,A),"u1").reshape(-1,10).T])
