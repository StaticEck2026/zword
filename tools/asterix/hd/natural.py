"""Rough, rounded outlines: nothing that grew or crumbled has a ruler-straight edge."""
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
H=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],"u1");BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
def noise(shape,rng,s):n=gaussian_filter(rng.normal(size=shape),s,mode="nearest");return n/(n.std()+1e-9)
def soften(S,rng,bump=None,sigma=3.4,amount=.16,floor=True):
    "S: the shape in straight blocks. Corners become round, edges uneven by up to 4 dots; where one can stand, the height stays"
    P=16;Q=np.pad(S,P,mode="edge");B=gaussian_filter(Q.astype(float),sigma)[P:-P,P:-P];n=.6*noise(S.shape,rng,(3.2,2.2))+.55*noise(S.shape,rng,(7,3))+.35*noise(S.shape,rng,1.0)
    v=B-.5+amount*n
    if bump is not None:v=v+bump
    d_in=distance_transform_edt(Q)[P:-P,P:-P];d_out=distance_transform_edt(~Q)[P:-P,P:-P];o=np.where(d_in>5.5,True,np.where(d_out>4.5,False,v>0))
    if floor:
        h,w=S.shape;up=np.zeros_like(S);up[1:]=S[1:]&~S[:-1]
        for y in range(1,h):
            c=np.flatnonzero(up[y])
            if not len(c):continue
            for run in np.split(c,np.flatnonzero(np.diff(c)>1)+1):
                a,b=run[0],run[-1];left=a>0 and not S[min(y+2,h-1),a-1];right=b<w-1 and not S[min(y+2,h-1),b+1]
                for x in run:
                    e=min(x-a if left else 99,b-x if right else 99);drop=(4,2,1,1)[e] if e<4 else 0
                    o[max(0,y-6):y+drop,x]=False;o[y+drop:min(h,y+8),x]=S[y+drop:min(h,y+8),x]
                for s,x0 in((-1,a),(1,b)):
                    if (left if s<0 else right):
                        for k in range(1,5):
                            x=x0+s*k
                            if 0<=x<w:o[max(0,y-6):min(h,y+4+k*2),x]=False
    return o
def swap(a,m,pairs):
    c=a[...,:3].copy()
    for k,v in pairs.items():a[m&(c==H(k)).all(2),:3]=H(v)
LIGHT={"AA5500":"FFAA55","550000":"AA5500","555500":"AA5500","FF5500":"FFAA55","AAAAAA":"FFFFFF","555555":"AAAAAA"}
DARK={"FFAA55":"AA5500","AA5500":"550000","FF5500":"550000","555500":"550000","AAAAAA":"555555","FFFFFF":"AAAAAA"}
DARKG={"AAFF00":"55AA00","55AA00":"005500"}
def banks(a,top,rng):
    "earth walls of the forest: crumbling edges instead of straight ones, the turf bends down over them. top: height of the ground"
    h,w=a.shape[:2];t=np.where(top==999,h+30,np.minimum(top,900)+20).astype(int);src=a.copy();Y=np.arange(h)[:,None];S=Y>=t[None];E=[]
    for x in range(1,w):
        if abs(t[x]-t[x-1])>10:E.append((x,1 if t[x]<t[x-1] else -1))                    # +1: the wall looks to the left
    for x in range(w):                                    # walls that reach the ceiling go on up to the edge of the picture
        if t[x]<=22:
            for y in range(0,30):src[y,x]=src[30+(y*7+x*3)%60 if src[30+(y*7+x*3)%60,x,3] else 40,x]
            a[:30,x]=src[:30,x];t[x]=-40
    S=Y>=t[None]
    if t[-1]==-40:                                        # the end of the room: no edge
        for x in range(w-9,w):a[:,x]=src[:,2*(w-10)-x];src[:,x]=a[:,x]
    V=S.copy();N=soften(S,rng,None,3.,.17);by=np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
    for i,(x,s) in enumerate(E):
        hi=max(-40,min(t[x],t[x-1]));lo=max(t[x],t[x-1]);others=[abs(q-x) for q,_ in E if q!=x and (q-x)*s>0];wide=min(others) if others else 99;y0=max(0,hi-4);y1=min(h,lo+3)
        col=[(d,(x+d if s>0 else x-1-d)) for d in range(-5,9)]
        for d,q in col:
            if not 0<=q<w:continue
            sd=min(16-d,max(9,wide-9)) if wide<30 else 16-d;so=x+sd if s>0 else x-1-sd;so=min(max(so,0),w-1);n=N[y0:y1,q]
            first=np.flatnonzero(n);
            if not len(first):
                if d>=0:a[y0:y1,q]=0
                continue
            f=y0+first[0];drop=max(0,f-hi) if hi>0 else 0
            for y in range(y0,y1):
                if y>=lo-1 and d<0:continue
                if N[y,q]:
                    ys=min(h-1,max(0,y-drop+ (0 if hi>4 else 0)));a[y,q]=src[ys,so]
                    if a[y,q,3]==0:a[y,q]=[*H("AA5500"),255]
                elif d>=0 and y<lo-1 or d<0:
                    a[y,q]=0
        # light on the left, shade on the right
        for y in range(y0,y1):
            r=[q for d,q in col if 0<=q<w and N[y,q] and not (d<0 and y>=lo-1)]
            if not r:continue
            e=min(r) if s>0 else max(r)
            for k in range(8):
                q=e+k*s
                if not 0<=q<w or a[y,q,3]==0:continue
                lim=(1.0-k/3.4 if s>0 else 1.22-k/6.5)
                if lim>by[y,q] :
                    m=np.zeros((1,1),bool)|True;c=a[y:y+1,q:q+1];g=int(c[0,0,1])>int(c[0,0,0]);swap(c,m,(LIGHT if s>0 else DARK) if not g else ({} if s>0 else DARKG))
            if s<0 and a[y,e,1]<=a[y,e,0]:a[y,e]=[*H("550000"),255]
    return N
