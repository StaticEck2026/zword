"""The rooms outside of the levels: gate, halls and battlements of the castle, the two pictures of the story, the end, the title."""
from c5 import *
import c5,c0,cuts,cave
from toys import *
import importlib.util as _iu
_sp=_iu.spec_from_file_location('castle_obj',HERE+'/obj.py');OB=_iu.module_from_spec(_sp);_sp.loader.exec_module(OB)
SKY,WL,FL,GR,TL,TF=99,1,11,16,12,17
def tealwall(S,r):return brick(S,r,("000000","005555","005555","55AAAA","AAFFFF"),16,8,300.,.05,moss=.25,base=.40)
def purp2(S,r):return brick(S,r,("000055","5500AA","5555AA","AAAAFF","FFFFFF"),16,8,300.,.05,moss=.18,base=.50)
def tealdark(S,r):return brick(S,r,("000000","000055","005555","55AAAA","AAFFFF"),21,15,60.,.40,moss=.30,base=.44)
def crag(S,r):
    o=rock(S,r,("000055","005555","55AAAA","AAFFAA","FFFFFF"),14,12,40.,.46);return o
def crag2(S,r):return rock(S,r,("000000","000055","555555","AAAAAA","AAFFFF"),14,12,40.,.46)
HM=dict(purple=purp2,tealwall=tealwall,stone=ashlar,tealstone=tealdark,crag=crag,crag2=crag2)
def crenels(c,S,Ls,Lw,idx):
    "the top of a wall with its battlements; c.top: height for each column, or none"
    f=TOPS.get(c.A)
    if f:
        t=f(np.arange(c.w));Y=np.arange(PH)[:,None];Lw[Y<t[None]]=100
def mk_(n,wall,floor):
    st=Style(5,n,sky=[SKY],wall={wall:[WL]},solid={floor:[FL,GR]},mats=HM,crisp=(wall,"stone","tealstone"),caps={"turf":[GR]},fringe={"garden" if n==2 else "night":[GR],"rubble":[FL]},seed=80+n);st.amount=.08;st.number=n;st.pre=crenels;return st
S2,S3,S4,S5=mk_(2,"purple","crag"),mk_(3,"purple","stone"),mk_(4,"tealwall","tealstone"),mk_(5,"tealwall","crag2");c5.STYLES+=[S2,S3,S4,S5]
def room(top=WL,floor=FL,n=8):m=np.full((10,16),top);m[n:]=floor;return m
def merlon(y,h,w,g,off=0):return lambda x:np.where((x+off)%(w+g)<w,y,y+h)
def gatetop(x):t=merlon(66,9,15,10,4)(x);t2=merlon(24,8,14,10,6)(x);return np.where((x>=138)&(x<294),t2,t)
TOPS={41:gatetop,45:gatetop,44:merlon(100,16,30,16,12),46:merlon(100,16,30,16,12)}
STP=("000055","5555AA","AAAAFF","FFFFFF","FFFFFF");STT=("000000","005555","55AAAA","AAFFFF","FFFFFF");PU=("000000","5500AA","5555AA","AAAAFF","FFFFFF")
IV=["005500","005500","00AA00","55AA00","AAFF55"]
def blocks(c,x,y0,y1,w,cols,h=31):
    "a pilaster of great blocks"
    q=Cv(w+2,y1-y0);k=-(y0%h)
    for yy in range(k,q.h,h):q.puff(q.rect(.5,yy,w+1.5,yy+h-.6,2.5),cols,5,out=cols[0],grain=.16)
    n=noise((q.h,q.w),G(x+y0),.9);v=(q.a[...,3]>0)&(n>1.9);q.a[v,:3]=H(cols[1]);put(c.back,q.a,x-1,y0)
def arch(c,x,w,top,cols,fill=None,rim=13):
    "a round arch of wedge stones; x: middle, w: its opening, top: where the opening begins"
    W=w+2*rim;q=Cv(W,148-top+rim);HH=q.h;i=q.rect(rim,rim+w/2,W-rim,HH+4)|q.ell(rim,rim,W-rim,rim+w);R=w/2+rim/2;n=int(np.pi*R/11)
    for k in range(n+1):
        a0,a1=np.pi*(1+(k-.5)/n),np.pi*(1+(k+.5)/n);cx,cy=W/2,rim+w/2;P=[(cx+np.cos(a)*r_,cy+np.sin(a)*r_) for a,r_ in((a0,w/2-1),(a1,w/2-1),(a1,w/2+rim),(a0,w/2+rim))]
        q.puff(q.poly(*P)&~i,cols,4,out=cols[0],grain=.13)
    for t in np.arange(rim+w/2+4,HH,11):
        for sx in(0,W-rim):q.puff(q.rect(sx,t,sx+rim,t+10.4,2)&~i,cols,4,out=cols[0],grain=.13)
    q.puff(q.poly((W/2-6,0),(W/2+6,0),(W/2+4,rim+1),(W/2-4,rim+1)),GILT,4,out="550000");q.flat(i,"000000")
    if fill is not None:fill(q,i,rim)
    put(c.back,q.a,int(x-W/2),148-HH)
