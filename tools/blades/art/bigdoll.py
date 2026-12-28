"""A big fighter with joints, in the way of the game's own: head, shirt, shorts and boot are cut from its frames, arms and legs follow the same rules:
three flat tones, folds as short dark strokes, one dark line round everything. He looks to the right; x to the right, y up from the ice."""
import os
from big import *
from math import sin,cos,pi,atan2,hypot
W3,H3,OX3,OY3=168,84,100,74
_a,_,_=fighter(0x1d);_c,_,_=fighter(0x10);_h=_a[0:8,17:25].copy()
K=M["line"]
def cut(o,y0,y1,x0,x1):return o[y0:y1,x0:x1].copy()
def lined(o):
    """one dark line round what has none"""
    o=np.pad(o,1);e=nd.binary_dilation((o>0)&(o!=K),S4)&(o==0);o[e]=K;return o
# the head with its neck, turning point at the neck
HEAD=cut(_a,0,7,18,25);HEAD[0:4,0]=[0,K,K,K];HEAD[4,0]=K;HEAD[4,1:3]=M["ad"];HEAD[5,0:2]=[0,K];HEAD[6,0:3]=[0,0,K];HEAD=np.pad(HEAD,1);HP=(4,8)
# the shirt without arms, turning point at the belt
T=cut(_a,7,25,9,25)
for j in range(18):
    r=T[j];l=[5,3,2,1,1,1,1,1,1,2,2,2,2,1,1,1,1,1][j];r[:l]=0
    if j>0 and r[l]!=K:r[l]=K
    for i in range(l+1,min(l+4,16)):
        if r[i] in(K,M["skin"],M["skind"]) and i<l+3:r[i]=M["b"] if j>3 else M["a"]
SHIRT=lined(T);SP=(7,19)
SHORTS=cut(_a,23,33,9,26);SHORTS[:,0]=0;SHORTS[0:2,0:3]=0
for j in range(10):
    r=SHORTS[j];q=np.nonzero(r)[0];
    for i in range(q[0]+1,q[-1]):
        if r[i] in(0,M["b"],M["bl"],M["bd"],M["w"]):r[i]=M["al"] if i<6 else M["ad"]
    r[r==M["wd"]]=M["al"]
SHORTS[8:,14:]=0;SHORTS[9:]=0;SHORTS=lined(SHORTS);SHORTS[-1]=0;SHORTS[-2][SHORTS[-2]==K]=M['ad'];PP=(7,5)
BOOT=cut(_c,40,51,7,19);BOOT[0:2]=0
BOOT=lined(BOOT) if 0 else BOOT;BP=(3,3)
GLOVE=fighter(0x1e)[0]
def twice(a):
    h,w=a.shape;b=np.pad(a,1,mode="edge");c=b[1:-1,1:-1];u,d,l,r=b[:-2,1:-1],b[2:,1:-1],b[1:-1,:-2],b[1:-1,2:];o=np.zeros((h*2,w*2),a.dtype)
    o[::2,::2]=np.where((l==u)&(l!=d)&(u!=r),u,c);o[::2,1::2]=np.where((u==r)&(u!=l)&(r!=d),r,c);o[1::2,::2]=np.where((d==l)&(d!=r)&(l!=u),l,c);o[1::2,1::2]=np.where((r==d)&(r!=u)&(d!=l),d,c);return o
