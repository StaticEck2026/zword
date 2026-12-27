# paints the new rink over the game's own layout, dot for dot
import numpy as np,sys
from scipy.ndimage import gaussian_filter,label
sys.path.insert(0,"art")
from font import *
z=np.load("art/rink0.npz")
B4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
def bay(h,w):return np.tile(B4,(h//4+1,w//4+1))[:h,:w]
C=lambda *v:np.array(v,float)
def ramp(L,cols):
    n=len(cols)-1;k=np.clip(L,0,.9999)*n;i=np.floor(k+(bay(*L.shape)-.5)*.5+.5).astype(int).clip(0,n);return np.array(cols,float)[i]
ICE=[(104,164,204),(130,186,218),(156,206,230),(182,224,241),(208,240,250),(236,252,255)]
CX,RX,CY,RY,WX,WY=122,68,136,66,20,39   # the corner: centre, half sizes, and how far boards and glass reach outwards
def shape(H,W):
    """for every dot: how far out from the foot of the boards (0 foot, 1 top of the glass), and where along them"""
    Y,X=np.mgrid[:H,:W].astype(float);R=X>191.5;x=np.where(R,383-X,X)
    lo,hi=np.full((H,W),-.99),np.full((H,W),6.)
    dx,dy=np.maximum(CX-x,0),np.maximum(CY-Y,0)
    for _ in range(30):
        f=(lo+hi)/2;q=(dx/(RX+WX*f).clip(1e-3))**2+(dy/(RY+WY*f).clip(1e-3))**2;lo=np.where(q>1,f,lo);hi=np.where(q>1,hi,f)
    f=(lo+hi)/2;f=np.where(x>=CX,(CY-RY-Y)/WY,np.where(Y>=CY,(CX-RX-x)/WX,f))
    th=np.arctan2(dy/(RY+WY*f).clip(1e-3),dx/(RX+WX*f).clip(1e-3)+1e-9);ny=np.where(x>=CX,1,np.where(Y>=CY,0,np.sin(th)))**2
    q=np.linspace(0,np.pi/2,400);arc=np.r_[0,np.cumsum(np.hypot(np.diff(RX*np.cos(q)),np.diff(RY*np.sin(q))))];A=arc[-1]
    s=np.where(Y>=CY,-(Y-CY),np.where(x>=CX,A+x-CX,np.interp(th,q,arc)))   # nought where the corner starts
    zone=np.where(Y>=CY,np.where(R,2,0),np.where(x>=CX,1,3))
    return f,s,ny,zone,R,x
def strip(n,items,length):
    """one straight run of adverts: 14 rows, the bottom one first"""
    A=np.zeros((14,length,3));A[:]=C(228,236,244);A[0]=C(150,164,184);A[12]=C(38,78,168);A[13]=C(120,166,236)
    P=[]
    for i in items:
        t,ic,bg,fg,ico=ADS[i%len(ADS)];m=words(t,True);k=icon(ic);P.append((m,k,bg,fg,ico,m.shape[1]+(17 if n==14 else 5)))
    gap=(length-sum(p[5] for p in P))/(len(P)+1);assert gap>=0,(items,gap);x=gap
    for m,k,bg,fg,ico,w in P:
        a=int(round(x));x+=w+gap;q=A[:,a:a+w];lo,hi=(1,12) if n==14 else (1,10);q[lo:hi]=C(*bg);q[lo]*=.72;q[hi-1]=q[hi-1]*.75+60;q[lo:hi,0]*=.7;q[lo:hi,-1]*=.7
        b=3 if n==14 else 2
        def lay(mm,xx,col):
            for r in range(7):q[b+6-r,xx:xx+mm.shape[1]][mm[r]]=C(*col)
        if n==14:lay(k,4,ico);lay(m,12,fg)
        else:lay(m,3,fg)
    return A.clip(0,255)
def slim(items,length):
    """a run of adverts on a side: seen from high up only seven rows are left of the fourteen"""
    A=np.zeros((7,length,3));A[:]=C(228,236,244);A[0]=C(160,174,194);A[5]=C(236,242,248);A[6]=C(62,108,196);P=[]
    for t in items:
        _,ic,bg,fg,ico=next(a for a in ADS if t in a[0]);m=np.repeat(words(t,False),3,1);P.append((m,bg,fg,m.shape[1]+8))
    gap=(length-sum(p[3] for p in P))/(len(P)+1);assert gap>=0,(items,gap);x=gap
    for m,bg,fg,w in P:
        a=int(round(x));x+=w+gap;q=A[:,a:a+w];q[0:6]=C(*bg);q[0]*=.66;q[:6,0]*=.7;q[:6,-1]*=.7
        for r in range(5):q[5-r,4:4+m.shape[1]][m[r]]=C(*fg)
    return A.clip(0,255)
def paint(side):
    I=z[side][:680];H,W=I.shape;rng=np.random.default_rng(94);Y,X=np.mgrid[:H,:W];pal=z["pal"].astype(float)
    lb,rb=(210,490),(270,440)
    if side=="back":lb,rb=rb,lb
    f,s,ny,zone,R,x=shape(H,W);low=Y>=600
    l,_=label(np.isin(I,(0,1,2,8,9,10,11,13,15,4))&(Y>=596)&(X>54)&(X<329)&(Y<666));
    from scipy.ndimage import binary_fill_holes
    # the near end keeps the game's outline: everything above its white-grey rim is ice seen through glass
    ends=[];rim=np.zeros((H,W),bool);nearice=np.zeros((H,W),bool)
    for c in range(48,336):
        col=I[596:680,c];b=np.isin(col,(3,5,6,7,12));k=[i for i in range(20,84) if b[i]and (i+1>=84 or b[i+1] or not np.isin(col[i+1:],(0,2)).any())]
        a=[i for i in k if not np.isin(col[i+1:],(0,2)).any()]
        ends.append((c,596+a[0],596+a[-1]) if a and a[-1]>a[0]+1 else None)
    good=[e for e in ends if e];gx=[e[0] for e in good]
    for c in range(48,336):
        a,b=(int(round(np.interp(c,gx,[e[i] for e in good]))) for i in (1,2));rim[a:b+1,c]=True;nearice[596:a,c]=True
    side_=low&(f>=0)&(f<.5)&(Y<632)&~np.isin(I,(4,14));rim&=~side_&~((np.minimum(X,383-X)<57)&(Y<620))
    inside=np.where(low,nearice&(f<0),f<0)&~rim
    pool=np.zeros((H,W))
    for cy in range(120,680,64):
        for cx in (118,192,266):pool+=np.exp(-(((X-cx)/30.)**2+((Y-cy)/17.)**2))
    soft=gaussian_filter(rng.normal(size=(H,W)),(26,14));soft/=soft.std();fine=gaussian_filter(rng.normal(size=(H,W)),(1.2,5));fine/=fine.std()
    L=.42+.36*pool+.035*soft+.02*fine
    away=np.where(low,40,np.where(ny>0,-f*(WX+(WY-WX)*ny),-f*WX));L-=.26*(1-np.clip(away/24,0,1))**2
    marks=np.zeros((H,W))
    for _ in range(420):
        px,py=rng.uniform(56,328),rng.uniform(74,660);a=rng.uniform(0,6.283);c=rng.normal(0,.03);n=int(rng.uniform(10,58));v=rng.choice([.2,.2,.12,-.14])
        for i in range(n):
            if 0<=int(py)<H and 0<=int(px)<W and rng.random()<.86:marks[int(py),int(px)]=v
            px+=np.cos(a);py+=np.sin(a)*.8;a+=c
    L=L+marks;ice=ramp(L,ICE);tone=np.clip(L,0,1)[...,None]
    def under(mask,dark,light,k):
        c=C(*dark)*(1-tone)+C(*light)*tone;ice[mask]=ice[mask]*(1-k)+c[mask]*k
    crease=np.isin(I,(13,15))&(np.abs(X-192)<46)&((Y<140)|(Y>596))
    under(crease,(48,112,196),(128,196,246),.8)
    line=np.isin(I,(11,13,15))&~crease;under(line,(26,62,150),(86,136,222),.9);under((I==11)&~crease,(20,50,136),(48,96,196),.95)
    # the old drawing's white streaks cut the lines: close the gaps
    I=I.copy()
    for y in range(80,660):
        q=np.nonzero(np.isin(I[y,60:324],(9,10)))[0]+60
        if len(q)>110 and not 340<y<400:I[y,q[0]:q[-1]]=np.where(np.isin(I[y,q[0]:q[-1]],(1,2,3,8)),np.where(np.arange(q[0],q[-1])%2,9,10),I[y,q[0]:q[-1]])
        q=np.nonzero(np.isin(I[y,60:324],(9,10)))[0]+60
        for a,b in zip(q[:-1],q[1:]):
            if 1<b-a<=9 and np.isin(I[y,a+1:b],(1,2)).any() and (np.isin(I[y,max(a-6,0):a+1],(9,10)).sum()>=4 or np.isin(I[y,b:b+7],(9,10)).sum()>=4):I[y,a+1:b]=np.resize(I[y,a-1:a+1],b-a-1)
        q=np.nonzero(I[y,60:324]==11)[0]+60
        for a,b in zip(q[:-1],q[1:]):
            if 1<b-a<=9 and np.isin(I[y,a+1:b],(1,2)).any() and len(q)>100:I[y,a+1:b]=np.resize(I[y,a-1:a+1],b-a-1)
    under(np.isin(I,(9,10)),(170,40,58),(232,108,118),.85);under(I==10,(140,18,38),(206,44,62),.95)
    def onice(t,cx,cy,col,k=.62):
        m=words(t,True);h,w=m.shape;y,x_=int(cy-h/2),int(cx-w/2);sub=np.zeros((H,W),bool);sub[y:y+h,x_:x_+w]=m;c=C(*col)*(.72+.38*tone);ice[sub]=ice[sub]*(1-k)+c[sub]*k
    for a,b,cx,cy,col in (("ZIZZLE","COLA",104,331,(190,30,46)),("WOBBLE","AIR",280,409,(24,64,150)),("MOOSE","TYRES",104,409,(40,44,60)),("SNORF","SOAP",280,331,(28,110,170))):onice(a,cx,cy-5,col);onice(b,cx,cy+5,col)
    out=ice.copy()
    # boards
    bench=((X<192)&(Y>lb[0])&(Y<lb[1]))|((X>=192)&(Y>rb[0])&(Y<rb[1]));reach=WX+(WY-WX)*ny;fb=.35+.016*ny
    # a dot's row up the boards, counted from the foot
    r=np.floor(f*reach+1e-6).astype(int);nb=np.round(fb*reach).astype(int)
    face=(f>=0)&(r<nb)&~low|side_&(r<nb);lean=s-39*np.maximum(f,0)*(1-ny);u=np.where(ny>.999,r,np.round((r+.5)*(14/np.maximum(nb,1))-.5).astype(int)).clip(0,13)
    plain=np.array([(150,164,184),(228,236,244),(236,242,248),(236,242,248),(214,60,72),(214,60,72),(236,242,248),(38,78,168),(38,78,168),(236,242,248),(228,236,244),(220,228,238),(38,78,168),(120,166,236)],float)
    board=plain[u]
    def put(A,mask,at):
        k=at[mask];ok=(k>=0)&(k<A.shape[1]);t=np.zeros((H,W),bool);t[mask]=ok;v=u[mask].copy()
        if len(A)==7:v=r[mask].clip(0,6)
        board[t]=A[v[ok],k[ok]]
    q=1 if side=="front" else 4;pair=(2,6) if side=="front" else (7,10)
    put(strip(14,pair,140),(zone==1),X-122)
    def sidead(right,y0,y1,items):
        F=Y+2*r;m=(zone==(2 if right else 0))&(F>=y0)&(F<y1)&face;put(slim(items,y1-y0),m,np.where(right,F-y0,y1-1-F))   # what is higher up stands further out and further up the picture
    L2=((138,209,("MITT",)),(491,600,("ZIZZLE",))) if side=="front" else ((138,269,("SNORF",)),(441,600,("SODA","HONK")))
    R2=((138,269,("MOOSE",)),(441,600,("HONK","SOAP"))) if side=="front" else ((138,209,("DOZY",)),(491,600,("WOBBLE",)))
    for a in L2:sidead(False,*a)
    for a in R2:sidead(True,*a)
    b=bench&face;board[b]=np.array([(150,164,184),(222,230,240),(236,242,248),(214,60,72),(236,242,248),(38,78,168),(120,166,236)],float)[r.clip(0,6)][b]
    scuff=(rng.random((H,W))<.05)&face&(u>0)&(u<6);board[scuff]*=.74
    out[face]=board[face]
    lw=low&(Y>=620);foot=((r==-1)&~lw|(r==-2)&~lw&(ny<.6));out[foot]=C(226,182,48);out[(r==-2)&foot|(r==-1)&(ny>=.6)&~lw]=C(196,148,34)
    return dict(lean=lean,I=I,out=out,inside=inside&~foot,rim=rim,face=face,foot=foot,f=f,r=r,nb=nb,reach=reach,s=s,ny=ny,zone=zone,bench=bench,low=low,board=board,X=X,Y=Y,R=R,rng=rng,pal=pal,L=L)
