"""Level 3: the land of sweets."""
from base import *
from sweets import *
CH=[92-0,93,94,69,72,68,70,71];CH=[93,94,69,72,68,70,71];WA=[1,2];EC=[89,90];MILK=[39,42];CURT=[11]
THING=[12,13,14,15,16,17,18,19,20,21,24,27,28,30,32,33,35,43,44,45,46,47,48,49,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,74,75,76,77,78,79,80,81,82,83,88,91,92]
def tile(v,cols,mark=None):
    r=G(300+v);c=Cv(16,16);m=c.rect(0,0,16,16,1.6);Y,X=np.mgrid[:16,:16];e=np.minimum(np.minimum(X,15-X),np.minimum(Y,15-Y));l=np.full((16,16),.44);l[(Y<=X)&(Y<=15-X)&(e<4)]=.86;l[(X<Y)&(X<15-Y)&(e<4)]=.66;l[(X>Y)&(X>15-Y)&(e<4)]=.24;l[(Y>X)&(Y>15-X)&(e<4)]=.10;l[e>=4]=.50-(X+Y-15)[e>=4]*.018;l+=noise((16,16),r,1.2)*.05+(BAY[Y%4,X%4]-.5)*.12
    o=np.stack([H(q) for q in cols])[np.digitize(l,(.14,.36,.60,.93))];c.a[...,:3]=o;c.a[...,3]=255;c.flat((e==0)&~((Y==0)&(r.random((16,16))<.8)),cols[0])
    if r.random()<.45:c.flat(c.line([(5,6),(5+r.integers(2,5),6)],1),cols[4])
    if r.random()<.16:                                         # a nut
        x,y=r.uniform(6,10),r.uniform(6,10);c.puff(c.ell(x-3,y-2.2,x+3,y+2.2),("550000","AA5500","FFAA55","FFFFAA","FFFFFF"),2.2,out="550000")
    return c.a
DARKC=("000000","550000","AA0000","AA5500","FFAA55");MILKC=("550000","AA5500","AA5555","FFAA55","FFFFAA")
def choc(S,r):
    h,w=S.shape;T=[tile(v,DARKC) for v in range(10)];o=np.zeros((h,w,4),"u1");W=w//16
    for y in range(-1,10):
        for x in range(W):
            t=T[int(r.integers(10))];Y=TOP+y*16;y0=max(0,Y);o[y0:Y+16,x*16:x*16+16]=t[y0-Y:]
    if TOP>16:o[:4]=o[16:20]
    d=distance_transform_edt(np.pad(S,((40,40),(40,40)),mode="edge"))[40:-40,40:-40];dn(o,S&(np.clip((d-16)/50.,0,.75)>by(h,w)*1.05+.05));e=S&~binary_erosion(S,border_value=1);o[e,:3]=H("550000");o[~S]=0;return o
