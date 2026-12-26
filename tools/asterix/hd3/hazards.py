"""What hurts, burns, splashes and bangs."""
from items import *
import pickle
REF=pickle.load(open(HERE+"/refs.pkl","rb"))
def refs(kind):
    o={}
    for k,v in REF.items():
        if k[0]==kind and v["list"] not in o and v["box"][3]-v["box"][1]<=112:o[v["list"]]=v
    return o
FIRE=("AA0000","FF0000","FF5500","FFAA00","FFFF55","FFFFFF")
def fire(m,seed=0,cols=FIRE,k=4.5):
    "flames in the outline m: dark red outside, white inside, brighter below"
    h,w=m.shape;P=np.pad(m,2);d=distance_transform_edt(P)[2:-2,2:-2];Y=np.mgrid[:h,:w][0];X=np.mgrid[:h,:w][1];y1=np.where(m.any(0),h-1-m[::-1].argmax(0),h-1)[None];y0=np.where(m.any(0),m.argmax(0),0)[None];v=(Y-y0)/np.maximum(1,y1-y0)
    n=noise((h,w),G(seed),(1.6,.8));l=np.clip(d/k,0,1)*.75+v*.30-.12+n*.06+(by(h,w)-.5)*.10;C=np.stack([H(c) for c in cols]);return M.rgba(C[np.clip(np.digitize(l,(.10,.27,.46,.68,.93)[:len(cols)-1]),0,len(cols)-1)],m)
def tongues(w,h,P,t,seed=1):
    "a fire of several tongues: P = x, width, height; t = phase 0..1"
    s=Sh(w,h);r=G(seed)
    for i,(x,b,hh) in enumerate(P):
        f=2*np.pi*t+i*1.9;hh=hh*(1+.13*np.sin(f));q=np.sin(f+.7)*b*.24;y=h
        s.poly(*curve((x-b*.42,y),(x-b*.55,y-hh*.22),(x-b*.30+q*.3,y-hh*.55),(x+q,y-hh)),*curve((x+q,y-hh),(x+b*.22+q*.5,y-hh*.66),(x+b*.52,y-hh*.28),(x+b*.40,y)))
    m=s.m;a=fire(m,int(t*50)+seed)
    for k in range(3):                                      # sparks
        x=r.uniform(1,w-1);y=(r.uniform(0,h)-t*h)%h
        if y<h*.6:dots(a,("FFFF55","FFAA00","FF5500")[k],(int(x),int(y)))
    return a
X_={}                                                     # (kind, list) -> pictures drawn on the size of the old one
for li,v in refs(0x2a).items():
    im=v["im"];h,w=im.shape[:2]
    if li==0x8fee:continue
    m=im[...,3]>0;m=binary_dilation(m,iterations=1)&(np.pad(m,2)[1:-3,2:-2]|np.pad(m,2)[2:-2,1:-3]|np.pad(m,2)[2:-2,3:-1]|m|np.pad(m,2)[3:-1,2:-2]);l,n=label(m);X_[0x2a,li]=[fire(m,li%97)]
O["smallfire0"]=[tongues(8,16,[(4,7,14)],k/6.,3) for k in range(6)];O["smallfire1"]=[tongues(24,16,[(4,7.6,13),(12,8,15),(20,7.6,12)],k/6.,4) for k in range(6)]
O["walkfire"]=[tongues(8,16,[(4,8,15)],k/6.,5) for k in range(6)];O["torchfire"]=[tongues(24,16,[(3,6,10),(8,8,15),(13,7,11),(18,8,14),(22,5,9)],k/6.,6) for k in range(6)]
def burst(w,h,seed,n,r0,r1,cols=("AA0000","FF5500","FFAA00","FFFF55","FFFFFF")):
    r=G(seed);p=[]
    for i in range(2*n):a=i*np.pi/n+r.uniform(-.1,.1);q=(r1 if i%2==0 else r0)*r.uniform(.86,1.08);p.append((w/2+np.cos(a)*q*w/h,h/2+np.sin(a)*q))
    m=Sh(w,h).poly(*p).m;Y,X=np.mgrid[:h,:w];d=distance_transform_edt(np.pad(m,1))[1:-1,1:-1];l=np.clip(d/(r0*.9),0,1)+(by(h,w)-.5)*.12;C=np.stack([H(c) for c in cols]);return M.rgba(C[np.digitize(l,(.13,.32,.52,.86))],m)