_big={}
class Big:
    def __init__(s):s.o=np.zeros((H3,W3),int)
    def stamp(s,a,piv,x,y,ang,over=1,sy=1.0):
        """ang: leaning to the right, in radians"""
        k=id(a)
        if k not in _big:_big[k]=twice(twice(np.pad(a,1)))
        g=_big[k];c,n=cos(ang),sin(ang);R=30;Y,X=np.mgrid[-R:R+1,-R:R+1];u=X*c+Y*n+piv[0];v=(-X*n+Y*c)/sy+piv[1]
        i=np.floor((u+1.5)*4).astype(int);j=np.floor((v+1.5)*4).astype(int);ok=(i>=0)&(j>=0)&(i<g.shape[1])&(j<g.shape[0]);q=np.zeros(X.shape,int);q[ok]=g[j[ok],i[ok]]
        yy=Y+int(round(OY3-y));xx=X+int(round(OX3+x));m=(q>0)&(yy>=0)&(xx>=0)&(yy<H3)&(xx<W3);s.o[yy[m],xx[m]]=q[m]
    def limb(s,P,r,mats):
        """a bent limb: points, half its thickness at each; mats(t,d)->colours for main, dark, light; t runs along in dots, d from the light side (-1) to the dark one"""
        Y,X=np.mgrid[0:H3,0:W3];px,py=X-OX3,OY3-Y;best=np.full(px.shape,9e9);t=np.zeros(px.shape);dd=np.zeros(px.shape);run=0
        for (a,b),(ra,rb) in zip(zip(P,P[1:]),zip(r,r[1:])):
            ux,uy=b[0]-a[0],b[1]-a[1];L=max(1e-6,hypot(ux,uy));q=np.clip(((px-a[0])*ux+(py-a[1])*uy)/L/L,0,1);dx,dy=px-a[0]-q*ux,py-a[1]-q*uy;R=ra+(rb-ra)*q;e=np.hypot(dx,dy)-R;m=e<best
            best[m]=e[m];t[m]=(run+q*L)[m];dd[m]=((dx*.62-dy*.78)/R)[m];run+=L
        m=best<=.05;e=nd.binary_dilation(m,S4)&~m;o=s.o;o[e&(o==0)]=K;o[e&(o!=K)&(o>0)]=K
        fold=((t+dd*2.2)%6.5<1.3)&(dd>-.35);v=mats(t,dd,fold);o[m]=v[m]
    def fist(s,x,y,glove=0,r=2.35):
        A,D_,L_=("a","ad","al") if glove else ("skin","skind","skin")
        s.limb([(x-.6,y),(x+.7,y)],[r,r],lambda t,d,f:np.where((d>.42),M[D_],np.where(d<-.62,M[L_],M[A])))
        X,Y=int(round(OX3+x)),int(round(OY3-y))
        for a,b in((1,-1),(1,1)):
            if 0<=Y+b<H3 and s.o[Y+b,X+a] in(M[A],M[L_]):s.o[Y+b,X+a]=M[D_]
def tone(n,t,d,f,main=0):
    m,k,l=M[n],M[n+"d"],M[n+"l"];return np.where((d>.45)|f,k,np.where((d<-.55),l,m))
def sleeve(L):
    def g(t,d,f):
        a=tone("a",t,d,f&False);b=tone("b",t,d,f);o=np.where(t<4.2,a,b);return np.where((t>=4.2)&(t<5.4),np.where(d>.4,M["wd"],M["w"]),o)
    return g
def sock(t,d,f):
    o=tone("b",t,d,f&(t<13));a=tone("a",t,d,f&False);o=np.where((t>11.5)&(t<15.5),a,o);return np.where(((t>10.6)&(t<=11.6))|((t>=15.4)&(t<16.4)),np.where(d>.4,M["wd"],M["w"]),o)
def pads(t,d,f):return np.where((d>.4)|f,M["wd"],M["w"])
def bend(a,b,l1,l2,sg):
    dx,dy=b[0]-a[0],b[1]-a[1];l=max(.01,hypot(dx,dy))
    if l>l1+l2-.05:k=(l1+l2-.05)/l;b=(a[0]+dx*k,a[1]+dy*k);dx,dy=b[0]-a[0],b[1]-a[1];l=l1+l2-.05
    x=(l1*l1-l2*l2+l*l)/2/l;h=max(0,l1*l1-x*x)**.5;return (a[0]+dx/l*x-dy/l*h*sg,a[1]+dy/l*x+dx/l*h*sg),b
