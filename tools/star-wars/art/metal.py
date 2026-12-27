"""Machines, plates, pipes, lamps: a light picture and a material picture, put together at the end."""
from life import *
class Metal:
    def __init__(s,w,h,seed=1):
        s.w,s.h=w,h;s.l=np.zeros((h,w));s.m=np.zeros((h,w),"i2")-1;s.R=[];s.r=G(seed);s.glow=[];s.n3=noise(h,w,3,s.r);s.n9=noise(h,w,14,s.r,3);s.n60=noise(h,w,70,s.r,2)
    def mat(s,*c,n=8):s.R.append(ramp(*c,n=n));return len(s.R)-1
    def box(s,x,y,w,h):x,y,w,h=int(x),int(y),int(w),int(h);return max(0,x),max(0,y),max(0,min(s.w,x+w)),max(0,min(s.h,y+h))
    def fill(s,x,y,w,h,m,l):x0,y0,x1,y1=s.box(x,y,w,h);s.l[y0:y1,x0:x1]=l;s.m[y0:y1,x0:x1]=m
    def add(s,x,y,w,h,v):x0,y0,x1,y1=s.box(x,y,w,h);s.l[y0:y1,x0:x1]+=v
    def plate(s,x,y,w,h,m,l=.5,bev=.17,groove=True,cut=0,grad=.10):
        "a plate with a light upper left edge and a dark lower right one; cut: corners cut off"
        x0,y0,x1,y1=s.box(x,y,w,h)
        if x1<=x0 or y1<=y0:return
        Y,X=np.mgrid[y0:y1,x0:x1];u,v=X-int(x),Y-int(y);w,h=int(w),int(h);q=l+grad*(.5-v/max(1,h))+grad*.4*(.5-u/max(1,w));k=np.ones(u.shape,bool)
        if cut:k=(u+v>=cut)&(w-1-u+v>=cut)&(u+h-1-v>=cut)&(w-1-u+h-1-v>=cut)
        e=1 if groove else 0
        q=np.where((v==e)|(u==e)|(cut>0)*((u+v==cut+e)),q+bev,q);q=np.where((v==h-1-e)|(u==w-1-e)|(cut>0)*((w-1-u+h-1-v==cut+e)),q-bev,q)
        if groove:q=np.where((v==0)|(u==0)|(v==h-1)|(u==w-1)|(cut>0)*((u+v==cut)|(w-1-u+v==cut)|(u+h-1-v==cut)|(w-1-u+h-1-v==cut)),.07,q)
        s.l[y0:y1,x0:x1][k]=q[k];s.m[y0:y1,x0:x1][k]=m
    def sunk(s,x,y,w,h,m,l=.25,bev=.17):s.plate(x,y,w,h,m,l,-bev,True)
    def rivets(s,x,y,w,h,step=8,l=.25):
        for xx in range(int(x)+2,int(x+w)-2,step):
            for yy in(int(y)+3,int(y+h)-4):
                if 0<=yy<s.h-1 and 0<=xx<s.w-1:s.l[yy,xx]+=l;s.l[yy+1,xx]-=l*.8;s.l[yy,xx+1]-=l*.4
        for yy in range(int(y)+2+step,int(y+h)-step,step):
            for xx in(int(x)+3,int(x+w)-4):
                if 0<=yy<s.h-1 and 0<=xx<s.w-1:s.l[yy,xx]+=l;s.l[yy+1,xx]-=l*.8
    def pipe(s,x0,y0,x1,y1,r,m,l=.5,k=.42,rings=0):
        "a pipe between two points, round"
        x0,y0,x1,y1=map(float,(x0,y0,x1,y1));L=np.hypot(x1-x0,y1-y0)+.01;a,b,c,d=s.box(min(x0,x1)-r-2,min(y0,y1)-r-2,abs(x1-x0)+2*r+5,abs(y1-y0)+2*r+5)
        if c<=a or d<=b:return
        Y,X=np.mgrid[b:d,a:c];t=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L;v=((X-x0)*(y1-y0)-(Y-y0)*(x1-x0))/L
        if x1<x0 or (y1>y0 and x1==x0):v=v
        q=v/r if abs(y1-y0)>abs(x1-x0) else -v/r*np.sign(x1-x0+.001)
        if abs(y1-y0)>abs(x1-x0):q=q*np.sign(y1-y0)
        ok=(abs(v)<=r)&(t>=0)&(t<=L);z=l+k*(np.sqrt(np.clip(1-(q+.35)**2,0,1))-.62);z=np.where(abs(abs(q)-1)<1.1/r,z-.12,z);z=np.where(abs(q+.42)<.9/r,z+.16,z)
        if rings:
            g=np.mod(t,rings);ok2=(g<4);z=np.where(ok2,z+.08,z);z=np.where((g>=4)&(g<5),z-.22,z)
        s.l[b:d,a:c][ok]=z[ok];s.m[b:d,a:c][ok]=m
    def disc(s,x,y,r,m,l=.5,k=.35):
        a,b,c,d=s.box(x-r-1,y-r-1,2*r+3,2*r+3);c,d=max(a,c),max(b,d);Y,X=np.mgrid[b:d,a:c];u,v=(X-x)/r,(Y-y)/r;q=u*u+v*v;ok=q<=1;z=l-k*(u*.5+v*.7)*np.sqrt(q)-(q>.8)*.12;s.l[b:d,a:c][ok]=z[ok];s.m[b:d,a:c][ok]=m
    def vent(s,x,y,w,h,m,l=.42,step=3):
        s.sunk(x,y,w,h,m,.12)
        for yy in range(int(y)+2,int(y+h)-2,step):s.add(x+2,yy,w-4,1,l)
    def lamp(s,x,y,w,h,m,l=.95,glow=None,g=0):
        "something that shines by itself"
        s.fill(x-1,y-1,w+2,h+2,m,.10);s.fill(x,y,w,h,m,l)
        if w>2 and h>2:s.fill(x,y,w,1,m,l-.18);s.fill(x,y,1,h,m,l-.18)
        if g:s.glow.append((x+w/2,y+h/2,g,glow,w,h))
    def grime(s,where=None,k=.10):
        v=s.n3*.045+s.n9*k+s.n60*.05;s.l+=v if where is None else v*where
    def shade(s,solid,drop=26,k=.34):
        "what stands in front throws shadows downwards and to the right"
        h=s.h;y=np.arange(h)[:,None];d=y-np.maximum.accumulate(np.where(solid,y,-999),0);s.l=np.where(~solid,s.l*(1-k*np.exp(-d/drop)*1.25),s.l);q=gauss(np.roll(np.roll(solid,5,0),3,1).astype(float),5);s.l=np.where(~solid,s.l-q*.12,s.l)
    def paint(s,p,dith=.5):
        for i,R in enumerate(s.R):p.set(s.m==i,tone(np.clip(s.l,.01,.995),R,dith=dith))
        for x,y,g,c,w,h in s.glow:shine(p,x,y,g,c,w,h)
