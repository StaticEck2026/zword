"""Level 4: the library; big books, small Mickey."""
from base import *
from draw import *
from c1 import rects
LAT=[113];LATX=[121];DESK=[59,61,63,60,62,114];ERA=[25,26,29,30,79,80];BOOK=[64,65,66,67,68,69,111,112];CUPS=[46,47,48,49,50,51,53,57,58,104,105,108,124,125,126];PIANO=[83,33];TEA=[41,44]
THING=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,31,32,34,35,39,45,52,54,55,56,81,82,86,87,88,89,91,92,93,94,95,96,97,98,99,100,101,102,103,106,107,109,116,117,118,119,122,123,85,120]
WOODC=("550000","AA0000","AA5500","FF5500","FFAA55");MAHO=("000000","550000","550000","AA0000","AA5500");DARKW=("000000","000000","550000","550000","AA5500")
def lattice(v,front=True):
    "an inlaid wooden tile"
    c=Cv(16,16);r=G(500+v);Y,X=np.mgrid[:16,:16];c.puff(c.rect(0,0,16,16,1.5),("550000","AA5500","FFAA00","FFAA55","FFFFAA"),2.5,out="550000",dith=.1);i=c.rect(2,2,14,14,.5);l=.5+noise((16,16),r,(3,.7))*.10-(X+Y-15)*.012;o=np.stack([H(q) for q in("550000","AA0000","AA0000","FF5555")])[np.digitize(l,(.3,.5,.78))];c.a[i,:3]=o[i]
    a=(X-Y)%6;b=(X+Y-1)%6;k=i&((a==0)|(b==0));up=((X-Y)//6+(X+Y-1)//6)%2==0;c.a[k,:3]=H("FFAA00");c.a[k&(a==0)&up,:3]=H("FFFF55");s=i&~k&(np.roll(k,1,0)|np.roll(k,1,1));c.a[s,:3]=H("550000");c.a[2,2:14]=[*H("550000"),255];c.a[2:14,2]=[*H("550000"),255];return c.a
def tiles(T,seed):
    def f(S,r):
        h,w=S.shape;o=np.zeros((h,w,4),"u1")
        for y in range(-1,10):
            for x in range(w//16):Y=TOP+y*16;y0=max(0,Y);o[y0:Y+16,x*16:x*16+16]=T[int(r.integers(len(T)))][y0-Y:]
        o[:4]=o[16:20];d=distance_transform_edt(np.pad(S,((40,40),(40,40)),mode="edge"))[40:-40,40:-40];dn(o,S&(np.clip((d-18)/52.,0,.62)>by(h,w)*1.05+.05));e=S&~binary_erosion(S,border_value=1);o[e,:3]=H("550000");o[~S]=0;return o
    return f
blank_=lambda S,r:np.zeros(S.shape+(4,),"u1")
def deskwood(S,r):
    h,w=S.shape;Y,X=np.mgrid[:h,:w];n=noise((h,w),r,(.7,9))*.12+noise((h,w),r,(2,24))*.10;l=.42+n;o=ramp(l,MAHO,(.12,.40,.62,.86),.14);o=np.dstack([o,np.full((h,w),255,"u1")]);o[~S]=0;return o
MATS=dict(lattice=tiles([lattice(v) for v in range(6)],1),desk=deskwood,eraser=blank_,book=blank_,cup=blank_,piano=blank_)
def mk(n):
    if n==1:st=Style(3,1,sky=[0],water=TEA,solid={"cup":[40]},live={},mats=MATS,crisp=("cup",),seed=74,name="tea")
    else:st=Style(3,0,sky=[0]+THING+LATX,solid={"lattice":LAT,"desk":DESK,"eraser":ERA,"book":BOOK,"cup":CUPS,"piano":PIANO},live={110:"draught"},mats=MATS,crisp=("lattice","desk","eraser","book","cup","piano"),fringe={"rug":[]},seed=74,name="library")
    st.amount=0.;st.wob=0.;st.number=n;return st
STYLES=[mk(0),mk(1)];style=lambda A:STYLES[int(A==6)]
def runs(v):
    "stretches of equal values: (value, from, to)"
    i=0;o=[]
    while i<len(v):
        j=i
        while j<len(v) and v[j]==v[i]:j+=1
        o.append((v[i],i,j));i=j
    return o
def erasers(c):
    H2={25:"BB",26:"RR",29:"WW",30:"WW",79:"BW",80:"WR"};m=c.m;r=c.rng
    for y in range(10):
        row="".join(H2.get(int(b),"..") for b in m[y])
        # a rubber: its paper sleeve in red or blue and the bare end
        for v,a,b in runs(row):
            if v==".":continue
            w=(b-a)*8;q=Cv(w,16);wh=v=="W";cols=dict(B=("000055","0000AA","5555FF","5555FF","AAFFFF"),R=("550000","AA0000","FF5555","FF5555","FFAAAA"),W=("5555AA","AAAAAA","FFFFFF","FFFFFF","FFFFFF"))[v];q.puff(q.rect(0,0,w,16,3.5 if wh else 1),cols,4.5,out=cols[0] if not wh else "5555AA",grain=.05)
            if not wh:
                q.flat(q.rect(0,4,w,5)|q.rect(0,11,w,12),cols[4]);q.flat(q.rect(0,5,w,6)|q.rect(0,12,w,13),cols[1])
                for i in range(5,w-7,5):q.flat(q.rect(i,7,i+3+(i%2),9.4),"FFFFFF")
            else:
                for _ in range(3):x_,y_=r.uniform(2,w-3),r.uniform(3,13);q.flat(q.ell(x_-1,y_-.7,x_+1.6,y_+.7),"AAAAFF")
            Y0=TOP+y*16
            if y==0:put(c.level,q.a,a*8,4);put(c.level,q.a[12:],a*8,0)
            put(c.level,q.a,a*8,Y0)
def bookspine(w,h,col,r,top=True):
    q=Cv(w,h);C_=dict(b=("000055","0000AA","5555FF","5555FF","55AAFF"),n=("000000","000055","0000AA","0055AA","5555FF"),r=("550000","AA0000","FF5555","FF5555","FFAAAA"),g=("005500","005500","55AA55","55AA55","AAFFAA"),y=("550000","AA5500","FFAA55","FFAA55","FFFFAA"),v=("000055","5500AA","AA55FF","AA55FF","FFAAFF"))[col];m=q.rect(0,3 if top else 0,w,h+4,1.6);q.puff(m,C_,w*.5,out=C_[0],grain=.05,hard=1.15)
    if top:
        q.flat(q.rect(1,0,w-1,4),"FFFFAA")
        for i in range(2,w-1,2):q.a[0:4,i]=[*H("AAAA55"),255]
        q.flat(q.rect(1,3,w-1,4),C_[0])
    g_=("FFFF55","FFAA00","AA5500")
    for y in (9,13,h-12,h-8) if h>40 else (h-6,):
        if 4<y<h-1:
            for x in range(1,w-1):q.a[y,x]=[*H(g_[0] if x<w*.4 else g_[1] if x<w*.8 else g_[2]),255]
    for y in range(26,h-24,30):                              # bands across the back
        for k,c_ in((0,C_[3]),(1,C_[2]),(2,C_[0])):q.a[y+k,1:w-1]=[*H(c_),255]
    if h>54 and w>=9:
        y=18+int(r.integers(0,6));e=int(min(h-18,y+r.integers(18,34)))
        for yy in range(y,e,2):
            if r.random()<.86:q.flat(q.rect(w/2-1.5+r.integers(0,2)*.6,yy,w/2+1.5,yy+1),"FFFF55" if col!="y" else "550000")
    if h>30:q.flat(q.star(w/2,h-18,min(3.2,w*.28)),"FFFF55")
    return q.a
def books(c):
    m=c.m;r=c.rng;HF={64:"rr",65:"rr",66:"bb",67:"bb",68:"nn",69:"nn",111:"nr",112:"nr"};col=[]
    for x in range(m.shape[1]):
        k=np.flatnonzero(np.isin(m[:,x],BOOK))
        for z in np.split(k,np.flatnonzero(np.diff(k)>1)+1) if len(k) else []:
            for i in range(2):col.append((x*2+i,int(z[0]),int(z[-1])+1,HF[int(m[z[0],x])][i],int(m[z[0],x]) in(64,66,68,111)))
    i=0;done=set()
    D_={(x,a):(b,k,t) for x,a,b,k,t in col}
    for (x,a),(b,k,t) in sorted(D_.items()):
        if (x,a) in done:continue
        n=1;most=[1,2,2,3][int(r.integers(4))]+(k=="n")
        while n<most and (x+n,a) in D_ and D_[(x+n,a)][:2]==(b,k):n+=1
        for j in range(n):done.add((x+j,a))
        kk=k if r.random()<.72 else {"b":"g","r":"y","n":"v"}[k];y0=TOP+a*16;h=TOP+b*16-y0
        if a==0:y0=-6;h=TOP+b*16+6
        put(c.level,bookspine(n*8,h,kk,r,True),x*8,y0)
def desk(c):
    "a polished top with a moulding, drawers with brass knobs under it"
    m=c.m;S=c.up(np.isin(m,DESK));Y,X=np.mgrid[:PH,:c.w];r=c.rng;n=noise((PH,c.w),r,(.6,14))
    for y in range(10):
        for v,a,b in runs(list(np.isin(m[y],[59,61,63]))):
            if not v:continue
            Y0=TOP+y*16;x0,x1=a*16,b*16;L_=not c.S[Y0+4,x0-1] if x0 else False;R_=not c.S[Y0+4,x1] if x1<c.w else False
            for j,q in enumerate(("FFAA55","FFAA55","FFAA00","FFAA00","AA5500","AA5500","550000","AA5500","550000","000000","000000")):
                xx=np.arange(x0,x1);cc=np.tile(H(q),(len(xx),1));k=n[Y0+j,x0:x1];
                if j in(1,2,3,4):cc[k>1.0]=H(["","FFFFAA","FFAA55","FF5500","FFAA00"][j]);cc[k<-1.1]=H(["","FFAA00","AA5500","AA5500","550000"][j])
                if j==0:cc[k>.4]=H("FFFFAA")
                c.level[Y0+j,x0:x1,:3]=cc;c.level[Y0+j,x0:x1,3]=255
            for e,s in((x0,1),(x1-1,-1)):
                if (e==x0 and L_) or (e==x1-1 and R_):                   # turned edge
                    c.level[Y0:Y0+1,min(e,e+s):max(e,e+s)+1]=0;c.level[Y0+8:Y0+16,(e if s>0 else e-2):(e+3 if s>0 else e+1)]=0 if False else c.level[Y0+8:Y0+16,(e if s>0 else e-2):(e+3 if s>0 else e+1)]
            for x in range(a,b-1):                             # legs
                if m[y,x]==59 and m[y,x+1]==61:
                    j=y+1
                    while j<10 and m[j,x]==60:j+=1
                    h=TOP+j*16-Y0-10;q=Cv(32,max(6,h));q.puff(q.rect(0,0,32,h+3),WOODC,3,out="550000",grain=.06)
                    for d in range(3,h-6,22):
                        e=min(h-2,d+18);k=q.rect(4,d,28,e,1);q.puff(k,WOODC,2.2,out="550000",tone=.08);q.puff(q.disc(16,(d+e)/2,2.3),GOLD,2.3,out="550000")
                    nn=noise((q.h,32),r,(.6,6));z=q.a[...,3]>0;dn(q.a,z&(nn>1.3));put(c.level,q.a,x*16,Y0+10)
def ruler(c,x,y,h):
    "clear plastic: what is behind shines through"
    a=c.back;y0=0 if y<=TOP else y;n=y+h-y0;X=np.arange(32)
    for j in range(n):
        yy=y0+j;t=(j+2*X)
        for i in range(32):
            e=i in(0,31);tick=(i<7 or i>24) and j%4==0 and not(j%16 and (3<i<28));g_=((i*1.+j*.75)%40)<9 or ((i+j*.75)%40)in(12,13)
            v="FFFFFF" if e else "0000AA" if tick and 0<i<31 else "AAFFFF" if g_ else ("55FFFF" if (i+j)%2 and (i<8 or i>23) else None) if False else ("00AAAA" if (i+j)%4==0 else None)
            if v:a[yy,x+i]=[*H(v),255]
        if j==0:a[yy,x:x+32]=[*H("FFFFFF"),255]
    c.items.append(("glass",x,y0,32,n,0))
    if y>TOP:
        q=Cv(32,16);q.flat(q.disc(16,8,4.6)&~q.disc(16,8,3.4),"FFFFFF");put(a,q.a,x,y+4)
def square(c,x,y,n):
    q=Cv(n,n);o=q.poly((0,0),(n,n),(0,n));i=q.poly((n*.17,n*.42),(n*.60,n*.84),(n*.17,n*.84));Y,X=np.mgrid[:n,:n];b=o&~i;q.flat(b&((X+Y)%4==0),"00AAAA");q.flat(b&(((X-Y*.6)%26)<6),"AAFFFF");e=(o&~binary_erosion(o))|(binary_dilation(i)&~i);q.flat(e,"FFFFFF")
    for j in range(6,n-3,4):q.flat(q.rect(1,j,4 if j%16 else 7,j+1)&b,"0000AA");q.flat(q.rect(j,n-4 if j%16 else n-7,j+1,n-1)&b,"0000AA")
    put(c.back,q.a,x,y)
def pencil(h,cols,w=10):
    q=Cv(w,h);q.puff(q.poly((w/2,0),(w-.5,16),(.5,16)),("AA5500","FFAA55","FFFFAA","FFFFAA","FFFFFF"),3,out="AA5500");q.puff(q.poly((w/2,0),(w/2+1.8,6),(w/2-1.8,6)),(cols[0],cols[0],cols[1],cols[2],cols[3]),2)
    Y,X=np.mgrid[:h,:w];k=(Y>=14+((X%4)>1)*2)&(X<w);u=X/(w-1.)
    q.flat(k,cols[2]);q.flat(k&(u<.2),cols[3]);q.flat(k&(u>.62),cols[1]);q.flat(k&(u>.9),cols[0]);q.flat(k&(abs(u-.33)<.06),cols[4]);
    if h>60:q.flat(k&(Y%40==30)&(u>.3)&(u<.6),"FFFF55")
    return q.a
def match_(h):
    q=Cv(14,h);q.puff(q.rect(4.5,14,9.5,h),("AA5500","FFAA55","FFFFAA","FFFFAA","FFFFFF"),2.5,out="AA5500",grain=.12);q.puff(q.ell(2,0,12,20),RED,5,out="550000");return q.a
def cup(w,h):
    "porcelain with a blue pattern"
    P=("0055AA","55AAFF","AAFFFF","FFFFFF","FFFFFF");q=Cv(w,h);b=w*.80
    k=(q.ell(b-14,10,w-2,h*.66)&~q.ell(b-14,18,w-11,h*.66-9))&(np.mgrid[:h,:w][1]>b-6);q.puff(k,P,5,out="0055AA");mid=(9+b)/2;R_=(b-9)/2;prof=[(mid+R_*(1. if t<.45 else np.sqrt(max(0,1-((t-.45)/.62)**2.2))*.62+.38),2+t*(h-11)) for t in np.linspace(0,1,24)];m=q.poly(*prof,*[(2*mid-x_,y_) for x_,y_ in prof[::-1]]);q.puff(m,P,22,out="0055AA",grain=.02,hard=1.1)
    Y,X=np.mgrid[:h,:w];q.flat(m&(Y>=3)&(Y<5),"0055FF");q.flat(m&(Y==2),"FFFFFF")
    for y0 in(h*.30,):
        for x in range(20,int(b-8),16):
            for i in range(5):a=i*1.2566;q.flat(q.disc(x+np.cos(a)*3.1,y0+np.sin(a)*3.1,1.9)&m,"0055FF")
            q.flat(q.disc(x,y0,1.5)&m,"FFFF55");q.flat(q.line([(x+5,y0+3),(x+8,y0+5),(x+11,y0+3)],1)&m,"00AAAA")
    q.flat(m&(abs(Y-h*.30-8)<.6),"55AAFF");q.flat(m&(abs(Y-h*.30+8)<.6),"55AAFF")
    s=q.ell(0,h-10,b+9,h+3)&(Y<h);q.puff(s,P,4,out="0055AA");q.flat(s&(Y==h-5)&(X%6<3),"0055FF");return q.a
def piano(c):
    m=c.m;r=c.rng
    ys,xs=np.nonzero(np.isin(m,[122,81,88]))
    if not len(xs):return
    x0,x1=np.flatnonzero((m==123).any(0))[[0,-1]];px,py,pw=xs.min()*16,TOP+ys.min()*16,(xs.max()-xs.min()+1)*16;ph=(ys.max()-ys.min()+1)*16;W=(x1-x0+1)*16;B=("000000","000055","0000AA","0055AA","5555FF")
    q=Cv(W,PH);q.puff(q.rect(0,0,W,PH+9),B,10,grain=.05);q.puff(q.rect(0,TOP-6,W,TOP+10,2),B,4,out="000000",tone=.1);q.flat(q.rect(4,TOP+4,W-4,TOP+5),"FFAA00")
    for x in range(40,W-40,96):
        k=q.rect(x,TOP+116,x+70,TOP+124,3);q.flat(k&~binary_erosion(k),"FFAA00")
    put(c.back,q.a,int(x0)*16,0)
    # the music, taken over note by note
    q=Cv(pw,ph);q.puff(q.rect(0,0,pw,ph,2),("AAAA55","FFFFAA","FFFFFF","FFFFFF","FFFFFF"),5,out="AA5500",grain=.05);src=c.px[py:py+ph,px:px+pw];pal=c.st.pal[src].astype(int);dark=(pal.sum(2)<120);line=(pal==[170,170,170]).all(2)
    for i in range(int(ph*pw/700)):x_,y_=r.uniform(4,pw-8),r.uniform(4,ph-4);q.flat(q.ell(x_,y_,x_+r.uniform(3,9),y_+1.6),"FFFFAA")
    for j in range(ph):
        if line[j].mean()>.2:q.a[j,4:pw-4]=[*H("AAAAAA"),255]
    q.flat(np.roll(np.roll(dark,1,0),1,1)&~dark,"AAAAAA");q.flat(dark,"000055");put(c.back,q.a,px,py);sh=q.a[...,3]>0;Z=np.zeros((PH,c.w),bool);Z[py:py+ph,px:px+pw]=True;Z=np.roll(np.roll(Z,4,0),3,1)&~Z;dn(c.back,Z&(by(PH,c.w)<.7)&(c.back[...,3]>0))
    # keys
    ky=np.argwhere(m==33);kx0,kx1,y=ky[:,1].min()*16,(ky[:,1].max()+1)*16,TOP+ky[0,0]*16;q=Cv(kx1-kx0,32)
    for i in range(0,kx1-kx0,16):
        q.puff(q.rect(i,12,i+15.4,33,1.2),("555555","AAAAAA","FFFFFF","FFFFFF","FFFFFF"),2.6,out="000055");q.flat(q.rect(i+1,16,i+15,17),"FFFFFF")
    for i in range(16,kx1-kx0,16):
        b=int(m[ky[0,0]-1,(kx0+i)//16]);a=int(m[ky[0,0]-1,(kx0+i)//16-1])
        if a in(34,39):q.puff(q.rect(i-5,6,i+5,19,1),("000000","000000","555555","5555AA","AAAAFF"),3,out="000000")
    c.level[y:y+16,kx0:kx1]=0;c.level[y-4:y+16,kx0:kx1]=np.where((q.a[12-4:12+16,:,3]>0)[...,None],q.a[12-4:12+16],c.level[y-4:y+16,kx0:kx1]);put(c.back,q.a[:12],kx0,y-12)
    for k,x,yy,w,h in groups(m,[83]):
        q=Cv(w*16,h*16);q.puff(q.rect(0,0,w*16,h*16+4,1),B,5,out="000000",tone=.06);q.flat(q.rect(0,2,w*16,3),"5555FF");put(c.level,q.a,x*16,TOP+yy*16)
def dress(c):
    m=c.m;r=c.rng
    if c.A==6:return tea_room(c)
    piano(c)
    # hidden ways look like the wall in front of them
    X_=np.isin(m,LATX)
    if X_.any():
        k=c.up(X_);o=c.st.mats["lattice"](k|c.S,G(8));c.back[k]=o[k]
    for k,x,y,w,h in groups(m,[5,6,7]):ruler(c,x*16,TOP+y*16,h*16)
    for x,y in [(x,y) for y,x in np.argwhere(m==11)]:square(c,x*16,TOP+y*16,64)
    for x in range(m.shape[1]):
        for ids,f in(((31,32),lambda h:pencil(h+(4 if h<70 else 6),[BLUE,RED,LEAFG,BLUE][(x*5)%4] if x%3 else ORG)),((1,2,3,4),match_)):
            k=np.flatnonzero(np.isin(m[:,x],ids))
            for z in np.split(k,np.flatnonzero(np.diff(k)>1)+1) if len(k) else []:
                h=len(z)*16;s=f(h);put(c.back,s,x*16+(16-s.shape[1])//2,TOP+(int(z[-1])+1)*16-s.shape[0])
    for k,x,y,w,h in groups(m,[85,120]):y0=0 if y==0 else TOP+y*16-3;ladder(c.back,x*16,y0,16,TOP+(y+h)*16-y0,r,side=("550000","AA5500","FFAA55"),rung=("550000","AA0000","FF5555","FFAAAA"))
    # the cups: half of them stands in front of whoever falls in
    CC=[45,46,47,48,49,50,51,52,53,54,55,56,57,58,102,103,104,105,106,107,108,109,116,117,118,119,124,125,126,101]
    for k,x,y,w,h in groups(m,CC):
        s=cup(w*16,h*16);n="cup%dx%d"%(s.shape[1],s.shape[0]);c.movers.append(mover("cup",5,2,1.,x*16,TOP+y*16-1,0,0,ticks=30,turned=0,frames=1));q=Cv(w*16,12);q.puff(q.ell(9,0,w*16*.8,9),("0055AA","55AAFF","AAFFFF","AAFFFF","FFFFFF"),4,out="0055AA");q.flat(q.ell(13,2.5,w*16*.8-4,9),"AA5500");q.flat(q.ell(18,4.5,w*16*.8-20,8),"FFAA55");put(c.back,q.a,x*16,TOP+y*16-3);item(c,"smoke",x*16+w*7,TOP+y*16-2,0,1)
    desk(c);erasers(c);books(c)
    sh=np.roll(np.roll(c.S,6,0),4,1)&~c.S;v=c.back[...,3]>0;dn(c.back,v&sh&(by(PH,c.w)<.6))
    # what lies on a desk
    T=[(x,y) for x,y in tops(c.S,44)];Ts=set(T);used=[];busy=c.back[...,3]>0
    BAG=[candle(),inkpot(),globe(),smallbooks(1),smallbooks(2),hourglass(),scroll()]
    for i in range(c.w//40):
        x,y=T[int(r.integers(len(T)))];n=int(r.integers(len(BAG)));s=BAG[n];h_,w_=s.shape[:2]
        if x<24 or x>c.w-24 or (x-w_//2,y) not in Ts or (x+w_//2,y) not in Ts or any(abs(x-u)<50 for u in used) or busy[max(0,y-h_):y-1,max(0,x-w_//2-2):x+w_//2+2].any() or np.isin(m[max(0,(y-TOP)//16-1):(y-TOP)//16+1,max(0,x//16-1):x//16+2],[110,85,120,34,35,39]).any() or m[min(9,(y-TOP)//16),x//16]==33:continue
        g.paste(c.back,s,x,y);used.append(x)
        if n==0:item(c,"torch",x,y-26,3)
    ends(c)
    c.swarms=[swarm(14,1,1,("FFFFAA","AAFFFF","FFFFFF"),.05,.03,9,.02,.03,w=400.)]
    for i in range(c.w//420+1):c.movers.append(mover(["page","moth"][i%2],[0,1][i%2],0,1.,120+i*390,34+i*17%40,[.8,.5][i%2],[900,60][i%2],10,.05,i,ticks=[6,4][i%2],turned=1))
def candle():
    q=Cv(18,28);q.puff(q.rect(6,3,12,23,1.5),CREAM,3.5,out="AA5500");q.puff(q.ell(1,21,17,28),GOLD,4,out="550000");q.puff(q.disc(11.5,8,2),CREAM,2);q.flat(q.rect(8.5,0,9.5,4),"550000");return q.a
def inkpot():
    q=Cv(26,34);q.puff(q.rect(3,18,19,34,3),("000000","000055","0000AA","5555FF","AAFFFF"),5,out="000000");q.puff(q.rect(7,14,15,19,1),GOLD,2,out="550000");q.puff(q.poly((10,17),(12,10),(20,0),(25,1),(22,8),(13,17)),WHT,4,out="5555AA");q.flat(q.line([(11,17),(23,2)],1),"AAAAFF");return q.a
def globe():
    q=Cv(28,38);q.puff(q.ell(6,33,22,38),BRN,3,out="550000");q.puff(q.rect(12.5,26,15.5,35),GOLD,2);q.flat(q.disc(14,14,13.8)&~q.disc(14,14,12.6),"FFAA00");m=q.disc(14,14,11.4);q.puff(m,("000055","0055AA","00AAFF","55FFFF","FFFFFF"),10,out="000055");r=G(4);Y,X=np.mgrid[:38,:28];n=noise((38,28),r,2.6);q.puff(m,("005500","55AA00","55AA00","AAFF55","FFFFAA"),10,part=n>.35);return q.a
def smallbooks(k):
    q=Cv(40,20);y=20;r=G(k)
    for i in range(3):
        w=int(r.uniform(28,38));x=int(r.uniform(0,40-w));cols=[RED,BLUE,GREEN,PURP,ORG][int(r.integers(5))];y-=6;q.puff(q.rect(x,y,x+w,y+6,1.5),cols,3,out=cols[0]);q.flat(q.rect(x+w-5,y+1.4,x+w,y+4.6),"FFFFAA");q.flat(q.rect(x+4,y+1,x+5,y+5)|q.rect(x+8,y+1,x+9,y+5),"FFFF55")
    return q.a[2:]
def hourglass():
    q=Cv(18,30);q.puff(q.poly((3,3),(15,3),(10,15),(15,27),(3,27),(8,15)),("0055AA","55AAFF","AAFFFF","FFFFFF","FFFFFF"),3,out="0055AA");q.flat(q.poly((6,9),(12,9),(9,14)),"FFAA00");q.flat(q.poly((9,19),(14,26),(4,26)),"FFAA00");q.puff(q.rect(1,0,17,4,1),BRN,2,out="550000");q.puff(q.rect(1,26,17,30,1),BRN,2,out="550000");return q.a
def scroll():
    q=Cv(34,12);q.puff(q.rect(3,2,31,11,2),CREAM,4,out="AA5500");q.puff(q.ell(0,1,6,12),CREAM,3,out="AA5500");q.puff(q.rect(15,1,19,12),RED,3);return q.a
add("cup",cup(128,83));add("page",*[Cvp for Cvp in (lambda f:[f(k) for k in range(4)])(lambda k:page_(k))] if False else [np.zeros((1,1,4),"u1")])
def page_(k):
    q=Cv(13,10);p=[((1,3),(9,1),(12,6),(4,8)),((1,5),(9,2),(12,5),(4,8)),((2,6),(10,4),(11,6),(3,8)),((1,2),(8,3),(12,8),(5,7))][k];m=q.poly(*p);q.puff(m,("AAAA55","FFFFAA","FFFFFF","FFFFFF","FFFFFF"),2,out="AAAAAA");q.flat(m&(np.mgrid[:10,:13][0]%2==0)&(np.random.RandomState(k).rand(10,13)<.35),"5555AA");return q.a
SP["page"]=[page_(k) for k in range(4)]
q0,q1=Cv(9,7),Cv(9,7);q0.puff(q0.poly((4,3),(0,0),(1,6))|q0.poly((4,3),(8,0),(7,6)),CREAM,2,out="AA5500");q1.puff(q1.poly((4,3),(2,0),(2,5))|q1.poly((4,3),(6,0),(6,5)),CREAM,2,out="AA5500");add("moth",q0.a,q1.a);L.number()
def tea_room(c):
    "in the cup"
    Y,X=np.mgrid[:PH,:c.w];cc=Cv(1,1,c.level);cc.w,cc.h=c.w,PH
    k=c.S;cc.puff(k,("0055AA","55AAFF","AAFFFF","FFFFFF","FFFFFF"),9,out=None);cc.flat(k&(Y==PH-9),"55AAFF");cc.flat(k&(Y==PH-12)&(X%8<4),"0055FF")
    y=TOP+1*16+4;item(c,"surface",0,y,c.w,7);z=c.zone;z[:]=np.where(Y>=y,2,1);c.wall[:]=False;c.back[:]=0;r=c.rng
    for i in range(c.w//110):                                  # lumps of sugar and tea leaves on the bottom
        x=int(r.uniform(20,c.w-20));q=Cv(18,16);q.puff(q.rect(1,2,17,16,1.5),("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF"),4,out="AA5500",grain=.2);g.paste(c.back,q.a,x,TOP+145)
    for i in range(c.w//60):
        x=int(r.uniform(10,c.w-10));q=g.leaves(12,7,g.crownballs(12,8,r,6),("550000","550000","AA5500","AA5500","FFAA55"),r,3.,2.3,outline="550000");g.paste(c.back,q,x,TOP+146)
    c.movers+=[mover("tealeaf%d"%(i%2),1,0,1.,40+i*97,70+i*37%76,.25+.05*(i%3),40,8,.03,i,ticks=30,turned=2) for i in range(c.w//97)]
    c.swarms=[swarm(16,1,4,("FFFFAA","FFAA55"),.0,-.34,3,.05,w=380.,top=float(y+3)),swarm(12,1,1,("550000","FFAA55","FFAA00"),.10,-.05,9,.02,w=400.,top=float(y+3))]
for i in range(2):
    q=Cv(11,7);q.puff(q.ell(1,1,10,6),("550000","550000","AA5500","AA5500","FFAA55"),3,out="550000");q.flat(q.line([(1,3.5),(10,3.5)],1),"550000");add("tealeaf%d"%i,q.a if i==0 else np.rot90(q.a).copy())
L.number()
def tea():
    "the tea, seen from inside the cup"
    a=blank(320);Y,X=np.mgrid[:PH,:320];n=noise((PH,320),G(1),(6,26))*4;k=sum((Y+n-t+(by(PH,320)-.5)*24>0).astype(int) for t in(52,92,132,168));a[...,:3]=np.stack([H(q) for q in("FFAA55","FFAA00","AA5500","AA5500","550000")])[k];a[...,3]=255
    b=blank(FW(.25,1024));w=b.shape[1];r=G(4);YY,XX=np.mgrid[:PH,:w];l=np.zeros((PH,w))
    for i in range(9):                                       # light falls in
        x=r.uniform(0,w);u=(XX-x-(YY*.45));l=np.maximum(l,np.clip(1-abs(u)/(6+YY*.12),0,1)*np.clip(1-YY/150.,0,1))
    k=l*.75>by(PH,w)+.12;b[k]=[*H("FFFF55"),255];k=l*.55>by(PH,w)+.2;b[k]=[*H("FFFFAA"),255]
    return dict(sky=a,layers=[(.25,b)],movers=[mover("tealeaf%d"%(i%2),1,1,.3,i*70,60+i*23%90,.2,50,9,.03,i,ticks=30,turned=2) for i in range(8)],swarms=[swarm(16,1,1,("FFFF55","FFFFAA"),.02,-.14,5,.03,par=.3)])
def shelfrow(a,x,y,w,h,r,dim=0,pal=None):
    "one shelf full of books"
    box(a,x,y,w,3,("550000","AA5500","AA5500") if dim<2 else ("000000","550000","AA5500"));u=x+1;P=pal or [("550000","AA0000"),("000055","0000AA"),("005500","005555"),("550055","5500AA"),("AA5500","FFAA55"),("000055","0055AA"),("550000","AA5500")]
    while u<x+w-3:
        k=r.random()
        if k<.07:u+=int(r.integers(3,9));continue
        bw=int(r.integers(2,6));bh=int(h*r.uniform(.62,.93));q=P[int(r.integers(len(P)))]
        if u+bw>=x+w:break
        if k<.86:
            Y0=y-3-bh;a[Y0:y-3,u:u+bw]=[*H(q[1]),255];a[Y0:y-3,u+bw-1]=[*H(q[0]),255]
            if bw>2:a[Y0+2,u:u+bw-1]=[*H("FFAA00" if r.random()<.6 else q[0]),255];a[y-6,u:u+bw-1]=[*H("FFAA00" if r.random()<.4 else q[0]),255]
        else:
            for j in range(3):a[y-3-3*(j+1):y-3-3*j-1,u:u+min(12,x+w-u-2)]=[*H(P[int(r.integers(len(P)))][1]),255]
            bw=12
        u+=bw+(r.random()<.1)
def library():
    s=blank(320);s[...,:3]=H("005555");s[...,3]=255;Ly=[]
    a=blank(FW(.12,1536));w=a.shape[1];r=G(3);Y,X=np.mgrid[:PH,:w];l=.5-abs(Y-70)/260.+noise((PH,w),r,(12,18))*.05;p=((X//9)%2==0);o=np.where(p[...,None],np.stack([H(q) for q in("000055","005555","00AAAA")])[np.digitize(l+(by(PH,w)-.5)*.3,(.12,.72))],np.stack([H(q) for q in("000055","005555","00AAAA")])[np.digitize(l+(by(PH,w)-.5)*.3,(.12,.52))]);a[...,:3]=o;a[...,3]=255;x=8;c=Cv(1,1,a);c.w,c.h=w,PH
    while x<w-60:
        if r.random()<.36:                                     # tall window with the moon
            m=c.rect(x+4,30,x+46,132)|c.disc(x+25,30,21);c.puff(binary_dilation(m,iterations=3),("000000","550000","AA5500","AA5500","FFAA55"),4,out="000000");c.flat(m,"000055");c.flat(m&(Y+by(PH,w)*26>70),"0000AA");c.flat(m&(Y+by(PH,w)*26>112),"0055AA")
            if r.random()<.6:c.puff(c.disc(x+31,40,8),("AAAA55","FFFFAA","FFFFAA","FFFFFF","FFFFFF"),7)
            for _ in range(16):
                yy,xx=int(r.uniform(14,110)),int(r.uniform(x+6,x+45))
                if m[yy,xx]:a[yy,xx]=[*H("FFFFFF" if r.random()<.5 else "AAAAFF"),255]
            for i in range(4,42,9):c.flat(m&(X==int(x+i+3)),"000000")
            for j in range(10,134,12):c.flat(m&(Y==j),"000000")
            x+=62
        else:                                                  # shelves up to the ceiling
            W=int(r.uniform(56,90));box(a,x,134,W,134,("000000","000000","550000"))
            for y in range(20,136,19):shelfrow(a,x+3,y,W-6,17,r)
            for e in(x,x+W-4):c.puff(c.rect(e,0,e+4,136),("000000","550000","AA5500","AA5500","FFAA55"),2)
            x+=W+int(r.uniform(3,14))
    k=Y>=134;c.puff(k,("000000","550000","550000","AA5500","AA5500"),4);dn(a,k&(((X+Y*2)%46)<2));Ly.append((.12,a))
    a=blank(FW(.34,1536));w=a.shape[1];c=Cv(1,1,a);c.w,c.h=w,PH;Y,X=np.mgrid[:PH,:w];r=G(8);x=-20
    while x<w:                                                 # nearer: cases with a gap to look through
        W=int(r.uniform(80,130));top=int(r.uniform(18,58));c.puff(c.rect(x,top,x+W,PH),("000000","550000","550000","AA5500","AA5500"),4,out="000000");c.puff(c.rect(x-3,top-5,x+W+3,top+3,2),("550000","AA5500","AA5500","FFAA55","FFFFAA"),3,out="550000")
        i=c.rect(x+6,top+6,x+W-6,PH);c.flat(i,"000000")
        for y in range(top+32,PH+20,27):
            if x>=0 and x+W<w and y<PH:shelfrow(a,x+6,y,W-12,24,r,1,[("550000","AA0000"),("000055","0000AA"),("005500","55AA55"),("550055","5500AA"),("550000","AA5500"),("000055","0055AA"),("AA5500","FFAA55"),("005555","00AAAA"),("550055","AA0055")])
        x+=W;k=r.random()
        if True:
            q=Cv(30,70);q.puff(q.rect(13.5,8,16.5,66),GOLD,2);q.puff(q.poly((6,14),(24,14),(20,0),(10,0)),("AA5500","FFAA00","FFFF55","FFFFAA","FFFFFF"),6,out="AA5500");q.puff(q.ell(6,63,24,70),GOLD,3);g.paste(a,q.a,x+28,172)
        x+=int(r.uniform(56,110))
    c.puff(Y>=168,("550000","AA5500","AA5500","FFAA55","FFFFAA"),3,out=None);Ly.append((.34,a))
    M=[mover("page",0,1,.2,i*120,40+i*29%80,.35*(-1)**i,560,16,.04,i,ticks=9,turned=1) for i in range(5)]+[mover("owl",5,1,.12,150,121,turned=0,ticks=26),mover("bat",0,1,.14,30,34,-.5,520,8,.05,0,ticks=4)]
    return dict(sky=s,layers=Ly,movers=M,swarms=[swarm(18,1,1,("FFFFAA","55FFFF","FFFFFF"),.05,.03,10,.02,.03,par=.2)])
B=dict(library=library,tea=tea)
def backs(A):return ("library",) if A!=6 else ("library","tea")

#ARENA
ARENA=np.zeros((10,16),int);ARENA[:,[0,15]]=113;ARENA[9]=63
abacks=("library",);astyle=lambda:STYLES[0]