def wafer(S,r):
    h,w=S.shape;o=np.zeros((h,w,4),"u1");A=[]
    for v in range(6):
        c=Cv(16,16);m=c.rect(0,0,16,16,3);c.puff(m,("AA5500","FFAA00","FFAA55","FFFF55","FFFFAA") if v%2 else ("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF"),5,out="AA5500",grain=.1);q=G(v)
        for y in(4,8,12):
            for x in(4,8,12):c.flat(c.disc(x,y,.9),"AA5500");c.a[y,x-1]=[*H("FFFFFF"),255]
        A.append(c.a)
    for y in range(10):
        for x in range(w//16):o[TOP+y*16:TOP+y*16+16,x*16:x*16+16]=A[int(r.integers(3))*2+(x+y)%2]
    o[:TOP]=o[TOP:TOP+TOP];o[~S]=0;return o
WALLC=("000000","550000","550055","AA0055","AA55AA")
def fudge(S,r):return rock(S,r,WALLC,19,14,90.,.05,1.0)
MATS=dict(choc=choc,wafer=wafer,fudge=fudge)
def slope_(c,S,Ls,Lw,idx):
    X=np.arange(16);Y=np.arange(16)[:,None]
    for y,x in np.argwhere(np.isin(c.m,[68,70,71])):
        b=c.m[y,x];t={68:Y>=15-X,71:Y>=X,70:Y<=X}[int(b)];yy=TOP+y*16;xx=x*16;S[yy:yy+16,xx:xx+16]=t;Ls[yy:yy+16,xx:xx+16]=np.where(t,idx["choc"],-1);Lw[yy:yy+16,xx:xx+16]=np.where(t,-1,100 if c.st.number==0 else idx["fudge"])
def mk(n):
    k={} if n==0 else dict(wall={"fudge":[0]+THING},holes=((40,86),(26,44),(20,34),2))
    st=Style(2,0,sky=([0]+THING if n==0 else [])+CURT,solid={"choc":CH,"wafer":WA,"eclair":EC},water=(),live={85:"cupcake"},mats=dict(MATS,eclair=lambda S,r:np.zeros(S.shape+(4,),"u1")),crisp=("wafer","eclair"),fringe={"icing":[68,71,93,94]},seed=73,name="sweets",**k);st.amount=.05;st.wob=0.;st.pre=slope_;st.number=n;return st
STYLES=[mk(0),mk(1)];style=lambda A:STYLES[int(A in(2,4))]
def eclair(w):
    c=Cv(w,16)
    m=c.rect(0,2,w,16,6);c.puff(m,WAF,7,out="AA5500",grain=.08);c.puff(c.rect(1,0,w-1,8,5),SAUCE,4,out="000000");Y,X=np.mgrid[:16,:w]
    for x in range(5,w-3,6):
        d=int(4+2*np.sin(x*1.7));c.puff(c.rect(x-3,4,x+3,6+d,3),SAUCE,3)
    c.puff((Y==9)|(Y==10)&(X>2)&(X<w-3),VAN,1.5) if False else None
    for x in range(4,w-4,5):c.a[2+(x%3),x]=[*H("FFAAFF" if x%2 else "FFFFFF"),255]
    c.flat(c.line([(6,2.4),(w*.4,2.4)],1),"FFAA55");return c.a
def icing(c,cols,r):
    "icing runs down over the edge of whatever is made of chocolate"
    S=c.S;W=c.w;ok=c.up(np.isin(c.m,[93,94,68,71]));k=np.zeros((PH,W),bool);T=S&~np.r_[np.ones((1,W),bool),S[:-1]]&ok;n=noise((1,W),r,(0,3.4))[0];n2=noise((1,W),r,(0,1.3))[0]
    for y,x in np.argwhere(T):
        if y<6 or S[max(0,y-14):y,x].any():continue
        d=int(5+max(0,n[x])*4.2+n2[x]*.8);k[y:y+d,x]=True
    k=binary_dilation(k,np.array([[0,1,0],[1,1,1],[0,1,0]],bool))&(S|np.roll(S,1,0));k&=~np.roll(~S,-0,0)|True
    cv=Cv(1,1,c.level);sh=np.roll(k,2,0)&S&~k;c.level[sh,:3]=darker(c.level[sh][:,:3]);k&=S;cv.w,cv.h=W,PH;cv.puff(k,cols,3.2,tone=.08,out=None);e=k&~np.roll(k,-1,0)&np.roll(S,-1,0);c.level[e,:3]=H(cols[1])
    for y,x in np.argwhere(k&(r.random((PH,W))<.035)):
        if x+1<W and k[y,x+1] and y<PH-1:q=["FF0000","FFFF55","00AAFF","00AA00","FF55AA","AA55FF"][int(r.integers(6))];c.level[y,x,:3]=H(q);c.level[y,x+1,:3]=H(q)
    c.S=S
def dress(c):
    m=c.m;r=c.rng
    I=[STRAW,STRAW,VAN,PIST,VAN,STRAW][c.A%6];icing(c,I,r)
    # wafers that hang down from above
    for k,x,y,w,h in groups(m,CURT):
        for a,b,cw,ch in __import__("c1").rects(k):
            W,HH=cw*16,ch*16+(TOP if y+b==0 else 0);Y0=TOP+(y+b)*16-(TOP if y+b==0 else 0);X0=(x+a)*16;Y,X=np.mgrid[:HH,:W];cv=Cv(W,HH+3);M=np.zeros((HH+3,W),bool);M[:HH]=True
            l=.60-.18*((X/W)-.5)*2+noise((HH,W),r,(2,2))*.06+(by(HH,W)-.5)*.2;d=((X+Y)%10<1)|((X-Y)%10<1);l=np.where(d,l-.36,l);l=np.where(np.roll(d,1,0)&~d,l+.24,l);l[:,:2]+=.3;l[:,-2:]-=.4;l[-2:]-=.35
            o=np.stack([H(q) for q in("AA5500","FFAA55","FFFF55","FFFFAA")])[np.digitize(l,(.22,.46,.80))];below=m[min(9,y+b+ch),x+a:x+a+cw]
            v=c.back[Y0:Y0+HH,X0:X0+W];bite=np.ones((HH,W),bool)
            if not np.isin(below,CURT+CH).all():bite=Y<HH-1-np.abs(noise((1,W),r,(0,2.))[0])*2.2
            v[bite,:3]=o[bite];v[bite,3]=255
            if not np.isin(below,CURT+CH).all():
                e=np.zeros((PH,c.w),bool);e[Y0:Y0+HH,X0:X0+W]=bite;e&=~np.roll(e,-4,0)
                cc=Cv(1,1,c.back);cc.w,cc.h=c.w,PH;cc.puff(e,SAUCE,2)
    sh=np.roll(np.roll(c.S,6,0),4,1)&~c.S;v=c.back[...,3]>0;dn(c.back,v&sh&(by(PH,c.w)<.6))
    # milk
    W_=0
    for k,x,y,w,h in groups(m,MILK):
        for a,b,cw,ch in __import__("c1").rects(k):pool(c,k[b:b+ch,a:a+cw],(x+a)*16,TOP+(y+b)*16,cw*16,ch*16,("FFAAAA","FFFFAA","FFFFFF","FFFFFF"),6)
    # sweets that stand about
    done=lambda *a:np.isin(m,a)
    for k,x,y,w,h in groups(m,[74,77,75,78,76,79]):
        for i in range(0,w-1):
            if m[y,x+i]==74 or (m[y:y+h,x+i]==74).any():
                yy=y+int(np.flatnonzero(m[y:y+h,x+i]==74)[0]);j=yy
                while j<10 and m[j,x+i] in(74,75,76):j+=1
                L_=[(ORG,CREAM),(STRAW,WHT),(LEAFG,CREAM),(BLUE,WHT)][(x+i+c.A)%4];put(c.back,lolly(32,(j-yy)*16-31,*L_),(x+i)*16-1,TOP+yy*16)
    for x in range(m.shape[1]-1):
        t=np.flatnonzero(np.isin(m[:,x],[80,81]));q=np.flatnonzero(np.isin(m[:,x],[14,15]));u=np.flatnonzero(np.isin(m[:,x],[12,13]))
        for z in np.split(t,np.flatnonzero(np.diff(t)>1)+1) if len(t) else []:
            y0,j=int(z[0]),int(z[-1])+1;f=0
            while j<10 and m[j,x] in(14,15):j+=1;f+=1
            put(c.back,swirl(36,(j-y0)*16+4,*[(VAN,STRAW),(VAN,PIST),(VAN,LEMON),(VAN,SAUCE)][(x//4)%4],foot=f*16),x*16-2,TOP+y0*16-4)
        for z in np.split(u,np.flatnonzero(np.diff(u)>1)+1) if len(u) else []:
            y0,j=int(z[0]),int(z[-1])+1;f=0
            while j<10 and m[j,x] in(14,15):j+=1;f+=1
            put(c.back,scoop(36,(j-y0)*16+4,[VAN,STRAW,VAN,PIST][(x//3)%4],foot=max(4,f*16),extra="sauce" if (x//3)%4 in(0,2) else "cherry"),x*16-2,TOP+y0*16-4)
    for k,x,y,w,h in groups(m,[43,44,45,46,47,48,49]):put(c.back,fir(w*16,h*16+4),x*16,TOP+y*16-4)
    for ids,A,B in(((20,21,24),PIST,VAN),((27,28,30),LEMON,VAN),((32,33,35),STRAW,VAN)):
        for k,x,y,w,h in groups(m,ids):put(c.back,cake(w*16+2,h*16+10,A,top=B,fruit=[RED,ORG,RED][x%3],seed=x),x*16-1,TOP+y*16-10)
    # the cakes in their wafer boxes
    for k,x,y,w,h in groups(m,[51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67]):
        v=set(m[y:y+h,x:x+w][k].tolist());A=SAUCE if v&{52,53} else PIST if v&{57,58} else STRAW if v&{64,65} else VAN;cc=c.level if v&{59,60,61,62} else c.back
        put(c.back,cake(w*16,h*16+2,A if A is not SAUCE else MILKC,top=VAN,fruit=LEMON if v&{60} else RED if v&{66} else SAUCE,seed=x),x*16,TOP+y*16-2)
        for (yy,xx) in np.argwhere(np.isin(m[y:y+h,x:x+w],[59,60,61,62])):c.level[TOP+(y+yy)*16:TOP+(y+yy)*16+16,(x+xx)*16:(x+xx)*16+16]=0
    for k,x,y,w,h in groups(m,EC):
        for i in range(0,w-1,2):put(c.level,eclair(32),(x+i)*16,TOP+y*16)
    for k,x,y,w,h in groups(m,[88]):
        q=gumdrop(16,13,PIST)[::-1];swing(c,q,x*16,TOP+y*16-1,30.)
    for k,x,y,w,h in groups(m,[91,92]):
        y0=0 if y==0 else TOP+y*16-3;x0=x*16;hh=TOP+(y+h)*16-y0
        for q in(0,12):
            cv=Cv(4,hh);Y,X=np.mgrid[:hh,:4];cv.puff(np.ones((hh,4),bool),WHT,2);cv.puff(np.ones((hh,4),bool),RED,2,part=((X+Y)%8)<4);put(c.back,cv.a,x0+q,y0)
        for j in range(5,hh,8):
            cv=Cv(10,5);cv.puff(cv.rect(-2,0,12,4),PIST,2);cv.flat(cv.rect(0,3.6,10,5),"005555");put(c.back,cv.a,x0+4-1,y0+j)
    # small things
    T=[(x,y) for x,y in tops(c.S,40)];used=[];busy=c.back[...,3]>0
    BAG=[gumdrop(14,12,LEAFG),gumdrop(14,12,STRAW),gumdrop(14,12,ORG),gingerman(),cane(18,40),gumdrop(14,12,BLUE),lolly(18,16,RED,WHT),scoop(24,34,foot=18),cotton(34,46),cotton(30,40,PIST),gumdrop(12,10,PURP)]
    Ts=set(T)
    for i in range(c.w//40):
        x,y=T[int(r.integers(len(T)))];s=BAG[int(r.integers(len(BAG)))];h_,w_=s.shape[:2]
        if x<24 or x>c.w-24 or y>172 or (x-w_//2,y) not in Ts or (x+w_//2,y) not in Ts or any(abs(x-u)<34 for u in used) or busy[max(0,y-h_):y-1,x-w_//2:x+w_//2].any() and c.st.number==0 or np.isin(m[min(9,(y-TOP)//16),max(0,x//16-1):x//16+2],[85,91,92]).any() or np.isin(m[max(0,(y-TOP)//16-1),max(0,x//16-1):x//16+2],[85,91,92,39]).any():continue
        g.paste(c.back,s,x,y);used.append(x)
    if c.st.number:
        ceiling(c,.03,lambda x,t:drops(c,x,t))
    c.swarms=[swarm(10,2,5,("FF55AA","55FFFF","FFFF55","FFFFFF"),-.05,.22,7,.03,w=420.),swarm(8,1,1,("FFFFFF","FFAAFF"),.06,-.03,8,.03,.04,w=400.)]
def drops(c,x,t):
    "sauce that has run down from the ceiling"
    n=int(c.rng.integers(5,17));cc=Cv(1,1,c.back);cc.w,cc.h=c.w,PH;cc.puff(cc.rect(x-2.6,t-3,x+2.6,t+n,2.5),[SAUCE,STRAW,VAN][int(c.rng.integers(3))],3)
    if c.rng.random()<.3:
        e=np.flatnonzero(c.S[t+4:,x]);item(c,"drip",x,t+n-2,int(e[0])+t+4 if len(e) else 179)
q=Cv(17,10);q.puff(q.ell(3,1,14,9),STRAW,4,out="AA0055");q.puff(q.poly((0,1),(5,5),(0,9)),WHT,2,out="AA0055");q.puff(q.poly((17,1),(12,5),(17,9)),WHT,2,out="AA0055");add("gumfish",q.a,np.roll(q.a,0,0));L.number()
def ridge(a,t,cols,seed,sx=12,sy=5):
    "soft heaps: cream and ice"
    h,w=a.shape[:2];Y=np.arange(h)[:,None];S=Y>=t[None];c=Cv(1,1,a);c.w,c.h=w,h;c.r=G(seed);c.puff(S,cols,26,grain=.10,dith=.3)
def candy():
    s=sky([(0,"5500AA"),(18,"AA55FF"),(56,"FFAAFF"),(96,"FFFFAA"),(124,"FFFFFF")],stars=0);c=Cv(320,PH,s);c.puff(c.disc(236,40,17),WAF,12,out=None)
    for x,y in((230,34),(241,38),(235,47),(228,44),(244,46)):c.flat(c.disc(x,y,1.6),"AA5500")
    Ly=[];a=blank(FW(.07,2048));w=a.shape[1];r=G(3);cc=Cv(1,1,a);cc.w,cc.h=w,PH;x=10
    L_=[]
    while x<w+40:L_.append((x,r.uniform(40,80),r.uniform(56,100)));x+=r.uniform(36,64)
    for x,h,ww in sorted(L_,key=lambda q:-q[1]):              # mountains of ice cream, sauce on their tops
        pts=[(x+np.sin(i*.55)*ww/2*np.sin(min(1,(1-abs(i)/12.))*1.57)**.0*0+i/12.*ww/2,136-h*(1-(abs(i)/12.)**1.6)) for i in range(-12,13)];k=cc.poly((x-ww/2,140),*pts,(x+ww/2,140));p=[("FFAAFF","FFAAFF","FFFFFF","FFFFFF","FFFFFF"),("AAAAFF","AAFFFF","FFFFFF","FFFFFF","FFFFFF"),("FFAA55","FFFFAA","FFFFAA","FFFFFF","FFFFFF")][int(r.integers(3))];cc.puff(k,p,20,grain=.05)
        Y,X=np.mgrid[:PH,:w];n=noise((1,w),r,(0,2.6))[0];top=k&(Y<136-h*.62+n[None]*5);cc.puff(top,("AA5555","AA5555","AA5500","FFAA55","FFAAAA"),8);cc.puff(cc.disc(x,136-h,4),("AA0055","FF5555","FF5555","FFAAAA","FFFFFF"),4)
    ridge(a,wave(w,132,5,4),("AAAAFF","FFAAFF","FFAAFF","FFFFFF","FFFFFF"),5);Ly.append((.06,a))
    a=blank(FW(.18,2048));w=a.shape[1];r=G(6);t=wave(w,146,8,7);x=20
    ridge(a,t,("AA55AA","FF55AA","FFAAFF","FFAAFF","FFFFFF"),8)
    while x<w-20:
        k=r.random();y=int(t[int(x)])+5
        if k<.45:q=cotton(int(r.uniform(28,46)),int(r.uniform(40,64)),[STRAW,("5555AA","55AAFF","AAFFFF","FFFFFF","FFFFFF"),PIST,LEMON][int(r.integers(4))],r)
        elif k<.60:q=gingerhouse(54,52,[STRAW,VAN][int(r.integers(2))])
        elif k<.78:q=lolly(int(r.uniform(18,28)),int(r.uniform(16,30)),*[(RED,WHT),(BLUE,WHT),(ORG,CREAM),(LEAFG,CREAM)][int(r.integers(4))])
        elif k<.90:q=cane(20,int(r.uniform(40,60)))
        else:q=scoop(34,54,[VAN,STRAW,PIST][int(r.integers(3))],extra="sauce")
        g.paste(a,q,x,y);x+=r.uniform(20,60)
    k=np.zeros((PH,w),bool);b=wave(w,156,4,9);kk=np.arange(PH)[:,None]>=b[None];cc=Cv(1,1,a);cc.w,cc.h=w,PH;cc.puff(kk,("AA0055","FF55AA","FFAAFF","FFFFFF","FFFFFF"),14,grain=.1);Ly.append((.17,a))
    a=blank(FW(.40,2048));w=a.shape[1];r=G(9);t=wave(w,164,5,5);cc=Cv(1,1,a);cc.w,cc.h=w,PH;cc.puff(np.arange(PH)[:,None]>=t[None],("550000","AA5500","AA5555","FFAA55","FFFFAA"),12,grain=.08);k=np.arange(PH)[:,None];n=noise((1,w),r,(0,4.))[0];cc.puff((k>=t[None])&(k<t[None]+4+np.maximum(0,n[None])*4),VAN,4);x=10
    while x<w-10:
        y=int(t[int(x)])+4;k=r.random();q=cotton(int(r.uniform(44,66)),int(r.uniform(74,108)),[STRAW,PIST,("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF"),STRAW][int(r.integers(4))],r) if k<.34 else gumdrop(int(r.uniform(16,26)),int(r.uniform(14,22)),[LEAFG,STRAW,ORG,PURP,RED][int(r.integers(5))]) if k<.72 else gingerman() if k<.84 else cane(24,60)
        g.paste(a,q,x,y);x+=r.uniform(26,90)
    Ly.append((.38,a))
    for i,(n,q) in enumerate((("puffcloud0",("AA55AA","FFAAFF","FFFFFF","FFFFFF","FFFFFF")),("puffcloud1",("5555FF","AAAAFF","FFFFFF","FFFFFF","FFFFFF")))):pass
    M=[mover("puffcloud%d"%(i%3),0,0,.02,i*140,14+i*23%60,.05+.02*(i%3),760,turned=0,ticks=30) for i in range(6)]+[mover("airship",0,1,.1,80+i*260,56+i*19,.22*(-1)**i,560,9,.03,i,ticks=20,turned=0) for i in range(2)]
    return dict(sky=s,layers=Ly,movers=M,swarms=[swarm(22,1,5,("FF55AA","5555FF","FFFF55","FFFFFF"),-.05,.12,6,.03,par=.2,w=420.)])
for i,(w,h,q) in enumerate(((60,22,("AA55AA","FFAAFF","FFFFFF","FFFFFF","FFFFFF")),(44,17,("AA55FF","FFAAFF","FFFFFF","FFFFFF","FFFFFF")),(78,28,("FF55AA","FFAAFF","FFAAFF","FFFFFF","FFFFFF")))):
    c_=Cv(w,h);r_=G(i)
    for j in range(9):t=r_.uniform(-1,1);d=h*.28*(1.3-abs(t)*.7);c_.puff(c_.disc(w/2+t*(w/2-d-1),h*.64-(1-t*t)*h*.24*r_.random(),d),q,d,grain=.07)
    c_.puff(c_.rect(3,h*.62,w-3,h*.92,h*.15),q,4);add("puffcloud%d"%i,c_.a)
add("donutufo",donut(20,STRAW));L.number()
def hall():
    "a cave under the sweets: glowing jelly, columns of candy"
    s=sky([(0,"550055"),(40,"AA0055"),(80,"FF55AA"),(118,"FFAA55"),(140,"FFFFAA")],dith=1.4);Ly=[]
    a=blank(FW(.14,2048));w=a.shape[1];r=G(3);ridge(a,wave(w,140,9,4),("550055","AA0055","FF55AA","FFAAAA","FFFFFF"),5);x=20
    while x<w-20:g.paste(a,cotton(int(r.uniform(26,40)),int(r.uniform(40,60)),("AA0055","FF55AA","FF55AA","FFAAFF","FFFFFF"),r),x,int(wave(w,140,9,4)[int(x)])+5);x+=r.uniform(24,60)
    Ly.append((.14,a));a=blank(FW(.38,2048));w=a.shape[1];cc=Cv(1,1,a);cc.w,cc.h=w,PH;x=20;Y,X=np.mgrid[:PH,:w]
    while x<w-30:
        k=cc.rect(x,0,x+13,PH);cc.puff(k,WHT,7,out="AA55AA");cc.puff(k,STRAW,7,part=((X+Y)%28)<14);x+=r.uniform(70,130)
    t=wave(w,164,5,6);cc.puff(Y>=t[None],SAUCE,12);x=40
    while x<w-20:g.paste(a,gumdrop(int(r.uniform(18,30)),int(r.uniform(16,24)),[LEAFG,PURP,ORG,STRAW][int(r.integers(4))]),x,int(t[int(x)])+4);x+=r.uniform(20,60)
    Ly.append((.38,a));return dict(sky=s,layers=Ly,movers=[mover("gumfish",1,1,.25,60+k*120,60+k*21%70,.5,90,9,.05,k,ticks=8,turned=1) for k in range(5)],swarms=[swarm(18,1,4,("FFFFFF","FFAAFF"),.02,-.16,5,.03,par=.3)])
B=dict(candy=candy,sweethall=hall)
def backs(A):return ("candy","sweethall") if A not in(2,4) else ("sweethall","candy")

#ARENA
ARENA=np.frombuffer(mapof(2,0),"u1").reshape(-1,10).T.astype(int)
abacks=("candy",);astyle=lambda:style(0)