STAND=dict(hip=(0,29.5),lean=.04,head=0,hd=(0,0),n=(9,-3),f=(10,1),ne=-1,fe=-1,nf=(-4,0,0),ff=(5,0,0),lay=0,at=(0,0),gloves=0,helmet=1,shirt=0,mitt=None,swing=0)
def figure(**q):
    p={**STAND,**q};b=Big();L=p["lay"];cl,sl=cos(L),sin(L);ax,ay=p["at"]
    w=lambda v:((v[0])*cl+(v[1]-5)*sl+ax,-(v[0])*sl+(v[1]-5)*cl+5+ay)
    hip=p["hip"];le=p["lean"];c,n=cos(le),sin(le);up=lambda x,y:(hip[0]+x*c+y*n,hip[1]-x*n+y*c)
    sn,sf=up(-3.6-p["swing"],15.6),up(3.4+p["swing"],16.2);neck=up(1.3,18.6)
    def leg(foot,side):
        h=(hip[0]+side*1.7,hip[1]-2.5);x,y,a=foot;ank=(x-1.6*cos(a)+5.4*sin(a),y+1.6*sin(a)*0+6.6*cos(a));kn,ank=bend(h,ank,11,11,1);H,Kn,A=w(h),w(kn),w(ank);b.limb([H,Kn,A],[4.1,3.3,2.3],sock);b.stamp(BOOT,BP,A[0],A[1]+.4,a+L)
        # shorts over the thigh
        m=(H[0]+(Kn[0]-H[0])*.42,H[1]+(Kn[1]-H[1])*.42);b.limb([H,m],[4.4,4.3],lambda t,d,f:tone("a",t,d,f))
    def arm(sh_,hand,sg,mitt=0):
        S_=w(sh_);h=w((sh_[0]+hand[0],sh_[1]+hand[1]));e,h=bend(S_,h,7.6,8.2,sg*1);b.limb([S_,e,(e[0]+(h[0]-e[0])*.74,e[1]+(h[1]-e[1])*.74)],[3.1,2.6,2.3],pads if p["shirt"]>.6 else sleeve(0));b.fist(h[0],h[1],p["gloves"])
    if p["shirt"]<=.6 or 1:arm(sf,p["f"],p["fe"])
    leg(p["ff"],1);leg(p["nf"],-1)
    H=w((hip[0],hip[1]-1));b.stamp(SHORTS,PP,H[0],H[1],le*.45+L)
    B=w(up(0,1.5));s=p["shirt"]
    if s<=0:b.stamp(SHIRT,SP,B[0],B[1],le+L);N=w((neck[0]+p["hd"][0],neck[1]+p["hd"][1]));b.stamp(HEAD if p["helmet"] else BARE,HP,N[0],N[1],le*.55+p["head"]+L)
    else:
        # the shirt goes up: pads show, then the head is in it
        a,z=w(up(0,1)),w(up(.6,13));b.limb([a,z],[6.2,7.4],pads);N=w((neck[0]+p["hd"][0],neck[1]+p["hd"][1]))
        if s<.75:b.stamp(HEAD if p["helmet"] else BARE,HP,N[0],N[1],le*.55+p["head"]+L)
        lo=1.5+15*s;hi=12.5+10.5*s;q=p["head"];e=(up(.8,hi)[0]+p["hd"][0]+5*s*sin(q),up(.8,hi)[1]+p["hd"][1]);b.limb([w(up(.4,min(lo,hi-2))),w(e)],[7.4,7.6-2.2*s],lambda t,d,f:np.where(t<2.2,tone("a",t,d,f&False),tone("b",t*1.5,d,((t*1.5+d*2.2)%5<1.6)&(d>-.4))))
    if s>.6:arm(sn,p["n"],p["ne"])
    else:arm(sn,p["n"],p["ne"])
    if p["mitt"]:
        x,y,a=p["mitt"];b.stamp(np.where(GLOVE>0,GLOVE,0),(6,7),x,y,a)
    return b.o
BARE=HEAD.copy()
for j,i in np.argwhere(np.isin(BARE,[M["a"],M["ad"],M["al"],M["w"]])):BARE[j,i]=M["woodd"] if BARE[j,i]!=M["ad"] else M["skind"]
if __name__=="__main__":
    from PIL import Image
    T_=[dict(),dict(n=(15.5,1),lean=.3,hip=(2,25),nf=(-10,1,.5),ff=(7,0,0)),dict(n=(6,13),f=(8,4),lean=-.1),dict(shirt=1,n=(9,6),f=(11,2),lean=.7,hip=(-1,24),head=.5),dict(shirt=.4,lean=.5,hip=(-1,24)),dict(lay=-1.45,nf=(3,2,.1),ff=(7,3,.2),n=(-7,9),f=(4,9),helmet=0,at=(10,0)),
        dict(lean=.55,hip=(0,24),n=(8,-6),f=(8,-10),head=.3),dict(gloves=1,n=(-9,-8),ne=-1,lean=-.05)]
    z=5;p=palette(0x12,0x16);S=np.zeros((2*H3,4*W3,3),"u1")+np.array((150,170,190),"u1")
    for k,q in enumerate(T_):
        o=figure(**q);v=S[k//4*H3:k//4*H3+H3,k%4*W3:k%4*W3+W3];v[o>0]=p[o[o>0]]
    for k,n_ in enumerate((0xd,0xf)):
        o,x0,y0=fighter(n_);ys,xs=np.nonzero(o);S[ys+OY3-31+y0+2,xs+x0+24+k*W3]=p[o[ys,xs]]
    Image.fromarray(S).resize((S.shape[1]*z,S.shape[0]*z),0).save("../v/bd.png")
