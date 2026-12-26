"""Things that stand or hang in the rooms: doors, windows, spikes, ivy, torches … They are painted into the room or handed to the game as moving items."""
from land import *
SWAY=np.zeros(0)
def item(c,kind,x,y,a=0,b=0,s=0):c.items.append((kind,int(x),int(y),int(a),int(b),int(s)))
def sway(c):
    if not hasattr(c,"hang"):c.hang=np.zeros((PH,c.w,4),"u1");c.amt=np.zeros((PH,c.w),"u1")
    return c.hang,c.amt
def swing(c,s,x,y,k=20.,least=0):
    "a small picture that hangs from its top at x, y (upper left) and moves more the lower it is"
    h,a=sway(c);put(h,s,x,y);Y=np.arange(s.shape[0])
    for j in Y:
        if 0<=y+j<PH:
            q=s[j,:,3]>0;x0=max(0,int(x));x1=min(c.w,int(x)+s.shape[1]);a[int(y+j),x0:x1][q[x0-int(x):x1-int(x)]]=max(least,min(3,int(j/k)))
def spike(h,w,r,cols):
    Y,X=np.mgrid[:h,:w].astype(float);half=(w/2)*(Y+.6)/h;u=(X-w/2+.5)/np.maximum(half,.5);m=abs(u)<=1.02;l=.62-u*.62+(Y/h-.5)*-.15;return g.colour(l,m,list(cols),(.05,.34,.62,.92))