FONT={"B":"1110 1001 1110 1001 1110","O":"0110 1001 1001 1001 0110","M":"10001 11011 10101 10001 10001","P":"1110 1001 1110 1000 1000","W":"10001 10001 10101 11011 10001","H":"1001 1001 1111 1001 1001","A":"0110 1001 1111 1001 1001","S":"0111 1000 0110 0001 1110","L":"1000 1000 1000 1000 1111","T":"11111 00100 00100 00100 00100"}
def word(a,L,cols=("FF0000","550000"),scale=1.5):
    "letters like in a comic, each at its own height: (letter, x, y)"
    h,w=a.shape[:2];m=np.zeros((h,w),bool)
    for c,x,y in L:
        s=Sh(w,h)
        for j,r in enumerate(FONT[c].split()):
            for i,b in enumerate(r):
                if b=="1":s.d.rectangle([(x+i*scale)*Z,(y+j*scale)*Z,(x+(i+1)*scale)*Z,(y+(j+1)*scale)*Z],fill=255)
        m|=s.m
    e=binary_dilation(m,np.ones((3,3)))&~m;o=a.copy();o[e]=[*H(cols[1]),255];o[m]=[*H(cols[0]),255];u=m&~np.roll(m,1,0);o[u]=[*H("FF5555" if cols[0]=="FF0000" else "FFFFFF"),255];return o
O["bang"]=[burst(24,32,2,7,5,10.5)];O["bom"]=[word(burst(26,32,3,10,9.6,14),[("B",3.6,9),("O",9.6,12),("M",15.6,9.4)])]
O["wham"]=[word(burst(26,34,5,10,11,16),[("W",3,5),("H",12.6,8),("A",4,17),("M",12,19.4)])]
O["pow_y"]=[word(burst(28,34,7,11,10.6,15.5,("AA5500","FFAA00","FFFF55","FFFF55","FFFFFF")),[("P",3.6,8),("O",10.6,12),("W",16,15)])];O["pow_r"]=[word(burst(28,34,8,11,10.6,15.5,("550000","AA0000","FF0000","FF0000","FF5500")),[("P",3.6,8),("O",10.6,12),("W",16,15)],("FFFF55","550000"))]
def splat(seed,n,big):
    r=G(seed);s=Sh(24,32)
    for i in range(n):q=r.uniform(0,6.3);d=r.uniform(2,11);s.oval(12+np.cos(q)*d*.9,16+np.sin(q)*d*1.2,r.uniform(.8,big*(1.3-d/14)));s.line(1,(12,16),(12+np.cos(q)*d*.8,16+np.sin(q)*d*1.1))
    return lit(s.m,("550000","AA5500","FFAA00","FFFF55","FFFFAA"),3,(-.02,.36,.68,.94))
O["splash_b"]=[splat(1,16,3)];O["splat"]=[word(splat(4,26,4.6),[("S",2,2),("P",11,6),("L",15,14),("A",3,14),("T",9,22)],scale=1.4)]
def rockcone(k):
    m=Sh(16,32).poly(*curve((8,.4),(11.6,9),(14.8,20),(13.6,29),(8,32),(2.4,29),(1.2,20),(4.4,9),(8,.4))).m;a=lit(m,("000055","555555","AAAAAA","AAAAAA","FFFFFF"),7,(-.02,.36,.70,.93),rough=.13,seed=3,dith=.18);r=G(4)
    for i in range(6):x,y=int(r.integers(4,12)),int(r.integers(8,28));dots(a,"555555",(x,y),(x+1,y+1),(x+1,y));dots(a,"FFFFFF",(x,y+1))
    a[(a[...,3]>0)&~m]=0
    if k:a=over(a,np.pad(burst(16,18,9,7,4,8.6),((14,0),(0,0),(0,0))))
    return a
