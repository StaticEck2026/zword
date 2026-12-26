"""The things one finds, throws, breaks and stands on."""
from draw import *
BLUE=("000055","0055AA","55AAFF","AAFFFF","FFFFFF");IRON=("000000","555555","AAAAAA","FFFFFF","FFFFFF");GOLD=("550000","AA5500","FFAA00","FFFF55","FFFFFF");WOOD=("550000","AA5500","AA5500","FFAA55","FFAA55");RED=("550000","AA0000","FF0000","FF5555","FFFFFF")
BONE=("555555","AAAA55","FFFFAA","FFFFFF","FFFFFF");GREY=("000055","555555","AAAAAA","AAAAAA","FFFFFF")
O={}
def pot(w=16,h=16,open_=0):
    "a glazed jar with a cloth over its mouth, tied with string"
    s=Sh(w,h);k=w/16.;s.oval(8*k,h-6.2*k,7.3*k,5.9*k);s.box(4.4*k,h-13*k,7.2*k,5*k,1);a=lit(s.m,BLUE,6*k,(-.02,.36,.80,.97),dith=.16)
    c=Sh(w,h);c.oval(8*k,h-13.4*k,5.6*k,2.3*k);c.poly((3.2*k,h-12.6*k),(12.8*k,h-12.6*k),(11.6*k,h-10.2*k),(9.6*k,h-11.2*k),(7.6*k,h-9.8*k),(5.8*k,h-11.2*k),(4*k,h-10.2*k));b=lit(c.m,("AA5500","FFAA55","FFFFAA","FFFFFF"),2.5*k,(-.02,.40,.75))
    o=over(a,b);r=Sh(w,h);r.line(.9,(4.2*k,h-11.8*k),(11.8*k,h-11.8*k));o[r.m&(o[...,3]>0)]=[*H("AA0000"),255];g=Sh(w,h);g.line(1.1*k,*curve((3.6*k,h-7.6*k),(4.4*k,h-9*k),(5.6*k,h-9.7*k)));o[g.m&(a[...,3]>0)]=[*H("FFFFFF"),255];return o
def flask(liquid,shine,k=1,flame=False):
    "a potion bottle: glass, liquid, cork"
    s=Sh(16,16);s.poly((6.2,4),(9.8,4),(9.8,7),(14,13.4),(13.2,15.4),(2.8,15.4),(2,13.4),(6.2,7));m=s.m;a=lit(m,("000055","55AAFF","AAFFFF","FFFFFF"),4,(-.02,.45,.8))
    if flame:a=lit(m,("550000","AA5500","FFFF55","FFFFAA"),4,(-.02,.3,.7))
    q=m&(np.mgrid[:16,:16][0]>8)&binary_erosion(m);a2=lit(q,liquid,3.5,(-.02,.32,.72),line=False);a=over(a,a2);X=np.arange(16);r=q[9];a[9,r]=[*H(shine),255]
    c=Sh(16,16);c.box(6,1.2,4,3.4,.8);a=over(a,lit(c.m,("550000","AA5500","FFAA55"),2,(-.02,.6)));dots(a,"w",(4,11),(4,12),(5,10));dots(a,shine,(9,12),(7,13),(10,10))
    return a
O["pot"]=[pot()];O["bigpot"]=[pot(24,24)]
O["redflask"]=[flask(("AA0000","AA0000","FF0000","FF5555"),"FF5555")];O["brownflask"]=[flask(("550000","550000","AA5500","FFAA55"),"FFAA55")]
O["fireflask"]=[over(flask(("AA0000","FF0000","FF5500","FFAA00"),"FFFF55"),dots(new(16,16),"y",(7,11),(8,10),(8,12),(9,13),(7,13)))]
def blueflask():
    s=Sh(16,16);s.oval(8,10.2,6,5.3);s.box(6.3,2.6,3.4,4);a=lit(s.m,("000055","0055AA","55AAFF","AAFFFF","FFFFFF"),5,(-.02,.38,.78,.96));c=Sh(16,16);c.box(5.6,.6,4.8,2.8,1);a=over(a,lit(c.m,GOLD,2));b=Sh(16,16)
    b.line(1,(3.6,7.4),(1.6,8.6),(1.8,10.8),(3,11));a=over(lit(b.m|np.fliplr(b.m),GOLD[:4],1.5,(-.02,.3,.7)),a);return dots(a,"w",(5,8),(5,9),(6,7))
