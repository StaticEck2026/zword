"""Shaded pixel art from light and leaf shapes: trees, bushes, pines, stones, clouds. Colours of the console only."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation,binary_erosion
H=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],"u1")
LI=np.array([-.52,-.66,.54]);BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
SUN=["005500","005500","55AA00","AAFF00","FFFF55"];SUN2=["005500","00AA00","55AA00","AAFF00","AAFF55"]
FAR1=["005555","005555","55AA55","AAFF55","FFFFAA"];FAR2=["005555","005555","00AA55","55AA55","AAFF55"];FAR3=["005500","005500","55AA55","55AA00","AAFF55"]
NEAR=["000000","005500","005500","55AA00","AAFF00"];DARK=["000000","000000","005500","005500","55AA00"]
def colour(l,m,ramp,cuts,outline=None):
    o=np.zeros(l.shape+(4,),"u1");q=np.digitize(l,cuts);R=np.stack([H(c) for c in ramp]);o[...,:3]=R[q];o[...,3]=255*m;o[~m]=0
    if outline:
        e=m&~binary_erosion(m,border_value=0);o[e]=[*H(outline),255]
    return o
def leaves(w,h,balls,ramp,rng,sx=4.2,sy=3.1,cuts=(-.18,.12,.47,.80),outline=None,amb=.0,rough=.30):
    "balls: (x, y, r) from back to front; every leaf takes the light of the place it grows on"
    g=np.stack(np.meshgrid(np.arange(-1,w/sx+1),np.arange(-1,h/sy+1)),-1).reshape(-1,2).astype(float);g[:,0]+=(g[:,1]%2)*.5;g+=rng.uniform(-.34,.34,g.shape);P=g*[sx,sy]
    lum=np.full(len(P),np.nan)
    for x,y,r in balls:
        d=(P-[x,y])/r;k=(d**2).sum(1);i=k<1;z=np.sqrt(1-k[i]);v=d[i]@LI[:2]+z*LI[2];lum[i]=v+.16*(1-(y+d[i][:,1]*r)/h)-.09
    lum+=rng.uniform(-rough/2,rough/2,len(P))
    Y,X=np.mgrid[:h,:w];p=np.stack([X.ravel(),Y.ravel()],1).astype(float);D,i=cKDTree(P*[1/sx,1/sy]).query(p*[1/sx,1/sy]);l=lum[i];m=~np.isnan(l)
    off=(p[:,1]-P[i][:,1])/sy+.45*(p[:,0]-P[i][:,0])/sx;l=np.where(m,l,0)-off*.34+amb
    return colour(l.reshape(h,w),m.reshape(h,w),ramp,cuts,outline)
def crownballs(w,h,rng,n=26,rr=(.15,.25)):
    "lumps of leaves filling an oval, the lower and nearer ones last"
    b=[(w/2,h*.55,min(w,h)*.33)];s=min(w,h)
    for i in range(n):
        a=rng.uniform(0,2*np.pi);q=rng.uniform(.35,1)**.6;r=s*rng.uniform(*rr);b.append((w/2+np.cos(a)*q*(w/2-r-1),h*.5+np.sin(a)*q*(h/2-r-1),r))
    e=b[1:];e.sort(key=lambda t:t[1]-abs(t[0]-w/2)*.15);return b[:1]+e
def bark(w,h,rng,flare=7,ramp=("000000","550000","AA5500","AA5500","FFAA55"),branches=True,knots=1,fd=6.):
    "trunk w wide with roots; the picture is 2*flare+? wider"
    W=w+2*flare+16;x0=W/2;Y,X=np.mgrid[:h,:W].astype(float);t=(h-1-Y);half=w/2+flare*np.exp(-t/fd)+ (np.exp(-(Y)/5.)*3 if branches else 0)+.7*np.sin(Y*.23+rng.uniform(0,6))*(w>10)
    u=(X-x0+.5)/half;m=abs(u)<=1
    g=np.stack(np.meshgrid(np.arange(-1,W/2.6+1),np.arange(-1,h/9.+1)),-1).reshape(-1,2).astype(float);g+=rng.uniform(-.4,.4,g.shape);P=g*[2.6,9];p=np.stack([X.ravel(),Y.ravel()],1);D,i=cKDTree(P*[1/2.6,1/9.]).query(p*[1/2.6,1/9.]);n=rng.uniform(-.24,.24,len(P))[i].reshape(h,W);ed=(((p[:,0]-P[i][:,0])/2.6).reshape(h,W))
    l=np.sqrt(np.clip(1-u*u,0,1))*.52-u*.62-ed*.30+n-.18*np.clip(1-Y/9.,0,1)*3
    for _ in range(knots):
        kx,ky=x0+rng.uniform(-.16,.16)*w,rng.uniform(.25,.7)*h;q=((X-kx)/max(2.,min(3.2,w*.13)))**2+((Y-ky)/max(3.,min(5.,w*.2)))**2;l=np.where(q<1,-.9,np.where(q<1.9,np.where(Y>ky,.75,-.1),l))
    return colour(l,m,ramp,(-.62,-.12,.35,.72),"000000" if ramp[0]=="000000" else ramp[0])
def pine(w,h,rng,ramp=("005555","005555","00AAAA","55AAAA","AAFFAA"),tiers=6):
    Y,X=np.mgrid[:h,:w].astype(float);c=w/2-.5;bh=h*.9;f=np.clip(Y/bh,0,1)*tiers;k=np.floor(np.minimum(f,tiers-.001));s=f-k;half=(w/2-1)*((k+.35+s*.95)/(tiers+.3))
    jag=rng.uniform(-1.4,1.4,(h,2));jag[1::2]*=.2;half=half+np.where(X<c,jag[:,:1],jag[:,1:])*(half>2);m=(abs(X-c)<=half)&(Y<bh)
    n=rng.uniform(-.28,.28,(h//2+1,w//2+1)).repeat(2,0).repeat(2,1)[:h,:w];l=-.55*(X-c)/np.maximum(half,1)+.95*(s-.45)+n*1.1-.1+np.where((X+Y*1.5)%4<1,-.2,0)
    o=colour(l,m,ramp,(-.45,-.12,.22,.62),None);tr=(abs(X-c)<=max(1,w*.06))&(Y>=bh);o[tr]=[*H("550000"),255];o[tr&(X<c)]=[*H("AA5555"),255];return o
def stone(w,h,rng,ramp=("000000","555555","AAAAAA","AAAAAA","FFFFFF")):
    Y,X=np.mgrid[:h,:w].astype(float);t=1-Y/(h-1.);half=(w/2-.5)*np.where(t<.72,1-.12*t,np.sqrt(np.clip(1-((t-.72)/.285)**2,0,1))*.92);c=w/2-.5+1.2*np.sin(t*3+rng.uniform(0,6))*.6;u=(X-c)/np.maximum(half,.5);m=abs(u)<=1
    n=rng.uniform(-.25,.25,(h//3+1,w//3+1)).repeat(3,0).repeat(3,1)[:h,:w];l=np.sqrt(np.clip(1-u*u,0,1))*.4-u*.7+n*.8+(BAY[Y.astype(int)%4,X.astype(int)%4]-.5)*.22+.12*t
    cr=abs(X-(c+half*.15+np.sin(Y*.6)*1.4))<.6;l=np.where(cr&(t>.3)&(t<.6),-.7,l);return colour(l,m,ramp,(-.62,-.08,.38,.80),ramp[0])
def cloud(w,h,rng,far=False):
    "lit from above left, dithered into the shadow, flat underneath"
    n=max(9,int(w/4.5));B=[(w*q,h*.76,h*.2) for q in np.linspace(.16,.84,max(4,int(w/11)))]
    for i in range(n):
        t=rng.uniform(-1,1);r=h*rng.uniform(.20,.36)*(1-.5*abs(t));B.append((w/2+t*(w/2-r-1),h*.74-rng.uniform(0,1)*(1-t*t)*h*.42,r))
    B.append((w*.45,h*.52,h*.42));B.sort(key=lambda b:b[1]);Y,X=np.mgrid[:h,:w].astype(float);l=np.full((h,w),np.nan)
    for x,y,r in B:
        dx,dy=(X-x)/r,(Y-y)/r;k=dx*dx+dy*dy;i=k<1;v=dx*LI[0]+dy*LI[1]*1.25+np.sqrt(np.clip(1-k,0,1))*LI[2];l[i]=v[i]
    m=~np.isnan(l)&(Y<h*.86+np.sin(X*.7)*.8);l=np.nan_to_num(l)-.62*np.clip((Y/h-.42)/.45,0,1)+(BAY[Y.astype(int)%4,X.astype(int)%4]-.5)*.30
    return colour(l,m,("5555AA","AAAAFF","AAFFFF","FFFFFF") if not far else ("55AAFF","AAAAFF","AAFFFF","FFFFFF"),(-.42,-.05,.36))
def paste(a,s,x,y):
    "picture s onto a with its lower middle at x, y"
    h,w=s.shape[:2];x=int(round(x-w/2));y=int(round(y-h+1));x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,a.shape[1]),min(y+h,a.shape[0])
    if x1<=x0 or y1<=y0:return
    v=a[y0:y1,x0:x1];q=s[y0-y:y1-y,x0-x:x1-x];k=q[...,3]>0;v[k]=q[k]
def tree(w,h,tw,rng,ramp,trunk=("000000","550000","AA5500","AA5500","FFAA55"),out="000000",cr=.62,n=26,**k):
    "a whole tree: returns the picture and the box of its crown"
    ch=int(h*cr);W=w+4;a=np.zeros((h,W,4),"u1");k.setdefault("amb",-.20);t=bark(tw,h-int(ch*.55),rng,flare=max(2,int(tw*.42)),ramp=trunk,knots=1);paste(a,t,W/2,h-1)
    paste(a,leaves(w,ch,crownballs(w,ch,rng,n),ramp,rng,outline=out,**k),W/2,ch-1);return a
if __name__=="__main__":
    from PIL import Image
    g=np.random.default_rng;C=np.zeros((230,560,4),"u1");C[:]=[*H("AAFFFF"),255]
    paste(C,tree(108,170,14,g(1),SUN,n=34),60,225);paste(C,tree(124,176,30,g(2),SUN2,n=38),180,225)
    for i,r in enumerate((FAR1,FAR2,FAR3)):paste(C,tree(58,66+5*i,6,g(5+i),r,trunk=("550000","550000","AA5555","AA5555","FFAA55"),out="005555",n=16,sx=3.4,sy=2.6),280+i*62,225)
    paste(C,pine(26,66,g(3)),270,140);paste(C,pine(34,84,g(4)),305,140)
    for i,r in enumerate((NEAR,DARK)):paste(C,leaves(44,26,crownballs(44,34,g(8+i),12),r,g(9),outline="000000"),350+50*i,140)
    paste(C,stone(16,34,g(1)),440,140);paste(C,stone(11,22,g(2)),460,140);paste(C,cloud(84,34,g(3)),500,60);paste(C,cloud(60,24,g(4)),300,40);paste(C,cloud(36,14,g(5),True),400,36);paste(C,cloud(70,28,g(6)),510,110)
    Image.fromarray(C[...,:3]).resize((560*4,230*4),0).save("../hd/gen.png")