def strips(im,top,W):
    "grass that runs on in front of walls and ledges: (first, last, height) in lines of the room"
    b=(im==[170,255,0]).all(2);h=b.shape[0];run=np.zeros((h,W),bool)
    for y in range(h-4):run[y]=b[y]&b[y+1]&b[y+2]&(~b[y-1] if y else True)
    o=[]
    for y in range(h):
        x=0
        while x<W:
            if run[y,x] and (top[x]==999 or y>top[x]+9):
                a=x
                while x<W and run[max(0,y-1):y+2,x].any():x+=1
                if x-a>=12:o.append((a,x-1,y))
            x+=1
    return o
def pave(a,seg,surf,rng):
    "draws those strips: the turf of the nearest open ground goes on, the wall behind gets a dark foot"
    h,w=a.shape[:2];s2=np.full(w,999);src=a.copy();by=np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
    good=[x for x in range(8,w-8) if surf[x]!=999 and (surf[x-4:x+5]==surf[x]).all() and surf[x]<h-13];runs=[];k=0
    for x in good:
        if runs and x==runs[-1][1]+1:runs[-1][1]=x
        else:runs.append([x,x])
    r0=max(runs,key=lambda r:r[1]-r[0])
    for x0,x1,y in seg:
        y=y+20
        for x in range(x0,x1+1):
            n=r0[1]-r0[0];q=(x*1)%(2*n);q=r0[0]+(q if q<n else 2*n-q);g=surf[q];e=min(x-x0 if x0>0 and abs(int(surf[x0-1])-y)>2 else 9,x1-x if x1<w-1 and abs(int(surf[min(w-1,x1+1)])-y)>2 else 9);dr=(3,1,1)[e] if e<3 else 0
            for k in range(-1,40):
                if y+k+dr>=h or g+k>=h:break
                c=src[g+k,q] if g+k<h else None
                if k>=0 and c[3]:
                    green=c[1]>c[0]
                    if green or k<13:a[y+k+dr,x]=c
            for k in range(1,9):
                yy=y-k+dr
                if a[yy,x,3] and a[yy,x,0]>=a[yy,x,1] and 1.05-k/8.>by[yy,x]:swap(a[yy:yy+1,x:x+1],np.ones((1,1),bool),DARK)
            s2[x]=y+dr
    return s2
def merge(seg,top):
    o=[]
    for a,b,y in seg:
        xs=[x for x in range(a,b+1) if top[x]<y-9]
        if len(xs)<12:continue
        for q in o:
            if abs(q[2]-y)<2 and xs[0]<=q[1]+34 and xs[-1]>=q[0]-34:q[0]=min(q[0],xs[0]);q[1]=max(q[1],xs[-1]);break
        else:o.append([xs[0],xs[-1],y])
    for q in o:                                           # as far as the open ground of the same height
        for k in range(1,22):
            if q[0]-k>0 and abs(int(top[q[0]-k])-q[2])<4:q[0]-=k-1;break
        for k in range(1,22):
            if q[1]+k<len(top) and abs(int(top[q[1]+k])-q[2])<4:q[1]+=k-1;break
    return o