STEEL=("000055","555555","AAAAAA","FFFFFF","FFFFFF");BONE=("555500","AAAA55","FFFFAA","FFFFFF","FFFFFF");COPPER=("550000","AA5500","FFAA55","FFFFAA","FFFFFF")
def spikes(c,mask,x,y,w,h,cols=STEEL,down=False,foot=None,tip=None,n=8):
    r=c.rng
    for i in range(0,w,n):
        cx=x+i
        if not mask[-1 if not down else 0,i//16]:continue
        hh=int(h-r.integers(0,3));ww=int(n+r.integers(-1,1));s=spike(hh,ww,r,cols)
        if tip:
            q=s[:4];k=q[...,3]>0;q[k,:3]=H(tip)
        if down:s=s[::-1];put(c.level,s,cx+(n-ww)/2,y)
        else:put(c.level,s,cx+(n-ww)/2,y+h-hh)
    ys=y if down else y+h-3
    for i in range(w):
        if mask[-1 if not down else 0,i//16]:
            for k in range(int(r.integers(1,4))):yy=ys+(k if down else 2-k);c.level[min(PH-1,yy),x+i]=[*H((foot or ("000055","555555"))[int(k==0)]),255]
@paints("spikes")
def _(c,m,x,y,w,h):spikes(c,m,x,y,w,h)
@paints("spikesdown")
def _(c,m,x,y,w,h):spikes(c,m,x,y,w,h,down=True)
def oak(w,h,r,frame=True,cols=("550000","AA5500","AA5500","FFAA55"),round_=True):
    "an old door of oak: the leaf and, behind it, the passage"
    a=np.zeros((h+16,w+24,4),"u1");a[...,:]=0;leaf=N.door(a,12,h+12,r,w,h);return a,leaf
@paints("door")
def door(c,m,x,y,w,h):
    r=c.rng;a=c.back;leaf=N.door(a,x,y+h,r,w,h);c.items.append(("door",x,y,w,h,leaf));k=c.level[y:y+h,x:x+w];k[...]=0
def arch(a,x,y,w,h,r,frame,inside,sill=True):
    "an arched opening in a wall; x left, y bottom"
    H_,W_=a.shape[:2];Y,X=np.mgrid[:H_,:W_];cx=x+w/2-.5;rr=w/2.;t=y-h;p_=2. if rr<h*1.1 else 3.6;up_=min(rr,h*.62);ell=lambda q,e:t+up_-(up_+e)*np.clip(1-abs((X-cx)/q)**p_,0,None)**(1/p_);inn=(abs(X-cx)<rr-2)&(Y<y)&(Y>=ell(rr-2,-3));out=(abs(X-cx)<rr+1.5)&(Y<y)&(Y>=ell(rr+1.5,0))&~inn
    an=np.arctan2(Y-(t+rr),X-cx);k=np.where(Y<t+rr,np.floor(an*rr/4.6),np.floor(Y/5.)+99*(X>cx)).astype(int);tone=r.uniform(-.2,.2,400)[(k-k.min())%400];kk=(np.where(Y<t+rr,(an*rr/4.6)%1,(Y/5.)%1)<.2);l=.62-(X-cx)/w*.5+tone-.4*kk;o=ramp(l,frame,(.2,.5,.8),.2);a[out,:3]=o[out];a[out,3]=255
    l=.35-(Y-t)/h*.3+noise((H_,W_),r,2)*.05-(X-cx)/w*.2;o=ramp(l,inside,(.14,.4),.4);a[inn,:3]=o[inn];a[inn,3]=255
    q=inn&(np.roll(inn,-3,1)==0);a[q,:3]=H(frame[1])
    if sill:box(a,x-3,y+2,w+6,3,(frame[0],frame[1],frame[2]))
    return inn
@paints("archwin")
def _(c,m,x,y,w,h):
    for i in range(0,w,32):arch(c.back,x+i+2,y+h,28,h-2,c.rng,("550000","AA5500","FFAA55","FFFFAA"),("000000","000000","550000"))
def bars(a,inn,x,y,w,h,step=6,cols=("AAAAAA","555555")):
    for i in range(3,w-1,step):
        for k,q in enumerate(cols):
            z=inn[:,x+i+k];a[z,x+i+k]=[*H(q),255]
    for j in range(6,h,9):
        for k,q in enumerate(cols):
            if y-h+j+k<PH:z=inn[y-h+j+k];a[y-h+j+k,z]=[*H(q),255]
@paints("barwin")
def barwin(c,m,x,y,w,h):
    "a barred window: one sees the sky through it"
    r=c.rng;z=np.zeros((PH,c.w,4),"u1");inn=arch(z,x,y+h,w,h,r,("000055","555555","AAAAAA","FFFFFF"),("000000","000000","000000"));k=z[...,3]>0;c.back[k]=z[k];c.back[inn]=0;c.zone[inn]=1;c.wall&=~inn;bars(c.back,inn,x,y+h,w,h);item(c,"beam",x+w//2,y+h//2,w,0)
@paints("grate")
def grate(c,m,x,y,w,h):
    r=c.rng;a=c.back;Y,X=np.mgrid[:PH,:c.w];inn=(X>=x+3)&(X<x+w-3)&(Y>=y+4)&(Y<y+h);box(a,x,y+h,w,h,("555555","AAAAAA","FFFFFF"));fill(a,inn,"000000");k=inn&(by(PH,c.w)<(Y-y)/h*.5);a[k]=[*H("000055"),255];bars(a,inn,x,y+h,w,h,5);item(c,"eyes",x+w//2,y+h//2,w-12,h-8)
def leafy(c,x,y,w,h,cols,r,k=26.):
    "a climbing plant over the whole height"
    s=np.zeros((h,w+8,4),"u1");n=max(1,w//7)
    for i in range(n):
        q=4+(i+.5)*w/n
        for j in range(h):
            q+=r.uniform(-.7,.7)-(q-(4+(i+.5)*w/n))*.08;xx=int(np.clip(q,0,w+6));s[j,xx]=[*H(cols[1]),255];s[j,min(w+7,xx+1)]=[*H(cols[0]),255]
            if r.random()<.5:
                d=int(r.choice([-1,1]));L=[(0,0),(1,0),(2,0),(1,-1),(2,-1),(1,1)]
                for a,b in L:
                    yy,x2=j+b,xx+d*(a+1)
                    if 0<=yy<h and 0<=x2<w+8:s[yy,x2]=[*H(cols[3] if b<0 or a==1 and d<0 else cols[2] if a<2 else cols[1]),255]
    swing(c,s,x-4,y,k)
@paints("ivy")
def ivy(c,m,x,y,w,h):
    top=y if y>TOP else 0;leafy(c,x,top,w,h+y-top,("005500","005500","55AA00","AAFF00"),c.rng)
def pool(c,m,x,y,w,h,cols,kind):
    "a liquid one must not touch: still body, the surface is moved by the game"
    k_=np.zeros((PH,c.w),bool);k_[y:y+h,x:x+w]=m.repeat(16,0).repeat(16,1);k=k_&~c.S;Y,X=np.mgrid[:PH,:c.w];top=np.full(c.w,999)
    for q in range(x,x+w):
        z=np.flatnonzero(k_[:,q]);
        if len(z):top[q]=z[0]
    l=.80-(Y-top[None])/34.+noise((PH,c.w),c.rng,(1,7))*.12;o=ramp(l,cols,(.2,.45,.72),.4);k=k_;c.level[k,:3]=o[k];c.level[k,3]=255
    q=x
    while q<x+w:
        if top[q]<999:
            e=q
            while e<x+w and top[e]==top[q]:e+=1
            item(c,"surface",q,top[q],e-q,kind);q=e
        else:q+=1
@paints("lava")
def _(c,m,x,y,w,h):pool(c,m,x,y,w,h,("550000","AA0000","FF0000","FF5500"),1)
def torch(c,x,y,kind=0):item(c,"torch",x,y,kind)
def seat(c,every=110,y=72,kind=0,clear=10,lo=40,hi=100,names=None):
    "torches on free pieces of the back wall"
    last=-60;D=distance_transform_edt(~binary_dilation(c.S,np.ones((3,3)),2));plain=c.up(np.isin(c.m,[b for b,n in c.st.wall.items() if names is None or n in names]))&c.wall
    for x in range(24,c.w-24):
        if x-last<every:continue
        for yy in([y] if names is None else [y,y+16,y-16]):
            if plain[yy-10:yy+16,max(0,x-20):x+21].all() and not c.S[yy-14:yy+18,x-10:x+11].any():torch(c,x,yy,kind);last=x;break
def ceiling(c,p,f,lo=12,hi=40,free=None):
    "calls f(x, y) at random places under the ceiling"
    w=c.w;S=c.S
    for x in range(14,w-14):
        ys=np.flatnonzero(~S[:,x])
        if len(ys)<40 or c.rng.random()>p:continue
        t=int(ys[0])
        if S[max(0,t-1),x-4:x+5].all() or t==0 and False:f(x,t)
def root(c,x,t,n,cols=("AA5500","FFAA55","550000","55AA00","AAFF00")):
    s=np.zeros((n,17,4),"u1");q=8.;r=c.rng
    for k in range(n):
        q=np.clip(q+r.choice([0,0,0,0,-1,1]),3,12);X=int(q);s[k,X]=[*H(cols[0] if k%5 else cols[1]),255]
        if k<n*.6:s[k,X+1]=[*H(cols[2]),255]
        if k>6 and r.random()<.18:
            d=int(r.choice([-1,1]))
            for z in(1,2):s[min(n-1,k+z-1),X+d*z]=[*H(cols[3] if z==1 else cols[4]),255]
    swing(c,s,x-8,t,14.)
def chain(c,x,t,n,end=None):
    s=np.zeros((n+(end.shape[0] if end is not None else 0),17,4),"u1")
    for k in range(n):s[k,8 if k%3 else 7]=[*H("AAAAAA" if k%3==0 else "555555"),255];s[k,8 if k%3==0 else 8]=[*H("555555"),255]
    if end is not None:put(s,end,8-end.shape[1]//2,n)
    swing(c,s,x-8,t,18.)
def crystal(c,x,y,cols=None):cave.crystal(c.back,x,y,c.rng,cols or c.rng.choice([("0055AA","55AAFF","AAFFFF"),("5500AA","AA55FF","FFAAFF"),("00AAAA","55FFAA","FFFFFF")]))
import cave
def scatter(c,p,f,names=None,clear=20,edge=6):
    "calls f(x, y) at random places on the ground"
    T=tops(c.S,clear);H_={}
    for x,y in T:H_.setdefault(x,[]).append(y)
    for x,y in T:
        if c.rng.random()<p and edge<x<c.w-edge and all(y in H_.get(x+d,()) for d in(-edge,-edge//2,edge//2,edge)) and (names is None or c.st.solid.get(int(c.m[min(9,(y+2-TOP)//16),x//16]),"").rstrip("~") in names):f(x,y)