O["blueflask"]=[blueflask()]
def key(ph=0):
    s=Sh(16,16);s.oval(4.7,8,4,4);s.box(7,7,8.6,2.2,.5);s.box(11,8.6,1.7,4);s.box(13.6,8.6,1.8,4.6);s.oval(4.7,8,1.7,1.7,0);a=lit(s.m,("550000","AA5500","FFAA00","FFFF55","FFFFFF"),2.2,(-.02,.32,.62,.9));return over(a,sparkle(ph))
def sparkle(ph,x=3,y=5,w=16,h=16):
    a=new(w,h)
    if ph==1:dots(a,"w",(x,y))
    if ph==2:dots(a,"w",(x,y),(x-1,y),(x+1,y),(x,y-1),(x,y+1))
    if ph==3:dots(a,"w",(x,y));dots(a,"Y",(x-2,y),(x+2,y),(x,y-2),(x,y+2))
    return a
O["key"]=[key(p) for p in(0,0,0,0,0,1,2,3)]
def sign(what,c):
    "a small wooden board with a picture, hung in a frame"
    a=lit(Sh(16,16).box(0,0,16,16,2).m,WOOD,2.5,rough=.08);b=Sh(16,16).box(2,2,12,12,1).m;a[b]=[*H(c),255];s=what[1:15,1:15];return over(a,np.pad(s,((1,1),(1,1),(0,0))))
def small(a):
    "a flask that fits a board"
    i=PI.fromarray(a).resize((12,12),PI.BOX);v=np.asarray(i).copy();v[...,3]=np.where(v[...,3]>110,255,0);v[...,:3]=(np.round(v[...,:3]/85.)*85).astype("u1");return np.pad(v,((2,2),(2,2),(0,0)))
O["sign_drop"]=[sign(lit(Sh(16,16).poly(*curve((8,3),(10.2,7),(11.6,9.6),(10.4,12.4),(8,13.2),(5.6,12.4),(4.4,9.6),(5.8,7),(8,3))).m,("000055","0055AA","55AAFF","AAFFFF","FFFFFF"),3.5),"FFFFAA")]
O["sign_green"]=[sign(small(flask(("005500","00AA00","55FF55","AAFFAA"),"AAFFAA")),"FFFFAA")];O["sign_fire"]=[sign(small(O["fireflask"][0]),"FFFFAA")];O["sign_red"]=[sign(small(O["redflask"][0]),"FFFFAA")];O["sign_key"]=[sign(small(key()),"55AAFF")]
def bag():
    s=Sh(16,16);s.oval(8,10.6,6.9,4.9);s.poly((5,8),(11,8),(9.8,4.4),(6.2,4.4));a=lit(s.m,("550000","AA5500","FFAA55","FFFFAA","FFFFFF"),5,(-.02,.40,.80,.97));t=Sh(16,16)
    for x,y in((4.6,3.4),(7,2.2),(9.4,2.6),(11.4,3.8)):t.oval(x,y,1.9,1.9)
    c=lit(t.m,GOLD,1.9,(-.02,.28,.55,.85));a=over(c,a);r=Sh(16,16).line(1,(4.8,6.6),(11.2,6.6)).m;a[r&(a[...,3]>0)]=[*H("AA0000"),255];dots(a,"b",(7,10),(8,10),(9,10),(7,11),(8,12),(9,12),(7,13),(8,13),(9,13),(8,9));return a
O["bag"]=[bag()]
def coin(w,ph=0):
    s=Sh(16,16);s.oval(8,8,w,7.6);a=lit(s.m,GOLD,2.4,(-.02,.30,.60,.90))
    if w>4:
        i=Sh(16,16);i.oval(8,8,w-2.6,5);q=i.m;b=lit(q,("AA5500","FFAA00","FFAA00","FFFF55"),4,(-.02,.2,.7));a=over(a,b);l=Sh(16,16);l.line(1,(8-w*.25,10.6),(8-w*.3,7),(8,5.2),(8+w*.3,7),(8+w*.25,10.6));a[l.m]=[*H("FFFFAA"),255]
    return over(a,sparkle(ph,int(8-w*.5),4))
