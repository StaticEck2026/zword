"""Level 1: the enchanted forest and the dens under it."""
from base import *
import cave
TREE=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15];LEAF=[17,18,19,20,21,22,23,24,25,26,27,28,29,30,31];BUSH=[32,33,34,37,40,41,44]
EARTH=[35,36,45,50,51,55,56,57,58,59,60,64,70,71,74,75,76,77,78,79,81,82]
MOSSY=("000000","550000","555500","AAAA55","FFFFAA");DEN=("000000","000000","550000","550000","AA5500");DEEP=("000000","000055","550055","5555AA","AA55AA")
def earth(S,r):
    "round field stones packed in clay, moss in the joints"
    o=rock(S,r,("000000","550000","555500","AAAA00","FFFF55"),13,10,46.,.50);h,w=S.shape;n=noise((h,w),r,(2.2,3.4));m=S&(n>1.25)&(depth(S,1)<30);l=.5+noise((h,w),r,1.)*.2-(depth(S,1)-6)/40.;q=ramp(l,("005500","005500","55AA00","AAFF00"),(.2,.5,.85),.3);o[m]=np.dstack([q,np.full((h,w),255,"u1")])[m]
    v=S&(noise((h,w),r,.9)>2.1);o[v,:3]=H("FFFFAA");return o
def den(S,r):return rock(S,r,DEN,16,11,90.,.10,.9)
def deepden(S,r):return rock(S,r,DEEP,15,12,90.,.02,.9)
MATS=dict(earth=earth,den=den);MATS2=dict(earth=earth,den=deepden)
def slope_(c,S,Ls,Lw,idx):
    X=np.arange(16);Y=np.arange(16)[:,None]
    for y,x in np.argwhere(np.isin(c.m,[42,67])):
        t=Y>=X;yy=TOP+y*16;xx=x*16;b=int(c.m[y,x]);S[yy:yy+16,xx:xx+16]=t;Ls[yy:yy+16,xx:xx+16]=np.where(t,idx["earth"],-1);Lw[yy:yy+16,xx:xx+16]=np.where(t,-1,100 if b==42 else idx["den"])
def mk(mats,number):
    st=Style(0,0,sky=[0]+TREE+LEAF+BUSH,wall={"den":[47,61,62,63]},solid={"earth":EARTH+[43,69,42,67]},deco={"trunk":[2]},live={46:"boulder",54:"boulder"},mats=mats,caps={"turf":[35,42,45,71]},fringe={"grass":[35,42,45,71],"moss":[36,64,50,51,58,70,81,82]},backs=("wood","den"),seed=71,holes=((26,90),(24,46),(18,34),2),name="forest")
    st.deco={};st.wall[49]="den";st.wall[72]="den";st.pre=slope_;st.number=number;return st
STYLES=[mk(MATS,0),mk(MATS2,1)]
def style(A):return STYLES[A==2]
def trunk(c,x,y0,y1,w,r):
    "x: middle, y0 y1: top and foot; the roots spread over the ground and into it"
    t=g.bark(w,y1-y0+7,r,flare=15,ramp=("550000","550000","AA5500","AA5500","FFAA55"),knots=2,fd=7.);g.paste(c.back,t,x,y1+3)
    W=c.level.shape[1]
    # roots in the earth below, seen where the ground is cut open
    for i in range(9):
        q=x+r.uniform(-20,20);vx=(q-x)*.055+r.uniform(-.25,.25);n=int(r.integers(12,26));k=r.uniform(1.,2.2)
        for j in range(n):
            q+=vx+r.uniform(-.5,.5);k*=.955;yy=y1+9+j
            for d in range(-int(k),int(k)+1):
                X=int(q+d)
                if yy<PH and 0<=X<W and c.S[yy,X]:c.level[yy,X]=[*H("FFAA55" if d<0 else "AA5500" if d==0 or k>1.4 else "550000"),255]
    ys=np.arange(max(0,y1-30),y1);return t
