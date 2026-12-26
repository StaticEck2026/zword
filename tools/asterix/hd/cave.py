"""The caves of the forest: rock with a lit edge, a dark hall behind it, roots, crystals and torches. Same shape as in the game."""
from pxart import *;import pxgen as g
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt,gaussian_filter,binary_erosion
import lev
G=np.random.default_rng;ROCK=["000000","550000","555500","AA5500","FFAA55"]
def stones(h,w,rng,sx,sy):
    "irregular courses of stone: number of the stone, place inside it from the upper left (-1) to the lower right (1), distance to the joint"
    gy=np.arange(-1,h/sy+2);gx=np.arange(-1,w/sx+2);P=np.stack(np.meshgrid(gx,gy),-1).reshape(-1,2).astype(float);P[:,0]+=(P[:,1]%2)*.5;P+=rng.uniform(-.24,.24,P.shape)*[1,.55]
    Y,X=np.mgrid[:h,:w];p=np.stack([X.ravel()/sx,Y.ravel()/sy],1);d,i=cKDTree(P*[1,1.25]).query(p*[1,1.25],k=2);u=(p-P[i[:,0]]);return i[:,0].reshape(h,w),((u[:,0]+u[:,1])).reshape(h,w),(d[:,1]-d[:,0]).reshape(h,w)