O["coin"]=[coin(7.5,p) for p in(0,0,0,0,0,1,2,3)];O["coinside"]=[coin(2.4)]
def meat():
    s=Sh(16,16);s.line(2.4,(8,8),(13,13));s.oval(12.6,14.2,1.7);s.oval(14.2,12.6,1.7);a=lit(s.m,BONE,1.6);b=Sh(16,16);b.poly(*curve((.6,6.5),(4,2.6),(8.6,1.6),(11.8,4.4),(12,8.6),(9.8,11.4),(6,11.4),(2,9.6),(.6,6.5)));m=lit(b.m,("550000","AA5500","AA5500","FFAA55","FFFFAA"),4.6,(-.02,.30,.66,.94),rough=.07);dots(m,"m",(5,8),(8,9),(7,6),(9,5));return over(a,m)
O["meat"]=[meat()]
def helmet():
    s=Sh(16,16);s.poly(*curve((8,3.4),(11.6,5.2),(12.8,9),(12.8,13)),(8,14.4),(3.2,13),*curve((3.2,13),(3.2,9),(4.4,5.2),(8,3.4)));a=lit(s.m,("000055","0055AA","55AAFF","AAFFFF","FFFFFF"),5,(-.02,.34,.72,.95));w=Sh(16,16)
    w.poly((5.4,9.4),(4.6,4.6),(2.8,.4),(2,3),(.4,2.6),(.9,5),(0,5.4),(1.2,7.6),(1,8.6),(3.4,10.4));f=lit(w.m,("5555AA","AAAAFF","FFFFFF"),2.2,(-.02,.34));a=over(a,f,flip(f));b=Sh(16,16).box(2.6,11,10.8,2.6,.8).m;a=over(a,lit(b,GOLD[:4],1.6,(-.02,.25,.65)));return dots(a,"w",(6,6),(5,7))
O["helmet"]=[helmet()]
def bone(a=0,both=False):
    s=Sh(16,16)
    for (x0,y0,x1,y1) in((3.6,12.4,12.4,3.6),)+(((12.4,12.4,3.6,3.6),) if both else ()):
        s.line(2.2,(x0,y0),(x1,y1));n=np.array([x1-x0,y1-y0]);n=n/np.hypot(*n);p=np.array([-n[1],n[0]])
        for q,z in(((x0,y0),-1),((x1,y1),1)):
            for e in(-1,1):s.oval(*(np.array(q)+n*z*.7+p*e*1.5),1.8)
    return lit(s.m,BONE,2.2,(-.02,.30,.55,.8))
O["bone"]=[bone()];O["bones"]=[bone(both=True)]
def fruit(k):
    a=new(8,16)
    if k==0:s=Sh(8,16);s.oval(2.8,12,2.7,3.2);s.oval(5.2,12,2.7,3.2);a=lit(s.m,("550000","AA0000","FF0000","FF5555","FFFFFF"),3,(-.02,.3,.7,.93));dots(a,"m",(4,8),(4,9));dots(a,"G",(5,8),(6,7),(6,8))
    if k==1:s=Sh(8,16);s.poly(*curve((1,9.5),(4,8.6),(7,9.5),(6.4,12.6),(4,15.4),(1.6,12.6),(1,9.5)));a=lit(s.m,("550000","AA0000","FF0055","FF5555","FFAAAA"),3,(-.02,.25,.7,.95));dots(a,"y",(3,11),(5,12),(4,13),(2,12),(5,10));dots(a,"g",(2,9),(3,8),(4,9),(5,8),(6,9))
    if k==2:s=Sh(8,16);s.oval(4,10.6,3.7,2.8);t=Sh(8,16);t.box(2.8,11,2.4,4.6,1);a=over(lit(t.m,BONE,1.6),lit(s.m,("550000","AA5500","FFAA55","FFFFAA"),2.8,(-.02,.35,.8)));a[13:,:][(a[13:,:,3]>0)&(np.mgrid[13:16,:8][1]<2)]=0
    if k==3:s=Sh(8,16);s.oval(4,12,3.8,3.5);a=lit(s.m,("AA5500","FF5500","FFAA00","FFFF55","FFFFAA"),3.4,(-.02,.3,.7,.95),rough=.05);dots(a,"D",(4,8));dots(a,"g",(5,8),(6,7))
    return a
