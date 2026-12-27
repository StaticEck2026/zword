"""Objects: stones, bones, dynamite, gems, pillars, the gate. Grey ones take the colours of their cave."""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+"/.."]
import beasts as B;from beasts import *
from stone import B4
STEP=19
RAMP["tint"]=np.array([[i*STEP]*3 for i in range(1,14)],"u1")
r_("gold","3a1c04 8a5208 d89a1c ffd84a fff6b8 ffffff",10);r_("tnt","3a0608 8a1414 d8302a ff7058 ffc8a8");r_("strap","1a140e 4a3a24 86683c c49c60");r_("fuse","5a4a34 a89470 e8dcb8 ffffff");r_("rope","3a2410 7a5426 b88a48 ecc884 fff2cc");r_("ember","7a1004 d83a08 ff8a1c ffd048 fffbd0",8);r_("icy","0c3a6a 2a80be 7cc8ee d4f4ff ffffff");r_("smoke","1c1816 3a332e 5e554d 8a7f74 b8ac9e")
class Thing(Beast):
    OX=OY=0
    def __init__(s,w,h,ox=0,oy=0):super().__init__(w,h);s.o=(ox,oy);s.P=lambda p:(p[0]*2+ox,p[1]*2+oy)
    def b(s,x,y,rx,ry,m,z=0,a=0,part=None,cut=None):X,Y=s.P((x,y));return s.ball(X,Y,z,rx*2,ry*2,m,a,cut,part)
    def eye(s,*a,**k):raise NotImplementedError
    def dab(s,x,y,rx,ry,c,a=0):
        X,Y=s.P((x,y));q=np.radians(a);u=(s.x-X)*np.cos(q)+(s.y-Y)*np.sin(q);v=-(s.x-X)*np.sin(q)+(s.y-Y)*np.cos(q);k=((u/rx/2)**2+(v/ry/2)**2<1)&(s.m>=0);s.flat[k]=True;s.flatc[k]=hexs(c)[0]
def gray(im):
    "tinted picture -> numbers 1..13, 0 hole"
    return np.where(im[...,3]>0,np.clip(np.round(im[...,0]/STEP),1,13),0).astype("u1")