import natural as N
def rock(S,rng,sx=15,sy=9,ramp=ROCK,deep=20.,floor=True,shape=None):
    "S: where the rock is. Every stone has its own round edge; bright at the rim, dark inside"
    h,w=S.shape;n,u,j=stones(h,w,rng,sx,sy);t=rng.uniform(-1,1,n.max()+1)[n]
    if shape is None:S=N.soften(S,rng,t*.17-np.clip(.26-j,0,.26)*1.5,3.2,.05,floor)
    D_=distance_transform_edt(np.pad(S,((0,1),(1,1)),mode="edge"))[:h,1:-1];t=t*.16;Y,X=np.mgrid[:h,:w];q=np.repeat(np.repeat(rng.uniform(-.13,.13,(h//2+1,w//2+1)),2,0),2,1)[:h,:w]
    out=lambda dy,dx:S&~np.roll(np.roll(S,dy,0),dx,1)
    l=.62-u*.62+t+q+(BAY[Y%4,X%4]-.5)*.16-np.clip((D_-5)/deep,0,1)*.52;l=np.where(j<.13,l-.45,l)
    l=l+np.where(out(1,0)|out(0,1),.30,0)-np.where((out(-1,0)|out(0,-1))&~out(1,0),.62,0)-np.where((out(-2,0)|out(0,-2)),.20,0)
    o=g.colour(l,S,ramp,(.12,.34,.60,.86));e=(o[...,:3]==H("000000")).all(2)&S&(D_<=1.5);o[e]=[*H(ramp[1]),255];return o
def turf(a,S,G_,rng):
    "grass on the ledges that have it, hanging over their ends: returns the height of the ground for every dot, 999 = none"
    h,w=S.shape;surf=np.full(w,999);R=a[...,3]>0;gt=G_.copy();gt[1:]&=~G_[:-1]
    for y in range(1,h):
        c=np.flatnonzero(gt[y])
        if not len(c):continue
        for run in np.split(c,np.flatnonzero(np.diff(c)>1)+1):
            p=rng.uniform(0,6);left=not S[y+2,run[0]-1] if run[0] else False;right=not S[y+2,run[-1]+1] if run[-1]<w-1 else False
            for x in range(run[0]-4,run[-1]+5):
                if not 0<=x<w:continue
                ins=run[0]<=x<=run[-1]
                if not ins and not (left if x<run[0] else right):continue
                k=np.flatnonzero(R[y-1:y+13,x])
                if not len(k):continue
                f=y-1+k[0]
                if ins and f<y:f=y
                e=min(x-run[0]+4 if left else 99,run[-1]+4-x if right else 99);jag=int(np.clip(2.6+1.6*np.sin(x*.55+p)+1.3*np.sin(x*.21+p*2)+rng.uniform(-.8,1.4),0,7))+(3 if e<4 else 1 if e<7 else 0)
                for k in range(6+jag):
                    if f+k<h and (R[f+k,x] or (e<8 and k<3+jag)):a[f+k,x]=[*H("AAFF00" if k<2-(rng.random()<.25) else "55AA00" if k<4+(rng.random()<.6) else "005500"),255]
                if f+6+jag<h and R[f+6+jag,x]:a[f+6+jag,x]=[*H("550000"),255]
                if ins:surf[x]=f
    return surf
def hanging(a,m):
    "the block of masonry that hangs over the second stretch"
    S=np.zeros(a.shape[:2],bool);k=m.repeat(16,0).repeat(16,1);S[20:180,:k.shape[1]]=k;S[:20]=S[21];r=rock(S,G(5),13,8,floor=False);v=r[...,3]>0;a[v]=r[v];S=v
    xs=np.flatnonzero(S.any(0));y=int(np.flatnonzero(S[:,xs[8]])[-1]);R=random.Random(4)
    for x in range(xs[0]+1,xs[-1],1):
        if R.random()<.5:
            for k in range(R.choice([1,2,3,5,7])):
                if y+k<180 and a[y+k,x,3]==0 or k<2:a[y+k,x]=[*H("55AA00" if k%3 else "005500"),255]
def spikes(a,rng,y0,down,step,hh,ramp,w0=(5,13),base=None):
    "stalactites or stalagmites, lit from the left"
    h,w=a.shape[:2];x=-6
    while x<w+6:
        n=rng.uniform(*hh);b=rng.uniform(*w0);yb=y0 if base is None else base[int(min(max(x,0),w-1))]
        for k in range(int(n)):
            r=b/2*(1-(k/n)**.75)+.4;y=int(yb+k if down else yb-k)
            for i in range(int(-r),int(r)+1):
                X=int(x+i+np.sin(k*.2+x)*.8)
                if 0<=X<w and 0<=y<h:
                    v=(i+.5)/r+(BAY[y%4,X%4]-.5)*.7+(0.25 if k%7==0 else 0);a[y,X]=[*H(ramp[2] if v<-.45 else ramp[1] if v<.35 else ramp[0]),255]
        x+=rng.uniform(*step)
def flat(a,m,c):a[m]=[*H(c),255]
def far(w,seed):
    "the hall far behind: darkness, blue light from openings, a still lake"
    r=G(seed);a=np.zeros((PH,w,4),"u1");a[...,3]=255;Y,X=np.mgrid[:PH,:w];n=gaussian_filter(r.uniform(-1,1,(PH,w)),(9,16));n/=abs(n).max()
    l=.34-abs(Y-96)/150.+n*.45
    for cx in range(90,w+90,170):
        cx=cx+r.uniform(-30,30);cy=r.uniform(66,92);l+=.75*np.exp(-(((X-cx)/r.uniform(38,60))**2+((Y-cy)/r.uniform(26,38))**2))
    q=l+(BAY[Y%4,X%4]-.5)*.30;flat(a,q>.22,"000055");flat(a,q>.56,"0000AA");flat(a,q>.82,"0055AA");flat(a,q>1.02,"55AAFF")
    t=wave(w,30,9,seed);flat(a,Y<t[None]+(BAY[Y%4,X%4]*3),"000000");spikes(a,r,0,True,(9,24),(8,40),("000000","000000","000055"),(5,14),t);b=wave(w,150,7,seed+1);flat(a,Y>b[None],"000000")
    spikes(a,r,0,False,(16,40),(8,34),("000000","000000","000055"),(6,15),b+2);return a
def wave(w,base,amp,seed):
    R=np.random.RandomState(seed);x=np.arange(w);return base+sum(amp/(i+1)*np.sin(x*(.013*(i+1)*(1+.3*R.rand()))+R.rand()*6.3) for i in range(4))
MID=["000000","000055","555555","5555AA","AAAAFF"]
def mid(w,seed):
    "pillars and arches of blue rock"
    r=G(seed);S=np.zeros((PH,w),bool);Y,X=np.mgrid[:PH,:w];t=wave(w,34,10,seed+3);b=wave(w,152,6,seed+4);S|=(Y<t[None])|(Y>b[None]);x=r.uniform(10,60);P=[]
    while x<w:
        k=r.uniform(9,17);c=x+5*np.sin(Y[:,0]*.03+x);half=k*(1+1.3*np.exp(-np.maximum(Y[:,0]-t[int(min(x,w-1))],0)/16.)+1.1*np.exp(-np.maximum(b[int(min(x,w-1))]-Y[:,0],0)/13.))/1.;S|=abs(X-c[:,None])<half[:,None];P.append(x);x+=r.uniform(80,150)
    a=rock(S,r,12,8,MID,16.,False);v=(a[...,:3]==H("FFAA55")).all(2)&(a[...,3]>0);a[v,:3]=H("5555AA")
    dn={"AAAAFF":"5555AA","5555AA":"000055","555555":"000055","000055":"000000","000000":"000000"};c0=a[...,:3].copy();q=(Y-112)/34.+(BAY[Y%4,X%4]-.5)*.5
    for lim in(.15,.75):
        cur=a[...,:3].copy()
        for k_,v_ in dn.items():a[(q>lim)&(a[...,3]>0)&(cur==H(k_)).all(2),:3]=H(v_)
    spikes(a,r,0,True,(18,44),(8,26),("000000","000055","5555AA"),(4,10),t);return a,P
def crystal(a,x,y,rng,cols):
    for i in range(rng.integers(3,6)):
        an=np.pi/2+rng.uniform(-.75,.75);n=int(rng.uniform(7,15));w=rng.uniform(1.6,2.8);dx,dy=np.cos(an),-np.sin(an)
        for k in range(n):
            q=w*(1 if k<n*.7 else (n-k)/(n*.3))
            for j in np.arange(-q,q+.5,.5):
                X=int(x+dx*k-dy*j);Y=int(y+dy*k+dx*j)
                if 0<=X<a.shape[1] and 0<=Y<a.shape[0]:a[Y,X]=[*H(cols[0] if abs(j)>q-.5 and j>0 else cols[2] if j<-q*.3 else cols[1]),255]
def mushroom(a,x,y,h,cols):
    for k in range(h):a[y-k,x-1:x+1]=[*H("FFFFAA"),255];a[y-k,x]=[*H("AAAA55"),255]
    r=max(3,h*.62)
    for yy in range(int(r)+1):
        q=r*np.sqrt(max(0,1-(yy/(r+.5))**2))
        for i in range(int(-q),int(q)+1):
            Y=y-h-yy
            if 0<=x+i<a.shape[1]:a[Y,x+i]=[*H(cols[1] if i<q*.1 else cols[0]),255]
    for i in(-2,1):
        if r>3.5:a[y-h-2,x+i]=[*H("FFFFFF"),255]
def cave(A,pad=0):
    m=np.frombuffer(lev.mapof(0,A),"u1").reshape(-1,10).T;H_,W_=m.shape;W=W_*16;r=G(200+A)
    if pad:q=pad//16;m=np.pad(m,((0,0),(q,q)),mode="edge");m[:8,:q]=76;m[:8,-q:]=73;W+=2*pad
    solid=np.isin(m,[0,70,71,72,73,74,75,76,113,115]);gr=np.isin(m,[71,72,74]);
    full=np.array([m[y,x] in(68,69) and not solid[y,x] for y in range(10) for x in range(m.shape[1])]).reshape(10,-1)
    # the columns of masonry at the end of a cave with narrow gaps in between are all wall
    up=lambda k:np.concatenate([np.repeat(k[:1].repeat(16,1),20,0),k.repeat(16,0).repeat(16,1)])
    S=up(solid);o={}
    c=up(solid);cols=np.flatnonzero(solid.all(0));end=[x for x in range(m.shape[1]) if solid[:,x].all()]
    last=max([x for x in range(m.shape[1]) if (np.isin(m[:,x],[69]).any())]);S[:,(last+1)*16:]=True
    lv=rock(S,r);top68=up(np.isin(m,[68]))&~S;o["level"]=lv;surf=turf(lv,S,up(gr)&S,r)
    w=lambda f:int((W-320)*f)+PW+8
    o["far"]=far(w(.12),300+A);o["mid"],pil=mid(w(.38),310+A)
    # things on the back wall, which moves with the level
    b=np.zeros((PH,W,4),"u1");fl=[];y_=np.argmax(S&(np.arange(PH)[:,None]>40),0);free=~S
    ceil=[];tor=[];cry=[]
    lastx=-99
    for x in range(24,W-24,1):
        c=S[:,x];ys=np.flatnonzero(~c)
        if len(ys)<40:continue
        t=int(ys[0]);e=int(ys[-1])+1
        if t<=60 and r.random()<.045:ceil.append((x,t))
        if x-lastx>104 and free[52:92,x-10:x+11].all() and not (m[2:4,(x-8)//16:(x+8)//16+1]==31).any():tor.append((x,72));lastx=x
    v=np.zeros((PH,W,4),"u1");R=random.Random(A)
    for x,t in ceil:                                     # roots that hang from the ceiling
        n=R.randint(16,46);dx=0
        for k in range(n):
            if R.random()<.18:dx+=R.choice([-1,1])
            X=x+dx
            if 0<=X<W-1 and t+k<PH:
                v[t+k,X]=[*H("AA5500" if k%5 else "FFAA55"),255];v[t+k,X+1]=[*H("550000"),255] if k<n*.6 else v[t+k,X+1]
                if k>6 and R.random()<.16:
                    s=R.choice([-1,1]);
                    for q in(1,2):
                        if 0<=X+s*q<W:v[min(PH-1,t+k+q-1),X+s*q]=[*H("55AA00" if q==1 else "AAFF00"),255]
    for x in range(12,W-12):
        if surf[x]!=999 and surf[x-6]==surf[x]==surf[min(W-1,x+6)] and R.random()<.030:
            y=int(surf[x]);cr_=R.random()
            if cr_<.42:crystal(b,x,y+1,r,R.choice([("0055AA","55AAFF","AAFFFF"),("5500AA","AA55FF","FFAAFF"),("00AAAA","55FFAA","FFFFFF")]))
            else:mushroom(b,x,y+1,R.randint(3,8),R.choice([("AA0000","FF5500"),("AA5555","FFAA55"),("0055AA","55AAFF")]))
    o["wall"]=b;o["roots"]=v
    f=np.zeros((PH,int((W-320)*1.35)+PW+8,4),"u1");x=30;import scene
    while x<f.shape[1]:
        if R.random()<.5:scene.fern(f,x,PH+2,R.randint(11,18),r,("000000","000000","005500","55AA00"))
        else:h=R.randint(9,18);g.paste(f,g.stone(int(h*1.6),h,r,("000000","000000","550000","555500","AA5500")),x,PH+3)
        x+=R.uniform(60,190)
    o["front"]=f;drips=[(x,t,int(np.flatnonzero(S[t+4:,x])[0]+t+4) if S[t+4:,x].any() else 179) for x,t in ceil[::3]]
    if (m==70).any():
        for x in np.flatnonzero(m[9]==70):
            Y,X=np.mgrid[:PH,:W];d=np.hypot((X-(x*16+7.5))/7.5,(Y-(20+9*16+7.5))/7.5);lv[d<1.12]=[*H("550000"),255];lv[d<1]=[*H("000000"),255]
    tufts=[x for x in range(0,W) if surf[x]!=999 and R.random()<.05];bl,fw=scene.meadow(surf,tufts,[],[],A)
    return o,dict(surf=surf,blades=bl,flowers=fw,torches=tor,drips=drips,pad=pad)
if __name__=="__main__":
    from PIL import Image
    for A,p in((0,0),(2,0),(4,32),(5,32)):
        o,i=cave(A,p);pickle.dump((o,i),open("../hd/room%d.pkl"%A,"wb"));print(A,{k:v.shape[1] for k,v in o.items()},len(i["torches"]),len(i["drips"]))
