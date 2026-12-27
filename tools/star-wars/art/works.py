"""Parts for halls and machine rooms: walls, beams, pillars, ladders, lifts, crates."""
from town import *
def mats(M):
    "the usual materials"
    class T:pass
    t=T();t.S=M.mat("0c0e16","1e222e","363c4a","555e6c","7c8894","a8b4bc","e4ecf0",n=9);t.D=M.mat("08080e","14141e","262834","3a3e4c","565c6c","8088a0",n=8);t.Y=M.mat("201008","5c3008","a86814","e0a828","fce070","fffcd0",n=8);t.K=M.mat("000004","101018","28283a",n=5);t.B=M.mat("020818","0a2850","1868b0","48b8f8","c8f4ff",n=8);t.R=M.mat("180408","501018","a02820","e05838","ffa078",n=7);t.W=M.mat("20242c","606870","a8b0b8","e0e8ec","ffffff",n=8);t.O=M.mat("180c08","482010","904818","d08030","f8c070",n=8);t.G=M.mat("041008","0c3420","1c6838","44a058","98dc80",n=8);return t
def wallpanels(M,wall,r,P,t,busy=.5,lampc=None):
    "a wall of plates of different sizes, some with vents, cables, small lights; wall: blocks of 32"
    h,w=wall.shape;free=wall.copy();lights=[];b_=up32(wall);M.m[b_]=P;M.l[b_]=.08
    for y in range(h):
        for x in range(w):
            if not free[y,x]:continue
            for a,b in((2,2),(3,1),(1,2),(2,1),(1,1)):
                if r.random()<.55 or (a,b)==(1,1):
                    if y+b<=h and x+a<=w and free[y:y+b,x:x+a].all():break
            free[y:y+b,x:x+a]=False;X0,Y0,W0,H0=x*32,y*32,a*32,b*32;v=.40+r.uniform(-.06,.06);M.plate(X0,Y0,W0,H0,P,v,.12,True,3)
            u=r.random()
            if u<busy*.30:M.sunk(X0+5,Y0+6,W0-10,H0-12,P,v-.10,.12);M.vent(X0+9,Y0+10,W0-18,min(H0-20,17),t.D,.30)
            elif u<busy*.55:
                M.sunk(X0+6,Y0+6,W0-12,H0-12,P,v-.06,.10);M.rivets(X0,Y0,W0,H0,10,.16)
            elif u<busy*.75:
                for q in range(X0+6,X0+W0-6,9):M.pipe(q+2,Y0+2,q+2,Y0+H0-3,2.4,P if r.random()<.7 else t.D,.46,.36,rings=int(r.integers(18,30)))
            elif u<busy*.95 and a>1:
                M.sunk(X0+8,Y0+7,22,16,t.D,.12);
                for j in range(3):M.fill(X0+11,Y0+10+j*4,int(r.integers(4,15)),2,(t.B,t.O,t.G)[int(r.integers(3))],.75)
                for j in range(4):M.fill(X0+36+j*5,Y0+10,3,3,(t.R,t.Y,t.B,t.W)[int(r.integers(4))],.8)
                lights.append((X0+19,Y0+14))
            else:M.rivets(X0,Y0,W0,H0,12,.14)
    return lights
def beam(M,X,Y,W,H,C,t,base=0):
    "a floor: a light plate on a girder"
    M.fill(X,Y,W,H,C,.30);u,v=np.meshgrid(np.arange(W)+X,np.arange(H))
    a,b,c,d=M.box(X,Y,W,H);u,v=u[:d-b,:c-a],v[:d-b,:c-a];z=np.full(u.shape,.16);p=u%24;hh=H-11;q=v-7;s=p*hh/12.;on=(abs(q-np.where(p<12,s,2*hh-s))<1.7)&(q>=0)&(q<hh);z=np.where(on,.62,z);z=np.where(on&(abs(q-np.where(p<12,s,2*hh-s))<.8),.74,z);z=np.where(p<2,np.where(p<1,.70,.48),z)
    for j,l in enumerate((.90,.99,.78,.62,.52,.40,.10)):z=np.where(v==j,l,z)
    z=np.where(v>=H-4,(.66,.54,.40,.14)[0],z);z=np.where(v==H-3,.54,z);z=np.where(v==H-2,.40,z);z=np.where(v==H-1,.14,z);M.l[b:d,a:c]=z;M.m[b:d,a:c]=C;M.m[b:d,a:c][(z==.16)|(v==6)]=t.D
    for x in range(X+12-X%24,X+W-1,24):
        for j in(3,H-4):M.fill(x,Y+j,2,2,C,.88);M.add(x,Y+j+2,2,1,-.25)
