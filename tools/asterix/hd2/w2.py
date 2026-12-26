"""World 2: snowy mountains, the frozen sea, the green vaults."""
from things import *;from living import *;from w1 import runners,frontlayer,rockfront,ends,SKYBIRDS,drip
import back2 as B2;from back2 import snowpine;B={k:B2.B[k] for k in("snow","icesea","dungeon")}
SL=[8,10,12,13,16,19,21,23,25,27,29,31,33,35,37,41,43,45]
ICE=dict(ice=lambda S,r:ice(S,r,("0055AA","5555FF","55AAFF","AAFFFF","FFFFFF"),12,22,46.,.34),iceback=lambda S,r:ice(S,r,("000055","0000AA","0055AA","5555FF","55AAFF"),14,26,60.,.2),fall=lambda S,r:ice(S,r,("5555FF","55AAFF","AAFFFF","FFFFFF","FFFFFF"),5,64,90.,.1),earth=lambda S,r:rock(S,r,("000000","550000","555500","AA5500","AA5500"),14,10,60.,.1,.9))
FILL=[4,9,11,14,17,20,22,24,26,28,30,32,34,36,38,39,42,73,74,110,111]
s0=Style(2,0,sky=[1,2,5,6,7,66,67,68,*range(77,95)],wall={"earth":[63,64,65],"earth~":[69,70]},solid={"ice":[3,49,109,*FILL,*SL],"fall":[54]},deco={"pine":[56,57,58],"door":[52,95,96,97,98,99,102]},live={50:"frost",51:"glass"},mats=dict(ICE),caps={"snow":[3,49,109,110,*SL,111,4]},fringe={"snow":[3,49,109,*SL]},backs=("snow",),seed=4);s0.wallnames=1
s0.mats["iceback"]=ICE["iceback"]
def pre0(c,S,Ls,Lw,idx):
    m=c.m;op=np.zeros(m.shape,bool);sl=slopes(SL,"ice","iceback",{8,13,21,23,29,35,37},1.);ground={3,49,109,*SL}
    for x in range(m.shape[1]):
        open_=False
        for y in range(9,-1,-1):
            b=int(m[y,x])
            if b in ground:open_=True
            elif b in FILL and open_ and b not in(3,):
                a=slice(0 if y==0 else TOP+y*16,TOP+y*16+16);k=slice(x*16,x*16+16)
                if b==110:open_=False;continue
                op[y,x]=True
            else:open_=False if b not in c.st.sky else open_
    for y in range(10):                                   # only real hollows, not the ground that goes on behind a cliff
        xs=np.flatnonzero(op[y])
        for q in np.split(xs,np.flatnonzero(np.diff(xs)>1)+1) if len(xs) else ():
            if len(q)<4 and not np.isin(m[min(9,y+1),q],SL).any():continue
            a=slice(0 if y==0 else TOP+y*16,TOP+y*16+16)
            for x in q:k=slice(x*16,x*16+16);S[a,k]=False;Ls[a,k]=-1;Lw[a,k]=idx["iceback"]
    sl(c,S,Ls,Lw,idx)
s0.pre=pre0
s1=Style(2,1,sky=[1,2,5,6,7,66,67,68,*range(77,95)],water=[100,101],solid={"ice":[3,4,75,76,111]},deco={"door":[52,95,96,97,98,99,102]},live={50:"frost",51:"glass"},mats=ICE,caps={"snow":[3,4,75,76,111]},fringe={"snow":[3]},backs=("icesea","under"),seed=5)
DUN=dict(back=lambda S,r:brick(S,r,("000000","000055","005555","555555","55AAAA"),15,8,60.,.12,moss=.35),moss=lambda S,r:brick(S,r,("000000","005500","55AA00","AAAA55","FFFFAA"),17,8,30.,.36,moss=.7),teal=lambda S,r:brick(S,r,("000055","005555","55AAAA","AAFFFF","FFFFFF"),16,8,40.,.2))
s2=Style(2,2,wall={"back":[1,13,14,15,16,17,22]},solid={"moss":[2,3,4,5,6,8,9,10,11,12],"teal":[61]},deco={"niche":[23,24,25,52,55],"hole":[28],"spikes":[30,98],"spikesdown":[31,32],"pipe":[33,34,35,36,37,38,39,40,41],"barwin":[47,48,49,50,51,53,54,56],"pole":[57,58,59],"door":[62,63,64,65,66,67,68,69,70,78],"lava":[95]},live={60:"grey"},mats=DUN,fringe={"moss":[2,3,4,5,6,8,9,10,11,12,61]},backs=("snow","icesea","dungeon"),holes=((60,190),(20,32),(28,44),3,1),seed=6)
@paints((2,0,"pine"))
def _(c,m,x,y,w,h):
    r=c.rng;hh=int(h*1.5+r.integers(0,10));t=snowpine(int(hh*.5),hh,r);g.paste(c.back,t,x+w/2,y+h+2)