O["rock0"]=[rockcone(0)];O["rock1"]=[rockcone(1)]
def icicle(w,h,seed):
    r=G(seed);s=Sh(w,h);n=max(1,w//6);P=[]
    for i in range(n):
        x=(i+.5)*w/n;big=h*(1.-abs(i-(n-1)/2.)/max(1,n)*1.5) if n>1 else h;s.poly((x-w/n*.72,0),(x+w/n*.72,0),(x+r.uniform(-.6,.6),max(5,big)))
    s.box(0,0,w,3,1);m=s.m;a=lit(m,("0055AA","55AAFF","AAFFFF","FFFFFF"),2.6,(-.02,.36,.74),rough=.10,seed=seed);u=np.mgrid[:h,:w][0]<2;a[m&u]=[*H("FFFFFF"),255];return a
for i,(li,v) in enumerate(refs(7).items()):h,w=v["im"].shape[:2];X_[7,li]=[icicle(w,h,i+2)]
STEEL_=("000055","555555","AAAAAA","FFFFFF","FFFFFF")
def lance(w,h,head,wide,n=1,x0=0):
    s=Sh(w,h)
    for i in range(n):cx=w/n*(i+.5);s.poly((cx-wide/2,head),(cx,0),(cx+wide/2,head));s.box(cx-wide*.24,head-.5,wide*.48,h-head+.5) if h>head else s
    m=s.m;a=lit(m,STEEL_,wide*.5,(-.02,.40,.72,.95));return a
O["spike2"]=[lance(16,16,16,7.4,2)];O["spike_tall"]=[lance(8,48,9,7.8)]
for li,v in refs(0x41).items():
    im=v["im"];y0=int(np.flatnonzero((im[...,3]>0).any(1))[0]);h,w=im.shape[:2]
    if h-y0<10:q=lance(9,h-y0,h-y0,9);q=np.pad(q,((0,0),(4,3),(0,0)))
    else:q=lance(16,h-y0,15,15.6)
    X_[0x41,li]=[np.pad(q,((y0,0),(0,0),(0,0)))]
def mace(k,cols=("000000","550000","AA5500","FFAA55","FFFFAA"),n=8,sz=16,r0=4.6,r1=8.):
    s=Sh(sz,sz);c=sz/2.
    for i in range(n):
        a=i*2*np.pi/n+k*np.pi/n;s.poly((c+np.cos(a-.34)*r0,c+np.sin(a-.34)*r0),(c+np.cos(a)*r1,c+np.sin(a)*r1),(c+np.cos(a+.34)*r0,c+np.sin(a+.34)*r0))
    a=lit(s.m,cols,2,(-.02,.3,.6,.9));b=lit(Sh(sz,sz).oval(c,c,r0+.5).m,cols,r0,(-.02,.36,.74,.96));return over(a,b)
O["mace0"]=[mace(0)];O["mace1"]=[mace(1)]
def urchin(t):
    a=new(16,16);c=7.5
    for i in range(16):
        q=i*np.pi/8+np.sin(t*2*np.pi/6+i)*.08;s=Sh(16,16);s.line(.8,(8,8),(8+np.cos(q)*(7.8-(i%2)*1.2),8+np.sin(q)*(7.8-(i%2)*1.2)));a[s.m]=[*H("550055" if i%2 else "5500AA"),255]
    return over(a,lit(Sh(16,16).oval(8,8,4.6).m,("000000","550055","AA00AA","FF55FF"),4,(-.02,.45,.9)))
O["urchin"]=[urchin(k) for k in range(6)]
def comet(w,h,k,ball_=True,seed=1):
    a=new(w,h);n=8;s=Sh(w,h);r=G(seed+k)
    for i in range(n):
        q=i*2*np.pi/n+k*.3+r.uniform(-.2,.2);L=(w*.36 if np.sin(q)>-.2 else w*.62)*r.uniform(.8,1.05);cx,cy=w/2,h-w*.42;s.poly((cx+np.cos(q-.5)*w*.27,cy+np.sin(q-.5)*w*.27),(cx+np.cos(q)*L+np.sin(k+i),max(0,cy+np.sin(q)*L)),(cx+np.cos(q+.5)*w*.27,cy+np.sin(q+.5)*w*.27))
    s.oval(w/2,h-w*.42,w*.36);a=fire(s.m,k,k=w*.3)
    if ball_:a=over(a,lit(Sh(w,h).oval(w/2,h-w*.42,w*.2).m,("550000","AA0000","FF5500","FFFF55"),w*.2,(-.02,.45,.85)))
    return a
O["fireball"]=[comet(16,16,k,True) for k in range(4)];O["fireball_s"]=[np.pad(comet(8,10,k,False),((3,3),(0,0),(0,0))) for k in range(4)]
SNOW=("5555AA","AAAAFF","AAFFFF","FFFFFF","FFFFFF")
def snowball():
    a=lit(Sh(24,26).oval(12,13,11.8).m,SNOW,11,(-.02,.18,.36,.8),rough=.11,seed=2,dith=.2);r=G(3)
    for i in range(7):q=r.uniform(0,6.3);d=r.uniform(1,8);x,y=int(12+np.cos(q)*d),int(13+np.sin(q)*d);dots(a,"AAAAFF",(x,y),(x+1,y+1),(x+2,y+1))
    return a
O["snowball"]=[snowball()]
def flakes(seed,n,big):
    r=G(seed);s=Sh(24,32)
    for i in range(n):s.oval(r.uniform(2,22),r.uniform(3,29),r.uniform(.7,big))
    return lit(s.m,SNOW,2.6,(-.02,.2,.4,.8))
O["snow_b"]=[flakes(1,13,3.6)];O["snow_c"]=[flakes(2,22,1.1)]
O["seed"]=[ball(1,7.6,("550000","AA5500","AAAA00","FFFF55"),16,5)]
def dart(n):
    a=new(16 if n else 8,16);w=a.shape[1]
    if n:s=Sh(16,16);s.poly((0,8),(9,5.4),(9,10.6));s.poly((8,8),(15.8,4),(14,8),(15.8,12));a=lit(s.m,("550000","AA0000","FF5500","FFFF55"),2.6,(-.02,.3,.7));dots(a,"w",(1,8),(2,8),(3,8),(4,7))
    else:s=Sh(8,16);s.poly((0,8.4),(5,6.6),(8,6.8),(8,10),(5,10.2));a=lit(s.m,("550000","AA0000","FF5500","FFFF55"),1.6,(-.02,.3,.6));dots(a,"w",(1,8))
    return a
X_[0x5b,0x9e69]=[dart(0)];X_[0x5b,0x9e6e]=[dart(1)]
for li,v in refs(0x5b).items():
    if li not in(0x9e69,0x9e6e):X_[0x5b,li]=[flip(dart(int(v["im"].shape[1]>8)))]
def orb(r=4.6,w=16,h=16,cx=8,cy=5):return lit(Sh(w,h).oval(cx,cy,r).m,("000055","0055AA","55AAFF","AAFFFF","FFFFFF"),r,(-.02,.32,.72,.94))
def swing_chain(v,rel):
    "a heavy ball on a chain; the old picture says where the ball and the links are"
    im=v["im"];h,w=im.shape[:2];m=im[...,3]>0;c=(im[...,:3].astype(int).sum(2));cy=np.isin(im[...,2],(170,255))&(im[...,1]>150)&(im[...,0]<200)&m;p=np.argwhere(cy);by_,bx=p.mean(0) if len(p) else (6,6);far=np.argwhere(m);k=far[((far-[by_,bx])**2).sum(1).argmax()];o=new(w,h);d=np.hypot(k[0]-by_,k[1]-bx);n=max(1,int(round(d/6.)))
    for i in range(1,n+1):
        q=i/n;x,y=bx+(k[1]-bx)*q+.5,by_+(k[0]-by_)*q+.5;s=Sh(w,h);s.oval(x,y,3.1);s.oval(x,y,1.3,1.3,0);o=over(o,lit(s.m,IRON,1.6,(-.02,.25,.6,.9)))
    return over(o,mace(.5,("000055","555555","AAAAAA","FFFFFF","FFFFFF"),8,16,4.8,7.6) if False else np.zeros_like(o),place(w,h,mace(.5,("000055","555555","AAAAAA","AAFFFF","FFFFFF"),8,15,4.6,7.4),bx-7,by_-7))
def place(w,h,s,x,y):o=new(w,h);put(o,s,x,y);return o
for li,v in refs(0x5f).items():X_[0x5f,li]=[swing_chain(v,0)]
def hang(v):
    im=v["im"];h,w=im.shape[:2];o=new(w,h);y=10
    while y<h-2:s=Sh(w,h);s.oval(8,y+3,2.6,3.4);s.oval(8,y+3,1,1.7,0);o=over(o,lit(s.m,IRON,1.5,(-.02,.25,.6,.9)));y+=5.4
    return over(o,place(w,h,mace(.5,("000055","555555","AAAAAA","AAFFFF","FFFFFF"),8,14,4.4,6.9),1,-1))
for li,v in refs(0x60).items():X_[0x60,li]=[hang(v)]
O["club"]=[lit(Sh(8,16).oval(4,4,3.4).oval(4,11,3.8,4.6).m,("550000","AA5500","AA5500","FFAA55"),3.5,(-.02,.36,.8))]
def cock(v):
    m=v["im"][...,3]>0;return lit(m,("550000","AA5500","FF5500","FFAA55","FFFFAA"),2.2,(-.02,.30,.58,.86))
for li,v in refs(0x69).items():X_[0x69,li]=[cock(v)]
def stake(v,seed):
    im=v["im"];m=im[...,3]>0;h,w=m.shape;y=np.flatnonzero(m.any(1));y0=int(y[0])
    if h<=16 and li==0xa59b:return lit(m,("550000","AA5500","FFAA55"),2)
    p=Sh(w,h).poly((4,y0),(7.6,y0+6),(7.6,h),(.4,h),(.4,y0+6)).m;a=lit(p,PINE,4,(-.02,.3,.62,.9));n=noise((h,w),G(seed),(4,.7));a[binary_erosion(p)&(n>1.1)]=[*H("550000"),255];r=G(seed)
    for x in range(w):
        for k in range(int(r.integers(1,4))):a[h-1-k,x]=[*H(("550000","AA5500","AAAA55")[k]),255]
    return a
for i,(li,v) in enumerate(refs(0x6c).items()):X_[0x6c,li]=[stake(v,i)]
LAVA=("AA0000","FF0000","FF5500","FFAA00","FFFF55","FFFFFF")
def lava(v,seed):
    im=v["im"];m=im[...,3]>0;h,w=m.shape;st=(im[...,0]<150)&(im[...,1]>60)&(im[...,2]<60)&m;hot=(im[...,0]>200)&m;hot=binary_dilation(hot,np.ones((1,3)))&(m|np.roll(m,1,1)|np.roll(m,-1,1));o=new(w,h);spout=st.any() and h>=16
    Y,X=np.mgrid[:h,:w];d=distance_transform_edt(np.pad(hot,2,mode="edge"))[2:-2,2:-2];n=noise((h,w),G(seed),(2.6,.9));l=np.clip(d/4.6,0,1)*.9+n*.10+.10*np.sin(Y*.8+seed*2);C=np.stack([H(c) for c in LAVA]);o=M.rgba(C[np.digitize(l,(.16,.34,.52,.74,.98))],hot)
    if spout and st[:12].sum()>30:
        s=Sh(w,h);cx=w/2;s.poly((cx-7.6,0),(cx+7.6,0),(cx+7.4,3),(cx+5.6,7),(cx+5.6,10),(cx-5.6,10),(cx-5.6,7),(cx-7.4,3));q=lit(s.m,("000000","550000","555555","AAAA55","FFFFAA"),4,(-.02,.34,.64,.92),rough=.12,seed=3);z=Sh(w,h).oval(cx,8.6,3.6,2.4).m;q[z]=[*H("FF5500"),255];q[Sh(w,h).oval(cx,9,2.2,1.6).m]=[*H("FFFF55"),255];o=over(o,q)
    return o
for i,(li,v) in enumerate(refs(0x7e).items()):X_[0x7e,li]=[lava(v,i)]
def head(v):
    im=v["im"];m=im[...,3]>0;L,n=label(binary_dilation(m,np.ones((1,3))));o=new(im.shape[1],im.shape[0])
    for s in find_objects(L):
        y=(s[0].start+s[0].stop)/2.;x0,x1=s[1].start,s[1].stop;hh=(s[0].stop-s[0].start)/2.+.6;q=m[s];right=q[:,0].sum()>q[:,-1].sum();p=((x1,y),(x0,y-hh),(x0+2,y),(x0,y+hh)) if right else ((x0,y),(x1,y-hh),(x1-2,y),(x1,y+hh));o=over(o,lit(Sh(im.shape[1],im.shape[0]).poly(*p).m,STEEL_,2.4,(-.02,.4,.7,.95)))
    return o
for li,v in refs(0x9b).items():X_[0x9b,li]=[head(v)]
def star(k):return mace(k*.34,("000055","0055AA","55AAFF","AAFFFF","FFFFFF"),8,16,4.4,8.)
for k in range(3):O["star%d"%k]=[star(k)]
def whirl(t,w=32,h=48,n=6):
    a=new(w,h);r=G(3);f=2*np.pi*t/n
    for y in range(0,h):
        R_=2.6+(1-y/h)**1.15*12.6;cx=w/2+np.sin(y*.16+f)*1.8
        for i in range(int(R_*5)):
            q=i*2*np.pi/(R_*5);x=cx+np.cos(q)*R_;b=np.sin(q);z=np.sin(q*2+y*.95-f*2+np.sin(y*.7)*1.6)
            if b>-.1 and z>.05 or b<=-.1 and z>.55:
                c="FFFFFF" if z>.72 and b>0 else "AAFFFF" if b>0 else "5555AA";X=int(round(x+0));
                if 0<=X<w:a[y,X]=[*H(c),255]
    for i in range(9):
        y=(r.uniform(0,h)-t*h/n)%h;q=r.uniform(0,6.3)+f*2;x=w/2+np.cos(q)*(5+11*(1-y/h));dots(a,("AA5500","55AA00","FFFFAA")[i%3],(int(x),int(y)),(int(x)+1,int(y)))
    return a
O["whirl"]=[whirl(t) for t in range(6)]
def spray(v,cols,seed,r=2.2):return lit(binary_dilation(v["im"][...,3]>0,[[0,0,0],[0,1,1],[0,1,0]]),cols,r,(-.02,.25,.6))
W3=("0055AA","55AAFF","AAFFFF","FFFFFF")
for kd in(0x3d,0x4d,0x102):
    for li,v in refs(kd).items():
        im=v["im"]
        if kd!=0x3d and (im[...,2][im[...,3]>0]).mean()<150:continue
        X_[kd,li]=[spray(v,W3,1)]
def drops(v,cols):
    "falling drops, round below"
    m=v["im"][...,3]>0;return lit(m,cols,2.,(-.02,.2,.5))
for li,v in refs(0x99).items():X_[0x99,li]=[drops(v,("0055AA","55AAFF","AAFFFF","FFFFFF"))]
for li,v in refs(0x6f).items():X_[0x6f,li]=[drops(v,("005500","00AA00","55FF55","FFFFAA"))]
def bubble(m,cols):
    "a thin skin with a shine; one looks through it"
    h,w=m.shape;f=binary_fill_holes(m);e=f&~binary_erosion(f);i=binary_erosion(f)&~binary_erosion(f,iterations=2);o=new(w,h);Y,X=np.mgrid[:h,:w];yy,xx=np.nonzero(f);cy,cx=yy.mean(),xx.mean();o[i&((X-cx)+(Y-cy)>4)]=[*H(cols[1]),255];o[i&((X-cx)+(Y-cy)<-6)]=[*H(cols[2]),255];o[e]=[*H(cols[0]),255]
    if f.sum()>90:
        s=Sh(w,h);q=(yy.max()-yy.min())/2.;p=(xx.max()-xx.min())/2.;s.line(1.6,*curve((cx-p*.62,cy+q*.05),(cx-p*.52,cy-q*.42),(cx-p*.14,cy-q*.66)));o[s.m&f]=[*H("FFFFFF"),255];dots(o,"w",(int(cx+p*.4),int(cy+q*.5)))
    return o
from scipy.ndimage import binary_fill_holes
CB={"y":("FFAA00","FFFF55","FFFFFF"),"g":("00AA00","55FF55","FFFFFF"),"r":("FF0000","FF5555","FFFFFF")}
for kd in(0x9a,0xaa,0xab,0xac):
    for li,v in refs(kd).items():
        im=v["im"]
        if li in(0xaf93,0xb44c):continue
        q=im[im[...,3]>0][:,:3];q=q[(q.min(1)<100)];c=np.median(q,0) if len(q) else (255,255,0);X_[kd,li]=[bubble(im[...,3]>0,CB["y" if c[0]>200 and c[1]>200 else "g" if c[1]>150 else "r"])]
def airb():
    s=Sh(8,16);s.oval(4,8,2.6);s.oval(4,8,1.3,1.3,0);a=new(8,16);a[s.m]=[*H("AAFFFF"),255];return dots(a,"w",(3,6),(2,7))
O["airbubble"]=[airb()]
def puff(cols,seed):
    r=G(seed);s=Sh(8,16);s.oval(3,9,2.4);s.oval(5,7.4,2.2);s.oval(5.2,10.4,1.8);return lit(s.m,cols,2.4,(-.02,.3,.6))
O["puff"]=[puff(("555555","AAAAAA","FFFFFF","FFFFFF"),1)];O["leafbit"]=[lit(Sh(8,16).poly(*curve((.6,11),(3,7.4),(7.4,8),(6,12),(2.4,13),(.6,11))).m,("005500","55AA00","AAFF00"),2,(-.02,.5))]
for li,v in refs(0x51).items():X_[0x51,li]=[lit(v["im"][...,3]>0,("550000","AA5500","FFAA55"),1.6,(-.02,.4))]
def dust(v):
    m=binary_dilation(v["im"][...,3]>0,[[0,1,0],[0,1,0],[0,0,0]]);return lit(m,("AA5500","FFAA55","FFFFAA","FFFFFF"),2.4,(-.02,.35,.7))
for li,v in refs(0x4f).items():X_[0x4f,li]=[dust(v)]
def swish(v):
    im=v["im"];o=im.copy();m=im[...,3]>0;r=(im[...,0]>160)&(im[...,1]<100)&m;w_=(im[...,:3].min(2)>150)&m;o=fire(m,3);o[w_]=[*H("FFFFAA"),255];o[m&(im[...,:3].max(2)<60)]=0;return o
for li,v in refs(0x71).items():
    if v["im"].shape[1]==16:X_[0x71,li]=[swish(v)]
    else:X_[0x71,li]=O["torchfire"]
def falls(t,w=16,h=48,n=6,cols=("0055AA","55AAFF","AAFFFF","FFFFFF")):
    r=G(5);n1=r.normal(size=(h,w+4));n1=gaussian_filter(n1,(3.4,.55),mode="wrap");n1/=n1.std();n1=np.roll(n1,int(t*h/n),0)[:,2:-2];X=np.arange(w);l=.56+n1*.22-np.maximum(0,abs(X-w/2+.5)-w/2+3)*.10;m=np.ones((h,w),bool);e=noise((h,1),r,(3,1))[:,0];e=np.roll(e,int(t*h/n));m[:,0]=e>-.2;m[:,-1]=np.roll(e,9)>-.2;return M.rgba(M.ramp(l,cols,(.2,.52,.84),.18),m)
O["falls"]=[falls(t) for t in range(6)]
O["rockfire"]=[over(comet(16,18,k,False),place(16,18,ball(k,3.4,("550000","AA5500","AA5500","FFAA55"),8,2),4,6)) for k in range(4)]
O["ember"]=[fire(Sh(8,16).poly(*curve((1.4,11.6),(2.6,7+k%2),(4+(k-1)*.5,2.4+k*.6),(5.6,7.6),(6.8,11.6),(5.6,14.4),(4,15.2),(2.4,14.4),(1.4,11.6))).m,k,("AA5500","FFAA00","FFAA00","FFFF55","FFFFAA","FFFFFF"),3.) for k in range(3)]
def sandfall(w,t,n=6):
    r=G(8);n1=gaussian_filter(r.normal(size=(32,w)),(2.4,.5),mode="wrap");n1/=n1.std();n1=np.roll(n1,int(t*32/n),0)[:16];Y=np.mgrid[:16,:w][0];return M.rgba(M.ramp(.62+n1*.2-Y*.014,("550000","AA5500","FFAA00","FFFF55","FFFFAA"),(.12,.42,.70,.95),.12),(n1*.5+1.25-Y/11.+(by(16,w)-.5)*.5)>0)
O["sandfall0"]=[sandfall(8,t) for t in range(6)];O["sandfall1"]=[sandfall(24,t) for t in range(6)]
def cloudstep(k):
    w,h=36,20;s=Sh(w,h);r=G(12+k);R=(5.6,4.4)[k]
    for i in range(7):x=5+i*(w-10)/6.;s.oval(x,(9.6,9)[k]+r.uniform(-.5,1.4),R*r.uniform(.8,1.1)*1.0,R*r.uniform(.8,1.06))
    s.box(5,5,w-10,6,3);m=s.m;m[:3]=False;a=lit(m,("5555AA","AAAAFF","AAFFFF","FFFFFF","FFFFFF"),6,(-.02,.20,.38,.8),rough=.06,seed=k,dith=.2);f=new(w,h);q=Sh(w,h)
    for i in range(6):q.oval(4+i*5.6+r.uniform(-1,1),5.2+r.uniform(-.3,.8),r.uniform(1.8,3),r.uniform(1.6,2.6))
    b=lit(q.m,("AAAAFF","AAFFFF","FFFFFF","FFFFFF"),2.4,(-.02,.15,.4));f[2:9]=b[2:9];return a,f
for k in range(2):q=cloudstep(k);O["cloudstep%d"%k],O["cloudstep%df"%k]=[q[0]],[q[1]]
if __name__=="__main__":show([(k+("+" if len(v)>1 else ""),v[len(v)//3]) for k,v in list(O.items())]+[("%x.%x"%k,v[0]) for k,v in X_.items()],HERE+"/a.png",3,1900)