def pillar(M,X,Y,W,H,C,C2,t,r):
    for j in range(W):M.fill(X+j,Y,1,H,C,.20+.42*np.sqrt(max(0,1-((j-W*.36)/(W*.66))**2)))
    M.add(X,Y,W,H,0);
    for a in(0,W-6):
        M.fill(X+a,Y,6,H,C2,.5)
        for j,l in enumerate((.70,.86,.62,.50,.36,.16)):M.fill(X+a+j,Y,1,H,C2,l-(.12 if a else 0))
        for yy in range(Y+5,Y+H-3,12):M.fill(X+a+2,yy,2,2,C2,.95);M.add(X+a+2,yy+2,2,1,-.3)
    for yy in range(Y-Y%64+30,Y+H-4,64):
        if yy>=Y:M.add(X+6,yy,W-12,1,-.28);M.add(X+6,yy+1,W-12,1,.12)
    n=noise(H,W,4,r)*.05+noise(H,W,20,r,2,5)*.07;a,b,c,d=M.box(X,Y,W,H);M.l[b:d,a:c]+=n[:d-b,:c-a]
def ladder(M,X,Y,W,H,C):
    for a in(0,W-3):M.pipe(X+a+1,Y,X+a+1,Y+H,1.6,C,.55,.4)
    for yy in range(Y+3-Y%8,Y+H,8):
        if yy>=Y:M.fill(X+3,yy,W-6,2,C,.72);M.add(X+3,yy,W-6,1,.16);M.fill(X+3,yy+2,W-6,1,C,.12)
def box16(M,X,Y,C,r,k=0):
    "a small container"
    v=r.uniform(-.06,.06);M.plate(X,Y,16,16,C,.54+v,.22,True,2)
    if k==0:M.sunk(X+4,Y+4,8,8,C,.40+v,.18);M.fill(X+6,Y+6,3,1,C,.92)
    elif k==1:M.disc(X+7.5,Y+7.5,4.5,C,.58+v,.35);M.fill(X+6,Y+5,2,2,C,.95)
def longbox(M,X,Y,C,r):v=r.uniform(-.06,.06);M.plate(X,Y,32,16,C,.54+v,.22,True,3);M.sunk(X+5,Y+4,22,8,C,.40+v,.18);[M.add(X+8+j*4,Y+6,2,4,.18) for j in range(4)]
def tank(M,X,Y,C,t,r):v=r.uniform(-.04,.04);M.plate(X,Y,16,32,C,.44+v,.2,True,4);M.pipe(X+8,Y+3,X+8,Y+29,5,C,.55+v,.42,rings=9);M.fill(X+6,Y+1,4,2,t.S,.8)
def bigbox(M,X,Y,C,t,r):
    M.plate(X,Y,32,32,C,.54,.24,True,4);M.sunk(X+5,Y+5,22,22,C,.34,.2);M.disc(X+16,Y+15,7,C,.62,.40);M.disc(X+16,Y+15,3,t.B,.55,.3);M.fill(X+13,Y+12,2,2,t.W,.95);M.fill(X+7,Y+25,18,1,C,.75);[M.fill(X+a,Y+b,2,2,C,.9) for a,b in((3,3),(27,3),(3,27),(27,27))]
def cable(M,x0,x1,y,sag,m,l=.55):
    for x in range(int(x0),int(x1)+1):
        u=(x-x0)/max(1,x1-x0);yy=int(round(y+4*sag*u*(1-u)));M.fill(x,yy,1,2,m,l);M.add(x,yy,1,1,.16)