for k in range(4):O["fruit%d"%k]=[fruit(k)]
def hewn(cols,bw,bh,seed,brown=False,moss=0.,w=None,shape=None):
    "a piece of old wall with worn corners"
    m=Sh(bw,bh).box(0,0,bw,bh,1.6).m if shape is None else shape;r=G(seed);n=noise((bh,bw),r,1.4);e=distance_transform_edt(np.pad(m,1))[1:-1,1:-1];m=m&~((e<1.5)&(n>1.05))
    a=M.brick(m,r,cols,11,8,99.,0.,1.15,moss,.2,.16,.62);k=m&(e<1.5);low=m&(~np.roll(np.pad(m,1),-1,0)[1:-1,1:-1]|~np.roll(np.pad(m,1),-1,1)[1:-1,1:-1]);C=np.stack([H(c) for c in cols]);a[low,:3]=C[0];return a
SAND_=("550000","AA5500","FFAA55","FFAA55","FFFFAA");GOLD_=("550000","AA5500","FFAA00","FFFF55","FFFFAA");STONE_=("000055","555555","AAAAAA","AAAAAA","FFFFFF");PYR=("AA5500","AA5500","FFAA55","FFFFAA","FFFFFF")
O["gold32"]=[hewn(GOLD_,32,16,3)];O["gold16"]=[hewn(GOLD_,16,16,4)];O["stone32"]=[hewn(STONE_,32,16,5,moss=.6)];O["stone16"]=[hewn(STONE_,16,16,6,moss=.5)];O["column48"]=[hewn(STONE_,16,48,7,moss=.5)];O["moss32"]=[hewn(STONE_,32,16,15,moss=1.5)];O["moss48"]=[hewn(STONE_,16,48,16,moss=1.5)];O["pyr32"]=[hewn(SAND_,32,16,17)];O["pyr48"]=[hewn(SAND_,16,48,18)];O["pyr16"]=[hewn(SAND_,16,16,8)]
def switch():
    a=hewn(GOLD_,16,16,9);s=Sh(16,16).oval(8,8,4,4).m;b=lit(s,("550000","AA0000","FF0000","FF5555","FFFFFF"),3.5);return over(a,b)