def stone(r,seed,turn,w,cube=.0,cut=6,flat=1.):
    "a stone of radius r (fine dots), turned; a real ball with dents, so it can roll"
    g=np.random.default_rng(seed);y,x=np.mgrid[0:w,0:w]+.5;c=w/2;u,v=(x-c)/r,(y-c)/r/flat;q=np.radians(turn);U,V=u*np.cos(q)+v*np.sin(q),-u*np.sin(q)+v*np.cos(q);d=u*u+v*v
    n=[(g.uniform(0,6.28),g.uniform(.62,.90)) for _ in range(cut)];rim=np.ones_like(U)
    nx,ny=U.copy(),V.copy()
    for a,t in n:
        p=U*np.cos(a)+V*np.sin(a);k=p>t*(1-cube*.35);nx=np.where(k,np.cos(a)*(t+.1),nx);ny=np.where(k,np.sin(a)*(t+.1),ny)
        if cube:rim=np.minimum(rim,np.where(p>t+.12,0,1))
    k=(d<1)&(rim>0);Z=np.sqrt(np.clip(1-U*U-V*V,0,1))
    ni=((U*r*1.0+300).astype(int)&255,(V*r*1.0+300).astype(int)&255);f=FN[(ni[1]*2)&255,(ni[0]*2)&255]*.5+FN[ni[1],ni[0]]*.5
    nx,ny=nx*np.cos(q)-ny*np.sin(q),nx*np.sin(q)+ny*np.cos(q);nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1));l=nx*L0[0]+ny*L0[1]+nz*L0[2];t=.42+.56*l+f*.17
    for _ in range(int(r/5)+1):  # cracks go with it
        a=g.uniform(0,6.28);px,py=g.uniform(-.5,.5,2)
        for i in range(int(r*.9)):
            a+=g.normal(0,.45);px+=np.cos(a)/r;py+=np.sin(a)/r;X=(px*np.cos(q)-py*np.sin(q))*r+c;Y=(px*np.sin(q)+py*np.cos(q))*r*flat+c
            if 0<=int(X)<w and 0<=int(Y)<w:t[int(Y),int(X)]-=.22;t[min(w-1,int(Y)+1),int(X)]+=.07
    bb=np.tile(np.array([[.25,.75],[.99,.5]]),(w//2+1,w//2+1))[:w,:w];o=np.where(k,np.clip(t*13+(bb-.6)*.5,1,13),0).astype("u1");P=np.pad(k,1);e=k&~(P[2:,1:-1]&P[:-2,1:-1]&P[1:-1,2:]&P[1:-1,:-2]);o[e]=np.maximum(1,o[e]*.45).astype("u1");return o
def splinter(turn):return stone(8.4,11,turn,18,.9,5,.8)
def bone(a):
    s=Thing(20,20,10,10);q=np.radians(a);c,e=np.cos(q),np.sin(q);s.l((-c*2.6,-e*2.6),(c*2.6,e*2.6),.75,.75,"bone",0)
    for f in(-1,1):
        for g in(-1,1):s.b(f*c*3.0-g*e*.9,f*e*3.0+g*c*.9,1.15,1.1,"bone",2)
    return s.finish()
def dart(i):
    s=Thing(24,24,12,12);a=np.radians(38+i*6)
    for t,r in((-4.4,.5),(-3.2,.9),(-1.8,1.4),(-.4,1.8),(1.0,2.0),(2.2,1.7)):s.b(np.cos(a)*t,np.sin(a)*t,r,r,"ember",t*2)
    return s.finish()
def tnt(fuse,spark,seed=0):
    "three sticks; the fuse gets shorter, sparks fly at its end"
    s=Thing(48,48,10,12);g=np.random.default_rng(seed)
    for i,x in enumerate((3.0,6.0,9.0)):
        s.l((x,3.2),(x,13.6),1.55,1.55,"tnt",(3,6,3)[i]);s.b(x,2.8,1.45,.8,"tnt",(3,6,3)[i]+2);s.dab(x,2.6,.9,.42,"ffd8b8")
    for y in(5.2,11.2):s.l((1.9,y),(10.1,y),.8,.8,"strap",9)
    s.tube(fuse,[.55]*len(fuse),"fuse",12)
    x,y=spark
    for i in range(9):a=g.uniform(0,6.28);d=g.uniform(1.2,3.4);s.l((x,y),(x+np.cos(a)*d,y+np.sin(a)*d),.42,.18,"ember",16)
    s.b(x,y,1.2,1.2,"ember",22);im=s.finish(line="7a1004");return im
FU=[(6,2.4),(6.4,-.6),(9,-1.4),(11.6,-.8),(13.4,1.8),(14,6),(13.6,9)]
def gemcolours(k):return [hexs(s) for s in(("5a3a08 a8781c e8bc3c ffe67a fff8c8 ffffff","24303c 5a7484 9cb8c6 d2e6ee f4fcff ffffff","06380c 12802a 34cc4c 8cf88c dcffd4 ffffff","2a0a5a 6428b8 a060ec d4a4ff f4e2ff ffffff","5a0a30 b02060 ec5494 ff9cc4 ffdcec ffffff","042c5a 0c68b4 38aeec 94e0ff e2faff ffffff"))][k]
def gem(k,f):
    "a cut stone; light wanders over its sides"
    R=gemcolours(k);w,h=36,36;im=Image.new("L",(w*4,h*4));o=np.zeros((h,w,4),"u1");P=[(3,11),(9,5),(24,5),(30,11),(16.5,29)];T=[(9.5,11),(12.5,5),(20.5,5),(23.5,11)]
    fac=[([P[0],P[1],T[1],T[0]],2.6),([T[0],T[1],T[2],T[3]],4.2),([T[3],T[2],P[2],P[3]],1.8),([P[0],T[0],P[4]],1.9),([T[0],(16.5,11),P[4]],3.4),([(16.5,11),T[3],P[4]],2.2),([T[3],P[3],P[4]],.9)]
    for i,(q,l) in enumerate(fac):
        im=Image.new("L",(w*4,h*4));ImageDraw.Draw(im).polygon([((x+1)*4,(y+1)*4) for x,y in q],fill=255);m=np.array(im.resize((w,h),Image.BOX))>120;y,x=np.nonzero(m)
        v=l+1.3*np.cos((f-i*2.3)*2*np.pi/16)**3+(B4[y%4,x%4]-.5)*.5-(y-10)*.02*(i>2)+(x-10)*.01;o[y,x,:3]=R[np.clip(v,0,5).astype(int)];o[y,x,3]=255
    a=o[...,3]>0;p=np.pad(a,1);e=~a&(p[2:,1:-1]|p[:-2,1:-1]|p[1:-1,2:]|p[1:-1,:-2]);o[e]=(*(R[0]*.45).astype("u1"),255)
    # glint
    G=[(5,8),(10,6),(17,6),(25,7),(29,12),(26,17),(21,23),(16,28),(11,21),(6,14),(9,11),(17,12),(24,11),(20,8),(13,8),(7,10)][f];r=[1,2,3,4,4,3,2,1][f%8]
    for d in range(-r,r+1):
        for X,Y in((G[0]+d,G[1]),(G[0],G[1]+d)):
            if 0<=X<w and 0<=Y<h:o[Y,X]=(255,255,255,255) if abs(d)<r else (*R[4],255)
    return o
def goblet():
    s=Thing(40,40,4,4);s.b(8,5.6,5.2,5.0,"gold",6,cut=lambda u,v:v>-.35);s.l((8,9.6),(8,13),.95,.85,"gold",4);s.b(8,11.2,1.5,1.0,"gold",6);s.b(8,14.6,4.0,1.6,"gold",3);s.b(8,3.9,5.1,1.35,"gold",16);s.dab(8,4.0,4.1,.75,"5a2404");s.dab(8.4,4.3,2.6,.35,"a8501a")
    for x,c in((5.2,"e02848"),(8,"2aa0f0"),(10.8,"38c850")):s.dab(x,7.4,.8,.8,c);s.dab(x-.3,7.1,.25,.25,"ffffff")
    s.l((3.2,6.2),(12.8,6.2),.01,.01,"gold");s.dab(4.6,5.6,.35,1.3,"ffffff",10);return s.finish()
def roll():
    "a rope ladder rolled up"
    s=Thing(40,40,4,4)
    for x,z in((4.6,0),(11.4,0)):
        for r in(5.4,3.8,2.2):s.tube([(x+np.cos(t)*r*.62,8.4+np.sin(t)*r) for t in np.linspace(0,6.28,9)],[.75]*9,"rope",z+(5.4-r)*2,n=4)
    for a in(-90,-40,10,60,110,160,215):t=np.radians(a);x=np.cos(t)*5.4*.62;y=8.4+np.sin(t)*5.4;s.l((4.6+x-1.2,y),(11.4+x+1.2,y),.85,.85,"wood",4+x)
    s.tube([(11.6,13.4),(14.4,14.4),(15.4,12.6)],[.6,.6,.5],"rope",12);return s.finish()
def bundle():return tnt([(6,2.4),(6.6,-.4),(9.4,-1.0),(12.2,.4),(13.6,3.4),(13.4,6.6)],(13.4,6.8),3) if 0 else _b()
def _b():
    s=Thing(40,40,4,4)
    for i,x in enumerate((5.2,8.0,10.8)):s.l((x,4.6),(x,14),1.5,1.5,"tnt",(3,6,3)[i]);s.b(x,4.2,1.4,.8,"tnt",(3,6,3)[i]+2);s.dab(x,4.0,.9,.42,"ffd8b8")
    for y in(6.4,12.0):s.l((4.2,y),(11.8,y),.8,.8,"strap",9)
    s.tube([(8,3.8),(8.4,1.6),(10.6,.9),(13.2,2.2),(14.2,5.0),(14.0,7.4)],[.55]*6,"fuse",12);return s.finish()
def rocks():
    s=Thing(40,40,4,4)
    for x,y,r in((4.6,12.4,3.2),(11.2,12.6,3.0),(8,8.0,3.3)):s.b(x,y,r,r*.9,"tint",y)
    im=s.finish();im[...,:3]=np.where(im[...,3:]>0,np.maximum(im[...,:3],STEP),0);return im
def hang(seed=2,w=24):
    "stalactites that come down together"
    s=Thing(w*2+8,48,4,2);g=np.random.default_rng(seed);s.b(w/2,.6,w/2,2.6,"tint",0)
    for i in range(9):
        x=1.6+i*(w-3.2)/8;l=g.uniform(6,12.4)*(1 if i%8 else .7);r=g.uniform(1.4,2.2);s.tube([(x,0),(x+g.normal(0,.3),l*.5),(x+g.normal(0,.5),l)],[r,r*.72,.25],"tint",g.uniform(0,5))
    for i in range(6):s.b(2+i*(w-4)/5,1.0,2.2,1.6,"tint",7)
    return s.finish()
def pole(f):
    "a turning post full of thorns"
    s=Thing(44,64,2,0);s.OYY=0
    P=lambda y:(y+16)
    s.limb((19,-8),(19,72),5.0,5.0,"icy",0)
    k=s.m>=0;u=s.x*.9+s.y*.5-f*2.6;s.add[k]+=(np.where(np.sin(u*2*np.pi/13)>.55,.12,0)-np.where(np.sin(u*2*np.pi/13)<-.75,.16,0))[k]
    for i in range(-1,5):
        a=np.radians(30*f+90*i)
        for t in(0,np.pi):
            c=np.cos(a+t);z=np.sin(a+t);y=(i*8+4)*2+0;x0=19+c*4;x1=19+c*16
            s.limb((x0,y),(x1,y-1),2.4,.4,"icy",z*7,z*14);
            if z>.8:s.ball(19+c*6,y,z*9,2.2,2.2,"icy");s.dab((19+c*6-2)/2,y/2,.35,.35,"ffffff")
    return s.finish(line="0a2a50")
def boom(f):
    "f 0..7: flash, fire, smoke"
    s=Thing(112,112,56,56);g=np.random.default_rng(40)
    n=34;A=g.uniform(0,6.28,n);Q=g.uniform(.25,1,n)**.7;t=f/7
    for i in range(n):
        R=(3+15*(1-(1-t)**2))*Q[i];r=(2.4+4.2*min(1,t*2.2))*(1-.80*max(0,t-.25)/.75)*(1.25-Q[i]*.5)*(.6+.8*((i*7)%5)/4);x,y=np.cos(A[i])*R,np.sin(A[i])*R*.92-t*3
        hot=t+Q[i]*.35;m="ember" if hot<.62+.3*((i*3)%4==0) else "smoke";s.b(x,y,max(.4,r),max(.4,r),m,(1-hot)*30);
        if m=="ember":k=s.p==s.count;s.add[k]+=.32-hot*.62
    if f<4:
        for i in range(16):
            a=i*2*np.pi/16+g.uniform(-.1,.1);d=(7,12,17,21)[f]*g.uniform(.75,1.1);s.l((np.cos(a)*d*.55,np.sin(a)*d*.55),(np.cos(a)*d,np.sin(a)*d),.8-.12*f,.2,"ember",40);k=s.p==s.count;s.add[k]+=.25
    if f<2:s.b(0,0,(5,8)[f],(5,8)[f],"ember",60);k=s.p==s.count;s.add[k]+=.5
    return s.finish(line="3a0a04")
def star(r,c=("ffffff","fff0a0","ffb040")):
    w=r*2+3;o=np.zeros((w,w,4),"u1");C=[hexs(q)[0] for q in c]
    for y in range(w):
        for x in range(w):
            u,v=abs(x-r-1),abs(y-r-1);d=min(u,v);l=max(u,v)
            if d==0 and l<=r or d==1 and l<=r//2-1 or d<=2 and l<=2 and r>5:o[y,x]=(*C[0 if l<=r*.4 else 1 if l<=r*.75 else 2],255)
    return o
# ---- fixtures
def grain(s,a=.16):
    yy,xx=np.mgrid[0:s.h,0:s.w];k=s.m>=0;s.add[k]+=(FN[(yy*3)&255,(xx*2)&255]*a)[k];g=(SN[yy&255,xx&255]>.965)&k;s.add[g]-=.22
def pillar(part):
    "0 capital with shaft, 1 shaft, 2 shaft with base, 3 capital alone, sunk"
    s=Thing(36,32,2,0);X=17
    flute=lambda t,ex,ey:abs(ex)<99
    if part!=3:
        s.limb((X,-20),(X,60),10.4,10.4,"tint",0);u=(s.x-X)/10.4;k=s.m>=0;q=np.sin(np.arcsin(np.clip(u,-1,1))*7);s.add[k]+=(np.where(q>.35,.07,0)-np.where(q<-.55,.17,0))[k]
    def ring(y,r,h,z=8):s.limb((X-r+h,y),(X+r-h,y),h,h,"tint",z);k=s.p==s.count;s.n[k,0]=np.clip((s.x[k]-X)/r,-1,1)*.8;s.n[k,2]=np.sqrt(np.clip(1-s.n[k,0]**2-s.n[k,1]**2,.05,1))
    if part in(0,3):ring(2.4,16,2.6);ring(7.2,13,2.2,7);ring(11.4,15,2.4,8);ring(14.6,12,1.4,6)
    if part==3:ring(22,16,3);ring(28,15,3)
    if part==2:ring(18.6,12,1.6,6);ring(22.4,14.4,2.4,7);ring(28.4,16.4,3.6,8)
    grain(s);r=np.random.default_rng(part+3)
    for _ in range(3):
        x,y=r.uniform(8,26),r.uniform(0,32);
        for i in range(12):
            if s.m[int(y)%32,int(x)%36]>=0:s.add[int(y)%32,int(x)%36]-=.25
            x+=r.normal(0,.8);y+=1
    im=s.finish()
    return im
def rung():
    "a piece of ladder, joins above and below"
    s=Thing(32,32,0,0)
    for x in(3.2,12.8):s.limb((x*2,-10),(x*2,50),2.2,2.2,"rope",0);k=s.m>=0
    yy=np.mgrid[0:32,0:32][0];s.add-=np.where((yy+np.mgrid[0:32,0:32][1])%4==0,.22,0)
    for y in(3,11):s.l((1.2,y),(14.8,y),1.25,1.25,"wood",4);[s.b(x,y,1.7,1.5,"rope",7) for x in(3.2,12.8)]
    return s.finish()
def slab(seed=1):
    "the floor of a passage: worn flags, 64 dots wide, joins"
    s=Thing(64,14,0,0);r=np.random.default_rng(seed);x=0
    while x<64:
        w=min(int(r.uniform(14,26)),64-x);w=64-x if 64-x-w<8 else w;s.poly([(x/2+.1,.8),(x/2+w/2-.3,.6),(x/2+w/2-.2,6.4),(x/2+.2,6.4)],"tint",r.uniform(0,2),(-.1,-.35));k=s.p==s.count;s.add[k]+=.16-np.clip((s.y[k]-3)*.055,0,.5)+r.normal(0,.03);x+=w
    grain(s,.14);im=s.finish();return im
def gate():
    "128 x 98 dots, two blocks wide: lintel, piers, light behind the door"
    s=Thing(132,100,0,0);r=np.random.default_rng(9)
    # recess
    s.poly([(20,15),(62,15),(62,44),(20,44)],"tint",-6,(.5,.2));k=s.p==s.count;s.add[k]-=.52
    def block(x,y,w,h,z=6):
        s.poly([(x+.3,y+.5),(x+1,y+.1),(x+w-.9,y+.2),(x+w-.2,y+.9),(x+w-.3,y+h-.6),(x+w-1,y+h-.1),(x+.8,y+h-.2),(x+.2,y+h-.8)],"tint",z,(-.08,-.1));k=s.p==s.count;X,Y=x*2,y*2;d=np.minimum(np.minimum(s.x-X,X+w*2-s.x),np.minimum(s.y-Y,Y+h*2-s.y));up=(s.y-Y<4)|(s.x-X<3);dn=(Y+h*2-s.y<4)|(X+w*2-s.x<3);s.add[k]+=(np.where(up,.16,0)-np.where(dn&~up,.20,0)+r.normal(0,.03))[k]
    y=15
    for i,h in enumerate((7,7.5,7,7)):block(16+(i%2)*.8,y,8.6-(i%2)*.6,h);block(56.6-(i%2)*.6,y,7.4+(i%2)*.4,h);y+=h
    block(15,7.4,16.5,8,9);block(31.4,7.2,17,8.2,10);block(48.2,7.4,16.6,8,9)
    # carved signs
    for i,x in enumerate((20,26,36,42,53,59)):
        for q in(((-1,0),(1,0),(0,-1.4)),((-1,-1),(-1,1),(1,1)),((0,-1.2),(1.2,0),(0,1.2)))[i%3]:s.dab(x+q[0],11.4+q[1],.5,.7,"000000")
    k=s.flat.copy();s.flat[k]=False;s.add[k]-=.36
    for i,x in enumerate((-.4,13,25,39,52)):block(x,43,13.6,6.6,12)
    grain(s);im=s.finish()
    return im
def door():
    "the slab that shuts the way out, with Digger's sign: two crossed shovels in a ring"
    s=Thing(66,60,0,0);s.poly([(0,0),(33,0),(33,30),(0,30)],"tint",0,(-.1,-.15));k=s.m>=0;x,y=s.x,s.y;e=np.minimum(np.minimum(x,66-x),np.minimum(y,60-y));s.add[k]+=(-.16+np.where((e>4)&(e<6.2),-.24,0)+np.where((e>=6.2)&(e<7.6),.13,0))[k]
    r=np.hypot(x-33,y-29);s.add+=np.where(abs(r-17)<1.2,-.26,0)+np.where(abs(r-15.2)<.8,.12,0)
    for d in(-1,1):
        a=np.radians(45*d);u=(x-33)*np.cos(a)+(y-29)*np.sin(a);v=-(x-33)*np.sin(a)+(y-29)*np.cos(a);m=((abs(u)<1.3)&(abs(v)<12))|((abs(u)<3.4*np.clip((v-3)/4,0,1)*np.clip((14-v)/4,0,1)**.5)&(v>3))|((abs(u)<3)&(abs(v+11.5)<1.1));s.add+=np.where(m,-.30,0);m2=np.roll(np.roll(m,1,0),1,1)&~m;s.add+=np.where(m2,.16,0)
    g=np.random.default_rng(5)
    for _ in range(4):
        px,py=g.uniform(4,62),g.uniform(0,40)
        for i in range(16):
            if 0<=int(py)<60 and 0<=int(px)<66:s.add[int(py),int(px)]-=.22
            px+=g.normal(0,.9);py+=1
    grain(s,.13);return s.finish()
def doorlight(f):
    "what shines behind it"
    h,w=58,66;y,x=np.mgrid[0:h,0:w].astype(float);R=gr("ffb648 ffd878 fff0b8 fffbe8 ffffff",12,1.);d=np.maximum(abs(x-w/2)/(w/2),abs(y-h*.55)/(h*.55));v=1.12-d*.85+.10*np.sin(y*.35+f*np.pi/4+np.sin(x*.2)*1.5)*(d)+(np.tile(B4,(h//4+1,w//4+1))[:h,:w]-.5)*.10;o=np.zeros((h,w,4),"u1");o[...,:3]=R[np.clip(v*11,0,11).astype(int)];o[...,3]=255;return o
def mushroom():
    s=Thing(36,36,2,2);s.tube([(8,15.4),(7.6,11),(8.2,8)],[2.2,1.7,1.5],"bone",0);s.b(8,6.6,6.6,4.8,"critter",5,cut=lambda u,v:v<.35);s.b(8,8.2,6.2,1.1,"bone",3)
    im=None
    for x,y,r in((5,4.6,1.1),(9.4,3.6,1.3),(12,6.0,.9),(7.2,6.8,.8)):s.dab(x,y,r,r*.8,"fff2d8")
    return s.finish()
# ---- list of everything: name -> (picture or grey numbers, corner x, y in fine dots)
def crop(a,ox,oy):
    k=(a[...,3] if a.ndim==3 else a)>0;ys,xs=np.nonzero(k);return a[ys.min():ys.max()+1,xs.min():xs.max()+1],int(xs.min()+ox),int(ys.min()+oy)
def allof():
    L={}
    def put(n,a,ox=0,oy=0):L[n]=crop(a,ox,oy)
    for i in range(8):put("ball%d"%i,stone(16.2,21,i*45,34,.0,7),-1,-1)
    for i in range(4):
        put("ball_b%d"%i,stone(16.2,[5,33,34,35][i],i*20,34,.0,8),-1,-1);put("chunk%d"%i,stone(8.0,31,i*90+20,18,.5,6),-1,-1);put("pebble%d"%i,stone(6.4,37,i*90,16,.3,6),-1,-1);put("splinter%d"%i,splinter(i*90),-1,-1);put("dart%d"%i,dart(i),-4,-4)
    for i in range(8):put("bone%d"%i,bone(45+i*45 if 1 else 0),-2,-2)
    for n,(fu,sp) in dict(tnt0=(FU,(13.6,11)),tnt1=(FU[:5],(13.6,3.6)),tnt2=(FU[:4],(12.2,-.4)),tnt3=(FU[:6],(14,8.6)),tnt4=(FU[:4]+[(12.6,.4)],(13.2,1.4)),tnt5=(FU[:3],(8.8,-1.2))).items():put(n,tnt(fu,sp,int(n[3])),-10,-12)
    for k in range(6):
        for f in range(16):put("gem%d_%d"%(k,f),gem(k,f),-2,-2)
    put("goblet",goblet(),-4,-4);put("roll",roll(),-4,-4);put("bundle",_b(),-4,-4);put("rocks",gray(rocks()),-4,-4);put("hang",gray(hang()),-4,-2)
    for f in range(6):put("pole%d"%f,pole(f),-2,0)
    for f in range(8):put("boom%d"%f,boom(f),-56+16,-56+16)
    for r in range(1,9):put("star%d"%r,star(r),-r-1,-r-1)
    for i in range(4):put("pillar%d"%i,gray(pillar(i)),-2,0)
    put("rung",rung());put("slab",gray(slab()));put("gate",gray(gate()));put("door",gray(door()),48,30);[put("light%d"%f,doorlight(f),48,30) for f in range(8)];put("mushroom",mushroom(),-2,-2);return L
if __name__=="__main__":
    os.chdir(D);import looks;L=allof();T=looks.R("0c0a06 4a3c18 9a8638 dcca80 fff8d4")[0];S=Image.new("RGB",(1900,1500),(52,54,78));x=y=4;hh=0;d=ImageDraw.Draw(S)
    for n,(a,ox,oy) in L.items():
        if n[:3]=="gem" and int(n.split("_")[1])>3:continue
        if a.ndim==2:q=np.zeros(a.shape+(4,),"u1");q[...,:3]=T[np.clip(a.astype(int)-1,0,12)];q[...,3]=(a>0)*255;a=q
        im=Image.fromarray(a).resize((a.shape[1]*4,a.shape[0]*4),0)
        if x+im.width+8>1900:x=4;y+=hh+14;hh=0
        S.paste(im,(x,y+10),im);d.text((x,y),n,fill=(255,255,0));x+=max(im.width,40)+8;hh=max(hh,im.height)
    S.crop((0,0,1900,min(1500,y+hh+20))).save("out/things.png")