def outside(m,free=(0,)):
    "blocks that lie outside the building: reached from the upper left corner"
    lab,n=label(np.isin(m,list(free)));return (lab==lab[0,0])&(lab>0)
def window(M,X,Y,W,H,C,t,bars=0):
    "an opening through which the depth is seen"
    M.plate(X-5,Y-5,W+10,H+10,C,.62,.2,True,6);M.plate(X-2,Y-2,W+4,H+4,t.D,.34,-.2,True,4);a,b,c,d=M.box(X,Y,W,H);yy,xx=np.mgrid[b:d,a:c];u,v=xx-X,yy-Y;k=(u+v>=4)&(W-1-u+v>=4)&(u+H-1-v>=4)&(W-1-u+H-1-v>=4);M.m[b:d,a:c][k]=-1
    for q in range(bars):x=X+(q+1)*W//(bars+1)-2;M.fill(x,Y,4,H,C,.5);M.fill(x,Y,1,H,C,.75);M.fill(x+3,Y,1,H,C,.22)
def ship(p,L,box,ids,R,R2,rows=None,seed=5,lift=.13,close=2,warm=False,stern=0):
    "a craft from the game's drawing on the finished picture; rows: between these it is solid from its first to its last dot"
    x0,y0,x1,y1=box;keep=up32(np.isin(L["m"],list(ids)))[y0:y1,x0:x1];im=L["im"][y0:y1,x0:x1].astype(float);v=im.max(2)/255;sat=im.max(2)-im.min(2);yel=(im[...,0]>im[...,2]+60);m=(v>0)&keep&(~yel|warm);h,w=v.shape
    # the lights on it are drawn by themselves
    s=m.copy()
    if rows:
        a,b=rows
        for x in range(w):
            q=np.flatnonzero(m[a:b,x])
            if len(q):s[a+q[0]:a+q[-1]+1,x]=True
    if stern:                                              # its end is an open rim: the machinery lies further in
        Yy,Xx=np.mgrid[:h,:w];s&=m|(Xx<stern-3*np.abs((Yy-88)/20.)**2.)|(Yy<62)
    P_=close+2;s=ero(dil(np.pad(s,P_),iterations=close),iterations=close)[P_:-P_,P_:-P_]|m;lab,n=label(np.pad(~s,1,constant_values=True));s=~((lab==lab[0,0])[1:-1,1:-1])
    lab,n=label(s,np.ones((3,3)));sz=np.bincount(lab.ravel());s&=sz[lab]>14
    d=np.minimum(edt(np.pad(s,1))[1:-1,1:-1],20)/20;Y=np.arange(h)[:,None]/h;g=gauss(np.sqrt(d),2.4);gy,gx=np.gradient(g);r=G(seed);vs=gauss(v*s,.7)/np.maximum(gauss(s.astype(float),.7),.2)
    l=.13+lift+(v*.7+vs*.3)*.60-gy*1.6-gx*.7-(Y-.42)*.26+noise(h,w,3,r)*.03+noise(h,w,14,r,2)*.05;top=s&~np.roll(s,1,0);l=np.where(top,l+.16,l);under=s&~np.roll(s,-1,0);l=np.where(under,l-.12,l);l=np.where(v==0,np.minimum(l,.17+lift*.3+(vs*.2)),l)
    c=np.where((sat>70)[...,None],tone(np.clip(l,.02,.99),R2),tone(np.clip(l,.02,.99),R));a=p.c[y0:y1,x0:x1];a[s]=c[s];p.a[y0:y1,x0:x1]|=s;return s
def back_town(O,r,hh=330,y=0,k=.35):
    "the same evening over the town as in the street"
    sk=sky(1024,hh,r);O.back(sk,.0,.1);cc,ca=clouds(1024,hh,r,ramp("6c5880","a8788c","e09880","fcc490","fff0c8",n=7));O.back(cc,.03,.1,.025,ca)
    a,b=ridge(1024,hh,r,hh-90+y,44,ramp("503858","7c5068","ac6c68","dc9c74","fccc94",n=9),.46,2,1);O.back(a,.12,.27,0,b);a,b=skyline(1024,hh,r,hh-66+y,ramp("381c38","643448","985450","cc8858","f4c080",n=9),.40,1.15);O.back(a,.28,.3,0,b)