def beyond(q,i,rim):
    "what one sees through the open gate: a passage with a light at its end"
    Y,X=np.mgrid[:q.h,:q.w];d=np.maximum(abs(X-q.w/2)/22.,abs(Y-q.h*.62)/40.);l=1.05-d+(by(q.h,q.w)-.5)*.3
    for t,k in((.10,"000055"),(.44,"550055"),(.66,"AA5500"),(.86,"FFAA55")):q.flat(i&(l>t),k)
    k=i&(Y>q.h-9);q.flat(k&((X//5+Y//3)%2==0),"000055")
    for s in(-1,1):q.flat(i&(abs(X-q.w/2-s*15)<1.6),"000000");q.flat(i&(abs(X-q.w/2-s*20)<.8),"000000")
def gatepic():
    "the portcullis: heavy bars bound with iron, points below"
    q=Cv(48,72);B=("550000","AA5500","FFAA00","FFAA55","FFFFAA")
    for x in range(4,48,8):q.puff(q.poly((x-2,0),(x+2,0),(x+2,67),(x,72),(x-2,67)),B,2,out="550000");q.flat(q.rect(x-1,67,x+1,71),"AAAAAA")
    for y in range(9,68,14):
        q.puff(q.rect(0,y-2,48,y+2),STEELR,2,out="000000")
        for x in range(4,48,8):q.flat(q.rect(x-1,y-1,x+1,y+1),"FFFFFF")
    return q.a
def holepic(w=48,h=72):q=Cv(w,h);q.flat(q.rect(0,w/2,w,h)|q.ell(0,0,w,w),"FFFFFF");return q.a
def walled(k):
    "a door that has been walled up; the gem that was won behind it shines in the stones"
    q=Cv(32,52);m=q.rect(0,18,32,52)|q.ell(0,0,32,40);o=brick(m,G(90+k),("000055","5500AA","5555AA","AAAAFF","FFFFFF"),13,8,300.,.05,moss=.1,base=.62);q.a[m]=o[m];e=m&~binary_erosion(m,border_value=1);q.flat(e,"000055")
    q.puff(q.disc(16,25,10),STP,4,out="000055");q.flat(q.disc(16,25,7.6),"000055");s=OB.gem(OB.GEMS[k]) ;s=s[0] if isinstance(s,list) else s;put(q.a,s,16-s.shape[1]//2,25-s.shape[0]//2);return q.a
BOWS=[("AA0000","FF0000","FF5555"),("FF5500","FFAA00","FFAA55"),("FFAA00","FFFF00","FFFFAA"),("00AA00","55FF00","AAFF55"),("00AA55","00FFAA","AAFFAA"),("0000FF","0055FF","55AAFF"),("5500AA","AA00FF","FF55FF")]
def bow():
    a=np.zeros((128,160,4),"u1");Y,X=np.mgrid[:128,:160];d=120-np.hypot(X-127.5,Y-127.5);b=by(128,160);u=d/8.;k=np.floor(u+(b-.5)*.34).astype(int);m=(d>=0)&(d<56);k=np.clip(k,0,6);f=u-np.floor(u)
    for j,(p,q,r) in enumerate(BOWS):
        z=m&(k==j)
        for t,c_ in((f+(b-.5)*.5<.24,r),(f+(b-.5)*.5>=.24,q),(f+(b-.5)*.5>.80,p)):a[z&t,:3]=H(c_)
        a[z,3]=255
    e=((d>-1.5)&(d<0)|(d>=56)&(d<57.5))&((X+Y)%2==0);a[e]=[*H("FFFFFF"),255];return a
def ivy(c,x0,x1,top,lo,hi,n,r):
    "ivy that hangs down over a wall"
    B=[]
    for i in range(n):
        x=r.uniform(x0,x1);L_=r.uniform(lo,hi);y=top(np.array([int(x)]))[0]-2 if callable(top) else top;h=0;q=x
        while h<L_:B.append((q-x0+14,h+8,r.uniform(3.4,6.8)*(1-.5*h/hi)));q+=r.uniform(-3,3);h+=r.uniform(4,8)
    r.shuffle(B);s=g.leaves(int(x1-x0+28),int(hi+20),B,IV,r,3.6,2.9,outline="005500",amb=-.05)
    k=s[...,3]>0;z=k&(noise(k.shape,r,.8)>2.0);s[z,:3]=H("FFFFAA");swing(c,s,int(x0-14),int(top if not callable(top) else top(np.array([int(x0)]))[0])-8,22.)
def banner(c,x,y,h,col,k=0):s=tapestry(G(x+k),h,col);put(c.back,s,x-17,y)
def torch(c,x,y):c.items.append(("torch",x,y,0,0,0))
def flowers(c,x0,x1,n,r):
    for i in range(n):
        x=int(r.uniform(x0,x1));y=np.flatnonzero(c.S[:,x]);item(c,"flower",x,int(y[0]),int(r.integers(5,12)),num("bloom%d"%r.integers(4)),int(r.random()<.35))
def dgate(c):
    r=c.rng;day=c.A==41;K=STP if day else STT;T=gatetop
    for x in(144,256):blocks(c,x,40,148,32,K)
    q=Cv(84,20)
    for i in range(2):q.puff(q.rect(i*42,0,i*42+41,14,2),K,5,out=K[0],grain=.14)
    q.puff(q.rect(0,14,84,18),(K[0],K[0],K[1],K[2],K[3]),2,out=K[0]);put(c.back,q.a,174,40)
    arch(c,216,48,76,K,beyond)
    # light under the battlements, a sign above the gate
    b=Cv(26,24);b.puff(b.poly((1,1),(25,1),(25,14),(13,23),(1,14)),PURP if day else RED,7,out="000000");b.puff(b.poly((6,16),(5,6),(10,10),(13,4),(16,10),(21,6),(20,16)),GOLD,3,out="550000");put(c.back,b.a,203,41)
    for x in(161,271):torch(c,x,96)
    for x in(152,280):q=gargoyle();put(c.back,q if x<200 else q[:,::-1],x-13,24)
    for y in(100,118):
        for x in(20,58,308):
            if y==100:w=Cv(10,24);w.puff(w.rect(0,0,10,24,2),K,3,out=K[0]);w.flat(w.rect(3.5,3,6.5,21),"FFFF55" if x!=58 else "000000");put(c.back,w.a,x-5,y-8)
    if day:
        ivy(c,4,44,69,14,52,7,r);ivy(c,88,140,69,34,86,12,r);ivy(c,54,80,69,6,22,4,r);ivy(c,292,318,69,20,60,5,r);ivy(c,176,250,30,3,12,5,r)
        flowers(c,4,186,16,r);flowers(c,246,316,6,r);c.swarms=[swarm(9,2,1,("AAFF00",)*4,-.22,.36,9,.03,sprite="leaf0",frames=4,w=420.),swarm(10,2,3,("FFFF55","AAFF55"),.05,-.03,12,.02,.05,w=360.,top=100.,low=150.)]
        c.movers+=[mover("moth",1,1,1.,150,84,.3,30,8,.11,.3,ticks=4,turned=0),mover("owl",5,0,1.,24,56,turned=0,frames=2,ticks=90)]
    else:
        ivy(c,8,60,69,4,30,6,r);ivy(c,294,318,69,8,34,4,r);c.swarms=[swarm(9,2,3,("AAFFFF","55FFAA"),.05,-.04,12,.02,.05,w=360.,top=70.,low=150.)]
        for x in(30,118):web(c,x,72)
    c.movers+=[mover("bat",1,0,1.,30,52,.7,150,9,.07,0,ticks=4,turned=2),mover("bat",1,1,1.,190,60,.8,110,8,.08,1.1,ticks=4,turned=2)]
    ends(c)
def web(c,x,y):
    s=np.zeros((20,24,4),"u1")
    for a in np.linspace(0,np.pi/2,5):
        for d in range(20):s[int(d*np.sin(a)),int(d*np.cos(a)*1.1)]=[*H("555555"),255]
    for d in(6,11,16):
        for a in np.linspace(0,np.pi/2,40):s[int(d*np.sin(a)*(1-.12*np.sin(a*8)**2)),int(d*np.cos(a)*1.1)]=[*H("AAAAAA"),255]
    put(c.back,s,x,y)
def emblem(k):
    "a small painting over a door tells where it leads to"
    q=Cv(30,28);q.puff(q.rect(0,0,30,28,2),GILT,4,out="550000");i=q.rect(4,4,26,24);Y=np.mgrid[:28,:30][0]
    if k==0:
        q.flat(i,"55AAFF");q.flat(i&(Y>19),"00AA00")
        for x,h in((9,14),(20,16)):q.puff(q.rect(x-1,21-h*.5,x+1.6,22),BRN,1);q.puff(q.disc(x,20-h*.7,5)&i,LEAFG,4,out="005500")
    if k==1:q.flat(i,"FFAAFF");q.puff(q.disc(15,14,7.6),RED,5,out="550000");q.puff(q.disc(15,14,7.6)&(abs(Y-14)<2.2),YEL,3);q.flat(q.star(15,14,3,.45),"FFFFFF")
    if k==2:q.flat(i,"AAFFFF");q.puff(q.poly((9,15),(21,15),(19,23),(11,23)),CHOC,3,out="550000");q.puff(q.disc(11.5,13,3.4)|q.disc(18.5,13,3.4)|q.disc(15,10.5,4),PINK,3,out="AA0055");q.puff(q.disc(15,7,1.8),RED,1)
    if k==3:q.flat(i,"5500AA");q.puff(q.poly((6,9),(15,11),(15,22),(6,20)),CREAM,3,out="550000");q.puff(q.poly((24,9),(15,11),(15,22),(24,20)),CREAM,3,out="550000");[q.flat(q.rect(8,y,13,y+1)|q.rect(17,y,22,y+1),"AA5500") for y in(13,16,18)]
    if k==4:q.flat(i,"000055");q.puff(gear(q,15,14,6.4,9,2.4),GOLD,4,out="550000");q.flat(q.disc(15,14,2.2),"000055")
    return q.a
def stained(c,x,y,h,seed):
    "a tall window of coloured glass, its light falls into the hall"
    w=26;q=Cv(w,h);YY,XX=np.mgrid[:h,:w];o=q.rect(0,14,w,h)|q.ell(0,0,w,30);i=q.rect(5,16,w-5,h-5)|q.ell(5,5,w-5,28);q.puff(o,STP,4,out="000055",grain=.12);q.flat(i,"000055");r=G(seed);P=["55AAFF","FF55FF","FFFF55","AAFFFF","AA55FF","FF5555","55FFAA","FFAA00"]
    for j in range(int(h/9)+1):
        for k in range(2):z=i&(YY>=j*9+2)&(YY<j*9+10)&((XX>=w//2)==bool(k))&(XX!=w//2-1);n=int(r.integers(8));q.flat(z,P[n]);q.flat(z&(YY==j*9+2),"FFFFFF")
    q.puff(q.star(w/2-.5,18,6,.45,6),CREAM,3,out="000055");put(c.back,q.a,x-w//2,y);item(c,"beam",x-6,y+12,24)
def halldress(c,doors,first):
    r=c.rng;Y,X=np.mgrid[:PH,:c.w];dn(c.back,c.wall&(Y<20+by(PH,c.w)*22))
    q=Cv(320,9);q.puff(q.rect(-4,0,324,8),STP,3,out="000055");[q.puff(q.star(x,4,3.2,.42,4),GOLD,2,out="550000") for x in range(14,320,20)];put(c.back,q.a,0,20)
    for k,x in enumerate(doors):
        dooroak(c,x-16,100,32,48,r);put(c.back,emblem(first+k),x-15,52);s=Cv(2,6);s.flat(s.rect(0,0,2,6),"AA5500");put(c.back,s.a,x-1,46)
    for a,b in zip(doors,doors[1:]):torch(c,(a+b)//2,82)
    ts=[x for x in(doors[0]-32,doors[-1]+32)]
    for x in ts:torch(c,x,82)
def dhall1(c):
    halldress(c,(112,176,240),0)
    for x,tp in((8,0),(276,0)):column(c,x+6,28,148,True,True)
    banner(c,56,36,62,PURP,1);banner(c,304,40,58,RED,2) if 0 else None
    u=urn(BLUE);g.paste(c.back,u,62,148);cd=candelabra();g.paste(c.back,cd,302,148);[item(c,"torch",302+d,148-(42 if d else 46)+3,3,0,0) if 0 else c.items.append(("torch",302+d,148-(42 if d else 46)+3,7 if d else 3,0,0)) for d in(-11,0,11)]
    for x in(80,144,208,268):chain(c,x,28,14)
    base(c)
def dhall2(c):
    halldress(c,(176,240),3)
    for x in(6,282):column(c,x+6,28,148,True,True)
    stained(c,58,34,76,4);stained(c,96,34,76,7);u=urn(RED);g.paste(c.back,u,272,148);k=fireplace();g.paste(c.back,k,77,148) if 0 else None
    g.paste(c.back,candelabra(),124,148);[c.items.append(("torch",124+d,148-(42 if d else 46)+3,7 if d else 3,0,0)) for d in(-11,0,11)]
    for x in(208,276):chain(c,x,28,14)
    base(c)
def fireplace():return urn(GREEN)
def base(c):
    c.swarms=[swarm(14,1,1,("FFFFAA","AAAAFF","FFFFFF"),.05,.03,9,.02,.03,w=360.)];c.movers+=[mover("bat",1,0,1.,60,40,.7,190,7,.07,0,ticks=4,turned=2)];ends(c)
def dwall(c):
    r=c.rng;K=STT if c.A==44 else STP
    # the walk behind the battlements: coping stones, slits, moss, banners on poles
    t=TOPS[c.A](np.arange(c.w));Y,X=np.mgrid[:PH,:c.w];d=Y-t[None];k=(d>=0)&(d<4)
    c.back[k&(d<1.6)]=[*H(K[3]),255];c.back[k&(d>=1.6)&(by(PH,c.w)<.6)]=[*H(K[2]),255];c.back[(d>=3)&(d<4)]=[*H(K[0]),255]
    for x in range(0,c.w):
        if x and t[x]!=t[x-1]:a,b=sorted((int(t[x]),int(t[x-1])));xx=x if t[x]<t[x-1] else x-1;c.back[a:b+3,xx]=[*H(K[3] if t[x]<t[x-1] else K[0]),255]
    ladder(c.level,64,146,16,PH-146,r,side=("550000","AA5500","FFAA00"),rung=("550000","FF5500","FFAA55","FFFFAA"))
    for i in range(7):
        x=int(r.uniform(6,310))
        if abs(x-72)>18:s=g.leaves(20,12,g.crownballs(20,13,r,7),IV,r,3.2,2.6,outline="005500");swing(c,s,x-10,int(t[x])-3,9.)
    c.swarms=[swarm(8,2,1,("AAFF00",)*4,-.34,.36,10,.03,sprite="leaf0",frames=4,w=420.),swarm(8,1,1,("FFFFFF","FFFFAA"),-.12,.04,8,.03,w=360.)]
    c.movers+=[mover("pigeon",5,0,1.,17,92,turned=0,frames=1),mover("dove",0,1,1.,40,60,.8,420,6,.04,2,ticks=5),mover("butterfly",1,1,1.,200,104,.3,60,7,.09,.4,ticks=5,turned=0)]
def dkiss(c):
    r=c.rng;Y,X=np.mgrid[:PH,:c.w];q=Cv(320,9);q.puff(q.rect(-4,0,324,8),STP,3,out="000055");[q.puff(q.star(x,4,3.2,.42,4),GOLD,2,out="550000") for x in range(14,320,20)];put(c.back,q.a,0,2)
    column(c,14,11,148,True,True);column(c,280,11,148,True,True)
    # the wide window, morning outside; the light of it on wall and floor
    x0,x1,y0,y1=78,142,28,100;yy=(X-x0)*.42;lit=(X-Y*.62>x1-52)&(X-Y*.62<x1+48)&(Y>y0+20)&c.wall;b=by(PH,c.w);v=c.back[...,:3];k=lit&(b<.62);up_={"000055":"5555AA","5500AA":"AA55FF","5555AA":"AAAAFF","AAAAFF":"FFFFFF"}
    old=v.copy()
    for a,z in up_.items():v[k&(old==H(a)).all(2)]=H(z)
    v[lit&(b>.93)]=H("FFFFAA");o=(((X-110)/40.)**2+((Y-62)/40.)**2<1)&(Y<62)|(abs(X-110)<40)&(Y>=62)&(Y<y1+6);i=(((X-110)/32.)**2+((Y-62)/32.)**2<1)&(Y<62)|(abs(X-110)<32)&(Y>=62)&(Y<y1)
    q=Cv(320,PH);q.puff(o,STP,5,out="000055",grain=.12);q.puff(q.rect(64,y1,156,y1+9,2),STP,4,out="000055",grain=.1);q.a[i]=0;put(c.back,q.a,0,0);c.back[i]=0;c.zone[i]=1
    for s in(-1,1):   # curtains
        q=Cv(24,96)
        for n in range(4):q.puff(q.rect(n*5.4,0,n*5.4+7,90-n*(5 if s<0 else 1),2),RED,3.4,out="550000")
        q.puff(q.rect(0,48,23,53,1),GILT,2,out="550000");put(c.back,q.a if s<0 else q.a[:,::-1],110+s*52-12,24)
    q=Cv(120,6);q.puff(q.rect(0,1,120,5,2),GILT,2,out="550000");q.puff(q.disc(3,3,3),GILT,2);q.puff(q.disc(117,3,3),GILT,2);put(c.back,q.a,50,21)
    banner(c,250,30,70,PURP,3);torch(c,214,84) if 0 else None;g.paste(c.back,urn(BLUE),48,148)
    for x in(66,92,118):pass
    # a rug for the two
    q=Cv(150,14);q.puff(q.rect(0,1,150,13,3),("550000","AA0000","AA0000","FF0000","FF5555"),5,out="550000");q.flat(q.rect(5,3,145,4)|q.rect(5,10,145,11),"FFAA00");[q.flat(q.star(x,7,2.4,.4,4),"FFFF55") for x in range(12,145,14)];put(c.level,q.a,120,149)
    c.movers+=[mover("kiss",5,1,1.,170,151-58,0,turned=0,frames=1),mover("heart",5,2,1.,192,82,0,460,3.,.07,0,turned=0,frames=1),mover("pigeon",5,1,1.,92,93,turned=0,frames=1),mover("dove",1,0,1.,86,58,.25,30,5,.08,.4,ticks=5,turned=2)]
    c.swarms=[swarm(22,2,1,("FFFFFF","FFFFAA","FFAAFF"),.07,.06,9,.02,.03,w=360.),swarm(7,2,2,("FF5555","FFAAFF"),.05,-.22,10,.03,.03,w=120.,top=60.,low=150.)]
    c.swarms[1]=swarm(5,2,1,("FF5555","FFAAFF"),.05,-.22,10,.03,.03,w=360.,top=40.,low=150.);ends(c)
A_=cuts.pair();MK,WORDS,WITCH=cuts.scene2();KISS_,HEART=cuts.kiss()
for n,s in(("dancers",A_),("mickey0",MK),("help",WORDS),("witch",WITCH),("kiss",KISS_),("heart",HEART)):add(n,s)
def dstory1(c):
    r=c.rng
    for x in(60,262):c0.trunk(c,x,-4,148,32,r)
    k=np.zeros((10,20),bool)
    for x in range(20):k[:3 if x<4 or x>15 else 2 if x<7 or x>12 else 1,x]=1
    c0.crown(c,k)
    for x,w in((14,40),(304,40),(96,22)):s=g.leaves(w,26,g.crownballs(w,30,r,14,(.22,.34)),["005500","005500","00AA00","55AA00","AAFF55"],r,3.6,2.7,outline="005500");g.paste(c.back,s,x,150)
    flowers(c,4,316,46,r);put(c.back,A_,130,150-47);c.back[:0]=0
    c.swarms=[swarm(13,2,1,("AAFF00",)*4,-.24,.40,9,.03,sprite="leaf0",frames=4,w=420.),swarm(8,2,1,("AAFF00",)*4,-.3,.5,12,.026,sprite="leaf3",frames=4,w=420.),swarm(9,1,1,("FFFFAA","FFFFFF"),.10,.05,8,.03,w=400.)]
    c.movers+=[mover("butterfly",1,1,1.,96,96,.3,50,8,.09,.3,ticks=5,turned=0),mover("butterfly2",1,1,1.,200,84,.34,50,8,.08,1.2,ticks=5,turned=0)]
def dstory2(c):
    r=c.rng;c0.trunk(c,18,-4,int(148),30,r);k=np.zeros((10,20),bool);k[:3,:3]=1;k[:2,3:5]=1;c0.crown(c,k)
    flowers(c,4,150,26,r);flowers(c,176,316,14,r)
    c.movers+=[mover("mickey0",5,1,1.,72,150-37,0,turned=0,frames=1),mover("help",5,2,1.,92,34,0,460,1.6,.16,0,turned=0,frames=1),mover("witch",5,2,1.,196,40,0,460,5.,.045,0,turned=0,frames=1)]
    c.swarms=[swarm(9,2,1,("AAFF00",)*4,-.5,.40,9,.03,sprite="leaf0",frames=4,w=420.),swarm(16,2,1,("FFAAFF","AA55FF","FFFFFF"),-.35,.06,8,.03,.05,w=360.,top=70.,low=130.)]
def dgatebacks(c):pass
# --- what one sees behind the battlements by day, and the title
def mizday():
    s=sky([(0,"0055FF"),(16,"00AAFF"),(56,"55AAFF"),(96,"AAFFFF"),(126,"FFFFFF")],sun=(58,46,12,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));Ly=[]
    a=blank(FW(.05,1536));peaks(a,138,(24,60),(34,66),58,("5555FF","55AAFF","AAAAFF","AAFFFF"),21,snow=(("55AAFF","AAAAFF","FFFFFF","FFFFFF"),.35),foot=138);Ly.append((.04,a))
    a=blank(FW(.10,1536));w=a.shape[1];r=G(5);t=wave(w,138,7,3);ground(a,t,("5555AA","55AAAA","55AAAA","AAFFAA"),4,30)
    forest(a,t+3,r,(9,18),(4,11),lambda h,r:g.leaves(int(h*1.2),h,g.crownballs(int(h*1.2),int(h*1.1),r,6),["005555","55AAAA","55AAAA","55FFAA","AAFFAA"],r,3.,2.3,outline="55AAAA"));Ly.append((.09,a))
    a=blank(FW(.2,1536));c=Cv(1,1,a);c.h,c.w=a.shape[:2];r=G(8)      # other towers of the castle, flags on their roofs
    for x,h,q in((12,92,26),(104,64,18),(226,78,20),(286,104,28)):
        c.puff(c.rect(x-q/2,150-h,x+q/2,PH),PU,q*.45,out="5500AA",grain=.1);c.puff(c.rect(x-q/2-3,150-h,x+q/2+3,156-h,1),STP,3,out="5500AA");c.puff(c.poly((x-q/2-4,151-h),(x+q/2+4,151-h),(x,151-h-q*1.35)),("5500AA","AA55FF","FF55FF","FFAAFF","FFFFFF"),6,out="5500AA")
        for j in range(3):c.flat(c.rect(x-2+(j%2)*4-2,162-h+j*15,x+1+(j%2)*4-2,168-h+j*15),"FFFF55");c.flat(c.rect(x,151-h-q*1.35-7,x+1,151-h-q*1.35),"555555")
    n=noise(a.shape[:2],r,(1.2,3.));v=(a[...,3]>0)&(n>1.6)&((a[...,:3]==H("5555AA")).all(2));a[v,:3]=H("5500AA");Ly.append((.2,a));Ly.append((.22,back2.mist(158,8,("AAAAFF","FFFFFF"),5),.10))
    M=clouds(5,0,.02,(40,72),(.04,.08),True,3)+clouds(6,1,.05,(24,56),(.10,.20),False,1)+flock("bird",7,2,.2,(38,74),.5,3,560)+[mover("eagle",0,2,.14,120,52,.42,900,8,.02,0,ticks=14),mover("balloon1",0,1,.1,220,40,.12,620,6,.02,1,turned=0,frames=1,ticks=20)]
    for i,(x,h,q) in enumerate(((12,92,26),(104,64,18),(226,78,20),(286,104,28))):M.append(mover("pennant",5,3,.2,x+1,int(151-h-q*1.35-7),turned=0,ticks=7))
    return dict(sky=s,layers=Ly,movers=M,swarms=[])
def isle(q,x,y,w,h,cols,r):
    "a rock that floats: flat above, long roots of stone below"
    top=[(x-w/2+i*w/10,y+r.uniform(-1.5,1.5)) for i in range(11)];low=[]
    for i in range(10,-1,-1):u=abs(i-5)/5.;k=h*(1-u**1.4)*(1 if i%2 else .55)*r.uniform(.8,1.1);low.append((x-w/2+i*w/10,y+4+k))
    q.puff(q.poly(*top,*low),cols,7,out=cols[0],grain=.16)
def title():
    s=back2.nightsky(5,46,40,16,stars=170,stops=[(0,"000000"),(26,"000055"),(76,"0000AA"),(112,"5500AA"),(140,"5555AA")]);L_=[]
    a=blank(FW(.06,1536));peaks(a,156,(24,64),(30,60),54,("000000","000055","0000AA","5555AA"),4,foot=156);L_.append((.05,a));L_.append((.08,back2.mist(150,7,("0000AA","5555AA"),5),.10))
    # the castle on its island
    r=G(12);a=blank(460);c=Cv(1,1,a);c.h,c.w=a.shape[:2];P_=("000055","5500AA","AA00AA","AA55FF","FFAAFF");x0=258+21;ROCK_=("000055","550055","5500AA","AA00AA","FF55FF")
    isle(c,x0,112,104,44,ROCK_,r)
    def tower(x,y,w,h,R_=("550055","AA0055","FF55AA","FFAAFF","FFFFFF")):
        c.puff(c.rect(x-w/2,y-h,x+w/2,y),P_,w*.5,out="000055",grain=.1);c.puff(c.rect(x-w/2-2,y-h,x+w/2+2,y-h+4,1),P_,2,out="000055");c.puff(c.poly((x-w/2-3,y-h+1),(x+w/2+3,y-h+1),(x,y-h-w*1.5)),R_,5,out="550055");c.flat(c.rect(x-.5,y-h-w*1.5-6,x+.6,y-h-w*1.5),"AAAAFF")
        for j in range(int(h/13)):c.flat(c.rect(x-1+(j%2)*3-1.5,y-h+8+j*12,x+1+(j%2)*3-1.5,y-h+12+j*12),"FFFF55" if (j+int(x))%4 else "FFAA00")
    for x,w,h in((-32,11,42),(33,11,38),(-17,12,56),(19,12,52)):tower(x0+x,114,w,h)
    c.puff(c.rect(x0-40,88,x0+40,116),P_,9,out="000055",grain=.12)
    for i in range(-40,40,8):c.puff(c.rect(x0+i,84,x0+i+5,90),P_,2,out="000055")
    tower(x0,112,17,64);c.puff(c.rect(x0-13,92,x0+13,116),P_,6,out="000055",grain=.1);c.flat(c.rect(x0-5,104,x0+5,116)|c.disc(x0,104,5),"000000");c.flat((c.rect(x0-3,107,x0+3,116)|c.disc(x0,106,3)),"FFAA00")
    for x in(-27,27):c.flat(c.rect(x0+x-1,98,x0+x+2,103),"FFFF55")
    b=g.leaves(110,14,[(5+i*5,8+r.uniform(-2,2),r.uniform(3,5)) for i in range(21)],["000055","005555","00AA55","55AA55","AAFFAA"],r,3.2,2.5,outline="000055");g.paste(a,b,x0,121)
    n=np.argwhere((a[...,3]>0)&np.r_[a[1:,:,3]==0,np.zeros((1,460),bool)]&(np.arange(PH)[:,None]>118))
    for y,x in n[::7]:
        for j in range(int(r.uniform(2,13))):
            if y+j<PH:a[y+j,x]=[*H("AA00AA" if j%3 else "5500AA"),255]
    L_.append((.15,a))
    # islands hanging in a row
    a=blank(FW(.42,1536));c=Cv(1,1,a);c.h,c.w=a.shape[:2];r=G(4);x=10
    while x<a.shape[1]-20:
        w=r.uniform(40,84);isle(c,x+w/2,126+r.uniform(-3,6),w,r.uniform(20,40),("000055","5500AA","5500AA","AA00AA","FF55FF"),r)
        b=g.leaves(int(w*.8),12,[(3+i*4,8+r.uniform(-2,2),r.uniform(2.5,4.5)) for i in range(int(w*.8/4))],["000055","5500AA","AA00AA","FF55AA","FFAAFF"],r,3.2,2.5,outline="000055");g.paste(a,b,x+w/2,131);x+=w*r.uniform(.95,1.3)
    L_.append((.40,a));L_.append((.5,back2.mist(168,9,("5500AA","AA55FF"),9),.16))
    # the rock Mickey stands on, and the others
    W=480;Y,X=np.mgrid[:PH,:W];t=np.full(W,400.);r=G(33)
    for px,py,sl,sr in((239,111,.92,.80),(54,140,.7,.7),(130,158,.6,.6),(356,146,.75,.7),(440,160,.5,.6),(300,164,.5,.5),(180,166,.4,.4)):xx=np.arange(W);t=np.minimum(t,py+np.where(xx<px,np.maximum(0,px-9-xx)*sl,np.maximum(0,xx-px-13)*sr))
    t+=noise((1,W),r,(0,2.2))[0]*np.clip((t-112)/6.,0,1.8);S_=Y>=t[None];n1=noise((PH,W),r,(9,3.));n2=noise((PH,W),r,1.2);sl_=np.gradient(gaussian_filter(t,3.));l=.52+np.clip(sl_[None]*.36,-.4,.34)+n1*.17+n2*.06-np.clip((Y-t[None])/170.,0,.5)+np.where(Y-t[None]<2.4,.3,0)
    crack=abs(noise((PH,W),r,(14,3.5)))<.10;l[crack]-=.3;a=blank(W);o=ramp(l,["000000","550055","AA5555","FFAAAA","FFFFAA"],(.20,.44,.72,1.02),.24);a[S_,:3]=o[S_];a[S_,3]=255
    for x in range(4,W-4):                                 # moss, grass in the cracks
        if r.random()<.22:
            for j in range(int(r.uniform(1,6))):
                y=int(t[x])-j
                if 0<y<PH:a[y,x]=[*H(["005555","55AA55","AAFF55"][min(2,j//2)]),255]
    L_.append((1.,a))
    M=[mover("nightcloud%d"%(i%2),0,1,.03,i*150,22+i*31%66,.08+.02*i,760,turned=0,ticks=30) for i in range(5)]+[mover("bat",0,2,.1,k*150,34+k*17,.5*(-1)**k,520,9,.05,k,ticks=5) for k in range(4)]+[mover("bat",0,4,.4,k*190,92+k*13,.8*(-1)**k,520,9,.06,k,ticks=4) for k in range(2)]
    return dict(sky=s,layers=L_,movers=M,swarms=[swarm(14,5,3,("FFAAFF","AA55FF"),.05,-.05,10,.02,.05,par=.6,w=360.,top=80.,low=176.)])
c5.B.update(mizday=mizday,title=title)
def tiles_(n,i=-1):
    L_=cuts.load(n);e=L_[i];return cuts.tiles(e)[1][:20]
def bestof(n,stat=None):
    "the picture of a scene in which nothing has changed yet"
    L_=[e for e in cuts.load(n) if e["r"][1]&64 and max(e["c"])>40];return cuts.tiles(L_[min(10,len(L_)//2)])[1][:20]
st0=c0.mk(c0.MATS,2);c0.STYLES.append(st0)
M0=np.zeros((10,16),int);M0[8]=35;M0[9]=36;M02=M0.copy()
ROOMS={(5,41):(room(WL,GR),S2,("night2",),dgate,"s0"),(5,42):(room(),S3,("castle",),dhall1,"s1"),(5,43):(room(),S3,("castle",),dhall2,"s2"),(5,44):(room(),S4,("mizday",),dwall,"s3"),
 (5,45):(room(WL,GR),S5,("night2",),dgate,"s4"),(5,46):(room(),S3,("mizday",),dwall,"s6"),(5,47):(room(),S3,("mizday",),dkiss,None),(0,41):(M0,st0,("wood","den"),dstory1,None),(0,42):(M02,st0,("wood","den"),dstory2,None)}
if __name__=="__main__":
    import dataclasses