def branch(c,x,y,w,s,r):
    "a branch one can stand on: grows out of the trunk at x to the side s"
    n=w
    for i in range(-4,n):
        X=int(x+s*i);k=max(2.,6.-i*4./n)+(2.5 if i<3 else 0);sag=0
        for j in range(int(k)):
            if 0<=X<c.w:c.level[y+j,X]=[*H("FFAA55" if j==0 else "FFAA00" if j<k*.4 else "AA5500" if j<k*.75 else "550000"),255]
        if i>5 and r.random()<.16 and i<n-3:
            for q in range(int(r.integers(3,9))):
                X2=X+int(s*q*.5);Y2=y+int(k)+q
                if 0<=X2<c.w:c.level[Y2,X2]=[*H("AA5500" if q%3 else "FFAA55"),255]
        if i==n-1 or i>8 and r.random()<.07:
            b=g.leaves(15,9,g.crownballs(15,11,r,7),g.SUN,r,3.,2.4,outline="005500");swing(c,b,X-7,y+int(k)-1,8.,1)
def crown(c,mask):
    "the roof of leaves: in layers, the lower ones brighter, light falls through"
    r=c.rng;w=c.w;low=np.full(w,-1.)
    for x in range(mask.shape[1]):
        y=np.flatnonzero(mask[:,x])
        if len(y):low[x*16:x*16+16]=TOP+(y[-1]+1)*16-7
    if (low<0).all():return
    k=low>=0;q=gaussian_filter(np.where(k,low,0.),7)/np.maximum(gaussian_filter(k.astype(float),7),1e-3);cov=gaussian_filter(k.astype(float),5)>.42;q=np.where(cov,q,-1)
    h_,a_=sway(c);hh=int(max(low))+14
    def heap(ramp,drop,rad,step,amb,out,to,amt,seed,deep=999,luck_=1.):
        r=G(seed+c.A*7);B=[];k=0;y=float(max(low))+4
        while y>-rad[1]:
            for x in np.arange(-6+(k%2)*step*.5,w+10,step):
                X=int(np.clip(x+r.uniform(-.3,.3)*step,0,w-1));yy=y+r.uniform(-.35,.35)*step
                e=q[X]-drop+3.*np.sin(X*.05+seed)
                if q[X]>0 and e-deep<yy<e and r.random()<luck_:B.append((X,yy,r.uniform(*rad)))
            y-=step*.62;k+=1
        if not B:return
        r.shuffle(B);B.sort(key=lambda b:b[1]+r.uniform(-3,3));s=g.leaves(w,hh,B,ramp,r,4.2,3.1,outline=out,amb=amb,rough=.34);v=s[...,3]>0;to[:hh][v]=s[v]
        if amt:a_[:hh][v]=amt
    heap(["005500","005500","005500","005500","00AA00"],11,(10,16),15,-.10,None,c.back,0,1)
    heap(["005500","005500","00AA00","55AA00","AAFF00"],15,(10,17),19,-.14,"005500",h_,1,2)
    heap(["005500","005500","55AA00","55AA00","AAFF00"],20,(11,19),27,-.02,"005500",h_,1,3,luck_=.8)
    heap(["005500","55AA00","55AA00","AAFF00","FFFF55"],24,(9,14),34,-.02,"005500",h_,1,4,luck_=.45)
    # creepers with blossoms
    for x in range(10,w-10):
        if q[x]>30 and r.random()<.020:
            n=int(r.integers(10,30));s=np.zeros((n,11,4),"u1");z=5.
            for j in range(n):
                z=np.clip(z+r.choice([0,0,0,-1,1]),2,8);s[j,int(z)]=[*H("55AA00" if j%4 else "AAFF00"),255]
                if j%3==1:e=int(z+r.choice([-1,1]));s[j,e]=[*H("00AA00"),255]
                if j>6 and r.random()<.12:e=int(z+r.choice([-1,1]));s[j,e]=[*H("FF55AA" if r.random()<.5 else "FFFF55"),255]
            swing(c,s,x-5,int(q[x])-8,9.)
