"""From the block map of a room to natural shapes: solids, back walls, openings, ground, things."""
from mat import *
import pickle,random,os,zlib,struct
from scipy.ndimage import label,find_objects,binary_dilation,binary_erosion
import blk;from blk import blocks,mapof,blkpix,tset,rgb,kinds
PH,TOP=180,20
CO=dict(k="000000",w="FFFFFF",s="AAAAAA",d="555555",r="FF0000",m="550000",b="AA5500",o="FFAA55",y="FFFF55",n="0055AA",l="55AAFF",g="55AA00",G="AAFF00",D="005500",p="FF55AA",c="AAFFFF",e="AA0000",u="555500",N="000055",B="0000AA",v="5555AA",V="AAAAFF",t="00AAAA",T="005555",O="FFAA00",Y="FFFFAA",R="FF5555",q="AA5555",P="AA55FF",K="5500AA",h="AAAA55",a="55AA55",L="55FFAA",F="FFAAAA",S="55FFFF",z="AAAA00",Z="00AA55",f="FF5500",A="55AAAA")
def spr(t,**k):
    c={**CO,**k};r=t.strip("\n").split("\n");w=max(map(len,r));a=np.zeros((len(r),w,4),"u1")
    for y,q in enumerate(r):
        for x,i in enumerate(q):
            if i in c:a[y,x]=[*H(c[i]),255]
    return a
def ix(a):
    v=(a[...,0]//85)|(a[...,1]//85)<<2|(a[...,2]//85)<<4;v=v.astype("u1");v[a[...,3]==0]=255;return v
def put(a,s,x,y):
    "s onto a, x y = upper left"
    x,y=int(round(x)),int(round(y));h,w=s.shape[:2];x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,a.shape[1]),min(y+h,a.shape[0])
    if x1<=x0 or y1<=y0:return
    q=s[y0-y:y1-y,x0-x:x1-x];k=q[...,3]>0;a[y0:y1,x0:x1][k]=q[k]
def fill(a,m,c):a[m]=[*H(c),255]
UP={}
def lighter(v,n=1):
    "a brighter tone of the same hue on the console's scale"
    v=v.astype(int);k=v.max(-1,keepdims=True)
    for _ in range(n):v=np.where(v==v.max(-1,keepdims=True),np.minimum(255,v+85),v+np.where(v.max(-1,keepdims=True)>=255,85,np.where(v>0,85,0)));v=np.minimum(v,255)
    return v.astype("u1")
