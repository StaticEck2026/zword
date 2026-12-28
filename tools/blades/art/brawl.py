"""The fight: twenty-two movements for the big fighters. Each: name, circle or not, [(pictures until there, pose)]. Looked at from the side, to the right."""
from bigdoll import *
def P_(t,**k):return (t,k)
D=dict
G1=D(n=(9.5,-1),f=(10.5,1.5));G2=D(n=(8.5,.6),f=(11,-.6))
down=D(helmet=0)
FIGHT=[
("STANCE",1,[P_(7,**G1),P_(7,hip=(.6,28.4),lean=.1,**G2),P_(7,hip=(1,29),lean=.08,n=(10,.2),f=(9.6,1)),P_(7,hip=(.4,28.2),lean=.05,n=(9,-1.6),f=(10,2))]),
("GLOVES OFF",0,[P_(8,gloves=1,n=(6,-6),f=(8,-5)),P_(6,gloves=1,lean=-.12,n=(-3,-11),f=(8,-3)),P_(5,lean=.12,n=(12,3),f=(9,-3),mitt=(14,45,.6)),P_(5,lean=.2,n=(14,5),f=(9,-2),mitt=(17,38,1.9)),P_(5,lean=.1,n=(9,-6),f=(3,-9),mitt=(18,22,3.4)),P_(6,n=(9,-2),f=(13,3),mitt=(17,5,4.7)),P_(9,**G1)]),
("STEP",1,[P_(5,nf=(-7,0,.15),ff=(3,0,0),lean=.12,**G1),P_(5,nf=(-3,1.8,.1),ff=(4,0,0),hip=(0,30),lean=.1,**G2),P_(5,nf=(-1,0,0),ff=(7,1.4,-.1),lean=.06,**G1),P_(5,nf=(-4,0,0),ff=(6,0,0),hip=(0,29),lean=.1,**G2)]),
("JAB",0,[P_(3,lean=.02,n=(9,0),f=(6,0)),P_(3,hip=(2,28.6),lean=.18,n=(8,0),f=(16,2),swing=-1.4,ff=(8,0,0)),P_(3,hip=(2,28.6),lean=.18,n=(8,0),f=(16.4,2),swing=-1.4,ff=(8,0,0)),P_(6,**G1)]),
("CROSS",0,[P_(4,hip=(-1.6,28.6),lean=-.06,n=(1,-1),f=(9,3)),P_(4,hip=(4,27),lean=.36,n=(16.4,4),f=(5,-2),nf=(-11,1.4,.6),ff=(7,0,0),swing=-3.5),P_(5,hip=(4.6,27),lean=.4,n=(16.6,4.4),f=(5,-2),nf=(-11,1.4,.6),ff=(7,0,0),swing=-3.8),P_(5,hip=(2,28),lean=.16,n=(10,1),f=(9,0),nf=(-6,0,.2)),P_(4,**G1)]),
("BODY HOOK",0,[P_(4,hip=(-1,26.4),lean=.1,n=(-1,-8),f=(10,2)),P_(4,hip=(3.4,24.6),lean=.46,n=(14,-6),f=(8,3),nf=(-9,0,.35),ff=(7,0,0),swing=-3),P_(5,hip=(3.8,24.6),lean=.5,n=(14.4,-4.6),f=(8,3),nf=(-9,0,.35),ff=(7,0,0),swing=-3.4),P_(7,**G1)]),
("UPPERCUT",0,[P_(6,hip=(0,24.4),lean=.34,n=(3,-12),f=(9,3)),P_(3,hip=(2.6,27),lean=.16,n=(11,-5),f=(8,2),swing=-2),P_(3,hip=(4,31),lean=-.12,n=(10,11),f=(6,-2),nf=(-3,1.4,.4),ff=(7,.6,.1),swing=-3.4),P_(6,hip=(4,31.4),lean=-.2,n=(7,14),f=(5,-4),nf=(-3,1.8,.5),ff=(7,.8,.1),swing=-3.6),P_(8,**G1)]),
("HAYMAKER",0,[P_(8,hip=(-3,27.6),lean=-.2,n=(-11,3),f=(9,4),swing=2.4,ff=(5,1,-.15)),P_(6,hip=(-3.4,27),lean=-.26,n=(-12.4,6),f=(10,4),swing=3,ff=(5,2,-.2)),P_(3,hip=(2,27.4),lean=.14,n=(2,14),f=(8,0),swing=-1),P_(3,hip=(6,25.6),lean=.6,n=(16.4,2),f=(2,-7),nf=(-10,2.4,.8),ff=(9,0,0),swing=-4),P_(6,hip=(6.6,25),lean=.74,n=(14,-6),f=(0,-8),nf=(-10,3,.9),ff=(9,0,0),swing=-4),P_(10,hip=(2,28),lean=.2,**G1)]),
("GUARD HIGH",0,[P_(4,hip=(-.8,27.8),lean=.1,n=(9,7.4),f=(9.4,7.8),head=.3,hd=(-.6,-1.6)),P_(8,hip=(-.8,27.4),lean=.12,n=(8.8,7.8),f=(9.2,8.4),head=.35,hd=(-.8,-1.8))]),
("GUARD LOW",0,[P_(4,hip=(-1,26.4),lean=.3,n=(8,-7.4),f=(8.4,-6.4),ne=1,fe=1,head=.2),P_(8,hip=(-1,26),lean=.34,n=(7.6,-7.6),f=(8.2,-6.8),ne=1,fe=1,head=.24)]),
("LEAN BACK",0,[P_(4,hip=(-2,28),lean=-.4,n=(8,2),f=(9,4),head=.1,ff=(6,.6,-.1)),P_(8,hip=(-2.6,27.6),lean=-.5,n=(8,2),f=(9,4),head=.2,ff=(6,1.4,-.2)),P_(6,**G1)]),
("HIT IN THE FACE",0,[P_(2,hip=(-2,28.6),lean=-.26,head=-.5,hd=(-1.4,.6),n=(3,-6),f=(9,-3)),P_(5,hip=(-3.4,28),lean=-.36,head=-.75,hd=(-2,.4),n=(1,-9),f=(8,-6),nf=(-7,0,.1),ff=(5,1.6,-.2)),P_(6,hip=(-2,28.4),lean=-.1,head=-.2,n=(5,-6),f=(9,-3)),P_(5,**G1)]),
("HIT IN THE BODY",0,[P_(2,hip=(-3,27),lean=.5,head=.2,n=(5,-8),f=(6,-9)),P_(6,hip=(-4.4,25.6),lean=.78,head=.4,n=(3,-10),f=(4,-11),nf=(-6,0,0),ff=(4,.8,.2)),P_(7,hip=(-2,27),lean=.4,head=.2,n=(5,-7),f=(7,-6)),P_(5,**G1)]),
("STAGGER",0,[P_(3,hip=(-3,29),lean=-.4,head=-.7,hd=(-2,0),n=(-5,8),f=(9,8)),P_(6,hip=(-5,27.4),lean=-.5,head=-.5,n=(-9,5),f=(6,11),nf=(-9,0,.1),ff=(2,3,-.3)),P_(6,hip=(-4,26),lean=.06,head=.5,n=(-6,-6),f=(11,-4),nf=(-8,0,0),ff=(3,0,0)),P_(7,hip=(-4,25),lean=.5,head=.5,n=(2,-12),f=(6,-11),nf=(-7,0,0),ff=(2,0,0)),P_(7,hip=(-2,27),lean=.2,head=-.3,n=(4,-9),f=(8,-6)),P_(6,**G1)]),
("GRAB",0,[P_(4,hip=(-.6,28),lean=.06,n=(4,-1),f=(5,1)),P_(4,hip=(4,27.4),lean=.4,n=(15.6,1),f=(15,2),nf=(-9,0,.35),ff=(7,0,0)),P_(5,hip=(4.6,27),lean=.42,n=(14.6,0),f=(14.4,1),nf=(-9,0,.35),ff=(7,0,0)),P_(6,**G1)]),
("GRAPPLE",1,[P_(9,hip=(-1,26.6),lean=.42,head=-.1,n=(12,1),f=(12.4,-1),nf=(-9,0,.3),ff=(4,0,0)),P_(9,hip=(1.4,25.8),lean=.5,head=0,n=(11.4,2),f=(12.6,-2),nf=(-8,0,.25),ff=(6,0,0)),P_(9,hip=(-2,27),lean=.36,head=-.2,n=(12.6,0),f=(12,1),nf=(-9,1.4,.4),ff=(4,0,0)),P_(9,hip=(.6,26),lean=.46,head=0,n=(12,2),f=(12.8,0),nf=(-8,0,.25),ff=(5,1,-.1))]),
("PUNCH IN THE CLINCH",0,[P_(4,hip=(0,26.4),lean=.34,n=(-2,-4),f=(12.6,-1),nf=(-8,0,.25),ff=(5,0,0),swing=1.6),P_(3,hip=(2,26.4),lean=.42,n=(12.6,5),f=(11.6,-2),nf=(-8,0,.3),ff=(5,0,0),swing=-2.6),P_(4,hip=(2.2,26.4),lean=.44,n=(12.8,5.4),f=(11.4,-2),nf=(-8,0,.3),ff=(5,0,0),swing=-2.8),P_(4,hip=(0,26.4),lean=.42,n=(11.4,1),f=(12.4,-1),nf=(-8,0,.25),ff=(5,0,0))]),
("PULLS THE SHIRT",0,[P_(5,hip=(1,26),lean=.6,n=(13,-7),f=(13.4,-6),nf=(-8,0,.25),ff=(5,0,0)),P_(6,hip=(-1,28),lean=.24,n=(13.6,1),f=(13.6,2),nf=(-7,0,.15),ff=(4,0,0)),P_(5,hip=(-2.4,30),lean=-.06,n=(12.6,7),f=(12.8,8),nf=(-7,0,.1),ff=(4,1,-.2)),P_(6,hip=(-3.4,29),lean=-.1,n=(11.6,3),f=(12.8,2),nf=(-8,0,.1),ff=(3,0,0)),P_(8,hip=(-2,28),lean=.1,n=(5,3),f=(12.8,0),nf=(-7,0,.15),ff=(4,0,0))]),
("SHIRT OVER HIS HEAD",1,[P_(8,hip=(0,26),lean=.72,head=.5,shirt=1,n=(5,8),f=(8,6),nf=(-6,0,.1),ff=(5,0,0)),P_(8,hip=(-1.4,26.6),lean=.6,head=.2,shirt=1,n=(9,4),f=(3,9),nf=(-7,1,.2),ff=(4,0,0)),P_(8,hip=(.6,25.6),lean=.8,head=.7,shirt=1,n=(3,9),f=(10,3),nf=(-6,0,.1),ff=(6,1,-.1)),P_(8,hip=(-.6,26.4),lean=.66,head=.4,shirt=1,n=(8,7),f=(6,9),nf=(-7,0,.1),ff=(4,0,0))]),
("SHOVES HIM OFF",0,[P_(5,hip=(-2,26),lean=.2,n=(3,-1),f=(4,0)),P_(3,hip=(3,27.6),lean=.34,n=(15,0),f=(15.4,1),nf=(-9,0,.35),ff=(7,0,0)),P_(6,hip=(4,27.6),lean=.4,n=(16,1),f=(16.4,2),nf=(-10,1,.5),ff=(7,0,0)),P_(8,**G1)]),
("KNOCKED OUT",0,[P_(3,hip=(-3,29),lean=-.44,head=-.8,hd=(-2,0),n=(-6,8),f=(8,9),helmet=0),P_(4,at=(-6,3),lay=-.7,n=(-7,9),f=(6,11),nf=(0,2,-.2),ff=(8,4,-.4),helmet=0),P_(4,at=(-12,1.6),lay=-1.25,n=(-8,9),f=(3,12),nf=(3,3,.1),ff=(9,6,-.2),helmet=0),P_(4,at=(-15,3),lay=-1.5,n=(-8,8),f=(2,11),nf=(4,3,0),ff=(9,5,-.1),helmet=0),P_(6,at=(-16,0),lay=-1.5,n=(-8,8),f=(3,9),nf=(1,1,.1),ff=(5,3,0),helmet=0,hip=(0,28)),P_(30,at=(-16,0),lay=-1.52,n=(-9,6),f=(1,9),nf=(0,0,.15),ff=(4,2,.1),helmet=0,hip=(0,28)),P_(12,at=(-16,0),lay=-1.52,n=(-9,6),f=(3,7),nf=(0,0,.15),ff=(3,1,.1),helmet=0,hip=(0,28.4),head=.15)]),
("SHIRT GOES UP",0,[P_(6,hip=(1,26.4),lean=.5,shirt=.2,n=(7,-4),f=(10,-3)),P_(6,hip=(1,26),lean=.62,head=.3,shirt=.55,n=(6,2),f=(10,3)),P_(6,hip=(0,26),lean=.72,head=.5,shirt=1,n=(5,8),f=(8,6),nf=(-6,0,.1),ff=(5,0,0))]),
("OUT OF THE SHIRT",0,[P_(5,hip=(0,27),lean=.4,head=.2,shirt=.5,n=(8,6),f=(9,8)),P_(4,hip=(0,28.6),lean=.1,shirt=.15,n=(9,-2),f=(10,-1)),P_(5,**G1)]),
("WINNER",1,[P_(9,hip=(0,28.4),lean=-.04,n=(-6,11),f=(7,13)),P_(7,hip=(0,31),lean=-.12,head=-.2,n=(-5,14.6),f=(6,15.4)),P_(7,hip=(0,29),lean=-.06,n=(-6.6,13),f=(8,13.6)),P_(7,hip=(0,31),lean=-.12,head=-.2,n=(-5,14.6),f=(6,15.4))]),
]
FIGHT[21],FIGHT[22],FIGHT[23]=FIGHT[23],FIGHT[21],FIGHT[22]
def mixed(a,b,u):
    o={}
    for k in set(a)|set(b):
        x,z=a.get(k,STAND[k]),b.get(k,STAND[k])
        if k in("gloves","helmet","ne","fe"):o[k]=z if u>.5 else x
        elif k=="mitt":o[k]=tuple(p+(q-p)*u for p,q in zip(x,z)) if x and z else z if u>.99 else None
        elif isinstance(z,tuple):o[k]=tuple(p+(q-p)*u for p,q in zip(x,z))
        else:o[k]=x+(z-x)*u
    return o