def dress(c):
    r=c.rng;m=c.m
    # trees: two columns of trunk each
    for x in range(m.shape[1]-1):
        t=np.flatnonzero(np.isin(m[:,x],[1,2,5,7])&np.isin(m[:,x+1],[3,4,6,8]))
        if len(t):
            y1=TOP+(t[-1]+1)*16;trunk(c,x*16+16,-4,y1,27,r)
    for k,x,y,w,h in groups(m,[11,12,13,14,15]):
        left=x>0 and m[y,x-1] in(1,2,3,4,5,6);s=1 if left else -1;branch(c,x*16-3 if left else (x+w)*16+2,TOP+y*16,w*16,s,r)
    crown(c,np.isin(m,LEAF))
    for k,x,y,w,h in groups(m,BUSH):
        z=np.isin(m[y:y+h,x:x+w],[33,34,37,40,41,42]);
        W=w*16;hh=h*16-2
        if np.isin(m[y:y+h,x:x+w],[33,34]).any():
            a=g.leaves(W-2,hh,g.crownballs(W-2,int(hh*1.15),r,9+w*2,(.22,.34)),["005500","005500","00AA00","55AA00","AAFF55"],r,3.6,2.7,outline="005500");swing(c,a,x*16+1,TOP+y*16+h*16-hh+1,99,0)
            for i in range(int(r.integers(3,8))):
                X=x*16+int(r.integers(4,W-4));yy=np.flatnonzero(c.hang[:,X,3])
                yy=yy[(yy>TOP+y*16)&(yy<TOP+(y+h)*16-6)]
                if len(yy):Y_=int(r.choice(yy));c.hang[Y_:Y_+2,X:X+2]=[*H("FF5555"),255];c.hang[Y_,X]=[*H("FFFFFF"),255]
    # ladders
    for k,x,y,w,h in groups(m,[49,72]):ladder(c.back,x*16,TOP+y*16-3,16,h*16+3,r)
    lad=c.up(np.isin(m,[49,72]))
    # below ground: roots, drops, mushrooms that glow, bats
    inside=lambda x,y:0<=y<PH and c.up(np.isin(m,[47,61,62,63]))[y,min(c.w-1,max(0,x))]
    under=c.up(np.isin(m,[47,61,62,63]))
    ceiling(c,.055,lambda x,t:root(c,x,t,int(r.integers(12,40))) if under[min(PH-1,t+6),x] else None)
    def drip(x,t):
        e=np.flatnonzero(c.S[t+4:,x]);
        if under[min(PH-1,t+6),x]:item(c,"drip",x,t,int(e[0])+t+4 if len(e) else 179)
    ceiling(c,.012,drip)
    def f(x,y):
        if not under[max(0,y-4),x]:return
        if r.random()<.45:crystal(c,x,y+1)
        else:cave.mushroom(c.back,x,y+1,int(r.integers(4,10)),[("AA0000","FF5555"),("0055AA","55FFFF"),("5500AA","AA55FF"),("AA5500","FFAA00")][int(r.integers(4))])
    scatter(c,.035,f)
    if under.any():
        seat(c,150,70,0,names=("den",));ends(c)
    # meadows: flowers, a stone now and then
    def fl(x,y):
        if under[max(0,y-4),x] or lad[min(PH-1,y+4),x]:return
        k=r.random()
        if k<.80:item(c,"flower",x,y,int(r.integers(5,13)),num("bloom%d"%r.integers(4)),int(r.random()<.35))
    scatter(c,.075,fl,clear=26,edge=4)
    u=under.mean();c.swarms=[]
    if np.isin(m,[0]+TREE+LEAF).mean()>.12:
        c.swarms+=[swarm(11,2,1,("AAFF00",)*4,-.28,.42,9,.03,sprite="leaf0",frames=4,w=420.),swarm(7,2,1,("AAFF00",)*4,-.36,.52,12,.026,sprite="leaf3",frames=4,w=420.,par=1.15),swarm(9,1,1,("FFFFAA","FFFFFF"),.10,.05,8,.03,w=400.)]
        T=[(x,y) for x,y in tops(c.S,26) if not under[max(0,y-4),x]]
        for i in range(c.w//150):
            x,y=T[int(r.integers(len(T)))];n="fly" if "fly" in SP else "fly0";c.movers.append(mover(["butterfly","butterfly2"][i%2],1,1,1.,x-20,y-int(r.integers(14,40)),.35,60,7,.09,r.uniform(0,2),ticks=5,turned=0))
        SKYBIRDS(c,3,"bird",(34,52),3)
    if u>.12:
        if c.A in(1,2):c.swarms.append(swarm(8,2,3,("55FFAA","AAFF00"),-.04,-.02,12,.015,.04,w=420.))
        c.swarms.append(swarm(12,3,3,("FFFFAA","55AA00"),.05,.03,9,.02,.05,w=c.w*1.))
        xs=np.flatnonzero(under[96])
        for i in range(max(2,len(xs)//220)):
            q=r.integers(len(xs));c.movers.append(mover("bat",1,0,1.,int(xs[q])-60,int(r.integers(52,84)),(.6+.2*(i%3)),130,9,.07,r.uniform(0,2),ticks=4,turned=2))
        ceiling(c,.006,lambda x,t:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(12,34)),0,0,r.uniform(0,6),max(1,t),ticks=14)) if under[min(PH-1,t+6),x] else None)