def common(O,r):
    f1,f2,f3=flyers();O.sprite("a",f1);O.sprite("b",f2);O.sprite("c",f3);O.sprite("bird",birds());O.sprite("mote",[pix("ab",dict(a="ffe8b0",b="d8a868")),pix("a",dict(a="ffe8b0")),pix("ba",dict(a="ffe8b0",b="d8a868"))]);O.sprite("warm",[glow(26,"ffb050")]);O.sprite("cone",[cone(46,64,"ffc878")]);O.sprite("cold",[glow(24,"60b0ff")]);O.sprite("red",[glow(9,"ff5030")])
    for n_,c in(("tip","ff5030"),("tipy","ffd060"),("tipb","60d0ff"),("tipg","70ff90")):O.sprite(n_,[np.dstack([np.full((2,2,3),hx(c),"u1"),np.full((2,2),255,"u1")])])
    O.sprite("steam",steam(r));O.sprite("smoke",steam(r,c=("3c2c38","584450","7c6468")));O.sprite("spark",[pix(q,dict(a="ffffff",b="ffe080",c="ff9030")) for q in ("..b..\n.bab.\n..b..","b.c.b\n.....\nc.b.c\n.....\nb...c",".....\nc...c\n.....\n.....\nc..c.",".")])
def cone(w,h,c):
    "the light that falls from a lamp"
    Y,X=np.mgrid[:h,:2*w];hw=4+Y*.62;v=np.clip(1-abs(X-w+.5)/hw,0,1)**.7*np.clip(1-Y/h,0,1)**1.1;q=np.floor(v*6+(by(h,2*w)-.5)*.8)/6;m=q>0;a=np.zeros((h,2*w,4),"u1");a[m,:3]=(hx(c)[None]*np.clip(q[m],0,1)[:,None]).astype("u1");a[m,3]=255;return a
def steam(r,n=9,c=("3c4450","5c6674","8c98a4")):
    "a puff that rises, spreads and goes"
    R=[hx(q) for q in c];o=[];B=[(r.uniform(-1,1),r.uniform(-.3,1),r.uniform(.6,1.2)) for _ in range(9)]
    N_=noise(70,30,4,r,2)
    for t in range(n):
        a=np.zeros((40,30,4),"u1");Y,X=np.mgrid[:40,:30];k=t/(n-1);l=np.zeros((40,30))
        for x,u,s in B:cx=15+x*(2+6*k);cy=37-25*k-u*6*(.4+k);rr=s*(2.4+6.5*k);l=l+np.clip(1-np.hypot(X-cx,(Y-cy)*1.1)/rr,0,1)*(.75-.25*k)
        l=l*(1-.55*k)+N_[t*3:t*3+40]*.16*(l>0);m=l>by(40,30)*(.20+.62*k)+.05;v=np.clip(l-(Y-20)*.012-(X-15)*.012,0,.99);a[m,:3]=np.array(R)[np.clip((v[m]*3.2).astype(int),0,2)];a[m,3]=255;o.append(a)
    return o+[np.zeros((40,30,4),"u1")]*6
def show(p,O,name,y0=0,y1=None,rows=1,scale=1):
    b=np.zeros((p.h,p.w,3),"u1")
    for c,a,fx,fy,d in O.far:
        t=lambda q:np.tile(q[:p.h] if len(q)>=p.h else np.pad(q,((0,p.h-len(q)),)+((0,0),)*(q.ndim-1),mode="edge"),(1,-(-p.w//q.shape[1]))+((1,) if q.ndim==3 else ()))[:,:p.w];aa=t(a);b[aa]=t(c)[aa]
    im=np.asarray(p.im(b))[y0:y1];n=p.w//rows;im=np.concatenate([im[:,i*n:(i+1)*n] for i in range(rows)]);Image.fromarray(im).resize((im.shape[1]*scale,im.shape[0]*scale),0).save(HERE+"/../v/"+name)
