"""Level 2: the toy land."""
from base import *
from toys import *
BL={57:"b",70:"b",100:"b",101:"b",104:"b",110:"b",61:"b",58:"g",66:"g",106:"g",63:"g",55:"r",71:"r",111:"r",67:"o",107:"o"}
PAIR={65:"go",105:"go",102:"go",103:"go",69:"rb",109:"rb"}
COL=dict(b=("000055","0000AA","5555FF","5555FF","55AAFF"),g=("005500","005500","55AA55","55AA55","AAFFAA"),r=("550000","AA0000","FF5555","FF5555","FFAAAA"),o=("AA5500","AA5500","FFAA55","FFAA55","FFFFAA"),y=("AA5500","FFAA00","FFFF55","FFFF55","FFFFAA"),v=("5500AA","5500AA","AA55FF","AA55FF","FFAAFF"))
MARK=["star","heart","moon","ring","A","B","C","1","2","3","note","cross"]
SOLID=list(range(55,56))+[57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,100,101,102,103,104,105,106,107,108,109,110,111,112,113]
def wood(c,m,cols,r,deep=3.2,tone=0.):
    "painted wood: bevelled, scratched, the paint worn at the corners"
    c.puff(m,cols,deep,out=cols[0],tone=tone,grain=.04,dith=.14)
def scratch(c,m,cols,r,n):
    h,w=m.shape
    for _ in range(n):
        x,y=int(r.integers(3,w-6)),int(r.integers(3,h-3));k=int(r.integers(2,7));light=r.random()<.5
        for i in range(k):
            if m[y,min(w-1,x+i)]:c.a[y,min(w-1,x+i)]=[*H(cols[4] if light else cols[1]),255]
    for (y,x) in((0,0),(0,w-1),(h-1,0),(h-1,w-1)):
        if r.random()<.09:                                        # bare wood
            q=c.disc(x,y,r.uniform(3,5.5))&m;c.flat(q,"FFAA55");e=q&~binary_erosion(q);c.flat(e,"AA5500")
def one_block(n,k,r,mark=None):
    c=Cv(n,n);m=c.rect(0,0,n,n,2.2);q=COL[k];wood(c,m,q,r);i=3 if n<20 else 4
    if n>20 or r.random()<.35:c.puff(c.rect(i,i,n-i,n-i,1.5),q,1.6,tone=-.10,grain=.03,dith=.1);c.flat(c.rect(i,i,n-i,n-i,1.5)&~c.rect(i+1,i+1,n-i,n-i,1.5),q[1]);c.flat(c.rect(i,i,n-i,n-i,1.5)&~c.rect(i,i,n-i-1,n-i-1,1.5),q[4])
    if mark:emblem(c,n/2,n/2,n*(.27 if n>20 else .25),mark,{"b":"FFFF55","g":"FFFFAA","r":"FFFFFF","o":"AA0000","y":"AA0000","v":"FFFF55"}[k],q[0])
    scratch(c,m,q,r,int(n/6));return c.a
def two_tone(k,r):
    c=Cv(32,32);m=c.rect(0,0,32,32,2.5);Y,X=np.mgrid[:32,:32];lo,hi=(COL["o"],COL["g"]) if k=="go" else (COL["r"],COL["b"]);d=X-Y
    c.puff(m,lo,3.4,out=lo[0],grain=.04,dith=.14);c.puff(m,hi,3.4,part=d>0,grain=.04,dith=.14);e=m&~binary_erosion(m);c.flat(e&(d>0)&(X>30),hi[0]);c.flat(m&(d==0),lo[4]);c.flat(m&(d==1),hi[0]);c.flat(m&(d==-1)&((X+Y)%5<3),lo[4])
    for (x,y,q) in((22,9,hi),(9,22,lo)):
        if r.random()<.5:s=c.star(x,y,5) if r.random()<.5 else c.disc(x,y,3.6);c.flat(np.roll(np.roll(s,1,0),1,1),q[0]);c.flat(s,"FFFFAA" if q is hi else q[4])
    scratch(c,m,lo,r,5);return c.a
def wedge(n,b,k,r):
    "slopes: 59/60 rise to the right, 62/64 fall"
    c=Cv(16,16);m=c.poly((0,16),(16,0),(16,16)) if b in(59,60) else c.poly((0,0),(16,16),(0,16));wood(c,m,COL[k],r);return c.a