@paints((2,2,"hole"))
def _(c,m,x,y,w,h):
    for j,i in np.argwhere(m):X,Y=x+i*16,y+j*16;arch(c.back,X,Y+15,16,15,c.rng,("000000","005555","55AAAA","AAFFFF"),("000000","000000","000055"));item(c,"eyes",X+8,Y+8,6,4)
@paints((2,2,"niche"))
def _(c,m,x,y,w,h):arch(c.back,x+1,y+h,w-2,h,c.rng,("000000","005500","55AA55","AAFFAA"),("000000","000000","005500"));item(c,"torch",x+w//2,y+h//2+2,0)
def tube(a,mask,x,y,r,cols,gap=44):
    "a thick pipe along the given dots"
    h,w=mask.shape;d=distance_transform_edt(np.pad(mask,1,mode="edge"))[1:-1,1:-1];gy,gx=np.gradient(gaussian_filter(d,1.2));Y,X=np.mgrid[:h,:w];l=.5+np.where(abs(gy)>abs(gx),gy,gx)*.34-.3*(d<1.5)+noise((h,w),r,2.)*.05;hor=abs(gy)>abs(gx);p=np.where(gaussian_filter(hor.astype(float),4)>.5,X,Y)
    j=p%gap;l=np.where(j<5,l+.18,l);l=np.where((j==5)|(j==gap-1),l-.4,l);l-=.5*((j>2)&(j<4)&(d>2.4)&(d<4));o=ramp(l,list(cols),(.10,.34,.62,.9),.2);k=a[y:y+h,x:x+w];q=mask[:k.shape[0],:k.shape[1]];k[q]=np.dstack([o,np.full(l.shape,255,"u1")])[:k.shape[0],:k.shape[1]][q]
@paints((2,2,"pipe"))
def _(c,m,x,y,w,h):
    k=m.repeat(16,0).repeat(16,1);P=c.st.pal[c.px[y:y+h,x:x+w]].astype(int);ol=(P[...,0]>=P[...,2]+80)|(P.sum(2)>=700);ol=binary_dilation(ol&k,np.ones((3,3)),2);from_=np.ones((5,5));import scipy.ndimage as sn;q=sn.binary_opening(sn.binary_closing(np.pad(ol,8),np.ones((7,7)))[8:-8,8:-8],from_)&k
    sh=np.zeros_like(q);sh[5:,3:]=q[:-5,:-3];sh&=~q;z=c.back[y:y+h,x:x+w];dn(z,sh);tube(c.back,q,x,y,c.rng,("000000","555500","AAAA00","AAAA55","FFFFAA"))
@paints((2,2,"pole"))
def _(c,m,x,y,w,h):
    for j in range(0,h):
        for i,q in enumerate(("550000","AA5500","FFAA55","FFFFAA","FFAA55","AA5500","550000")):
            v=q if j%26 not in(0,1,2) else ("AA5500","FFAA55","FFFFFF","FFFFFF","FFAA55","FFAA55","AA5500")[i]
            if y+j<PH:c.level[y+j,x+2+i]=[*H(v),255]
@paints("poison")
def _(c,m,x,y,w,h):pool(c,m,x,y,w,h,("005500","55AA00","AAFF00","FFFF55"),2)
def icicles(c,p=.14,cols=("0055AA","55AAFF","AAFFFF","FFFFFF")):
    r=c.rng
    def f(x,t):
        n=int(r.integers(4,17))
        for k in range(n):
            q=max(0,int(round((1-k/n)*r.uniform(1.2,2.))));
            for d in range(-q,q+1):
                if t+k<PH and not c.S[t+k,x+d]:c.level[t+k,x+d]=[*H(cols[3] if d<0 or q==0 and k%3 else cols[2] if d==0 else cols[1]),255]
        if r.random()<.10:drip(c,x,t+n)
    ceiling(c,p,f)
SNOW=("FFFFFF","FFFFFF","AAFFFF")
def snowing(c):c.swarms=[swarm(70,0,1,("FFFFFF","AAFFFF","AAAAFF"),-.18,.45,6,.025,par=.5),swarm(56,1,1,SNOW,-.32,.75,8,.03),swarm(26,2,2,SNOW,-.55,1.25,10,.028,par=1.3)]
def snowfront(a,x,r):
    w=int(r.integers(40,90));h=int(r.integers(8,18));x=int(x);u=np.arange(-w,w+1);t=PH-h*np.exp(-(u/(w*.5))**2)+noise((1,2*w+1),r,(0,4))[0]*1.2
    for i,y in zip(u,t):
        X=x+i
        if 0<=X<a.shape[1]:
            for y_ in range(max(0,int(y)),PH):a[y_,X]=[*H("FFFFFF" if y_-y<3+2*np.sin(X*.3) else "AAFFFF" if y_-y<7+2*np.sin(X*.21) else "AAAAFF"),255]
def d0(c):
    r=c.rng;frontlayer(c,snowfront,(60,170));snowing(c) if c.A in(0,2,3,5) else setattr(c,"swarms",[swarm(12,1,1,("AA5500","AAFFFF"),.05,.05,8,.02,.05,w=c.w*1.)]);icicles(c)
    runners(c,"hare",.7,.9,None,(60,170),(400,1000),clear=30);runners(c,"fox",.18,.7,None,(100,240),(900,1900),clear=30);SKYBIRDS(c,3,"crow",(28,60),3)
    # owls and spare trees on the free snow
    def tree(x,y):
        if c.zone[y-24,x]==1 and not c.wall[y-24,x] and r.random()<.5:
            h=int(r.integers(26,58));g.paste(c.back,snowpine(int(h*.46),h,r),x,y+3)
    scatter(c,.012,tree,None,60,12)
    k=c.wall&~c.S
    for y,x in np.argwhere(np.isin(c.m,(63,64,65))):
        if r.random()<.05:root(c,x*16+int(r.integers(4,12)),TOP+y*16,int(r.integers(8,16)))
    seat(c,90,72,0,names=("earth",));ends(c)
def d1(c):
    r=c.rng;frontlayer(c,snowfront,(80,240));snowing(c);icicles(c,.2);runners(c,"hare",.5,.8,None,(40,120),(400,1000),clear=30);SKYBIRDS(c,4,"bigull",(26,70),3)
def d2(c):
    r=c.rng;seat(c,130,72,0,names=("back",));ends(c);runners(c,"rat",.8,.9,("moss",));c.swarms=[swarm(14,1,1,("555500","55AA55"),.06,.03,8,.02,.05,w=c.w*1.)]
    ceiling(c,.014,lambda x,t:chain(c,x,t,int(r.integers(12,34))) if c.wall[t+3,x] else None);ceiling(c,.012,lambda x,t:drip(c,x,t));ceiling(c,.02,lambda x,t:root(c,x,t,int(r.integers(10,34)),("005500","55AA00","000000","55AA55","AAFF55")) if c.wall[t+3,x] else None)
    ceiling(c,.006,lambda x,t:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(16,40)),0,0,r.uniform(0,6),max(1,t),ticks=14)))
    c.movers+=[mover("nearbat",0,0,.9,200+k*230,44+k*13,(1.+.2*k)*(-1)**k,1000,14,.047,k*2,ticks=4) for k in range(3)]