O["switch16"]=[switch()]
def turf(t,w=36,h=22,seed=2,phases=1,stone=False):
    "a clump of earth with grass on it; it hangs together by its roots. Behind the figures: all of it, in front: the grass alone"
    r=G(seed);Y,X=np.mgrid[:h,:w];n=noise((1,w),r,(1,3))[0]*1.3;low=h-3+n-np.maximum(0,abs(np.arange(w)-w/2+.5)-w/2+5)**1.5*.75;m=(Y>=4)&(Y<low[None])&(X>=1)&(X<w-1)
    a=M.rock(m,r,("550000","AA5500","AA5500","FFAA55") if not stone else ("000055","555555","AAAAAA","AAAAAA"),7,6,99.,.0) if False else M.rock(m,r,["550000","550000","AA5500","AA5500","FFAA55"] if not stone else ["000055","555555","555555","AAAAAA","FFFFFF"],8,6,99.,0.)
    for x in range(3,w-3,int(5)):                          # roots hang down
        x_=x+int(r.integers(0,4));y=int(low[min(x_,w-1)]);q=x_
        for k in range(int(r.integers(1,4))):
            if y+k<h:a[y+k,q]=[*H("AA5500" if k<2 else "FFAA55"),255];q=int(np.clip(q+r.integers(-1,2),1,w-2))
    d=4+(noise((1,w),r,(1,2))[0]*.9+.4).round().astype(int);
    for x in range(1,w-1):
        for y in range(4,min(h,d[x]+4)):
            if m[y,x]:a[y,x]=[*H(("AAFF00","55AA00","55AA00","005500")[min(3,y-4)]),255]
    f=new(w,h);R=G(seed+9)
    for x in range(1,w-1):
        for _ in range(2):
            hh=int(R.integers(2,6));b=np.sin(t*2*np.pi/max(phases,1)+x*.35)*.9;c=("005500","55AA00","AAFF00") if R.random()<.7 else ("005500","00AA00","55FF55")
            for k in range(hh):
                x_=int(round(x+b*(k/4.)**1.5));y=5-k
                if 0<=x_<w and 0<=y<h:f[y,x_]=[*H(c[min(2,k*3//hh)]),255]
    return a,f
P=6;q=[turf(t,phases=P) for t in range(P)];O["turf"]=[q[0][0]];O["turf_front"]=[z[1] for z in q];q=turf(0,20,22,5);O["turf16"]=[q[0]]
def plank(ang):
    "a board that turns around an iron pin"
    w,h=((32,16),(24,32),(16,32),(24,32))[ang];cx,cy=w/2,h/2;L=(13.6,12.6,13.6,12.6)[ang];th=(0,np.pi/4,np.pi/2,-np.pi/4)[ang];th=-th;d=np.array([np.cos(th),np.sin(th)]);n=np.array([-d[1],d[0]]);p=lambda u,v:tuple(np.array([cx,cy])+d*u+n*v)
    if ang==0:cy=8;
    s=Sh(w,h);s.poly(p(-L,-4.6),p(L,-4.6),p(L+.8,0),p(L,4.6),p(-L,4.6),p(-L-.8,0));m=s.m;a=lit(m,("550000","AA5500","AA5500","FFAA55","FFAA55"),3.2,(-.02,.30,.62,.90));Y,X=np.mgrid[:h,:w];u=(X+.5-cx)*d[0]+(Y+.5-cy)*d[1];v=(X+.5-cx)*n[0]+(Y+.5-cy)*n[1]
    g_=np.sin(v*1.9+np.sin(u*.33)*1.3+3*np.exp(-((u-7)**2+(v-1)**2)/9));i=binary_erosion(m);a[i&(g_<-.80)]=[*H("550000"),255];k=i&(g_>.86);a[k]=[*H("FFAA55"),255];b=lit(((X+.5-cx)**2+(Y+.5-cy)**2)<8.5,("000055","555555","AAAAAA","FFFFFF"),2.8,(-.02,.3,.7));a=over(a,b)
    for e in(-1,1):dots(a,"s",tuple(int(z) for z in p(e*(L-2),0)))
    return a
for k in range(4):O["plank%d"%k]=[plank(k)]
def peg(down):
    "a mushroom one can stamp into the ground"
    a=new(16,16);y=9 if down else 1
    if not down:
        s=Sh(16,16).box(5,5,6,11,1).m;a=lit(s,("555555","AAAAAA","FFFFAA","FFFFFF"),3,(-.02,.4,.75));Y=np.mgrid[:16,:16][0];a[s&(Y%3==1)]=[*H("AAAA55"),255]
    c=Sh(16,16);c.poly(*curve((0,y+4.6),(2.6,y+.8),(8,y-.4),(13.4,y+.8),(16,y+4.6),(13,y+6.2),(8,y+6.6),(3,y+6.2),(0,y+4.6)));b=lit(c.m,RED,4,(-.02,.34,.74,.97))
    for x,yy,r in((5,y+2.4,1.2),(9.6,y+1.6,1),(12.4,y+3.8,.9),(7.6,y+4.4,.8)):k=Sh(16,16).oval(x+.5,yy+.5,r).m;b[k&(b[...,3]>0)]=[*H("FFFFFF"),255]
    return over(a,b)
O["peg"]=[peg(0)];O["pegdown"]=[peg(1)]
def boards(m,cols,size,seed,upright=True):
    "boards side by side, each a little different"
    h,w=m.shape;Y,X=np.mgrid[:h,:w];q=X if upright else Y;v=Y if upright else X;r=G(seed);k=(q//size).astype(int);u=(q%size)/max(1,size-1);t=r.uniform(-.13,.13,k.max()+1)[k];o=r.integers(0,40,k.max()+1)[k];n=noise((h,w) if not upright else (h,w),r,(4,.6) if upright else (.6,4))
    l=.58+t-(u-.35)*.42+n*.07;l=np.where((q%size)==size-1,-.1,l);l=np.where((q%size==size//2)&((v+o)%23<1),.0,l)
    low=m&(~np.roll(np.pad(m,1),-1,0)[1:-1,1:-1]);up=m&(~np.roll(np.pad(m,1),1,0)[1:-1,1:-1]);l=np.where(low,-.1,np.where(up,l+.3,l));return M.rgba(M.ramp(l,cols,(.10,.40,.66,.9)[:len(cols)-1],.10),m)
PINE=("550000","AA5500","AA5500","FFAA55","FFFFAA")
def cart():
    a=new(32,16);s=Sh(32,16).box(0,3,32,4.4,1).m;b=boards(s,PINE,8,3)
    for cx in(7.5,24.5):
        w=Sh(32,16).oval(cx,10.4,5,5).m;q=lit(w,WOOD,2,(-.02,.3,.6,.9));i=Sh(32,16).oval(cx,10.4,2.9,2.9).m;q[i]=[*H("550000"),255];z=Sh(32,16);z.line(.9,(cx-3,10.4),(cx+3,10.4));z.line(.9,(cx,7.4),(cx,13.4));q[z.m]=[*H("FFAA55"),255];q=over(q,lit(Sh(32,16).oval(cx,10.4,1.3).m,IRON,1.5));b=over(b,q)
    return b
O["cart"]=[cart()]
def bridge(k):
    m=Sh(32,16).box(0,1,32,6.4,1).m;b=boards(m,PINE,5,5+k)
    if k==0:
        t=Sh(32,16);t.line(1.8,(1,7),(15,14));t.line(1.8,(31,7),(17,14));t.line(1.8,(1,14.4),(31,14.4));b=over(lit(t.m,WOOD,1.6),b)
    r=Sh(32,16);r.line(1.1,*[(x,1.4+(x//4%2)*1) for x in range(0,33,4)]);b[r.m]=[*H("FFFFAA"),255];return b
O["bridge0"]=[bridge(0)];O["bridge1"]=[bridge(1)]
def melt(k):
    if k==0:return pot(24,24)
    w,h=24,32;a=over(new(24,32),np.pad(pot(24,26),((6,0),(0,0),(0,0))));m=a[...,3]>0;c=Sh(24,32);c.oval(12,31,6 if k==1 else 8.6,11 if k==1 else 13);z=c.m&(np.mgrid[:32,:24][0]>12);a[z]=[*H("000055"),255] if k==1 else 0;r=G(4)
    for x in range(1,23):
        y=np.flatnonzero(m[:,x]&~z[:,x])
        if len(y):
            for i in range(int(r.integers(0,3))):
                if y[-1]+i<32:a[y[-1]+i,x]=[*H("55AAFF"),255]
    return a
for k in range(3):O["melt%d"%k]=[melt(k)]
def weight():
    s=Sh(16,16);s.poly((5,4.4),(12.6,6.6),(14.4,15),(2,12));a=lit(s.m,("000000","555500","AAAA55","FFFFAA"),4,(-.02,.45,.85));r=Sh(16,16);r.oval(8.6,3.4,2.6);r.oval(8.6,3.4,1.2,1.2,0);return over(a,lit(r.m,IRON[:4],1.3))
O["weight"]=[weight()]
def spring(k):
    h=(32,16)[k];a=new(16,h);n=4 if k==0 else 3;top=3 if k==0 else 2;p=(h-top-2)/n;Y,X=np.mgrid[:h,:16]
    for f in(0,1):                                         # first the coils behind, then those in front
        s=Sh(16,h)
        for i in range(n):
            y=top+i*p+1.4;q=curve((14,y),(8,y+p*.12),(2,y+p*.5)) if f==0 else curve((2,y+p*.5),(8,y+p*.86),(14,y+p));s.line(2.1,*q)
        a=over(a,lit(s.m,("000055","0055AA","5555AA","AAAAFF") if f==0 else ("000055","5555AA","AAAAFF","FFFFFF"),1.5,(-.02,.35,.7)))
    b=lit(Sh(16,h).box(.5,0,15,3.6,1.6).m,RED,2.4);c=lit(Sh(16,h).box(1,h-2.6,14,2.6,1).m,IRON,1.6);return over(c,a,b)
O["spring0"]=[spring(0)];O["spring1"]=[spring(1)]
def keg(k):
    "a barrel of powder, the fuse burns away"
    w,h=32,20;s=Sh(w,h).box(.5,5,15,14.6,3).m;a=lit(s,("550000","AA0000","AA0000","FF5555","FFAAAA"),6,(-.02,.34,.74,.95));X=np.mgrid[:h,:w][1];a[s&(X%4==3)&binary_erosion(s)]=[*H("550000"),255]
    for y in(7.2,15.6):
        r=Sh(w,h).box(0,y,16,2,.6).m;a=over(a,lit(r,("550000","AA5500","FFAA00","FFFF55"),2,(-.02,.35,.7)))
    c=Sh(w,h).box(5.4,2.6,5,3,.8).m;a=over(a,lit(c,WOOD,2));p=curve((8,2.6),(11,.9),(15,1.6),(18,5),(19,11),(21,15.4),(24,16.6),(27,14.4),(31,16));e=len(p)-int(k*len(p)/7.5);f=Sh(w,h);f.line(1.2,*p[:e]);a=over(lit(f.m,("AA5500","FFFFAA","FFFFFF"),1.2,(-.02,.4)),a)
    x,y=map(int,p[e-1])
    if k:dots(a,"w",(x,y));dots(a,"y",(x-1,y),(x+1,y),(x,y-1),(x,y+1));dots(a,"o",(x+2,y-1),(x-1,y-2),(x+2,y+2));dots(a,"f",(x+1,y-2),(x-2,y+1))
    return a
for k in range(6):O["keg%d"%k]=[keg(k)]
def anchor():
    s=Sh(32,32);s.line(3,(16,6),(16,28));s.line(2.4,(9.4,10),(22.6,10));s.line(3,*curve((3.4,19),(6,26),(16,30),(26,26),(28.6,19)));s.poly((.6,22),(4,15.6),(8,21.4));s.poly((31.4,22),(28,15.6),(24,21.4));s.oval(16,3.8,3.4);s.oval(16,3.8,1.6,1.6,0);return lit(s.m,("000055","555555","AAAAAA","FFFFFF"),2.2,(-.02,.42,.8),rough=.06)
O["anchor"]=[anchor()]
def links(n,cols):
    h=n*32;a=new(8,h)
    for k in range(h//8+1):
        y=k*8-1
        s=Sh(8,h);s.box(.6,y,6.8,6.4,3);s.box(2.6,y+1.8,2.8,2.8,1.2,v=0);a=over(a,lit(s.m,cols,1.6,(-.02,.34,.66,.9)))
    for k in range(h//8+1):
        q=Sh(8,h).box(2.9,k*8+3.6,2.2,5.2,1).m;a=over(a,lit(q,cols,1.2,(-.02,.2,.5,.8)))
    return a
for n in(1,2,3):O["goldchain%d"%n]=[links(n,GOLD)];O["chain%d"%n]=[links(n,IRON)]
MARB=("555555","AAAAAA","FFFFFF","FFFFFF")
def capital(k):
    "the top of a marble column that rolls under one's feet"
    s=Sh(32,16);s.d.pieslice([0,-15*Z,32*Z-1,15*Z],0,180,fill=255);s.box(0,0,32,3,1);m=s.m;a=lit(m,("5555AA","AAAAAA","FFFFFF","FFFFFF"),4,(-.02,.36,.8));Y,X=np.mgrid[:16,:32];an=np.arctan2(Y+.5,X-15.5);r=np.hypot(X-15.5,Y+.5);f=(an*9/np.pi+k/4.)%1;i=binary_erosion(m)&(r<12)&(r>4);a[i&(f<.24)]=[*H("AAAAAA"),255];a[i&(f<.12)]=[*H("5555AA"),255];c=lit(r<4.4,GOLD[:4],3.5,(-.02,.3,.7));c[~m]=0;a=over(a,c);e=binary_erosion(m)&(abs(r-12.4)<.6);a[e]=[*H("AAAAAA"),255];return a
for k in range(4):O["capital%d"%k]=[capital(k)]
def ionic():
    w,h=24,32;s=Sh(w,h).box(3.4,9,17.2,15,0).m;a=lit(s,("5555AA","AAAAAA","FFFFFF","FFFFFF"),7,(-.02,.36,.75));X=np.mgrid[:h,:w][1];a[s&(X%4==2)]=[*H("AAAAAA"),255];a[s&(X%4==3)]=[*H("5555AA"),255];t=Sh(w,h).box(0,0,24,3.6,1).m;a=over(a,lit(t,MARB,2.4,(-.02,.4,.8)))
    b=Sh(w,h).box(2,3.2,20,5,0).m;a=over(a,lit(b,MARB,3,(-.02,.4,.8)))
    for cx in(4.6,19.4):
        o=Sh(w,h).oval(cx,7,4.4,4.4).m;q=lit(o,MARB,2.6,(-.02,.4,.8));z=Sh(w,h).oval(cx,7,2.6).m&~Sh(w,h).oval(cx,7,1.5).m;q[z]=[*H("5555AA"),255];a=over(a,q)
    return a[:32]
O["ionic"]=[ionic()]
def ball(k,r=7.6,cols=("000055","555555","AAAAAA","FFFFFF"),w=16,seed=1):
    s=Sh(w,w).oval(w/2,w/2,r).m;a=lit(s,cols,r,(-.02,.42,.86),rough=.09,seed=seed,dith=.2);Y,X=np.mgrid[:w,:w];r_=G(seed)
    for i in range(int(r)):
        q=r_.uniform(0,6.3)+k*np.pi/4;d=r_.uniform(0,r*.72);x,y=int(w/2+np.cos(q)*d),int(w/2+np.sin(q)*d);dots(a,cols[1],(x,y),(x+1,y));dots(a,cols[2],(x,y+1))
    return a
O["ball0"]=[ball(0)];O["ball1"]=[ball(1)];O["pebble"]=[np.pad(ball(0,3.6,w=8),((4,4),(0,0),(0,0)))]
def post(h,seed=1):
    s=Sh(8,h);s.poly((.3,0),(7.7,0),(7.7,h-6),(4,h),(.3,h-6));m=s.m;a=lit(m,PINE,4,(-.02,.30,.62,.92),rough=.0);Y,X=np.mgrid[:h,:8];n=noise((h,8),G(seed),(6,.7));i=binary_erosion(m);a[i&(n>1.1)]=[*H("550000"),255];a[i&(n<-1.2)]=[*H("FFAA55"),255];return a
O["post0"]=[post(32)];O["post1"]=[post(64,2)]
def column_(w,h):return hewn(STONE_,w,h,7)
def grating():
    m=np.zeros((16,32),bool);m[:,::6]=1;m[:,1::6]=1;m[::7]=1;m[1::7]=1;return lit(m,("000055","555555","AAAAAA","FFFFFF"),1.4,(-.02,.3,.6))
O["grating"]=[grating()]
def cloudp(seed):
    a=g.cloud(38,20,G(seed));return a
O["cloudp"]=[cloudp(5)];
def arrow(k):
    "a painted wooden board that turns"
    w,h=16,48;W=(16,8,4)[k];x0=(0,0,2)[k];s=Sh(w,h).box(x0,0,W,h,.8).m;a=boards(s,("000055","0055AA","55AAFF","AAFFFF"),5,2);e=s&~binary_erosion(s);a[e]=[*H("550000"),255];b=s&~binary_erosion(s,iterations=2)&~e;a[b]=[*H("AA5500"),255] if k<2 else a[b]
    if k==0:q=Sh(w,h).poly((2.4,24),(8,18.4),(8,21.8),(13.4,21.8),(13.4,26.2),(8,26.2),(8,29.6)).m;a=over(a,lit(q,RED,2.4))
    if k==1:q=Sh(w,h).poly((1.6,24),(4,19),(4,22),(6.4,22),(6.4,26),(4,26),(4,29)).m;a=over(a,lit(q,RED,2.4))
    return a
for k in range(3):O["arrow%d"%k]=[arrow(k)]
def cauldron():
    s=Sh(32,24);s.oval(16,13,14,10.6);s.box(3,2.4,26,4,2);return lit(s.m,("000000","000055","555555","AAAAAA"),8,(-.02,.4,.85))
def berg(w,h,seed,cut=0):
    "a splinter of ice"
    r=G(seed);s=Sh(w,h);s.poly((1,h),(0.2,h*.35),(w*.28,1.),(w*.62,h*.10),(w-.4,h*.42),(w-1,h));m=s.m;a=M.ice(m,r,sx=6,sy=14,deep=99.,dark=0.);e=m&~binary_erosion(m);a[e]=[*H("0055AA"),255];u=m&~np.roll(m,1,0);a[u]=[*H("FFFFFF"),255];return a
O["ice0"]=[berg(8,16,1)];O["ice1"]=[berg(8,16,2)];O["ice2"]=[berg(16,32,3)];O["ice3"]=[berg(16,32,4)]
if __name__=="__main__":show([(k+("+" if len(v)>1 else ""),v[0]) for k,v in O.items()],HERE+"/a.png",5,1900)