def blocks_of(c,to,solid=True):
    m=c.m;H_,W_=m.shape;done=np.zeros(m.shape,bool);r=G(c.A+9);dep=distance_transform_edt(np.pad(np.isin(m,SOLID),1,mode="edge"))[1:-1,1:-1];S_=np.isin(m,SOLID)
    for y in range(H_):
        for x in range(W_):
            b=int(m[y,x])
            if done[y,x] or b not in SOLID:continue
            if b in PAIR and x+1<W_ and y+1<H_ and int(m[y,x+1]) in(66,70,106,110) and int(m[y+1,x]) in(67,71,107,111):
                k=PAIR[b];done[y:y+2,x:x+2]=True;q=r.random();s=two_tone(k,r) if q<.62 else one_block(32,{"go":"go","rb":"rb"}[k][int(r.integers(2))],r,MARK[int(r.integers(len(MARK)))]) if q<.92 else one_block(32,"y" if r.random()<.5 else "v",r,MARK[int(r.integers(len(MARK)))])
            elif b in(59,60,62,64):s=wedge(16,b,"b" if b<62 else "g",r)
            else:
                k=BL.get(b) or {65:"g",68:"g",72:"b",69:"b",108:"g",112:"b",105:"g",109:"b",102:"g",103:"g",113:"r"}[b];s=one_block(16,k,r,MARK[int(r.integers(4))] if r.random()<.12 else None)
            n=s.shape[0];Y,X=TOP+y*16,x*16;t=c.level[Y:Y+n,X:X+n];s=s[:t.shape[0],:t.shape[1]]
            k=s[...,3]>0;t[k]=s[k]
            # rounded corners show what is behind only at the edge of the pile
            for (yy,xx) in np.argwhere(~k):
                gy,gx=(Y+yy-TOP)//16,(X+xx)//16;dy=-1 if yy<n/2 else 1;dx=-1 if xx<n/2 else 1;ins=lambda a,b_:0>a or a>=H_ or b_<0 or b_>=W_ or S_[a,b_]
                if b in(59,60,62,64):t[yy,xx]=0;continue
                t[yy,xx]=[*H("000055"),255] if ins(gy+dy,gx) or ins(gy,gx+dx) else [0,0,0,0]
            if y==0:c.level[:TOP,X:X+n]=c.level[TOP:TOP+16 if n==16 else TOP+TOP,X:X+n][:TOP][::-1] if n>16 else np.concatenate([c.level[TOP+12:TOP+16,X:X+n],c.level[TOP:TOP+16,X:X+n]])
    # the inner ones lie in the shade
    d=distance_transform_edt(np.pad(c.S,((40,40),(40,40)),mode="edge"))[40:-40,40:-40];l=np.clip((d-20)/46.,0,.62);b=by(PH,c.w);dn(c.level,c.S&(l>b*1.05+.06))
def slope_(c,S,Ls,Lw,idx):
    X=np.arange(16);Y=np.arange(16)[:,None]
    for y,x in np.argwhere(np.isin(c.m,[59,60,62,64])):
        t=Y>=15-X if c.m[y,x] in(59,60) else Y>=X;yy=TOP+y*16;xx=x*16;S[yy:yy+16,xx:xx+16]=t;Ls[yy:yy+16,xx:xx+16]=np.where(t,0,-1);Lw[yy:yy+16,xx:xx+16]=np.where(t,-1,100)
def under(S,r):
    o=np.zeros(S.shape+(4,),"u1");o[S]=[*H("000055"),255];return o
SKYC=[0,5,6,7,8,1,2,3,4,12,13,14,15,16,22,31,32,33,34,35,36,37,38,39,40,41,42,43,48,49,50,51,52,53,54,99,79,80,81,96,97,98,10,11,17,18,89,90,91,92,93,94,95]
def mk(number):
    st=Style(1,0,sky=SKYC,solid={"block":SOLID},live={56:"ball"},mats=dict(block=under),crisp=("block",),fringe={"felt":[55,57,58,65,66,69,70,100,102,103,104,105,106,109,110]},seed=72,name="toys",key=[]);st.wob=0.;st.amount=0.;st.pre=slope_;st.number=number;return st
STYLES=[mk(0)];style=lambda A:STYLES[0]
def pole(c,x,y,w,h,A,B,twist=11.,wid=None,stars=None):
    "a painted pole, a band winds round it"
    Y,X=np.mgrid[:h,:w].astype(float);u=(X-w/2+.5)/(w/2);z=np.sqrt(np.clip(1-u*u,0,1));ph=(Y+np.arcsin(np.clip(u,-1,1))*w*.42)%(twist*2);l=.30+z*.45-u*.34+(BAY[Y.astype(int)%4,X.astype(int)%4]-.5)*.2
    a=np.where((ph<twist)[...,None],np.stack([H(q) for q in B])[np.digitize(l,(.16,.40,.66,.9))],np.stack([H(q) for q in A])[np.digitize(l,(.16,.40,.66,.9))]) if not stars else np.stack([H(q) for q in A])[np.digitize(l,(.16,.40,.66,.9))]
    o=np.dstack([a,np.full((h,w),255,"u1")]).astype("u1")
    if stars:
        cc=Cv(w,h,o)
        for yy in range(8,h,16):s=cc.star(w/2-.5,yy,5.2);cc.flat(np.roll(np.roll(s,1,0),1,1)&(z>.3),A[0]);cc.flat(s,B)
    put(c.back,o,x,y)