def shine(p,x,y,g,c,w=1,h=1,k=.5):
    "coloured light on what is around, in steps"
    a,b,c0,d=max(0,int(x-w/2-g)),max(0,int(y-h/2-g)),min(p.w,int(x+w/2+g)+1),min(p.h,int(y+h/2+g)+1)
    if c0<=a or d<=b:return
    Y,X=np.mgrid[b:d,a:c0];q=np.hypot(np.maximum(abs(X-x)-w/2,0),np.maximum(abs(Y-y)-h/2,0))/g;v=np.clip(1-q,0,1)**1.6*k;v=np.floor(v*8+(by(*v.shape,b,a)-.5)*.9)/8;v=np.clip(v,0,1)[...,None];z=p.c[b:d,a:c0].astype(float);col=hx(c) if isinstance(c,str) else np.array(c,float);n=z+(col*.35+z*col/255*1.3)*v;n=np.minimum(n,255);ok=p.a[b:d,a:c0];p.c[b:d,a:c0][ok]=n[ok].astype("u1")
def runs(k,vert=False):
    "straight runs of true cells: (x, y, length)"
    k=k.T if vert else k;o=[]
    for y,q in enumerate(k):
        e=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]))
        for a,b in zip(e[::2],e[1::2]):o.append((y,a,b-a) if vert else (a,y,b-a))
    return o
def rects(k):
    "rectangles that cover the true cells: (x,y,w,h)"
    k=k.copy();o=[]
    for y in range(k.shape[0]):
        for x in range(k.shape[1]):
            if not k[y,x]:continue
            w=1
            while x+w<k.shape[1] and k[y,x+w]:w+=1
            h=1
            while y+h<k.shape[0] and k[y+h,x:x+w].all():h+=1
            k[y:y+h,x:x+w]=False;o.append((x,y,w,h))
    return o
def at(m,*b):return np.isin(m,b)
def own(L,k):
    "the game's own drawing at these blocks, as colour numbers 0 to 3 and brightness"
    return L["im"]
def craft(p,L,x0,y0,x1,y1,R,R2,keep=None,lift=.13,r=None,solid=None):
    "a ship from the original drawing: its lines and lights kept, its black insides become shaded metal; R grey parts, R2 coloured parts"
    im=L["im"][y0:y1,x0:x1].astype(float);v=im.max(2)/255;sat=im.max(2)-im.min(2);h,w=v.shape;m=v>0
    if keep is not None:m&=keep
    # outline: what cannot be reached from outside
    free=~m;lab,n=label(np.pad(free,1,constant_values=True));out=(lab==lab[0,0])[1:-1,1:-1];m2=~out
    m2=binary_opening(m2,iterations=1)|m
    d=np.minimum(edt(np.pad(m2,1))[1:-1,1:-1],22)/22;Y=np.arange(h)[:,None]/h;gy=np.gradient(gauss(d,3.),axis=0);r=r or G(5)
    l=.16+lift+v*.62-(Y-.45)*.22-gy*2.2*.6+noise(h,w,3,r)*.03+noise(h,w,16,r,2)*.05;l=np.where(m,l,l-.02)
    top=m2&~np.roll(m2,1,0);l=np.where(top,l+.16,l)
    c=np.where((sat>70)[...,None],tone(np.clip(l,.02,.99),R2),tone(np.clip(l,.02,.99),R));p.set(place(p,m2,x0,y0),full(p,c,x0,y0));return m2
def place(p,m,x,y):o=np.zeros((p.h,p.w),bool);o[y:y+m.shape[0],x:x+m.shape[1]]=m;return o
def full(p,c,x,y):o=np.zeros((p.h,p.w,3),"u1");o[y:y+c.shape[0],x:x+c.shape[1]]=c;return o
def stars(w,h,r,n=300,c=("ffffff","a0c0ff","ffe0b0","6080c0")):
    a=np.zeros((h,w,3),"u1");neb=noise(h,w,130,r,4);a[:]=tone(np.clip(.30+neb*.32,0,.99),ramp("03040c","070a1c","0e1230","1a1840","2a2050",n=6))
    for _ in range(n):x,y=r.integers(w),r.integers(h);a[y,x]=hx(c[r.integers(len(c))])*(1 if r.random()<.35 else .55)
    for _ in range(n//22):
        x,y=r.integers(2,w-2),r.integers(2,h-2);a[y,x]=255;a[y,x-1]=a[y,x+1]=a[y-1,x]=a[y+1,x]=hx("7090d0")
    return a