def door(a,x,y,rng,w=32,hh=48):
    "an old oak door in a frame of field stones; x, y: left, bottom"
    h,W=a.shape[:2];Y,X=np.mgrid[:h,:W];dx=(X-(x+w/2-.5))/(w/2.-1);t=y-hh
    inn=(Y<y)&(abs(dx)<1)&(Y>=t+3+7*np.clip(abs(dx),0,1)**2.4);fr=(Y<y+1)&(abs((X-(x+w/2-.5))/(w/2.+6))<1)&(Y>=t-6+11*np.clip(abs(X-(x+w/2-.5))/(w/2.+6),0,1)**2.2)&~inn
    a[fr]=[*H("000000"),255]
    # stones of the frame
    pts=[]
    for s in(-1,1):
        yy=y-3.
        while yy>t+9:pts.append((x+w/2-.5+s*(w/2+2.6+rng.uniform(-.6,.6)),yy,rng.uniform(3.4,4.4),rng.uniform(2.9,3.7)));yy-=rng.uniform(6.2,7.4)
    for k in np.linspace(-1,1,6):pts.append((x+w/2-.5+k*(w/2-1),t-1.5+8*abs(k)**2.4+rng.uniform(-.5,.5),4.1,3.6))
    for cx,cy,rx,ry in pts:
        d=((X-cx)/rx)**2+((Y-cy)/ry)**2;l=-(X-cx)/rx*.5-(Y-cy)/ry*.8+rng.uniform(-.25,.25)+(BAY[Y%4,X%4]-.5)*.5
        for lim,c in((-9,"555555"),(-.35,"AAAAAA"),(.62,"FFFFFF")):a[(d<1)&(l>lim)]=[*H(c),255]
        a[(d>=1)&(d<1.35)&fr&(Y>cy)]=[*H("550000"),255]
    a[inn]=[*H("AA5500"),255];n=noise((h,W),rng,(5,.5))
    a[inn&(n>1.0)]=[*H("FFAA55"),255];a[inn&(n<-.9)]=[*H("550000"),255]
    for k,px_ in enumerate((7,14,21,27)):
        q=X==x+px_;a[inn&q]=[*H("550000"),255];q=X==x+px_+1;a[inn&q&(n>-.4)]=[*H("FFAA55"),255]
    a[inn&(dx>.62)&(BAY[Y%4,X%4]<.6)]=[*H("550000"),255];a[inn&(Y<t+9+5*abs(dx)**2)&(BAY[Y%4,X%4]<.7)]=[*H("550000"),255]
    for by_ in(t+15,y-11):
        q=inn&(Y>=by_)&(Y<by_+4);a[q]=[*H("555555"),255];a[q&(Y==by_)]=[*H("AAAAAA"),255];a[q&(Y==by_+3)]=[*H("000000"),255]
        for k in(3,11,19,27):a[by_+1:by_+2,x+k:x+k+2]=[*H("FFFFFF"),255]
    lx,ly=x+18,t+21;P=["..yyyyy..",".yYYYYYo.",".yYkkkYo.",".yYkkkYo.",".yYYkYYo.",".yYYkYYo.",".yYkkkYo.",".oYYYYYo.","..ooooo.."]
    for j,r in enumerate(P):
        for i,c in enumerate(r):
            if c!=".":a[ly+j,lx+i]=[*H({"y":"FFFFAA","Y":"FFAA00","k":"000000","o":"AA5500"}[c]),255]
    leaf=a[t:y,x:x+w].copy();leaf[~inn[t:y,x:x+w]]=0
    # what one sees when it is open: a passage with a few steps, light from far below
    a[inn]=[*H("000000"),255];q=inn&(BAY[Y%4,X%4]>.35+np.hypot((X-(x+w/2)),(Y-(t+26))*.7)/16.);a[q]=[*H("550000"),255]
    for k in range(4):
        q=inn&(Y==y-3-k*5)&(abs(X-(x+w/2-.5))<w/2-2-k*2);a[q]=[*H(("AA5500","550000","550000","000000")[k]),255];a[inn&(Y==y-2-k*5)&(abs(X-(x+w/2-.5))<w/2-2-k*2)&(BAY[Y%4,X%4]>.4)]=[*H("550000"),255]
    return leaf