def cord(c,x,y,n,star=True):
    "a star on a string: it swings"
    r=c.rng;s=np.zeros((n+24,25,4),"u1");s[:n,12]=[*H("FFFFFF"),255];s[:n:3,12]=[*H("55AAFF"),255];s[:n,13]=[*H("5555AA"),255];q=Cv(25,24);k=int(r.integers(5));cols=[YEL,PINK,ORG,TEAL,YEL][k];q.puff(q.star(12.5,11.5,11,.52),cols,5,out=cols[0]);q.flat(q.star(11.5,10.5,3.6),"FFFFFF");s[n-2:n+22]=np.where((q.a[...,3]>0)[...,None],q.a,s[n-2:n+22]);swing(c,s,x-12,y,26.)
def parasol(c,x,y,w,h):
    pole(c,x+w//2-2,y+8,5,h-8,WHT,PINK,4.)
    q=Cv(w+6,26);W=w+6;m=q.ell(0,0,W,38)&(np.mgrid[:26,:W][0]<17);Y,X=np.mgrid[:26,:W];u=np.clip((X-W/2+.5)/(W/2*np.sqrt(np.clip(1-((Y-19)/19.)**2,.05,1))),-1,1);k=((np.arcsin(u)/np.pi+.5)*6).astype(int)
    for i in range(6):q.puff(m,[BLUE,WHT,LEAFG,WHT,ORG,WHT][i],15,part=k==i)
    for i in range(6):q.puff(q.disc((i+.5)*W/6,16.5,W/12+.4)&(Y>=15),[BLUE,WHT,LEAFG,WHT,ORG,WHT][i],4)
    e=(q.a[...,3]>0)&~binary_erosion(q.a[...,3]>0);q.flat(e&(Y>3),"000055");q.puff(q.disc(W/2,1.6,2),RED,2);put(c.back,q.a,x-3,y-4)
def awning(c,x,y,w,h,ropes=True):
    "a striped marquee roof with scallops"
    q=Cv(w,h+10);Y,X=np.mgrid[:h+10,:w];n=max(2,w//16)
    for i in range(n):
        cols=[RED,CREAM][i%2];m=(X//16==i)&(Y<h);l=.75-.40*(Y/h)+.10*np.cos((X%16)/16*6.28)-(X%16>13)*.2+noise((h+10,w),c.rng,(3,.7))*.05;o=np.stack([H(z) for z in cols])[np.digitize(l+(by(h+10,w)-.5)*.2,(.14,.36,.62,.95))];q.a[m]=np.dstack([o,np.full((h+10,w),255,"u1")]).astype("u1")[m];q.puff(q.disc(i*16+8,h-1,8.2)&(Y>=h),cols,5,out=cols[0])
    q.flat((Y<2)|((Y>=h-3)&(Y<h-1)),"FFAA00");q.flat(Y==0,"FFFF55");put(c.back,q.a,x,y)
def tower(c,x,y,w,h,cols,roof_):
    s=castletower(w,h,cols,roof_);put(c.back,s,x,y)
def ladder_(c,x,y,h):
    a=c.back
    for j in range(h):
        if not 0<=y+j<PH:continue
        for q,k in((x,0),(x+13,0)):
            for i,t in enumerate(("FFFFFF","55FFFF","0055AA")):a[y+j,q+i]=[*H(t),255]
        if j%8 in(3,4,5):
            for i in range(3,13):a[y+j,x+i]=[*H({3:"FFAAFF",4:"FF55AA",5:"AA0055"}[j%8]),255]
        elif j%8==6:
            for i in range(3,13):
                if a[y+j,x+i,3]:a[y+j,x+i,:3]=darker(a[y+j,x+i,:3])
def house_(c,x,y,w,h):
    "the doll's house: roof, row of arches, flowers in the windows"
    q=Cv(w,h);r=c.rng;q.puff(q.rect(4,14,w-4,h+8),PINK,14,grain=.03);n=max(1,(w-20)//30);s=(w-16)/n
    for i in range(1,h//10+2):q.flat(q.rect(4,14+i*10,w-4,14+i*10+1)&(q.a[...,3]>0),"FF55AA")
    for i in range(n):
        cx=8+s*(i+.5);m=q.rect(cx-10,34,cx+10,h)|q.disc(cx,34,10);q.puff(binary_dilation(m,iterations=2),WHT,3,out="AA55AA");Y,X=np.mgrid[:h,:w];q.flat(m,"0000AA");q.flat(m&(Y>34+(X-cx)*.6+8),"0055FF");q.flat(m&(abs(X-cx)<1),"FFFFFF");q.flat(m&(Y%16==6),"FFFFFF");b=q.poly((cx-10,25),(cx-1,25),(cx-10,h*.75))|q.poly((cx+10,25),(cx+1,25),(cx+10,h*.75));q.puff(b&m,VIO,4)
    q.puff(q.poly((10,0),(w-10,0),(w,16),(0,16)),RED,9,out="550000")
    for yy in range(3,15,4):
        for xx in range(int(10-yy*.7)+(yy//4%2)*3,int(w-10+yy*.7),6):q.flat(q.disc(xx+3,yy,2.6)&~q.disc(xx+3,yy-1,2.6)&(q.a[...,3]>0),"550000")
    q.puff(q.rect(0,14,w,18,1),YEL,2,out="AA5500");put(c.back,q.a,x,y)
def panel(c,k,x,y,w,h,kind):
    "a painted board on the wall"
    W,HH=w*16,h*16
    r=c.rng;Y,X=np.mgrid[:HH,:W].astype(float)
    if kind=="pink":
        cols=("FF55AA","FFAAFF","FFAAFF","FFFFFF");l=.62+.0*X;p=((X-8)%22-11)**2+((Y+((X-8)//22%2)*11)%22-11)**2<11
        a=np.stack([H(q) for q in cols])[np.digitize(.58-(X/W+Y/HH-1)*.22+(by(HH,W)-.5)*.2,(.36,.5,.8))];a[p]=H("FF55AA");a[p&(np.roll(p,1,0)==0)]=H("FFFFFF")
    elif kind=="blue":
        cols=("0000AA","0055FF","00AAFF","55AAFF");a=np.stack([H(q) for q in cols])[np.digitize(.60-(X/W+Y/HH-1)*.26+(by(HH,W)-.5)*.2,(.2,.44,.82))]
        for i in range(int(W*HH/520)):
            q=Cv(W,HH);s=q.star(r.uniform(8,W-8),r.uniform(8,HH-8),r.uniform(2.6,5.5));a[s]=H("FFFF55" if r.random()<.6 else "AAFFFF")
    else:
        cols=("5555AA","AAAAFF","AAAAFF","FFFFFF");a=np.stack([H(q) for q in cols])[np.digitize(.58-(X/W+Y/HH-1)*.22+(by(HH,W)-.5)*.2,(.36,.5,.8))];p=(X.astype(int)%16<7);a[p]=np.where((a[p]==H("AAAAFF")).all(1)[:,None],H("FFAAFF"),a[p])
    e=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,HH-1-Y));fr=np.stack([H(q) for q in("AA5500","FFAA00","FFFF55","FFAA55","AA5500")])
    for i in range(4):
        z=e==i;a[z]=fr[[4,2,1,0][i]]
    c.back[TOP+y*16:TOP+(y+h)*16,x*16:(x+w)*16]=np.dstack([a,np.full((HH,W),255,"u1")])
def rects(k):
    "splits a mask of cells into rectangles"
    k=k.copy();o=[]
    while k.any():
        y,x=np.argwhere(k)[0];w=1
        while x+w<k.shape[1] and k[y,x+w]:w+=1
        h=1
        while y+h<k.shape[0] and k[y+h,x:x+w].all():h+=1
        k[y:y+h,x:x+w]=False;o.append((x,y,w,h))
    return o
def riddle():
    "the box with the question mark: nine squares, red and blue in turn"
    r=G(77);c=Cv(32,32);R_=("550000","AA0000","FF5555","FF5555","FFAAAA");B_=("000055","0000AA","5555FF","5555FF","AAAAFF");E=[1,8,24,31]
    wood(c,c.rect(0,0,32,32,2.2),R_,r)
    for j in range(3):
        for i in range(3):
            if (i+j)%2==0:c.puff(c.rect(E[i],E[j],E[i+1],E[j+1],1),B_,3,grain=.03)
    e=c.rect(0,0,32,32,2.2)&~c.rect(1,1,31,31,1.6);c.flat(e,"AA5500");c.flat(e&((np.mgrid[:32,:32][0]<1)|(np.mgrid[:32,:32][1]<1)),"FFFF55")
    Q=["..#####..",".##...##.",".##...##.","......##.","....###..","....##...","....##...",".........","....##...","....##..."]
    for d,col in((1,"000055"),(0,"FFFFFF")):
        for j,l in enumerate(Q):
            for i,q in enumerate(l):
                if q=="#":c.a[11+j+d,11+i+d]=[*H(col),255]
    scratch(c,c.rect(2,2,30,30),R_,r,3);return c.a
def jewelbox():
    "a small box of wood with a jewel in a diamond"
    r=G(19);c=Cv(16,16);O=("550000","AA5500","FFAA55","FFAA55","FFFFAA");wood(c,c.rect(0,0,16,16,2),O,r)
    dia=lambda s:c.poly((8,8-s),(8+s,8),(8,8+s),(8-s,8));c.flat(dia(7),"550000");c.puff(dia(6),("AA5500","FFFFAA","FFFFFF","FFFFFF","FFFFFF"),2);c.flat(c.disc(8,8,3.1),"0000AA");c.puff(c.disc(8,8,2.6),("0055AA","00AAFF","55FFFF","AAFFFF","FFFFFF"),2)
    return c.a
def dress(c):
    m=c.m;r=c.rng;c.back[:]=0
    # boards on the wall of the room
    for ids,kind in(((11,91,92,93),"pink"),((10,89,90,95),"blue"),((17,18,94),"plain")):
        for x,y,w,h in rects(np.isin(m,ids)):
            panel(c,None,x,y,w,h,kind)
    if (m[0]!=0).any():
        for x in range(m.shape[1]):                            # they go on behind the bar
            if m[0,x] in(17,89,91,93,94,95,18,10,11,90,92):c.back[:TOP,x*16:x*16+16]=c.back[TOP+4:TOP+24,x*16:x*16+16]
    for x in range(m.shape[1]):
        for ids,A,B,w,st in(((3,),("005500","005500","55AA55","55AA55","AAFFAA"),"FFFFAA",16,True),((4,),("0000AA","5555FF","5555FF","55AAFF","AAFFFF"),("AA55AA","FF55AA","FFAAFF","FFAAFF","FFFFFF"),13,False)):
            k=np.flatnonzero(np.isin(m[:,x],ids))
            for q in np.split(k,np.flatnonzero(np.diff(k)>1)+1) if len(k) else []:
                y0=0 if q[0]==0 else TOP+q[0]*16;pole(c,x*16+(16-w)//2,y0,w,TOP+(q[-1]+1)*16-y0,A,B,9.,stars=st)
    for k,x,y,w,h in groups(m,[51,52]):
        y0=0 if y==0 else TOP+y*16;h_=TOP+(y+h)*16-y0;pole(c,x*16+3,y0,26,h_,("AA0055","FF55AA","FFAAFF","FFFFFF","FFFFFF"),("5500AA","5555FF","55FFFF","AAFFFF","FFFFFF"),13.)
        for yy in range(y0+10,y0+h_,48):put(c.back,ring_(32,9),x*16,yy)
    for k,x,y,w,h in groups(m,[35,36,37,38,39,40,41,42,43]):house_(c,x*16,TOP+y*16-6,w*16,h*16+6)
    for k,x,y,w,h in groups(m,[96,97,98,113]):
        n=np.isin(m[y:y+h,x:x+w],[96]).any(1).sum();awning(c,x*16,TOP+y*16,w*16,max(1,n)*16)
        for i in range(w):
            if m[y+h-1,x+i]==98:
                j=y+h
                while j<10 and m[j,x+i]==32:j+=1
                pole(c,x*16+i*16+5,TOP+(y+h-1)*16+6,6,(j-(y+h-1))*16-6,WHT,PINK,5.)
    for k,x,y,w,h in groups(m,[48,49,50]):
        j=y+1
        while j<10 and m[j,x+1]==32:j+=1
        parasol(c,x*16,TOP+y*16,w*16,(j-y)*16)
    # stars on strings (those which are not the poles of something)
    for x in range(m.shape[1]):
        for y in np.flatnonzero(m[:,x]==34):
            t=y-1
            while t>=0 and m[t,x] in(32,33):t-=1
            y0=TOP+(t+1)*16 if t>=0 else 0;cord(c,x*16+8,y0,TOP+y*16-6-y0)
    for k,x,y,w,h in groups(m,[31]):                         # paper flags with garlands under them
        q=Cv(w*16,14);
        for i in range(w):
            cols=[RED,YEL,BLUE,LEAFG,PURP][(i+x)%5];q.puff(q.poly((i*16+1,2),(i*16+15,2),(i*16+8,14)),cols,4,out=cols[0])
        q.flat(q.rect(0,0,w*16,2),"FFFFFF");swing(c,q.a,x*16,TOP+y*16+2,30.)
        for i in range(w):
            j=y+1
            while j<10 and m[j,x+i]==32:j+=1
            if j>y+1:pole(c,(x+i)*16+5,TOP+y*16,5,(j-y)*16,WHT,[RED,BLUE,LEAFG][(x+i)%3],5.)
    # toy castles
    for k,x,y,w,h in groups(m,[1,2,5,6,7,8,12,13,14,15,16]):
        yy=np.flatnonzero(k.any(1));w_=min(w,2);j=y+h
        for i in range(0,w,3 if w>3 else 2):
            col=np.flatnonzero(np.isin(m[:,x+i],[1,2,5,6,7,8,12,13,14,15,16]))
            if len(col):t=TOP+col[0]*16;b=TOP+(col[-1]+1)*16;tower(c,(x+i)*16-1,t-6,34,b-t+6,[WHT,CREAM,PINK][(x+i)%3],[BLUE,RED,PURP][(x+i)%3])
    for k,x,y,w,h in groups(m,[79,80,81]):put(c.back,engine(),x*16-10,TOP+y*16-4)
    for k,x,y,w,h in groups(m,[54,99]):y0=0 if y==0 else TOP+y*16-2;ladder_(c,x*16,y0,TOP+(y+h)*16-y0)
    # what children have left lying about
    T=[(x,y) for x,y in tops(c.S,40)] if c.A!=40 else [(0,0)];used=[]
    good=lambda x,y,w:all(abs(x-u)>w for u in used) and not np.isin(m[min(9,max(0,(y-TOP)//16)),max(0,x//16-1):x//16+2],[56,54,99,79,80,81]).any() and not np.isin(m[max(0,(y-TOP)//16-1),max(0,x//16-1):x//16+2],[56,54,99,79,80,81]).any()
    TOYS=[bear(),bear(.8,("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF")),horsey(),cube(16,BLUE,"A","FFFF55"),cube(18,YEL,"B","AA0000"),bear(.7,VIO)]
    for i in range(c.w//75):
        x,y=T[int(r.integers(len(T)))]
        if x<20 or x>c.w-20 or not all((a in Ts) for a in((x-12,y),(x+12,y)) for Ts in(set(T),)) or not good(x,y,60):continue
        s=TOYS[int(r.integers(len(TOYS)))];g.paste(c.back,s,x,y);used.append(x)
    blocks_of(c,None)
    for k,x,y,w,h in groups(m,[27,28,29,30]):put(c.level,riddle(),x*16,TOP+y*16)
    for y,x in np.argwhere(m==19):put(c.level,jewelbox(),x*16,TOP+y*16)
    # soft shadow of the blocks on what stands behind
    sh=np.roll(np.roll(c.S,5,0),4,1)&~c.S;v=c.back[...,3]>0;dn(c.back,v&sh&(by(PH,c.w)<.6))
    c.swarms=[swarm(9,1,1,("FFFFFF","FFFF55","FFAAFF"),.06,.05,8,.03,.03,w=400.)]
    if c.A in(0,3):
        for i in range(5):c.movers.append(mover("balloon%d"%(i%4),0,3,.55,i*190+40,30+i*17%70,.12+.03*(i%3),1300,7,.02,i,ticks=30,turned=0))
    else:
        for i in range(c.w//400+1):c.movers.append(mover("balloon%d"%(i%4),0,0,1.,i*400+100,34+i*23%50,.16*(-1)**i,500,9,.03,i,ticks=30,turned=0))
def ring_(w,h):
    c=Cv(w,h);c.puff(c.rect(0,0,w,h,3),YEL,3.4,out="AA5500");return c.a
for i,q in enumerate((RED,YEL,BLUE,LEAFG)):add("balloon%d"%i,balloon(17,26,q))
add("smallballoon",balloon(9,14,("AA5555","FF5555","FFAAAA","FFFFFF","FFFFFF")));add("smallballoon2",balloon(9,14,("5555FF","55AAFF","AAFFFF","FFFFFF","FFFFFF")))
add("toyplane",*[plane(f) for f in range(3)]);add("airship",airballoon(26,40,("AA55AA","FF55AA","FFAAFF","FFAAFF","FFFFFF"),WHT));add("airship2",airballoon(20,30,("5555FF","55AAFF","AAFFFF","AAFFFF","FFFFFF"),("AAAAFF","FFFFAA","FFFFAA","FFFFFF","FFFFFF")));add("fartrain",*[engine(f,True) for f in range(4)])
L.number()
def quilt(a,t,seed,cols,size=22):
    "hills sewn together from patches"
    h,w=a.shape[:2];Y,X=np.mgrid[:h,:w].astype(float);v=Y-t[None]+0.;k=v>=0;u=X+v*.5;q=X-v*.5;i=np.floor(u/size).astype(int);j=np.floor(v/(size*.55)+.4*np.sin(i*1.3)).astype(int);R_=np.random.RandomState(seed);tab=R_.randint(0,len(cols),(64,64));n=tab[i%64,j%64];l=.60-v/90.+noise((h,w),G(seed),1.2)*.03+.10*np.sin(u/size*6.28)*.6;o=np.zeros((h,w,3),"u1")
    for z,c in enumerate(cols):
        s=np.stack([H(p) for p in c])[np.digitize(l+(by(h,w)-.5)*.2,(.2,.45,.72))];o[n==z]=s[n==z]
    st=((u%size)<1)&((v.astype(int)%4)<2)|((np.floor((v/(size*.55)+.4*np.sin(i*1.3))*size*.55)%(size*.55))<1)&((X.astype(int)%4)<2);o[st]=H("FFFFFF");e=(v>=0)&(v<2);o[e]=H("FFFFFF");a[k,:3]=o[k];a[k,3]=255
def nursery():
    s=sky([(0,"5555FF"),(24,"AAAAFF"),(62,"FFAAFF"),(100,"FFFFAA"),(128,"FFFFFF")],sun=(236,40,13,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));Ly=[]
    a=blank(FW(.08,1792));w=a.shape[1];r=G(3);t=wave(w,134,8,5);x=6
    while x<w:                                                 # the skyline of a toy town far away
        k=r.random();hh=int(r.uniform(26,62));ww=int(r.uniform(11,20));PALE=[("AAAAFF","FFAAFF","FFFFFF","FFFFFF","FFFFFF"),("AAAAFF","AAAAFF","AAFFFF","FFFFFF","FFFFFF"),("FFAAAA","FFAAFF","FFFFAA","FFFFFF","FFFFFF")];q=PALE[int(r.integers(3))]
        g.paste(a,castletower(ww,hh,q,[("AA55AA","FF55AA","FFAAFF","FFAAFF","FFFFFF"),("5555FF","55AAFF","AAAAFF","AAFFFF","FFFFFF"),("FF5555","FFAAAA","FFAA55","FFFFAA","FFFFFF")][int(r.integers(3))]),x,int(t[min(w-1,x)])+6);x+=int(r.uniform(9,34))
    quilt(a,t,4,[("AAAAFF","AAAAFF","FFAAFF","FFFFFF"),("AAAAFF","AAFFFF","AAFFFF","FFFFFF"),("FFAAAA","FFAAFF","FFFFAA","FFFFFF")],14);Ly.append((.08,a))
    a=blank(FW(.20,1792));w=a.shape[1];r=G(6);t=wave(w,146,9,8);x=30
    while x<w-30:
        k=r.random();y=int(t[int(x)])+4
        if k<.34:g.paste(a,castletower(int(r.uniform(22,30)),int(r.uniform(60,92)),[("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF"),("AA5555","FFAAAA","FFFFAA","FFFFFF","FFFFFF")][int(r.integers(2))],[BLUE,RED,PURP][int(r.integers(3))]),x,y)
        elif k<.56:                                           # a pile of cubes
            n=int(r.integers(18,26))
            for j in range(int(r.integers(2,5))):q=cube(n-j*2,[RED,BLUE,YEL,LEAFG,PURP][int(r.integers(5))],["A","B","C","star","heart","1","2"][int(r.integers(7))],["FFFFFF","FFFF55"][int(r.integers(2))]);g.paste(a,q,x+r.uniform(-3,3),y-j*(n-j-1))
        elif k<.74:g.paste(a,bear(1.3,[BRN,("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF")][int(r.integers(2))]),x,y)
        elif k<.88:g.paste(a,topp(34,40,[RED,BLUE,PURP][int(r.integers(3))],[YEL,PINK][int(r.integers(2))]),x,y)
        else:                                                  # a wheel of the fair
            c=Cv(70,76);cx,cy=35,34
            for i in range(8):e=(cx+np.cos(i*.785)*29,cy+np.sin(i*.785)*29);c.flat(c.line([(cx,cy),e],1),"FFFFFF")
            c.puff(c.disc(cx,cy,31)&~c.disc(cx,cy,27.6),PINK,2,out="AA0055");c.puff(c.poly((cx,cy),(cx+3,cy),(cx+20,76),(cx+15,76)),BLUE,2);c.puff(c.poly((cx,cy),(cx-3,cy),(cx-20,76),(cx-15,76)),BLUE,2)
            for i in range(8):e=(cx+np.cos(i*.785)*29,cy+np.sin(i*.785)*29+3);c.puff(c.disc(*e,4.4),[RED,YEL,BLUE,LEAFG][i%4],4,out="000055")
            c.puff(c.disc(cx,cy,4),YEL,4,out="AA5500");g.paste(a,c.a,x,y)
        x+=r.uniform(46,96)
    quilt(a,t,9,[("5555AA","AAAAFF","FFAAFF","FFFFFF"),("00AAAA","55FFAA","AAFFAA","FFFFFF"),("FF5555","FFAAAA","FFFFAA","FFFFFF"),("5555FF","55AAFF","AAFFFF","FFFFFF")],20);Ly.append((.18,a))
    a=blank(FW(.40,1792));w=a.shape[1];r=G(8);t=wave(w,164,5,6);quilt(a,t,3,[("AA0055","FF55AA","FFAAFF","FFFFFF"),("5500AA","AA55FF","FFAAFF","FFFFFF"),("AA5500","FFAA00","FFFF55","FFFFAA"),("005500","55AA55","AAFF55","FFFFAA"),("0000AA","5555FF","55AAFF","AAFFFF")],26);Ly.append((.38,a))
    M=clouds(6,0,.02,(38,84),(.04,.09),False,2,860.)+[mover("airship",0,1,.10,60+i*330,44+i*22,.10*(-1)**i,660,5,.015,i,ticks=30,turned=0) for i in range(2)]+[mover("airship2",0,1,.07,220,70,.07,560,4,.02,2,ticks=30,turned=0)]+[mover("fartrain",4,2,.18,120,127,-.55,600,.0,0,200,1500,ticks=5,turned=0,swing=0)]+[mover("toyplane",0,2,.2,20,56,-.8,520,12,.03,1,ticks=2,turned=1)]
    M+=[mover("smallballoon" if i%2 else "smallballoon2",0,2,.18,i*97,40+i*19%60,.10+.03*(i%3),520,6,.02,i,ticks=30,turned=0) for i in range(5)]
    return dict(sky=s,layers=Ly,movers=M,swarms=[])
def playroom():
    "inside: wallpaper, shelves with toys, a window with the evening sky"
    s=blank(320);s[...,:3]=H("5555AA");s[...,3]=255;w=FW(.30,2100);a=blank(w);Y,X=np.mgrid[:PH,:w];r=G(5)
    l=.56-abs(Y-70)/300.+noise((PH,w),r,(20,20))*.02;str_=(X//12)%2;o=np.where((str_==0)[...,None],np.stack([H(q) for q in("000055","5555AA","5555AA")])[np.digitize(l+(by(PH,w)-.5)*.3,(.3,.8))],np.stack([H(q) for q in("000055","5555AA","AAAAFF")])[np.digitize(l+(by(PH,w)-.5)*.3,(.3,.62))]);a[...,:3]=o;a[...,3]=255;c=Cv(1,1,a)
    for y in range(10,PH,24):
        for x in range(6+(y//24%2)*12,w,24):c.flat(np.zeros((PH,w),bool)|((abs(X-x)+abs(Y-y))<3),"AAAAFF") if False else None
    for y in range(12,130,22):
        for x in range(6+(y//22%2)*12,w-4,24):a[y-1:y+2,x]=[*H("AAAAFF"),255];a[y,x-1:x+2]=[*H("FFAAFF"),255]
    k=Y>150;a[k,:3]=np.stack([H(q) for q in("000055","5500AA","5555AA","AAAAFF")])[np.digitize(.7-(Y-150)/60.+(by(PH,w)-.5)*.2,(.3,.5,.9))][k];a[(Y==150)|(Y==152),:3]=H("AAAAFF");x=20
    while x<w-80:
        kind=r.random()
        if kind<.30:                                           # a window
            q=Cv(58,66);q.puff(q.rect(0,0,58,66,3),("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF"),3,out="000055");i=q.rect(5,5,53,61);q.flat(i,"000055");yy,xx=np.mgrid[:66,:58];q.flat(i&(yy+by(66,58)*8>32),"0000AA");q.flat(i&(yy+by(66,58)*8>48),"0055AA");q.flat(q.disc(38,20,8)&~q.disc(42,17,7),"FFFFAA")
            for _ in range(12):q.a[int(r.integers(7,44)),int(r.integers(7,51))]=[*H("FFFFFF"),255]
            q.flat(q.rect(27.5,5,30.5,61)|q.rect(5,31,53,34),"AAAAFF");q.puff(q.poly((0,0),(20,0),(6,60),(0,60)),("5500AA","AA0055","FF55AA","FFAAFF","FFFFFF"),6,out="550055");q.puff(q.poly((58,0),(38,0),(52,60),(58,60)),("5500AA","AA0055","FF55AA","FFAAFF","FFFFFF"),6,out="550055");put(a,q.a,int(x),46);x+=70
        else:                                                  # shelves
            n=int(r.integers(2,4));W=int(r.uniform(60,100))
            for j in range(n):
                y=int(144-j*42);b=c.rect(0,0,1,1) if False else None;box(a,int(x),y,W,4,("550000","AA5500","FFAA55"));u=x+3
                while u<x+W-20:
                    s_=[bear(.75),soldier(),cube(16,RED,"A"),cube(14,BLUE,"star","FFFF55"),topp(20,24),engine()[:, :50],bear(.6,VIO),balloon(13,20,YEL),cube(18,YEL,"C","AA0000"),horsey()][int(r.integers(10))]
                    if u+s_.shape[1]>x+W:break
                    s_=s_.copy();dn(s_,(s_[...,3]>0)&(by(*s_.shape[:2])<.55));g.paste(a,s_,u+s_.shape[1]/2,y-4);u+=s_.shape[1]+r.uniform(1,7)
            x+=W+r.uniform(14,40)
    return dict(sky=s,layers=[(.30,a)],movers=[mover("smallballoon" if i%2 else "smallballoon2",3,1,.34,i*160+60,34+i*13%40,.018,14,0,.05,i,ticks=30,turned=0) for i in range(6)],swarms=[swarm(12,1,1,("FFFFFF","AAAAFF"),.04,.05,8,.02,.04,par=.4)])
B=dict(nursery=nursery,playroom=playroom)
def backs(A):return ("nursery",) if A in(0,3) else ("playroom",)

#ARENA
ARENA=np.zeros((10,16),int);ARENA[:,0]=58;ARENA[:,15]=57;ARENA[9]=58
abacks=("nursery",);astyle=lambda:style(0)
def adress(c):
    "the tent of the clown: striped cloth, garlands, stars"
    dress(c);q=Cv(320,86);Y,X=np.mgrid[:86,:320];r=c.rng;low=30+38*(abs(((X-160)/128.))**2.2)
    for i in range(-1,17):
        a,b=[160+(k-8)*(20+0)for k in(i,i+1)];m=(X>=a+(Y-20)*(i-8)*.045)&(X<b+(Y-20)*(i-7)*.045)&(Y<low+3*np.sin((X-a)/20.*np.pi)**2);q.puff(m,PINK if i%2 else ("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF"),9,out="AA0055" if i%2 else "5555AA",grain=.03)
    e=(q.a[...,3]>0);f=e&~np.roll(e,-3,0);q.flat(f,"FFAA00");q.flat(e&~np.roll(e,-2,0),"FFFF55")
    for k in range(5):q.puff(q.star(48+k*56,14+[8,2,0,2,8][k]*0+4,5),GOLD,3,out="AA5500")
    put(c.back,q.a,0,14);c.back[:14]=c.back[14:15]