def frames(m,step=1):
    """a picture every so many of the game's: [(pose)]"""
    name,loop,K_=m;n=sum(t for t,_ in K_);start=K_[-1][1] if loop else (dict(shirt=0,**G1) if name!="GLOVES OFF" else K_[0][1]);o=[]
    if name=="SHIRT GOES UP":start={**FIGHT[15][2][1][1],"shirt":.05}
    if name=="OUT OF THE SHIRT":start=FIGHT[18][2][0][1]
    if name in("PUNCH IN THE CLINCH","PULLS THE SHIRT","SHOVES HIM OFF"):start=FIGHT[15][2][0][1]
    for f in range(step,n+step,step):
        a=start;t=min(f,n)
        for d,q in K_:
            if t<=d:u=t/d;u=u*u*(3-2*u) if d>4 else u;o.append(mixed(a,q,u));break
            t-=d;a=q
    return o
def add(CH,u16):
    "chapter 17: the movements, how many pictures each, whether it goes round; then the glove and the helmet that lie on the ice"
    def pic(o,x,y):
        ys,xs=np.nonzero(o);a,b,c,d=ys.min(),ys.max()+1,xs.min(),xs.max()+1;return u16(d-c,b-a,c-x,a-y)+o[a:b,c:d].astype("u1").tobytes()
    b=bytes([len(FIGHT)])
    for m in FIGHT:
        F=frames(m);b+=u16(len(F))+bytes([m[1]])+b"".join(pic(figure(**q),OX3,OY3) for q in F)
    h=np.pad(HEAD[1:5,1:],1);h[h==M["skin"]]=0;h[h==M["skind"]]=0;h=lined(h)
    q=Big();q.stamp(np.where(GLOVE>0,GLOVE,0),(6,7),0,5,4.7);g=q.o
    CH[17]=b+pic(g,OX3,OY3)+pic(h,h.shape[1]//2,h.shape[0]-2)
if __name__=="__main__":
    from PIL import Image,ImageDraw
    import sys
    I=list(map(int,sys.argv[2:]));z=3;p=palette(0x12,0x16);w=max(len(FIGHT[i][2]) for i in I);S=np.zeros((len(I)*70,w*100,3),"u1")+np.array((150,170,190),"u1")
    for r_,i in enumerate(I):
        for k,(t,q) in enumerate(FIGHT[i][2]):
            o=figure(**q)[6:76,36:136];v=S[r_*70:r_*70+70,k*100:k*100+100];v[o>0]=p[o[o>0]]
    Image.fromarray(S).resize((S.shape[1]*z,S.shape[0]*z),0).save(sys.argv[1])