STYLES={0:s0,1:s1,2:s2};DRESS={0:d0,1:d1,2:d2};BACKS={A:("snow",) if A<6 else ("icesea","icedeep") if A<9 else ("snow","icesea","dungeon") for A in range(14)}
def icedeep():
    q=__import__("back1").B["deep"]();return q
B["icedeep"]=icedeep
def l_snow(b):
    b["movers"]=clouds(5,0,.02,(50,72),(.04,.08),True,11)+clouds(5,0,.05,(2,36),(.12,.25),False,12)+[mover("eagle",0,2,.2,90,40,.5,640,8,.022,0,ticks=14),mover("eagle",0,2,.2,150,30,.46,640,8,.022,2,ticks=14)]+flock("crow",5,3,.3,(50,80),.7,5)+[mover("stag",5,3,.34,300,142,ticks=60),mover("stag",5,3,.34,342,144,ticks=60,turned=0),mover("hare",4,4,.6,240,154,.8,200,phase=100,every=700,ticks=5)];b["swarms"]=[swarm(60,1,1,("FFFFFF","AAAAFF"),-.1,.28,4,.03,par=.12),swarm(40,3,1,("FFFFFF","FFFFFF"),-.14,.4,5,.03,par=.34)]
def l_ice(b):b["movers"]=clouds(5,0,.02,(44,66),(.04,.08),True,14)+clouds(6,0,.05,(2,34),(.10,.2),False,15)+[mover("ship",0,2,.10,160,92,.16,640,1.,.06,turned=0)]+flock("gull",8,2,.2,(40,80),.5,7)+[mover("bigull",0,4,.5,60,50,.9,520,6,.04,0,ticks=8),mover("dolphin",2,3,.24,380,132,.8,46,15,every=700)];b["swarms"]=[swarm(50,1,1,("FFFFFF","AAAAFF"),-.1,.28,4,.03,par=.12)]
def l_icedeep(b):
    from w1 import life_deep;life_deep(b)
def l_dun(b):b["movers"]=[mover("bat",0,1,.12,k*90,50+k*9,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(5)]+[mover("nearbat",0,2,.3,k*180,60+k*14,.8*(-1)**k,520,12,.047,k*2,ticks=4) for k in range(3)];b["swarms"]=[swarm(12,2,3,("AAFFAA","55AA55"),.05,.02,8,.02,.045,par=.3)]
LIFE=dict(snow=l_snow,icesea=l_ice,icedeep=l_icedeep,dungeon=l_dun)
