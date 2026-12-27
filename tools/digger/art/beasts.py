"""The creatures, frame by frame after the originals. Places in dots of the game, as seen from the figure's own corner."""
import sys,os;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,D+"/.."]
from puppet import *;from looks import gr;from stone import tnoise;from PIL import Image,ImageDraw
W,H=216,160;OX,OY=76,68
def r_(n,s,k=9,g=1.05):RAMP[n]=gr(s,k,g)
r_("fur_w","2a3850 5b7497 9db6cc d8e6ee ffffff");r_("face_y","1c2740 3b5478 6c8bae a9c4d8");r_("dark","120c10 2a1c20 4a343a");r_("red","5a0c10 b82a22 f07a5a");r_("white","9a9aa8 d8d8e0 ffffff",5);r_("claw","4a4030 9a8c6c dccfa6 fff8de",6)
r_("hair","2a0c06 6e2410 b04a1c e08a3c f8c878");r_("hide","1e120a 4a2e18 80552c b48748 dcb878");r_("club","241208 55301a 8c5a30 bd8a52 e6c08a");r_("bone","2e2a24 6e6652 b0a684 e2dabc fffdf0")
r_("liz","06240e 0f5a22 2a9a30 72cf44 d4f58c");r_("belly","5a5a2a a8a452 dfdc94 fffcd4");r_("egg","1c3018 4a6a34 8aa85a c8dc96 f8fce0");r_("dgreen","051d12 0c4a2c 1d8248 5cbc62 c0eea0");r_("dviolet","1e0830 501a70 8c3cb0 c87ce0 f6d0ff");r_("dbelly","4a3a5a 9a86a8 d8c6dc fff4ff");r_("gbelly","4a5a34 98aa62 d8e0a0 fcffdc")
r_("gar","180a26 40205c 74489a ae86cc e8d4f8");r_("web","2a0c30 6a2468 a84c94 dc90c0");r_("drag","04200c 0a5a1e 22a030 7cdc3c e8ff9c");r_("wing","0a2c1c 1a6a3c 58a850 b4dc78 f4ffc4")
r_("critter","3a0a0a 86201a cc4a26 f08c3e ffd890");r_("cskin","2e3008 6a7014 a8ac24 dcd850 fcfaa8");r_("wasp","3a0c18 8a1c34 d8485c ff94a0 ffe4e4");r_("wasp2","3a1606 8a3a10 dc7a24 ffb85c fff0c0");r_("wingw","6a7a94 a8bccc dcecf4 ffffff");r_("fire","b02008 f05010 ff9c20 ffe060 fffce0",8)
SEED=np.random.default_rng(3);FN=np.clip(tnoise(256,5,SEED,2),-1,1);SN=np.random.default_rng(4).random((256,256))
FUR={"fur_w","hair","hide","critter"};SCALE={"liz","dgreen","dviolet","drag"};ROUGH={"gar","club","egg"}
class Beast(Figure):
    def __init__(s,w=W,h=H):super().__init__(w,h)
    P=staticmethod(lambda p:(p[0]*2+OX,p[1]*2+OY))
    def b(s,x,y,rx,ry,m,z=0,a=0,part=None,cut=None):return s.ball(x*2+OX,y*2+OY,z,rx*2,ry*2,m,a,cut,part)
    def l(s,p,q,r1,r2,m,z=0,part=None):return s.limb(s.P(p),s.P(q),r1*2,r2*2,m,z,part=part)
    def tube(s,pts,rad,m,z=0,part=None,n=7):
        "a soft bend through all the points"
        p=np.array([pts[0]]+list(pts)+[pts[-1]],float);R=np.array([rad[0]]+list(rad)+[rad[-1]],float)
        if part is None:s.count+=1;part=s.count
        q=[];w=[]
        for i in range(1,len(p)-2):
            for t in np.linspace(0,1,n,endpoint=i==len(p)-3):
                c=lambda a:.5*((2*a[i])+(a[i+1]-a[i-1])*t+(2*a[i-1]-5*a[i]+4*a[i+1]-a[i+2])*t*t+(3*a[i]-a[i-1]-3*a[i+1]+a[i+2])*t**3)
                q.append(c(p));w.append(max(.2,c(R)))
        for i in range(len(q)-1):s.limb(s.P(q[i]),s.P(q[i+1]),w[i]*2,w[i+1]*2,m,z,part=part)
    def poly(s,pts,m,z=0,n=(0,0),part=None,bulge=0.):
        im=Image.new("L",(s.w*4,s.h*4));ImageDraw.Draw(im).polygon([tuple((np.array(s.P(p)))*4) for p in pts],fill=255);k=np.array(im.resize((s.w,s.h),Image.BOX))>110
        nx,ny=np.full((s.h,s.w),float(n[0])),np.full((s.h,s.w),float(n[1]))
        return s.lay(k,np.full((s.h,s.w),float(z)),nx,ny,np.sqrt(np.clip(1-nx**2-ny**2,.05,1)),m,part)
    def line(s,p,q,m,z=0,r=.4):s.l(p,q,r,r,m,z)
    def spikes(s,pts,m,z,size=1.2,up=(0,-1)):
        for x,y in pts:s.poly([(x-size*.7,y),(x+up[0]*size*1.8,y+up[1]*size*1.8),(x+size*.7,y)],m,z,(-.2,-.4))
    def eye(s,x,y,r,z,look=(-1,0),white="ffffff",dark="180c10",shut=False):
        X,Y=x*2+OX,y*2+OY;d=np.hypot(s.x-X,(s.y-Y)*.92);k=d<r*2;s.flat[k]=True;s.flatc[k]=hexs(white)[0];q=np.hypot(s.x-X-look[0]*r*.75,s.y-Y-look[1]*r*.75)<r*1.05;q&=k;s.flatc[q]=hexs(dark)[0];q=np.hypot(s.x-X-look[0]*r*.75+.7,s.y-Y-look[1]*r*.75+.9)<.8;s.flatc[q&k]=255
    def dab(s,x,y,rx,ry,c,a=0):
        X,Y=x*2+OX,y*2+OY;q=np.radians(a);u=(s.x-X)*np.cos(q)+(s.y-Y)*np.sin(q);v=-(s.x-X)*np.sin(q)+(s.y-Y)*np.cos(q);k=((u/rx/2)**2+(v/ry/2)**2<1)&(s.m>=0);s.flat[k]=True;s.flatc[k]=hexs(c)[0]
    def finish(s,**k):
        yy,xx=np.mgrid[0:s.h,0:s.w]
        for i,n in enumerate(s.mats):
            m=s.m==i
            if n in FUR:
                f=FN[(yy*1.0/2.2+xx*.25).astype(int)&255,(xx*1.6+(yy//5)*3).astype(int)&255]*.20+(SN[(yy//3+xx*7)&255,xx&255]-.5)*.16;s.add[m]+=f[m]
            if n in SCALE:
                a=(xx+(yy//3%2)*2)%4;b=yy%3;s.add[m]+=(np.where((b==0)&(a<2),.10,0)-np.where((b==2)&(a>1),.11,0))[m]
            if n in ROUGH:s.add[m]+=(FN[(yy*2)&255,(xx*2)&255]*.14)[m]
        # fur does not end in a clean edge
        F=[i for i,n in enumerate(s.mats) if n in FUR]
        if F:
            for t in range(2):
                on=s.m>=0;fu=np.isin(s.m,F);
                for dy,dx in((1,0),(0,-1),(0,1),(1,1),(1,-1)):
                    src=np.roll(np.roll(fu,dy,0),dx,1)&~on&(SN[(yy*3+t*17)&255,(xx*5+dy*31+dx*11)&255]<(.40 if dy else .22)-t*.12)
                    for A in(s.m,s.p,s.z,s.add):q=np.roll(np.roll(A,dy,0),dx,1);A[src]=q[src]
                    q=np.roll(np.roll(s.n,dy,0),dx,1);s.n[src]=q[src]
        return super().finish(**k)
F={}
def beast(*names):
    def w(f):
        for n in names:F[n[0] if isinstance(n,tuple) else n]=(f,n[1:] if isinstance(n,tuple) else ())
        return f
    return w
# ---- the yeti; faces left
@beast((0xca63,0),(0xca7b,1),(0xca97,2),(0xcab3,3),(0xcb23,4))
def yeti(k):
    s=Beast();x=[0,1.2,2.2,2.4,0][k];hd=[(7.2,-4),(8.4,-4),(8.6,-4),(8.6,-3.2),(9.6,-4)][k];bk=[(9.6,1.6),(10.6,1.8),(10.6,1.6),(10.6,1.6),(7,1.6)][k];f=1 if k<4 else -1
    feet=[[(4.6,14.4),(10.8,14.4)],[(2.4,14.2),(12.2,14.4)],[(2.0,14.2),(14.6,14.4)],[(2.6,14.2),(15.6,14.4)],[(12.6,14.4),(6.2,14.4)]][k];hip=[(8.4,8.8),(9,8.8),(9.4,8.8),(9.8,8.8),(8.4,8.8)][k]
    far=[(13.2,6.6),(15.4,5.8),(13.8,6.6),(14.6,5.0),(3.0,6.6)][k];s.tube([(bk[0]+2.4*f,-.4),(far[0]+.8*f,far[1]-3),far],[2.2,1.9,1.7],"fur_w",-9)
    s.tube([hip,(feet[1][0]*.55+hip[0]*.45,11.6),(feet[1][0],13)],[3.4,3.0,2.5],"fur_w",-6);s.b(feet[1][0]-1.0*f,14.3,3.0,1.6,"face_y",-6)
    s.b(*bk,5.7,6.0,"fur_w",0,-14*f);s.b(hip[0],hip[1]-.4,4.8,5.0,"fur_w",0,part=s.count)
    s.tube([(hip[0]-1.2*f,hip[1]+1),(feet[0][0]*.55+hip[0]*.45,11.8),(feet[0][0],13)],[3.4,3.0,2.5],"fur_w",3);s.b(feet[0][0]-1.0*f,14.3,3.0,1.6,"face_y",3)
    s.b(hd[0],hd[1],4.6,4.5,"fur_w",7);s.b(hd[0]+.6*f,hd[1]-2.2,3.6,2.8,"fur_w",7,part=s.count);s.b(hd[0]-2.0*f,hd[1]+.9,2.9,3.1,"face_y",10)
    s.b(hd[0]-2.0*f,hd[1]-1.6,3.0,1.0,"fur_w",14,8*f);s.eye(hd[0]-3.2*f,hd[1]-.1,.75,30,(-f,0),"fff2b0");s.eye(hd[0]-1.0*f,hd[1]-.1,.75,30,(-f,0),"fff2b0")
    if k==3:s.dab(hd[0]-2.4,hd[1]+2.4,1.6,1.7,"3a0c18");s.dab(hd[0]-2.4,hd[1]+1.2,1.3,.4,"ffffff");s.dab(hd[0]-2.3,hd[1]+3.6,.9,.35,"ffffff")
    else:s.dab(hd[0]-2.4*f,hd[1]+2.5,1.7,.5,"24101c");s.dab(hd[0]-3.0*f,hd[1]+2.2,.3,.5,"ffffff");s.dab(hd[0]-1.6*f,hd[1]+2.2,.3,.5,"ffffff")
    a=[((8.4,.8),(5.6,4.4),(3.0,7.6)),((9.0,1),(5.8,4.0),(2.2,7.4)),((9.4,1),(6.8,4.6),(4.2,8.0)),((9.6,.8),(4.4,.8),(-1.8,0)),((8.6,.8),(11.6,4),(12.4,7.2))][k]
    s.tube(a,[2.7,2.4,2.1],"fur_w",13);h=a[-1];q=(-1,0) if k==3 else (-.5*f,1)
    if k==3:
        s.b(-3.2,0,2.2,2.4,"face_y",15)
        for dy in(-1.9,-.6,.7,1.9):s.tube([(-4.0,dy*.8),(-5.8,dy*1.15)],[.75,.55],"face_y",16)
    else:
        s.b(h[0]+q[0],h[1]+q[1],1.9,1.8,"face_y",15)
        for d in(-1.1,0,1.1):s.tube([(h[0]+q[0]+d,h[1]+1.4),(h[0]+q[0]+d-.3*f,h[1]+3.0)],[.65,.5],"face_y",16)
    return s.finish(line="1a2438")
@beast(0xcaf7)
def yeti_sleeps():
    s=Beast();s.b(6.4,8,6.6,6.4,"fur_w",0,20);s.b(5,11.8,5.2,3.6,"fur_w",3);s.b(12.4,14.2,2.6,1.6,"face_y",5);s.b(4.6,14.2,2.8,1.6,"face_y",5);s.b(10.4,3.4,5.0,4.6,"fur_w",7);s.b(12.4,4.4,3.0,2.8,"face_y",10);s.b(12.2,2.0,3.2,1.2,"fur_w",15,-12);s.dab(11.6,4.4,.9,.3,"24101c",10);s.dab(13.8,4.4,.8,.3,"24101c",-10);s.dab(12.9,6.0,.7,.5,"3a0c18")
    s.tube([(4.6,6),(7,9.6),(11.4,10.6)],[2.7,2.4,2.0],"fur_w",13);s.b(12.4,10.6,1.8,1.6,"face_y",15);return s.finish()
@beast(0xcb0b)
def yeti_bends():
    s=Beast();s.tube([(6.4,9),(4.6,11.6),(4.2,13.2)],[3.4,3,2.5],"fur_w",-5);s.b(5.4,14.3,3.0,1.6,"face_y",-5);s.b(7,3.6,5.2,5.8,"fur_w",0,18);s.b(7,8.6,4.7,4.4,"fur_w",0,part=s.count);s.tube([(8,9.6),(11,11.4),(11.6,13.2)],[3.3,3,2.5],"fur_w",3);s.b(12.8,14.3,3.0,1.6,"face_y",3)
    s.b(11.4,-1.2,4.7,4.3,"fur_w",7);s.b(13.6,.2,2.8,2.8,"face_y",10);s.b(13.4,-2.0,3.0,1.0,"fur_w",14,14);s.eye(12.6,-.4,.75,30,(1,.4),"fff2b0");s.eye(14.6,-.2,.7,30,(1,.4),"fff2b0");s.dab(14.0,1.9,1.4,.45,"24101c")
    s.tube([(9,2.4),(12.4,5.6),(12.6,8.8)],[2.7,2.4,2.0],"fur_w",13);s.b(12.8,10.0,1.9,1.7,"face_y",15);return s.finish()
# ---- the cave folk
def folk(head,body,legs,arm1,arm2,club,shout=False,lean=0):
    s=Beast();x,y=head
    for i,(a,b,c) in enumerate(legs):s.tube([a,b,c],[1.7,1.5,1.2],"skin",-5+i*6);s.b(c[0]-.9,c[1]+.7,2.5,1.4,"hide",-4+i*6)
    s.b(*body,5.0,5.4,"hide",0);s.b(body[0],body[1]+3.0,4.6,2.8,"hide",0,part=s.count)
    for d in(-3,-1,1,3):s.poly([(body[0]+d-1.1,body[1]+4.4),(body[0]+d+.2,body[1]+7.4),(body[0]+d+1.3,body[1]+4.4)],"hide",9,(d*.12,.2))
    s.tube(arm2,[1.8,1.6,1.3],"skin",-2);s.b(*arm2[-1],1.5,1.4,"skin",-1)
    s.b(x+1.0,y,7.2,6.4,"hair",8);s.b(x+3.6,y+5,4.2,5.4,"hair",6,-10);s.b(x-4.2,y+3.4,2.2,4.2,"hair",8,10)
    s.b(x-1.6,y+2.2,4.4,4.3,"skin",14);s.b(x-1.0,y-1.8,5.6,2.6,"hair",19,-6);s.b(x-.6,y+7.0,4.6,4.2,"hair",17);s.b(x-1.8,y+5.4,3.6,1.5,"hair",19)
    s.b(x-3.2,y+2.8,1.5,1.3,"skin",24);s.eye(x-3.4,y+1.0,.95,30,(-1,.2));s.eye(x-.4,y+1.0,.95,30,(-1,.2));s.dab(x-3.6,y-.3,1.3,.4,"4a160a",18);s.dab(x-.2,y-.3,1.3,.4,"4a160a",-18)
    if shout:s.dab(x-1.8,y+5.9,1.8,1.2,"3a0a10");s.dab(x-1.8,y+5.2,1.4,.35,"ffffff")
    else:s.dab(x-2.0,y+5.6,1.3,.4,"5a1a14")
    if club:
        p,q=club;s.tube([p,((p[0]+q[0])/2,(p[1]+q[1])/2),q],[.8,1.2,2.0],"club",27);d=np.array(q)-p;d=d/np.hypot(*d);n=np.array([-d[1],d[0]])
        for t,o in((.62,1),(.78,-1),(.92,1)):
            c=np.array(p)*(1-t)+np.array(q)*t+n*o*(.8+t);s.b(*c,.8,.8,"club",31)
    s.tube(arm1,[1.9,1.7,1.4],"skin",28);s.b(*arm1[-1],1.6,1.5,"skin",31);return s.finish()
F[0xcbbf]=(lambda:folk((8,-8),(9,3.6),[((10.4,8.4),(12.4,10.8),(14.6,13)),((7.6,8.6),(5.8,11),(5.2,13))],[(6.4,2.4),(2.8,5.6),(0,6.0)],[(12.6,1.6),(14.6,4.6),(15.0,8.2)],((0,6.4),(-4.8,-5.6))),())
F[0xcc0f]=(lambda:folk((8.6,-8),(9.6,3.2),[((11.4,8.2),(13.6,10.6),(16.0,13)),((7.6,8.2),(4.4,9.8),(1.8,12.2))],[(13.4,1.4),(12.4,5.2),(9.2,7.0)],[(6.6,2.2),(7,5.6),(9.6,7.6)],((9.6,6.8),(-1.6,5.2))),())
F[0xcc5f]=(lambda:folk((9,-8),(10,3.6),[((11,8.4),(12.2,10.8),(12.8,13)),((8.6,8.6),(8.4,11),(6.6,13))],[(7,2.4),(3.2,6.0),(-.2,5.4)],[(13.6,1.4),(17,3.8),(16.6,7.6)],((-1.0,5.8),(-2.8,-7.2))),())
F[0xccb7]=(lambda:folk((7,-8),(8,3.2),[((9.8,8.2),(12.4,10.6),(14.4,13)),((6.4,8.2),(5.4,10.8),(4.0,13))],[(5.8,1.8),(7.0,5.4),(4.0,7.2)],[(11.6,.6),(15,-2.4),(16.4,-6.4)],((15.8,-5.6),(22.6,-14.0)),True),())
F[0xcd07]=(lambda:folk((8,-8),(9,3.4),[((10.6,8.2),(12.2,10.8),(14.2,13)),((7.2,8.2),(5.8,10.8),(4.2,13))],[(6.4,2.4),(2.8,5.0),(-.8,5.6)],[(12,1.4),(16,2.0),(19.4,3.6)],((-.8,6.2),(-6.0,-5.4))),())
# ---- the skeleton
def bones(s,p,z=0,r=.72,ends=True,m="bone"):
    for i in range(len(p)-1):
        s.l(p[i],p[i+1],r,r*.85,m,z)
        if ends:s.b(*p[i],r*1.45,r*1.35,m,z+.5);s.b(*p[i+1],r*1.4,r*1.3,m,z+.5)
def skull(s,x,y,z=12,a=0,f=1,open_=0):
    c,q=np.cos(np.radians(a)),np.sin(np.radians(a));T=lambda u,v:(x+(u*c-v*q)*f,y+u*q+v*c)
    s.b(*T(.6,-.7),4.3,3.9,"bone",z,a*f);s.b(*T(-1.9,1.8),2.6,2.2,"bone",z,part=s.count);t=T(-1.6,3.9+open_);s.b(*t,2.4,1.1,"bone",z-2,a*f)
    s.dab(*T(-2.8,.6),1.15,1.35,"1c1210");s.dab(*T(.5,.7),1.35,1.45,"1c1210");s.dab(*T(-2.7,.7),.38,.42,"ff6a2a");s.dab(*T(.7,.8),.42,.45,"ff6a2a");s.dab(*T(-1.2,2.2),.45,.55,"1c1210")
    for i in range(4):s.dab(*T(-3.4+i*1.1,3.3),.16,.75,"3a2c22")
def ribs(s,p,q,z=4,r=2.6,n=4):
    p,q=np.array(p),np.array(q);bones(s,[p,q],z-2,.7,False);d=(q-p)/np.hypot(*(q-p));e=np.array([-d[1],d[0]])
    for i in range(n):
        c=p+(q-p)*(i+.35)/n;w=r*(1-.12*abs(i-1));s.tube([c-e*w-d*.2,c+d*.7,c+e*w-d*.2],[.42,.6,.42],"bone",z+.1*i,n=5)
    s.b(*(q+d*.5),r*.9,1.2,"bone",z-1)
def skel(sk,neck,hip,l1,l2,a1,a2,**k):
    s=Beast();bones(s,a2,-6,.62);bones(s,l2,-5);s.b(l2[-1][0]-.9,l2[-1][1]+.3,1.7,.8,"bone",-4);bones(s,[(sk[0]+1,sk[1]+3),neck],2,.6,False);ribs(s,neck,hip);bones(s,l1,6);s.b(l1[-1][0]-.9,l1[-1][1]+.3,1.7,.8,"bone",7);bones(s,a1,8,.62);s.b(*a1[-1],1.0,.9,"bone",9);skull(s,*sk,**k);return s.finish()
F[0xce47]=(lambda:skel((8,-3.4),(8.6,1.8),(8.6,7),[(8,8),(7,10.6),(6.8,13.8)],[(9.2,8),(9.8,10.8),(10,14)],[(7.6,2.4),(6,4.6),(7,6.8)],[(9.6,2.4),(11,4.6),(10,6.8)]),())
F[0xce67]=(lambda:skel((8.6,-3.4),(9,1.8),(9.4,6.8),[(9.8,7.6),(11.4,10.6),(13.4,13.8)],[(8.8,7.8),(6.2,9.8),(4.6,13)],[(8.2,2.4),(6.6,5.2),(3.4,6.6)],[(10,2.4),(12.6,3.8),(12,6.4)]),())
F[0xce97]=(lambda:skel((8,-3.4),(9.2,1.8),(9.6,6.6),[(9.6,7.4),(8.2,10.4),(6.8,13.6)],[(10.2,7.4),(11.8,10),(12.4,13.4)],[(10.6,2.2),(13.2,3.4),(12.6,5.8)],[(8,2.6),(5.4,5.2),(2.4,4.4)]),())
F[0xcec7]=(lambda:skel((8.2,-2.6),(11.2,2),(10.4,6.6),[(9.8,7.6),(9.8,9.8),(7.4,12)],[(9.4,7.6),(7,7.6),(5.6,8.8)],[(11,2.6),(13.6,3.8),(10,5.4)],[(10.2,3),(7.4,5.2),(5.6,3.4)],a=22),())
@beast(0xcdf7)
def sk0():s=Beast();bones(s,[(9,14.4),(11.2,12),(12.6,10.8),(14,13.8)],0);bones(s,[(8.6,13.6),(12.4,14.4)],-3);skull(s,4.8,12.0,a=10);im=s.finish();im[OY+32:]=0;return im
@beast(0xce07)
def sk1():s=Beast();ribs(s,(8,9.6),(11,12.2),4,2.2,3);bones(s,[(11.6,13),(13.4,13.8),(12,15)],2);bones(s,[(8,10),(6.6,12.6),(4.6,14.4)],8,.62);bones(s,[(9,11),(9.6,13),(8.4,14.8)],-3,.62);skull(s,5,5.4,a=8);return s.finish()
@beast(0xce27)
def sk2():s=Beast();bones(s,[(8,9),(11,8.6),(14,10)],-3,.62);ribs(s,(7.6,8.6),(8.4,12.2),4,2.3,3);bones(s,[(8.4,13),(11.6,11.8),(11.2,14.6)],6);bones(s,[(8,13),(6.6,12.4),(4.6,14.6)],2);skull(s,5,3.6,a=6);return s.finish()
@beast(0xceef)
def sk3():s=Beast();bones(s,[(9,14),(5,13.2),(2.4,14.6),(-1,14.4)],-2);bones(s,[(9,13.4),(4,14.8),(1,12.4)],-4);ribs(s,(13.6,11.8),(9,13.8),4,2.0,4);bones(s,[(13,12),(12,14.6),(8,15)],7,.62);skull(s,16,10,a=-14,f=-1);return s.finish()
# ---- the lizard and its egg
def liz(head,body,tail,feet,egg=None,arm=None,low=0):
    s=Beast();x,y=head
    if tail:s.tube(tail,[2.6,1.7,1.0,.35],"liz",-4)
    if egg is None:
        for i,(a,b,c) in enumerate(feet):s.tube([a,b,c],[2.6,1.5,1.1],"liz",-6+i*9);s.tube([(c[0]+.6,c[1]+.4),(c[0]-1.8,c[1]+.8)],[1.0,.7],"liz",-5+i*9);s.spikes([(c[0]-2.2,c[1]+1.3)],"claw",10+i*9,.5,(-1,.1))
    if body:
        bx,by,rx,ry,a=body;s.b(bx,by,rx,ry,"liz",0,a);s.b(bx-rx*.42,by+.3,rx*.52,ry*.80,"belly",3.2,a*1.15);s.tube([(x+.6,y+2),(x+1.0,(y+by-ry)/2+1.6),(bx-.8,by-ry*.45)],[2.0,2.1,3.0],"liz",1);s.tube([(x-.6,y+3.4),(x-.3,(y+by-ry)/2+2.4),(bx-2.4,by-ry*.2)],[1.0,1.1,1.6],"belly",4.6)
        n=5;px=np.linspace(x+2.8,bx+rx*.72,n);py=np.linspace(y+3,by-ry*.55,n)
        for i in range(n):s.poly([(px[i]-.7,py[i]+.7),(px[i]+1.3,py[i]-1.0),(px[i]+.9,py[i]+1.4)],"belly",-1,(.1,-.3))
    if arm:s.tube(arm,[1.3,1.0,.8],"liz",11);h=arm[-1];[s.l(h,(h[0]-1.0,h[1]+d),.42,.3,"claw",12) for d in(-.6,.4,1.2)]
    if egg:
        ex,ey,rx,ry=egg;s.b(ex,ey,rx,ry,"egg",8,cut=None if head is None else (lambda u,v:v>-.42+.16*np.sign(np.sin(u*13))*(.4+.6*abs(np.sin(u*6.5)))))
        for u,v,r in((-.55,.1,.9),(-.1,.45,1.2),(.45,.15,1.0),(.2,-.15,.7),(-.35,.7,.8),(.65,.55,.7)):s.dab(ex+u*rx,ey+v*ry,r,r*.8,"5f8a3a")
    # head: crest, snout
    s.b(x,y,2.7,2.6,"liz",14);s.poly([(x-.6,y-1.8),(x+2.4,y-3.6),(x+4.0,y-3.2),(x+2.2,y+.2)],"liz",13,(.1,-.4));s.tube([(x-.8,y+.6),(x-3.4,y+1.9+low),(x-4.6,y+2.0+low)],[1.9,1.7,1.4],"belly",15);s.dab(x-5.2,y+1.3+low,.35,.35,"4a4a20");s.dab(x-3.4,y+3.0+low,1.9,.32,"5a5a24");s.eye(x-.9,y-.6,1.0,40,(-1,.1));return s.finish()
@beast(0xcf0f)
def egg():
    s=Beast();s.b(8.8,11,6.6,5.0,"egg",0,-4)
    for u,v,r in((-3.6,.6,1.1),(-1,2.6,1.3),(2.6,.4,1.2),(1,-2.2,.9),(4.4,2.4,.8),(-2.2,-2.2,.8)):s.dab(8.8+u,11+v,r,r*.8,"5f8a3a",20)
    s.dab(8.2,7.6,.25,1.0,"2c4420",24);s.dab(9.0,8.8,.25,.9,"2c4420",-30);return s.finish()
F[0xcf27]=(lambda:liz((8.2,3.2),(8.6,10,3.6,4,0),None,[],(8.8,11,6.4,5.0)),())
F[0xcf47]=(lambda:liz((7.4,-1.4),(9.6,8,3.8,5.4,-14),None,[],(9.6,10.4,6.2,5.4),[(6.8,5.4),(5.0,6.4),(3.6,7.8)]),())
F[0xcf6f]=(lambda:liz((6.6,-2.6),(9.8,7.4,4.4,6,-20),None,[],(10.4,10.4,6.0,5.4),[(6.4,3.6),(4.0,4.4),(2.4,6.2)]),())
F[0xcf9f]=(lambda:liz((6.0,-3.6),(9.8,5.8,4.0,6.6,-24),[(12,8.6),(14.6,11),(16.8,12.6),(18.4,13.4)],[((9.6,9.6),(7.8,11.4),(6.4,13)),((11.4,9.4),(11.2,12.4),(11.0,14.4))],None,[(5.8,2.8),(3.4,3.4),(2.2,5.4)]),())
F[0xcfd7]=(lambda:liz((6.0,-3.6),(10.4,5.8,4.0,6.8,-32),[(13.4,9.4),(17,11.6),(20,12),(22.6,13.2)],[((9.8,9.6),(6.8,10.6),(4.0,12.4)),((12.4,10),(13.4,12.6),(13.6,14.4))],None,[(5.8,2.8),(3.4,3.4),(2.2,5.4)]),())
F[0xd00f]=(lambda:liz((6.0,-2.6),(10.2,6.8,4.0,6.4,-28),[(13.4,10),(17,12),(20,12.2),(22.4,13.8)],[((12.4,10.4),(15,12.6),(17,14.4)),((9.6,10.6),(7.6,12.6),(8.6,14.4))],None,[(5.8,3.8),(3.4,4.4),(2.2,6.4)]),())
F[0xd047]=(lambda:liz((8.2,-2.0),(12.4,6.8,4.2,6.4,-36),[(15.4,10),(19,11.4),(22,11.8),(24.6,13.4)],[((11.2,10.4),(9.4,12),(9.6,13.4)),((13.6,10.4),(13.8,12.8),(14.2,14.4))],None,[(7.4,3.8),(5.0,4.6),(4.4,6.6)],1.4),())
# ---- the great dinosaur
def dino(k,c="dviolet",b="dbelly"):
    s=Beast();o=k==3;hy=[0,0,0,1.6][k];hx=[0,0,0,-3.2][k]
    s.tube([(16,20),(21,25.4),(27,26.6),(31.2,24.8),(29.6,21.2),(27.0,19.4),(28.4,16.8)],[6,4.4,2.9,2.3,1.6,1.1,.5],c,-8,n=9)
    L=[[((13,20),(13.6,24.6),(10.4,28.4)),((10,20),(7.4,23.6),(5.2,27.4))],[((15,20),(17.4,24.4),(16.6,28.6)),((11,18),(6.4,21.6),(2.4,26.0))],[((15,21),(18,24.6),(14.4,28.4)),((10.6,20),(6.4,22.6),(4.2,26.6))],[((13.4,20),(14.2,24.6),(11.2,28.4)),((10,20.4),(7.6,23.8),(5.0,27.0))]][k]
    for i,(p,q,t) in enumerate((L[1],L[0])):
        z=-10+i*17;s.tube([p,q,t],[5.0,3.0,1.9],c,z)
        s.tube([(t[0]+1,t[1]+.6),(t[0]-3.4,t[1]+1.4)],[1.6,1.1],c,z+1)
        for d in(0,1.7,3.2):s.poly([(t[0]-3.6+d,t[1]+.4),(t[0]-5.6+d*.8,t[1]+2.6),(t[0]-2.4+d,t[1]+2.2)],"claw",z+8,(-.3,-.3))
    s.tube([(-1+hx*.2,5+hy),(6,6.4+hy),(12,11.4),(15,18),(14.4,22)],[4.0,4.8,6.6,7.4,6.2],c,0,n=9)
    s.tube([(4.4,9.6+hy),(7.6,13.6),(8.8,18.4),(9.6,23)],[1.8,2.6,3.0,2.4],b,8,n=9)
    for t in range(6):s.dab(5.6+t*.8,11+hy*.5+t*2.1,2.4,.22,"6a5478" if c=="dviolet" else "7a8a48",8)
    # stripes over the back
    for (px,py,a) in((6,2.6,-60),(10.4,5.4,-50),(14.6,9.2,-38),(18.0,13.8,-24),(19.6,18.8,-8)):
        X,Y=(px+hx*(.2 if px>8 else .5))*2+OX,(py+hy*(.6 if px<12 else .1))*2+OY;q=np.radians(a);u=(s.x-X)*np.cos(q)+(s.y-Y)*np.sin(q);v=-(s.x-X)*np.sin(q)+(s.y-Y)*np.cos(q);m=((u/9)**2+(v/2.0)**2<1)&(s.m==s.mats.index(c));s.add[m]-=.20
    for i,(px,py) in enumerate(((3,1.0),(6.6,2.0),(10,3.8),(13.4,6.4),(16.4,9.4),(19,13),(20.8,17),(22,21))):s.poly([(px+hx*max(0,1-px/12)-1.0,py+hy*max(0,1-px/14)+1.0),(px+hx*max(0,1-px/12)+1.6,py+hy*max(0,1-px/14)-1.5),(px+hx*max(0,1-px/12)+1.7,py+hy*max(0,1-px/14)+1.8)],b,-2,(.2,-.4))
    # little arms
    for z,dx in((-3,1.6),(10,0)):s.tube([(5.4+dx+hx*.3,9.6+hy),(2.8+dx+hx*.3,11.4+hy),(1.4+dx+hx*.3,13.6+hy)],[1.7,1.2,.9],c,z);[s.l((1.4+dx+hx*.3,13.6+hy),(.6+dx+d+hx*.3,15.4+hy),.45,.25,"claw",z+1) for d in(-.8,.6)]
    # head
    x,y=(-1,4.0) if not o else (-5.4,5.6)
    if o:
        s.tube([(x+2,y+3.4),(x-1.6,y+6.4),(x-4.0,y+8.8)],[2.2,1.7,1.2],c,8);s.poly([(x+1,y+1.6),(x-7.6,y+1.4),(x-5,y+7.4),(x-2.2,y+5.8)],"red",7,(0,.2))
        s.tube([(x+1,y-.4),(x-4,y-1.0),(x-7.4,y-1.0)],[3.6,2.6,1.9],c,12)
        for i in range(5):s.poly([(x-8.4+i*1.5,y+.7),(x-7.8+i*1.5,y+2.6),(x-7.2+i*1.5,y+.7)],"white",26,(-.2,-.2))
        for i in range(3):s.poly([(x-4.6+i*1.3,y+8.0-i*1.3),(x-4.4+i*1.3,y+5.9-i*1.3),(x-3.4+i*1.3,y+7.2-i*1.3)],"white",26,(-.2,-.2))
        s.eye(x-.6,y-1.6,1.1,40,(-1,.3),"ffe24a");s.dab(x-8.4,y-1.6,.45,.45,"2a0c30")
    else:
        s.tube([(x+1.4,y+3.0),(x-3.0,y+4.0),(x-6.0,y+4.0)],[1.9,1.6,1.1],c,9)
        s.tube([(x+1.6,y-.2),(x-3.6,y+.6),(x-7.2,y+1.2)],[4.0,3.0,2.3],c,12)
        for i in range(6):s.poly([(x-8.6+i*1.5,y+3.0-i*.03),(x-8.0+i*1.5,y+4.7),(x-7.4+i*1.5,y+3.0)],"white",26,(-.2,-.2))
        s.eye(x-1.2,y-1.0,1.1,40,(-1,.2),"ffe24a");s.dab(x-8.0,y+.2,.45,.45,"2a0c30")
    s.b(x-1.0,y-2.4 if not o else y-2.9,1.9,.8,c,30,14);return s.finish()
for i,n in enumerate((0xd189,0xd1c5,0xd201,0xd23d)):F[n]=(lambda i=i:dino(i),());F[n|0x10000]=(lambda i=i:dino(i,"dgreen","gbelly"),())
# ---- the flying gargoyle
def gar(w):
    s=Beast();L=[[(-2.6,1),(-9.4,-1.0),(-8.4,4),(-7.0,14.4),(-5.0,8.6),(-3.4,15.4),(-1.6,8)],[(-2.6,1),(-11,3.4),(-9,6),(-6.4,16.4),(-4.8,10.4),(-3.0,18),(-1.2,8)]][w]
    R=[[(3.6,1),(10.4,-2.8),(11.0,4),(14.6,12.4),(10.0,8.8),(8.6,14.6),(5.4,8)],[(3.6,1),(12,-1),(12.2,5),(16.0,13.4),(11,10),(9.4,16.4),(5.4,8)]][w]
    for Q,sx,c in((L,-1,(-2.0,1.4)),(R,1,(3.2,1.4))):
        s.poly(Q,"web",-6,(sx*-.25,.10))
        for q in(Q[1],Q[3],Q[5]):s.tube([c,((c[0]+Q[1][0])/2+q[0]*.0,(c[1]+Q[1][1])/2),q] if q is Q[1] else [Q[1],((Q[1][0]+q[0])/2+sx*.6,(Q[1][1]+q[1])/2),q],[1.0,.8,.35],"gar",-4)
        s.poly([(Q[1][0]-.7,Q[1][1]+.4),(Q[1][0]+sx*.6,Q[1][1]-2.2),(Q[1][0]+.7,Q[1][1]+.4)],"claw",0,(-.2,-.3))
    for a,z in(([(2.4,11),(4.6,13.6),(3.4,16),(5.0,18.2)],-2),([(-.6,11),(-1.6,13.8),(.4,16),(-.2,18.4)],3)):
        s.tube(a,[2.0,1.6,1.1,.8],"gar",z);t=a[-1];[s.l(t,(t[0]+d,t[1]+1.6),.45,.25,"claw",z+1) for d in(-1.2,0,1.2)]
    s.b(.8,5.4,3.6,4.8,"gar",0);s.b(.8,9.6,2.9,3.0,"gar",0,part=s.count)
    for y,wd in((3.4,1.6),(5.6,1.5),(7.6,1.3),(9.4,1.0)):s.dab(.8,y,wd,.25,"2c1440")
    for sx,z in((-1,6),(1,6)):s.tube([(.8+sx*3.0,2.6),(.8+sx*4.8,6),(.8+sx*3.0,8.6)],[1.5,1.2,.9],"gar",z);t=(.8+sx*3.0,8.6);[s.l(t,(t[0]+d,t[1]+1.7),.4,.22,"claw",z+1) for d in(-.8,.2,1.0)]
    s.b(.6,-1.4,3.0,3.0,"gar",12);s.b(.6,.6,2.0,1.9,"gar",12,part=s.count);s.tube([(.4,-3.4),(.9,-5.6),(1.2,-7.8)],[1.9,1.2,.35],"gar",11)
    for sx in(-1,1):s.poly([(.6+sx*2.0,-2.4),(.6+sx*4.8,-4.6),(.6+sx*2.8,-.6)],"gar",10,(sx*.3,-.2))
    s.dab(-.7,-1.5,.95,.6,"ffdc3a",20);s.dab(2.0,-1.5,.95,.6,"ffdc3a",-20);s.dab(-.8,-1.5,.35,.5,"3a0a10");s.dab(1.9,-1.5,.35,.5,"3a0a10");s.dab(.6,1.0,1.4,.45,"1c0820");s.dab(-.2,1.3,.25,.5,"ffffff");s.dab(1.4,1.3,.25,.5,"ffffff");return s.finish()
F[0xd37c]=(gar,(0,));F[0xd3cc]=(gar,(1,))
# ---- the dragon
def dhead(s,x,y,f=1,z=16,fire=0,open_=0.):
    s.b(x,y,3.1,2.8,"drag",z);s.tube([(x-1*f,y+.8),(x-4.4*f,y+2.2),(x-7.4*f,y+2.4)],[2.1,1.5,1.2],"drag",z+1);s.tube([(x-1*f,y+2.4+open_*.5),(x-4*f,y+3.6+open_),(x-6.2*f,y+3.8+open_*1.4)],[1.3,.9,.6],"drag",z-1)
    s.poly([(x-.4*f,y-2),(x+.4*f,y-5.6),(x+1.4*f,y-2)],"claw",z-2,(-.2,-.4));s.poly([(x+1.2*f,y-1.6),(x+4.2*f,y-4.0),(x+2.8*f,y+.2)],"claw",z-2,(-.2,-.4));s.poly([(x-6.2*f,y+1.4),(x-6.8*f,y-.6),(x-7.4*f,y+1.6)],"claw",z,(0,-.4))
    s.eye(x-1.2*f,y-.4,1.0,60,(-f,.1),"ffe24a");s.dab(x-7.4*f,y+1.8,.35,.35,"062a10")
    for i in range(3):s.poly([(x-(3.6+i*1.4)*f,y+3.2),(x-(4.0+i*1.4)*f,y+4.6),(x-(4.6+i*1.4)*f,y+3.3)],"white",40,(-.2,-.2))
def dwing(s,p,tips,z,sx=1):
    p=np.array(p,float);T=[np.array(t,float) for t in tips];Q=[p]
    for i,t in enumerate(T):
        Q.append(t)
        if i<len(T)-1:Q.append((t+T[i+1])/2*.72+p*.28)
    s.poly(Q,"wing",z,(sx*.15,-.25));[s.tube([p,(p*.45+t*.55)+np.array([0,-.8]),t],[.9,.7,.3],"drag",z+3) for t in T]
def drag(k):
    s=Beast();s.tube([(8,4),(12.4,8.4),(15.6,9.8),(17.6,7.4)],[3.2,1.7,1.1,.5],"drag",-6);s.poly([(16.6,8.2),(17.4,4.6),(19.4,7.6)],"claw",-3,(0,-.3))
    if k==0:dwing(s,(1.4,-3),[(4.0,-8.4),(11.4,-8.8),(17.2,-2.4),(10.6,1.0)],-12)
    s.tube([(7.4,4),(9.4,6.8),(7.4,9.2)],[3.4,2.2,1.3],"drag",6);s.tube([(8,9.6),(5.4,10)],[1.2,.9],"drag",7);[s.poly([(4.8+d,9.4),(3.6+d,10.8),(5.6+d,10.6)],"claw",12,(-.2,-.3)) for d in(0,1.4)]
    s.tube([(-4.4,-8),(-3.4,-3.6),(1.4,.6),(7.4,3.6)],[2.7,3.6,3.8,3.8],"drag",0);s.tube([(-6.2,-6.4),(-6.0,-3),(-2.4,1.6),(3.4,5.2)],[1.1,1.9,1.9,1.4],"gbelly",5.4)
    for t in range(7):s.dab(-6.2+t*1.35,-3.6+t*1.25+(.8 if t>3 else 0),1.5,.2,"7a9a40",35)
    for x,y in((-2.0,-7),(0,-4.4),(2.6,-2.2),(5.6,-.6),(8.6,.6)):s.poly([(x-.8,y+.8),(x+1.2,y-1.5),(x+1.4,y+1.5)],"claw",-1,(.1,-.3))
    if k==1:
        dwing(s,(1.6,-3.2),[(5.2,-8.0),(11.0,-3.4),(9.4,2.4)],9);s.tube([(-3.6,2.4),(-4.8,5.6),(-3.6,9)],[2.4,1.7,1.2],"drag",8);[s.poly([(-5.0+d,8.8),(-6.2+d,10.8),(-4.2+d,10.2)],"claw",13,(-.2,-.3)) for d in(0,1.5)]
    s.tube([(-4.4,-2.4),(-7.2,-.8),(-9.4,-2.0)],[1.6,1.1,.8],"drag",9);[s.l((-9.4,-2),(-10.8,-2+d),.45,.25,"claw",10) for d in(-1.2,0,1.0)]
    dhead(s,-4.6,-10.6);return s.finish()
F[0xd489]=(drag,(0,));F[0xd4d9]=(drag,(1,))
def dfly(k):
    s=Beast();r=np.random.default_rng(5+k);x,y=((9,-3.4),(6.6,-3.2))[k]
    s.tube([(-6,6),(-8.8,10),(-10,13.4),(-13,14)],[3.0,1.7,1.0,.4],"drag",-5);s.poly([(-12.2,13.6),(-14.8,11.8),(-14.2,15)],"claw",-3,(0,-.3))
    if k==0:dwing(s,(-3.4,-2.6),[(-5.4,-8.2),(-12.4,-7.2),(-18.6,-1.8),(-10.4,-.6)],-8,-1)
    s.tube([(x-1,y),(1,-1.4),(-4.6,1.6),(-6,6)],[2.7,3.6,4.4,3.8],"drag",0);s.tube([(3.6,1.6),(-1.4,4.4),(-4,8.6)],[1.4,2.0,1.4],"gbelly",6)
    for X,Y in((3,-4.2),(-.6,-4.6),(-4.4,-3.2),(-7.6,-.6),(-9,3.2)):s.poly([(X-.8,Y+.9),(X-1.2,Y-1.5),(X+1.0,Y+.7)],"claw",-1,(-.1,-.3))
    s.tube([(-4,7.6),(-1.0,10.6),(1.4,10.4)],[2.6,1.7,1.1],"drag",8);[s.l((1.4,10.4),(3.0,10.4+d),.45,.25,"claw",9) for d in(-1.2,0,1.2)]
    s.tube([(.6,1.6),(3,4.2),(2.2,6.8)],[1.6,1.2,.8],"drag",9);[s.l((2.2,6.8),(3.4,6.8+d),.45,.25,"claw",10) for d in(-.4,.8,1.8)]
    if k==1:dwing(s,(-2.6,-2.4),[(-8.6,2.0),(-7.4,8.6),(-1.6,8.0),(3.0,4.2)],11,-1)
    dhead(s,x,y,-1,open_=1.6)
    # breath of fire
    fx,fy=x+8.2,y+3.4
    for i in range(46):
        t=r.random()**.8;a=.30+(r.random()-.5)*.75;d=t*11;q=(1-t)*1.5+.45;s.b(fx+np.cos(a)*d,fy+np.sin(a)*d*1.15,q*r.uniform(.7,1.2),q*r.uniform(.7,1.2),"fire",70+(1-t)*10)
    im=s.finish();return im
F[0xd555]=(dfly,(0,));F[0xd5a9]=(dfly,(1,))
# ---- small ones: the shaggy critter, the giant wasp
def critter(k):
    s=Beast();f=k<2
    if f:
        up=k*1.2;s.b(8.6,6.4,6.0,6.0,"critter",0);s.b(11.2,9.0,3.6,4.0,"critter",0,part=s.count)
        for a in range(-150,60,22):
            q=np.radians(a);c,e=np.cos(q),np.sin(q);s.poly([(8.8+c*4.6-e*1.2,6.4+e*4.8+c*1.2),(8.8+c*7.9,6.6+e*7.2),(8.8+c*4.6+e*1.2,6.4+e*4.8-c*1.2)],"critter",-1,(c*.5,e*.5))
        s.b(5.8,7.0,4.4,4.0,"cskin",7);s.b(7.2,2.9,4.6,1.7,"critter",12,-10);s.b(12.4,8.8,2.0,2.6,"cskin",9,-10)
        s.b(3.4,6.4,1.5,2.4,"white",13);s.b(7.0,6.4,2.2,2.6,"white",12);s.dab(3.0,6.8,.75,1.3,"180c10");s.dab(6.2,6.8,1.0,1.5,"180c10");s.dab(2.8,6.2,.3,.4,"ffffff");s.dab(5.9,6.1,.4,.5,"ffffff");s.dab(4.4,10.0,1.5,.4,"4a4a08")
        for x,y in(((12.0,14.0),(4.2,13.6-up)) if k==0 else ((4.4,14.0),(12.0,13.8))):s.b(x-.6,y-.2,3.8,1.9,"cskin",10);[s.b(x-3.4+d*1.5,y+.7,1.0,.9,"cskin",13) for d in range(3)]
    else:
        s.b(8,6.6,6.4,6.0,"critter",0)
        for a in range(-190,20,21):
            q=np.radians(a);c,e=np.cos(q),np.sin(q);s.poly([(8+c*4.8-e*1.2,6.6+e*4.8+c*1.2),(8+c*8.0,6.8+e*7.4),(8+c*4.8+e*1.2,6.6+e*4.8-c*1.2)],"critter",-1,(c*.5,e*.5))
        s.b(8,7.2,5.0,4.0,"cskin",7);s.b(8,2.9,5.2,1.8,"critter",12);s.b(5.4,6.2,2.2,2.6,"white",12);s.b(10.4,6.2,2.2,2.6,"white",12);s.dab(5.8,6.6,1.0,1.5,"180c10");s.dab(10.0,6.6,1.0,1.5,"180c10");s.dab(5.5,5.9,.4,.5,"ffffff");s.dab(9.7,5.9,.4,.5,"ffffff");s.dab(8,10.0,1.6,.4,"4a4a08")
        s.b(1.8,10.6,1.9,2.3,"cskin",9);s.b(14.2,10.6,1.9,2.3,"cskin",9);s.b(4.6,14,3.4,1.9,"cskin",10);s.b(11.4,14,3.4,1.9,"cskin",10);[s.b(2.4+d*1.5,14.6,1.0,.9,"cskin",13) for d in range(3)];[s.b(10.6+d*1.5,14.6,1.0,.9,"cskin",13) for d in range(3)]
    return s.finish()
F[0xc7e4]=(critter,(0,));F[0xc804]=(critter,(1,));F[0xc824]=(critter,(2,))
def wasp(k,c="wasp"):
    s=Beast()
    W=[[((8,8),(1.6,3.0),2.0),((8.6,8),(14.6,3.0),2.0)],[((7.6,8),(3.8,.8),1.9),((8.8,8),(13.4,1.0),2.1)],[((7.8,6),(3.0,1.6),1.8),((8.4,6),(14.2,6.4),1.6)]][k]
    for p,q,r in W:
        a=np.degrees(np.arctan2(q[1]-p[1],q[0]-p[0]));l=np.hypot(q[0]-p[0],q[1]-p[1]);s.b((p[0]+q[0])/2,(p[1]+q[1])/2,l*.56,r,"wingw",4,a);s.l(p,(q[0]*.8+p[0]*.2,q[1]*.8+p[1]*.2),.3,.2,"wasp" if c=="wasp" else c,18)
    if k<2:
        s.tube([(9,9.6),(12,9.4),(14.6,10.8),(15.6,13.0)],[2.2,2.7,2.0,.4],c,0)
        for x,y in((11.6,9.4),(13.4,10.2),(14.8,11.4)):s.dab(x,y,.38,2.1,"3a0c14",-14)
        s.b(8,9.6,2.5,2.3,c,6);s.b(4.0,10.2,2.9,2.7,c,10);s.eye(3.0,9.8,1.35,40,(-1,.2));s.eye(5.2,9.6,1.1,40,(-1,.2))
        s.line((3.0,8.0),(1.0,5.8),c,12,.32);s.line((4.4,7.8),(3.6,5.4),c,12,.32);s.poly([(2.2,12),(.6,15.4),(3.0,12.6)],"claw",12,(-.2,0))
        for x in(6.8,8.4,10.0):s.tube([(x,11.4),(x-.8,13.0),(x+.2,14.6)],[.42,.36,.28],c,12,n=4)
    else:
        s.tube([(8,7),(9.8,9.6),(9.8,12),(8.6,14.4)],[2.2,2.6,2.1,.4],c,0)
        for y in(9.4,11.0,12.6):s.dab(9.8,y,2.2,.38,"3a0c14",8)
        s.b(7,6.6,2.5,2.3,c,6);s.b(3.8,6.2,2.8,2.6,c,10);s.eye(2.8,5.8,1.3,40,(-1,.2));s.eye(5.0,5.6,1.1,40,(-1,.2));s.line((2.8,4.0),(1.2,2.0),c,12,.32)
        for x in(4.8,6.0,7.4):s.tube([(x,8.4),(x-3.0+x*.1,9.4),(x-3.6,12.6)],[.42,.36,.28],c,12,n=4)
    return s.finish()
for i,n in enumerate((0xc844,0xc864,0xc884)):F[n]=(wasp,(i,));F[n|0x10000]=(wasp,(i,"wasp2"))
def draw(n):f,a=F[n];return f(*a)
if __name__=="__main__":
    os.chdir(D+"/..");from grid2 import G,mirror;K={}
    for k in G:
        if k[0] in(2,4):K.setdefault(k[1],k)
    L=[n for n in F if not sys.argv[1:] or "%x"%(n&0xffff) in sys.argv[1:]];z=4 if len(L)<20 else 3;cw,ch=100*z,72*z;cols=max(1,1900//(cw*2+6));S=Image.new("RGB",(cols*(2*cw+6),-(-len(L)//cols)*(ch+4)),(20,20,30));d=ImageDraw.Draw(S)
    for i,n in enumerate(L):
        im,o=G[K[n&0xffff]][:2];h,w=im.shape[:2];cx,cy=(o[0]+w/2)*2+OX,(o[1]+h/2)*2+OY;x0,y0=int(cx-50),int(cy-36);a=np.zeros((H,W,3),"u1");a[:]=(52,54,78);q=im.repeat(2,0).repeat(2,1);yy,xx=o[1]*2+OY,o[0]*2+OX;a[yy:yy+q.shape[0],xx:xx+q.shape[1]]=q
        r=draw(n);b=np.zeros((H,W,3),"u1");b[:]=(52,54,78);m=r[...,3]>0;b[m]=r[...,:3][m];X,Y=i%cols*(2*cw+6),i//cols*(ch+4)
        for t,e in((a,0),(b,cw)):S.paste(Image.fromarray(np.pad(t,((40,40),(60,60),(0,0)),constant_values=60)[y0+40:y0+112,x0+60:x0+160]).resize((cw,ch),0),(X+e,Y))
        d.text((X,Y),"%x"%n,fill=(255,255,0))
    S.save("art/out/beasts.png");print(S.size)