def darker(v,n=1):return np.maximum(v.astype(int)-85*n,0).astype("u1")
def enh(P,pal,key,rng,outline=True,k=1.):
    "the game's own small drawing with light and shade: P = colour numbers, key = numbers that are not drawn"
    P=np.asarray(P);h,w=P.shape;m=~np.isin(P,list(key));c=pal[P].copy();dark=(c.max(2)==0)&m;l=np.zeros((h,w))
    if outline and dark.any():                            # thin black lines take a deep tone of what they enclose
        d=distance_transform_edt(np.pad(dark,1))[1:-1,1:-1];thin=dark&(d<=1.5)
        ok=m&~dark
        if ok.any() and thin.any():
            i=distance_transform_edt(~ok,return_indices=True)[1];near=c[i[0],i[1]];t=np.maximum(near.astype(int)//85-2,0);low=np.where(t.max(2,keepdims=True)>0,t,np.where(near==near.max(2,keepdims=True),1,0))*85;c[thin]=low[thin]
    v=P.astype(int)
    for q in np.unique(P[m]):
        lab,n=label(P==q)
        for i,o in enumerate(find_objects(lab),1):
            r=lab[o]==i
            if r.sum()<10:continue
            hh,ww=r.shape;Y,X=np.mgrid[:hh,:ww];e=np.pad(r,1);tl=r&~(e[:-2,1:-1]&e[1:-1,:-2]);br=r&~(e[2:,1:-1]&e[1:-1,2:])
            z=.16-.32*((X+.5)/ww*.45+(Y+.5)/hh*.55)*(min(hh,ww)>5)+np.where(tl,.5,0)-np.where(br&~tl,.5,0);l[o]+=z*r
    l+=noise((h,w),rng,1.)*.10+(by(h,w)-.5)*.5;b=(m&~dark)
    s=lighter(c);t=darker(c);c=np.where((l*k>.40)[...,None]&b[...,None],s,np.where((l*k<-.40)[...,None]&b[...,None],t,c)).astype("u1");return rgba(c,m)
def stone_block(v,r=("000000","555555","AAAAAA","FFFFFF"),moss=("55AA00","005500")):
    "a hewn block that can be smashed: worn corners, chips"
    q_=np.random.default_rng(40+v);Y,X=np.mgrid[:16,:16];n=noise((16,16),q_,1.1);n2=noise((16,16),q_,.6);q=(np.maximum(abs(X-7.5)-5.2,0)**2.2+np.maximum(abs(Y-7.5)-5.2,0)**2.2)**(1/2.2);m=q+n*.22<2.75
    e=lambda dy,dx:m&~np.roll(np.roll(np.pad(m,1),dy,0),dx,1)[1:-1,1:-1];l=.55-(X+Y-15)*.012+n2*.07+(BAY[Y%4,X%4]-.5)*.12;l=l+.42*((Y+n*.5<3.4)|(X+n*.5<3.4))*(X+Y<24)-.40*((Y+n*.5>12.4)|(X+n*.5>12.4));c=(abs(X-7.5+n*.3)<2.9)&(abs(Y-7.5+n*.3)<2.9)
    l=np.where(c,.55-.5*((X<6)|(Y<6))+.4*((X>9)|(Y>9)),l);o=g.colour(l,m,list(r),(-.2,.36,.80));w=e(-1,0)|e(0,-1);o[w]=[*H(r[0]),255];w=(e(1,0)|e(0,1))&~w;o[w]=[*H(r[1]),255]
    x,y=int(q_.integers(4,12)),3
    for k in range(int(q_.integers(4,7))):
        if m[min(15,y),x] and v!=1:o[min(15,y),x]=[*H(r[1]),255]
        y+=1;x=int(np.clip(x+q_.integers(-1,2),2,13))
    for x in range(1,15):
        if moss and (n[2,x]>.35 or v==2 and x>8):
            y=int(np.flatnonzero(m[:,x])[0])
            for k in range(1+int(q_.random()<.5)):o[y+k,x]=[*H(moss[k]),255]
    return o
CAPS={"turf":("AAFF00","55AA00","005500",5,"550000"),"moss":("55AA55","00AA00","005500",3,None),"snow":("FFFFFF","FFFFFF","AAFFFF",6,"55AAFF"),"sand":("FFFFAA","FFFF55","FFAA55",3,None),"algae":("55FFAA","00AA55","005555",4,"000055"),"swamp":("AAFF55","55AA55","005555",4,"000000"),"dust":("AAAAAA","AAAAAA","555555",1,None),"none":None}
def tops(S,clear=12):
    "where one can stand: (x, y)"
    h,w=S.shape;o=[]
    up=np.zeros_like(S);up[1:]=S[1:]&~S[:-1]
    for y,x in np.argwhere(up):
        if y>=TOP and not S[max(0,y-clear):y,x].any():o.append((int(x),int(y)))
    return o
def cap(a,S,want,rng,kind):
    "grass, snow, moss … on top of the ground, hanging over its ends"
    if kind=="tiled":return coping(a,S,want,rng)
    c=CAPS[kind]
    if c is None:return
    h,w=S.shape;A,B_,C_,th,un=c;R_=a[...,3]>0;p=rng.uniform(0,6);T=[(x,y) for x,y in tops(S,3) if want[min(h-1,y+2),x]];have=set(T)
    for x,y in T:
        e=9
        for d in range(1,6):
            if not any((x+d,y+k) in have or 0<=y+k<h and x+d<w and S[y+k,x+d] and S[max(0,y+k-3),x+d] for k in range(-3,4)):e=min(e,d-1)
            if not any((x-d,y+k) in have or 0<=y+k<h and x-d>=0 and S[y+k,x-d] and S[max(0,y+k-3),x-d] for k in range(-3,4)):e=min(e,d-1)
        if x<5 or x>w-6:e=9
        j=int(np.clip(1.6+1.6*np.sin(x*.55+p)+1.3*np.sin(x*.21+p*2)+rng.uniform(-.8,1.4),0,7)*(1 if th>3 else .5))+(3 if e<3 else 1 if e<5 else 0)
        for k in range(th+j):
            if y+k<h and S[y+k,x]:a[y+k,x]=[*H(A if k<max(1,th*.35)-(rng.random()<.25) else B_ if k<th*.7+(rng.random()<.6) else C_),255]
        if un and y+th+j<h and S[y+th+j,x]:a[y+th+j,x]=[*H(un),255]
def coping(a,S,want,rng,cols=("550000","AA0000","FF5500","FFAA55","FFFFAA")):
    "a row of half-round roof tiles along the top of a wall, sticking out a little at its ends"
    h,w=S.shape;C=[H(c) for c in cols]
    for x,y in tops(S,3):
        if not want[min(h-1,y+2),x]:continue
        u=(x%7)/7.;l=2 if u<.2 else 3 if u<.5 else 2 if u<.72 else 1
        for k in range(8):
            if y+k<h:v=l+(1 if k==0 else 0)-(1 if k>=5 else 0)-(k==7)*3;a[y+k,x]=[*C[max(0,min(4,v if u>.02 else v-1))],255]
        for k in(8,9):
            if y+k<h and S[y+k,x]:a[y+k,x]=[*C[0],255]
class Style:
    def __init__(s,W,r,sky=(),water=(),wall={},solid={},deco={},live={},ledge={},mats={},caps={},key=(),void=(0,),backs=(),name="",zone={},seed=0,holes=None,amount=.13,fringe={},under=None,crisp=(),bg={}):
        s.bg=bg
        s.crisp=set(crisp)
        s.W,s.r=W,r;s.sky=set(sky);s.water=set(water);s.mats=mats;s.caps=caps;s.live=live;s.void=set(void);s.backs=backs;s.zone=zone;s.seed=seed;s.holes=holes;s.amount=amount;s.fringe=fringe;s.under=under
        inv=lambda d:{b:n for n,v in d.items() for b in v};s.wall=inv(wall);s.solid=inv(solid);s.deco=inv(deco);s.ledge=inv(ledge)
        s.pix,_=blkpix(W,r);c,_=tset(W,r);s.cols=bytes(c);s.pal=rgb(c+c)
        s.key=set(key)
        for b in list(s.sky)[:1]:s.key|=set(np.unique(s.pix[b]).tolist())
class Ctx:
    "one room while it is built"
    pass
def grow(lab,none=-1):
    "every dot without a label takes the one of the nearest dot that has one"
    m=lab!=none
    if not m.any():return lab
    i=distance_transform_edt(~m,return_indices=True)[1];return lab[i[0],i[1]]
def warp(L,rng,k=2.4):
    h,w=L.shape;Y,X=np.mgrid[:h,:w];a=noise((h,w),rng,3.)*k*.7;b=noise((h,w),rng,3.)*k*.7;return L[np.clip(np.rint(Y+a).astype(int),0,h-1),np.clip(np.rint(X+b).astype(int),0,w-1)]
def build(st,A,**opt):
    W=st.W;m=np.frombuffer(mapof(W,A),"u1").reshape(-1,10).T&127;m=opt.get("map",m).copy();cols=m.shape[1];pad=2 if cols<20 else 0
    if pad:m=np.pad(m,((0,0),(pad,pad)),mode="edge")
    n=m.shape[1];w=n*16;rng=G(st.seed*1000+A*17+W);c=Ctx();c.st,c.m,c.w,c.pad,c.rng,c.A=st,m,w,pad*16,rng,A;c.items=[];c.movers=[];c.fr=[]
    up=lambda k:np.concatenate([np.repeat(k[:1].repeat(16,1),TOP,0),k.repeat(16,0).repeat(16,1)])      # cells -> dots, the first row goes on upwards
    px=st.pix[m].transpose(0,2,1,3).reshape(160,-1);px=np.concatenate([np.repeat(px[:1],TOP,0),px]);c.px=px
    names=sorted(set(st.solid.values())|set(st.wall.values()));base=lambda s:s.rstrip("~");NM=sorted({base(s) for s in names}|set(st.mats));c.NM=NM;idx={s:i for i,s in enumerate(NM)}
    S=np.zeros((PH,w),bool);Ls=np.full((PH,w),-1);Lw=np.full((PH,w),-1);SKY,WAT,VOID=100,101,102
    key=np.isin(px,list(st.key));cut=np.zeros((PH,w),bool)
    for b in np.unique(m):
        b=int(b);k=up(m==b)
        if b in st.solid:
            s=st.solid[b]
            if s.endswith("~"):
                ky=key
                if b in st.bg:ky=np.isin(px,np.unique(st.pix[st.bg[b]]))
                z=k&~ky;cut|=k;v=st.wall.get(st.bg.get(b));Lw[k&ky]=(WAT if st.bg.get(b) in st.water else SKY) if v is None else idx[base(v)]
            else:z=k
            S|=z;Ls[z]=idx[base(s)]
        elif b in st.wall:
            s=st.wall[b]
            if s.endswith("~"):Lw[k&~key]=idx[base(s)];Lw[k&key]=SKY
            else:Lw[k]=idx[s]
        elif b in st.water:Lw[k]=WAT
        elif b in st.sky:Lw[k]=SKY
        elif b in st.void:
            if (m==b).all(0).any() or True:S|=k;Ls[k]=99
        else:pass                                          # things: whatever is around them goes on behind them
    c.up=up;c.key=key;c.S0=S.copy()
    for y,x in np.argwhere(np.isin(m,list(st.live))):      # behind a block that can go is what lies beside it
        for d in(1,-1,2,-2,3,-3,4,-4,5,-5,6,-6):
            if 0<=x+d<m.shape[1] and int(m[y,x+d]) not in st.live and int(m[y,x+d]) not in st.solid:
                v=Lw[TOP+y*16+8,(x+d)*16+8]
                if v!=-1:Lw[TOP+y*16 if y else 0:TOP+y*16+16,x*16:x*16+16]=v;break
    for f in(opt.get("pre"),getattr(st,"pre",None)):
        if f:f(c,S,Ls,Lw,idx)
    c.S0=S.copy()
    # shapes
    T=N.soften(S,rng,None,3.0,st.amount,True)
    if cut.any():
        z=binary_dilation(cut,np.ones((3,3)),6);T=np.where(z,S,T)
        k=np.zeros_like(S)
    hard=np.isin(Ls,[idx[q] for q in st.crisp if q in idx])      # what people built of wood or fine stone keeps its edge
    if hard.any():z=binary_dilation(hard,np.ones((3,3)),2);e=noise((PH,w),rng,1.2);T=np.where(z,S&~(binary_dilation(~S,np.ones((2,2)))&(e>1.35)&~np.r_[np.ones((1,w),bool),~S[:-1]]),T)
    T[:,:3]=S[:,:3];T[:,-3:]=S[:,-3:];S=T;c.S=S
    Lw=grow(np.where(Lw==-1,-1,Lw));Lw_=Lw.copy();wall=(Lw<100)
    if wall.any() and not wall.all():
        wt=Lw==WAT;q=N.soften(wall,rng,None,3.2,.2,False)
        if wt.any():z=binary_dilation(wt,np.ones((3,3)),1);q=np.where(z&~wall,False,q)
        hard=np.isin(Lw_,[idx[q_] for q_ in st.crisp if q_ in idx])
        if hard.any():z=binary_dilation(hard,np.ones((3,3)),5);q=np.where(z,wall,q)
        wall=q;wall[:,:3]=Lw_[:,:3]<100;wall[:,-3:]=Lw_[:,-3:]<100
    zone=np.where(grow(np.where(Lw<100,-1,Lw))==WAT,2,1) if ((Lw==WAT)|(Lw==SKY)).any() else np.ones((PH,w),int)
    if st.holes and wall.any():holes(c,wall,zone,Lw,rng)
    c.zone=zone;c.wall=wall
    lay=np.zeros((PH,w,4),"u1");wl=np.zeros((PH,w,4),"u1");LS=warp(grow(Ls),rng,getattr(st,"wob",2.4));LW=warp(grow(np.where(Lw>=100,-1,Lw)),rng,getattr(st,"wob",2.4)) if wall.any() else Lw
    for q in np.unique(LW[wall]) if wall.any() else ():
        o=st.mats[NM[q]](wall,G(int(q)*7+A));k=wall&(LW==q);wl[k]=o[k]
    c.level,c.back=lay,wl;c.LS=LS
    # the solids throw a soft shadow on the wall behind them
    if wall.any():
        sh=gaussian_filter(np.roll(np.roll(S,6,0),5,1).astype(float),3.)*(1.1);sh=np.where(S,0,sh);b=by(PH,w);v=wl[...,3]>0;dn(wl,v&(sh>.30+b*.55));dn(wl,v&(sh>.72+b*.35))
    for q in np.unique(LS[S]):
        if q==99:fill(lay,S&(LS==q),"000000");continue
        o=st.mats[NM[q]](S,G(int(q)*7+A+50));k=S&(LS==q);lay[k]=o[k]
    if opt.get("mid"):opt["mid"](c)
    for kind,bl in st.caps.items():cap(lay,S,up(np.isin(m,list(bl))),rng,kind)
    # what grows or lies on the ground
    kindof={}
    for kind,bl in st.fringe.items():
        for b in bl:kindof[b]=kind
    for x,y in tops(S):
        b=int(m[min(9,(y+3-TOP)//16),x//16]);k=kindof.get(b)
        if k:c.fr.append((x,y,k))
    # things, one group of touching cells at a time
    for name in dict.fromkeys(st.deco.values()):
        bl=[b for b,q in st.deco.items() if q==name];L,_=label(np.isin(m,bl))
        for i,o in enumerate(find_objects(L),1):things(c,name,L[o]==i,o[1].start,o[0].start,o[1].stop-o[1].start,o[0].stop-o[0].start)
    if opt.get("post"):opt["post"](c)
    for a_ in(lay,wl):                                    # the room does not end in a line
        a_[:,0]=a_[:,2];a_[:,-1]=a_[:,-3]
    return c
def slopeline(st,b):
    "the line of a slope block, from its bright dots: rise, height at the left"
    p=st.pal[st.pix[b]].astype(int).sum(2);best=None;w=np.argwhere(p>=p.max()-90);r=np.random.default_rng(b)
    for _ in range(300):
        (y0,x0),(y1,x1)=w[r.integers(len(w))],w[r.integers(len(w))]
        if abs(x1-x0)<5:continue
        a=(y1-y0)/(x1-x0)
        if not .1<abs(a)<1.3:continue
        q=y0-a*x0;n=(abs(w[:,0]-a*w[:,1]-q)<1.8).sum()-abs(abs(a)-.5)*.01
        if best is None or n>best[0]:best=(n,a,q)
    return best[1:] if best else (0,0)
def slopes(blocks,solid,wall,sky,up=0.):
    "slope blocks get a clean line; above it is the sky when the neighbours say so, else the wall"
    def f(c,S,Ls,Lw,idx):
        X=np.arange(16);Y=np.arange(16)[:,None]
        for cy,cx in np.argwhere(np.isin(c.m,blocks)):
            b=int(c.m[cy,cx]);a,q=slopeline(c.st,b);body=Y>=a*X+q-up;y=TOP+cy*16;x=cx*16;o=int(c.m[cy-1,cx]) if cy else -1
            open_=o in c.st.sky or cy==0 or b in sky;S[y:y+16,x:x+16]=body;Ls[y:y+16,x:x+16]=np.where(body,idx[solid],-1);Lw[y:y+16,x:x+16]=np.where(body,-1,100 if open_ else idx[wall])
    return f
PAINT={}
def paints(*n):
    def f(q):
        for k in n:PAINT[k]=q
        return q
    return f
def things(c,name,mask,cx,cy,cw,ch):
    f=PAINT.get((c.st.W,c.st.r,name)) or PAINT.get(name)
    if f:return f(c,mask,cx*16,TOP+cy*16,cw*16,ch*16)
    own(c,mask,cx*16,TOP+cy*16,cw*16,ch*16,c.back if not name.endswith("!") else c.level)
def own(c,mask,x,y,w,h,to=None,key=None,**k):
    "the game's own drawing of this thing, shaded"
    k_=mask.repeat(16,0).repeat(16,1);P=c.px[y:y+h,x:x+w];o=enh(P,c.st.pal,c.st.key if key is None else key,c.rng,**k);o[~k_]=0;put(c.back if to is None else to,o,x,y);return o
def holes(c,wall,zone,Lw,rng):
    "openings in the back wall that nobody cut: through them one sees far away"
    n,rx,ry,z,*arch_=c.st.holes;w=c.w;free=np.array([[c.m[y,x] in c.st.wall for x in range(w//16)] for y in range(10)]);S=c.S;hi=getattr(c.st,'holein',None);free=free if hi is None else np.isin(c.m,[b_ for b_,n_ in c.st.wall.items() if n_ in hi]);Y,X=np.mgrid[:PH,:w];last=-999;ok=c.up(free)&~binary_dilation(S,np.ones((3,3)),4)
    x=rng.uniform(40,90)
    while x<w-50:
        best=None
        for cy in range(48,140,6):
            a,b=rng.uniform(*rx),rng.uniform(*ry);x0,x1,y0,y1=int(x-a),int(x+a),int(cy-b),int(cy+b)
            if x0<4 or x1>w-4 or y0<24 or y1>172:continue
            f=ok[y0:y1,x0:x1].mean()
            if f>.985 and (best is None or a*b>best[2]*best[3]):best=(x,cy,a,b)
        if best:
            cx,cy,a,b=best;q=((X-cx+noise((1,w),rng,(0,5))*1.5)/a)**2+((Y-cy+noise((PH,1),rng,(5,0))*1.8)/b)**2+noise((PH,w),rng,3.5)*.10
            if arch_:q=np.maximum((abs(X-cx)/a)**2,np.where(Y<cy,((X-cx)/a)**2+((Y-cy)/b)**2,(Y-cy)/b))+noise((PH,w),rng,3.5)*.05
            k=(abs(X-cx)<a*1.5)&(abs(Y-cy)<b*1.5)&(q<1);wall[k]=False;zone[k]=z;x+=a+rng.uniform(*n)
        else:x+=16