def spire(a,x,y,w,h,cols,roof_,r):
    "a round tower with a pointed roof: x middle, y foot"
    rh=int(h*.42);x0=int(x-w/2);box(a,x0,y,w,h-rh,cols,r)
    for j in range(rh):
        t=(j+1)/rh;q=(w/2+2)*t**1.15
        for i in range(int(round(x-q)),int(round(x+q))+1):
            if 0<=i<a.shape[1] and 0<=y-h+j<PH:u=(i-x)/max(q,.6);a[int(y-h+j),i]=[*H(roof_[2] if u<-.35 else roof_[1] if u<.4 else roof_[0]),255]
    for i in range(x0-1,x0+int(w)+1):
        if 0<=i<a.shape[1]:a[y-(h-rh)+1,i]=[*H(cols[0]),255]
    for j in range(5,h-rh-3,8):
        if w>5:a[y-(h-rh)+j:y-(h-rh)+j+3,int(x-1+(j%3)-1)]=[*H("FFFF55" if (j//8+int(x))%3 else cols[0]),255]
    a[y-h-3:y-h,int(x)]=[*H(roof_[0]),255];a[y-h-3,int(x)+1:int(x)+4]=[*H("FF5555"),255];a[y-h-2,int(x)+1:int(x)+3]=[*H("FF5555"),255]
def castle(a,x,y,k,cols,roof_,r):
    "the castle on its hill, k: size"
    W=lambda v:int(round(v*k))
    for dx,w,h in((-26,9,44),(26,9,46),(-14,11,60),(15,11,56)):spire(a,x+W(dx),y,W(w),W(h),cols,roof_,r)
    box(a,x-W(24),y,W(48),W(22),cols,r)
    for i in range(x-W(24),x+W(24),W(5)):box(a,i,y-W(22),W(3),W(3),cols,r)
    spire(a,x,y,W(15),W(82),cols,roof_,r);box(a,x-W(11),y,W(22),W(32),cols,r)
    for i in range(x-W(11),x+W(11),W(5)):box(a,i,y-W(32),W(3),W(3),cols,r)
    Y,X=np.mgrid[:PH,:a.shape[1]];q=(abs(X-x)<W(4))&(Y<y)&(Y>y-W(8)+W(4)-np.sqrt(np.clip(W(4)**2-(X-x)**2,0,None)))
    a[q]=[*H(darker(H(cols[0])).tobytes().hex().upper()),255]
    for dx in(-7,7):a[y-W(26):y-W(22),x+W(dx):x+W(dx)+W(2)]=[*H("FFFF55"),255]
def wood():
    s=sky([(0,"0055FF"),(20,"00AAFF"),(52,"55AAFF"),(92,"AAFFFF"),(122,"FFFFFF")],sun=(70,34,12,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));Ly=[]
    a=blank(FW(.05,1536));peaks(a,132,(20,48),(34,66),58,("5555FF","55AAFF","AAAAFF","AAFFFF"),24,snow=(("55AAFF","AAAAFF","FFFFFF","FFFFFF"),.35),foot=132);Ly.append((.04,a))
    a=blank(FW(.10,1536));w=a.shape[1];r=G(5);t=wave(w,132,7,3);hx=214
    t-=30*np.exp(-((np.arange(w)-hx)/40.)**2);ground(a,t,("5555AA","55AAAA","55AAAA","AAFFAA"),4,30);b=blank(w);castle(b,hx,int(t[hx])+3,.72,("5555AA","AAAAFF","FFFFFF"),("5500AA","AA55FF","FFAAFF"),r);k=b[...,3]>0;a[k]=b[k]
    b=blank(w);forest(b,t+3,r,(9,18),(4,11),lambda h,r:g.leaves(int(h*1.2),h,g.crownballs(int(h*1.2),int(h*1.1),r,6),["005555","55AAAA","55AAAA","55FFAA","AAFFAA"],r,3.,2.3,outline="55AAAA"));b[:,hx-22:hx+23]=0;k=b[...,3]>0;a[k]=b[k];Ly.append((.09,a))
    a=blank(FW(.20,1536));w=a.shape[1];r=G(7);t=wave(w,146,6,8);ground(a,t,("005555","55AA55","55AA55","AAFF55"),6,26)
    forest(a,t+3,r,(24,46),(9,26),lambda h,r:g.tree(int(h*.86),h,max(3,h//11),r,g.FAR1 if r.random()<.6 else g.FAR2,trunk=("550000","550000","AA5555","AA5555","FFAA55"),out="005555",n=14,sx=3.4,sy=2.6) if r.random()<.72 else g.pine(int(h*.46),int(h*1.15),r));Ly.append((.18,a))
    a=blank(FW(.38,1536));w=a.shape[1];r=G(9);t=wave(w,160,5,5);ground(a,t,("005500","55AA00","AAFF55","AAFF55"),7,22)
    forest(a,t+3,r,(56,104),(34,78),lambda h,r:g.tree(int(h*.80),h,max(5,h//9),r,g.FAR3 if r.random()<.5 else ["005500","005500","00AA55","55AA55","AAFF55"],trunk=("550000","550000","AA5500","AA5555","FFAA55"),out="005500",n=22,sx=3.8,sy=2.9))
    for x in range(8,w-8,5):                                # flowers and ferns of the glade
        y=int(t[x])+2+int(r.integers(0,14));k=r.random()
        if k<.5:a[y,x]=[*H(["FFFFFF","FFFF55","FF55AA","FFAAFF"][int(r.integers(4))]),255];a[min(PH-1,y+1),x]=[*H("005500"),255]
        elif k<.62:g.paste(a,g.leaves(12,8,g.crownballs(12,9,r,6),g.SUN2,r,3.,2.3,outline="005500"),x,y+3)
    Ly.append((.36,a));M=clouds(5,0,.02,(44,70),(.04,.08),True,3)+clouds(5,1,.05,(6,44),(.08,.18),False,1)+flock("bird",6,2,.2,(38,64),.5,3,560)+[mover("eagle",0,2,.14,120,52,.42,900,8,.02,0,ticks=14)]
    M+=[mover("hare",4,4,.36,120+k*260,int(158),.7*(-1)**k,90,2,.3,k*300,620+k*90,ticks=5) for k in range(3)]+[mover("stag",5,3,.18,330,134,turned=0,frames=1)]
    return dict(sky=s,layers=Ly,movers=M,swarms=[swarm(16,4,1,("FFFFAA","FFFFFF"),-.05,.04,9,.02,par=.36,w=420.)])
def hall():
    s=blank(320);s[...,3]=255;w1,w2=FW(.12,1536),FW(.38,1536);return dict(sky=s,layers=[(.12,cave.far(w1,411)),(.38,cave.mid(w2,412)[0])],movers=[mover("bat",0,1,.2,k*90,40+k*11,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(5)],swarms=[swarm(16,2,3,("55FFAA","55AAFF"),.05,-.03,8,.02,.045,par=.45)])
B=dict(wood=wood,den=hall)
def backs(A):return("wood","den")

#ARENA
ARENA=np.zeros((10,16),int);ARENA[:,[0,15]]=64;ARENA[8]=35;ARENA[9]=36;ARENA[8:,[0,15]]=64
abacks=("wood",);astyle=lambda:STYLES[0]
