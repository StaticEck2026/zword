"""the big pictures between the levels.  Chapters 76, 77 maps, 78 the makers, 83 hangar, 84 the great ship, 86 the team, 87 hall, 88 stairs"""
import sys
from cockpit import *
from scn import all_,rgb
from pack import Out
from heavens import deep,blink
import cockpit
SCR={n:(q,p) for n,q,p,_ in all_()[1]};HP=lambda h:bytes.fromhex(h.replace(" ",""))
def show(p,n):Image.fromarray(np.where(p.a[...,None],p.c,(255,0,255)).astype("u1")).resize((p.w*2,p.h*2),0).save("../v/k%d.png"%n)
def full(p,n,f=None):
    O=Out(p,room=(0,W,0,H))
    if f:f(O)
    O.save(n);show(p,n)
def plain(c):p=Pic(c.shape[1],c.shape[0]);n=6.;c=np.clip(np.floor((c+(by(*c.shape[:2])-.5)[...,None]*n)/n)*n,0,255);p.set(np.ones(c.shape[:2],bool),c.astype("u1"));return p
def poly(w,h,pts):im=Image.new("1",(w,h));ImageDraw.Draw(im).polygon([tuple(p) for p in pts],fill=1);return np.asarray(im).copy()
def oct_(x0,y0,x1,y1,c):return poly(W,H,[(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)])
def plate(M,m,mat,l,bev=.22,wid=3.):
    "a plate of any shape with slanted edges"
    d=edt(m);gy,gx=np.gradient(np.minimum(d,wid+1));z=np.full(m.shape,l)+np.where(d<=wid,-(gx*.5+gy*.8)*bev*-1*-1,0);z=np.where(d<=wid,l+(gx*.5+gy*.8)*bev,l);z=np.where(d<1.2,.05,z);M.l[m]=z[m];M.m[m]=mat
def maps(name,ch):
    q,pal=SCR[name];q=q[12:228];k=Kit(31+ch,("06080e","182034","34486c","607ca8","9cb8dc","e0f0ff"),("04060a","0e141e","1c2838","344860","586c88"));M=k.M;M.fill(0,0,W,H,k.D,.2)
    for x in range(-4,W,46):k.panel(x,-4,46,70,k.D,.30);k.panel(x,66,46,84,k.S if (x//46)%2 else k.D,.28);k.panel(x,150,46,70,k.D,.30)
    for x0 in(8,54,284,330):
        M.sunk(x0,14,36,40,k.K,.12);k.lamps(x0+4,18,6,7);M.vent(x0,80,36,26,k.K,.25);k.switches(x0+2,116,5,7);k.switches(x0+2,130,5,7)
        if x0 in(8,330):k.screen(x0+4,164,28,22,k.B)
        else:k.dial(x0+18,176,9,k.G)
        k.lamps(x0+4,196,6,2)
    plate(M,oct_(100,8,268,215,18),k.S,.46,.24,4);plate(M,oct_(112,22,256,201,11),k.K,.10,-.35,2.5)
    for x,y in((110,18),(258,18),(110,205),(258,205)):M.disc(x,y,3,k.S,.7,.6);M.l[y,x-1:x+2]=.1
    for a in range(0,7):
        z=oct_(100,8,268,215,18)&(abs((X-100)+(Y-8)-30-a*9-(a>3)*120)<1.0)&~oct_(110,19,258,204,12);M.l[z]+=.16
    M.grime(k=.05);p=Pic(W,H);M.paint(p,.5);c=p.c.astype(float);scr=oct_(114,24,254,199,10);g=np.zeros((H,W,3));g[...]=(3,16,14);g+=np.where(((X-114)%10<1)|((Y-24)%10<1),1,0)[...,None]*np.array([3,16,12]);g*=(1-.35*(((X-184)/80)**2+((Y-110)/100)**2))[...,None];c[scr]=g[scr]
    b=np.zeros((H,W,3));src=rgb(q,pal).astype(float);src[(q>0)&(src[...,2]>src[...,1]+40)&(src[...,2]>src[...,0]+20)]=0;b[:,64:320]=src;b*=scr[...,None];lum=b.max(2)
    red=(b[...,0]>b[...,1]+60);col=np.where(red[...,None],(255,70,70),np.array([120,255,120])*(.45+.55*lum/255)[...,None]);lit=lum>30;hal=gauss(np.where(lit,lum,0),1.6)/255
    c+=(hal*1.5)[...,None]*np.where(gauss(red.astype(float),1.5)[...,None]>.08,(150,20,30),(10,110,60))*scr[...,None];c[lit]=np.where(red[...,None],(255,110,100),col)[lit];sheen=scr&(((X+Y)%97<16)|((X+Y)%97>86))&((X+Y).astype(int)%2==0);c[sheen]+=(6,14,14)
    p.c=np.clip(c,0,255).astype("u1")
    def f(O):
        L,n=label(red&lit);
        a=np.zeros((9,9,4),"u1");d=np.hypot(*(np.mgrid[:9,:9]-4));a[...,0]=np.clip(255-d*50,0,255);a[...,1]=60;a[...,2]=50;a[...,3]=np.where(d<4.4,255,0);O.sprite("gl",[a])
        for s in find_objects(L):y,x=(s[0].start+s[0].stop)//2,(s[1].start+s[1].stop)//2;O.add("gl",8,8,x-4,y-4,9,190)
        for i,(x,y,m,on) in enumerate(k.blink):
            if M.m[y,x]!=m:continue
            nm="b%d%d"%(m,on)
            if nm not in O.names:R=M.R[m];a=np.zeros((2,2,4),"u1");a[...,:3]=R[-2] if on else R[2];a[...,3]=255;O.sprite(nm,[a])
            O.add(nm,7,8,x,y,k.r.integers(20,90),k.r.integers(20,160))
        w=np.zeros((2,138,4),"u1");w[0]=(40,110,80,255);w[1]=(20,60,46,255);O.sprite("sweep",[w]);
    full(p,ch,f)
def makers():
    q,pal=SCR["p6_DDA3"];q=q[12:228];p=deep(61,"0c2c40","0c3020");c=rgb(q,HP("0f 1c 3b 30 0f 00 10 30 0f 19 2a 30 0f 1a 1a 1a")).astype(float);m=q>0;P=np.pad(m,3);sil=ero(dil(P,iterations=2),iterations=2)[3:-3,3:-3]|m;a=m.astype(float)[...,None]
    s=np.stack([gauss(c[...,i]*m,.7)/np.maximum(gauss(m.astype(float),.7),.05) for i in range(3)],2);c=np.where(m[...,None],c*.62+s*.38,s*.22);top=m&~np.roll(m,1,0);c[top]=c[top]*.6+100;o=np.zeros((H,W,3));o[:,64:320]=c;S_=np.zeros((H,W),bool);S_[:,64:320]=sil
    g=gauss(S_.astype(float),7)*.55;bg=p.c.astype(float)+g[...,None]*np.array([20,110,110]);out=dil(S_)&~S_;bg[out]=(4,10,14);bg=np.where(S_[...,None],o,bg);full(plain(np.clip(bg,0,255)),78)
def hangar():
    w=512;q=SCR["s3 cb64"][0];pal=HP("0f 22 33 11 0f 36 26 17 0f 27 30 11 0f 00 23 11");r=G(5)
    M=Metal(w,H,17);St=M.mat("06080e","141c2c","2c3c54","506880","88a4b8","c8dce8",n=9);Dk=M.mat("03050a","0a101c","141e30","24344c","3c5474",n=8);Fl=M.mat("0c0806","2c1c18","5c3c30","8c6450","c09878","ecd0b0",n=9);K=M.mat("020306","080a12","10141e",n=4);Ye=M.mat("180c02","6c3c04","d89018","ffd860",n=7);Bl=M.mat("020814","06285a","1070c8","50c0ff","d8f8ff",n=8);Rd=M.mat("180202","641008","d83018","ff9060",n=7);Gn=M.mat("081008","1c3418","3c6430","70985c","b0cc98",n=8)
    # the back wall: tall bays between pillars, far away and dim
    M.fill(0,0,w,H,Dk,.30)
    for i in range(8):
        x=i*64
        for y in range(-6,170,24):M.plate(x+10,y,54,24,Dk,.26+.05*((i*3+y//24)%3),.10)
        if i%2==0:
            M.sunk(x+18,40,38,74,K,.12)
            for yy in range(46,108,8):
                for xx in range(x+22,x+52,6):
                    if r.random()<.6:M.fill(xx,yy,3,3,Bl if r.random()<.75 else Ye,.35+.4*r.random())
        else:M.vent(x+20,56,34,40,K,.18,4);M.fill(x+20,112,34,3,Ye,.6)
        M.plate(x-4,-6,16,180,St,.34,.18);M.rivets(x-4,-6,16,180,12,.2);M.plate(x-7,130,22,12,St,.42,.2)
    for y in(18,24):M.pipe(0,y,w,y,3 if y==18 else 2,St,.36,.36,40)
    n=np.clip((np.mgrid[:H,:w][0]-10)/150.,0,1);p=Pic(w,H);M.grime(k=.07);M.paint(p,.5);c=p.c.astype(float)
    hz=np.clip((np.mgrid[:H,:w][0]-60)/110.,0,1)**1.4*(.75+.25*noise(H,w,60,G(8),3,120));c=c*(1-.55*hz[...,None])+hz[...,None]*np.array([26,66,120])
    # lamps on long cables
    y_,x_=np.mgrid[:H,:w].astype(float);LM=[(12,28),(84,28),(148,44),(212,28),(268,34),(340,26),(404,42),(468,28)]
    for lx,ly in LM:
        d=np.hypot((x_-lx+w/2)%w-w/2,y_-ly);cone=np.clip(1-abs((x_-lx+w/2)%w-w/2)/np.maximum((y_-ly)*.42+5,1),0,1)*(y_>ly)*np.exp(-(y_-ly)/110.)*.34;c+=(np.exp(-d/9.)*.75+cone)[...,None]*np.array([255,170,80])
    p=plain(c)
    M=Metal(w,H,18);M.R=[];St=M.mat("06080e","141c2c","2c3c54","506880","88a4b8","c8dce8",n=9);Fl=M.mat("08080c","20222a","444854","6c707c","9ca0a4","d0d4d4",n=10);K=M.mat("020306","080a12","10141e",n=4);Ye=M.mat("180c02","6c3c04","d89018","ffd860",n=7);Gn=M.mat("081008","1c3418","3c6430","70985c","b0cc98",n=8);Rd=M.mat("180202","641008","d83018","ff9060",n=7)
    for lx,ly in LM:
        M.fill(lx-0,0,1,ly-6,K,.5);M.plate(lx-6,ly-7,13,5,St,.4,.2);M.fill(lx-3,ly-2,7,4,Ye,.98)
    # the floor: big plates in perspective, wet with light
    M.fill(0,174,w,42,Fl,.42)
    for j,y in enumerate((174,178,184,192,203)):M.fill(0,y,w,1,Fl,.16);M.fill(0,y+1,w,1,Fl,.60)
    for i in range(16):
        for t in np.linspace(0,1,42):xx=int(i*32+(t-0)*0+((i%2)*0));M.l[174+int(t*41),xx%w]=.18
    f=noise(H,w,7,G(3),3,16);M.l+=np.where(np.mgrid[:H,:w][0]>174,f*.045,0)
    for lx,_ in LM:d=((x_-lx+w/2)%w-w/2)/24;M.l+=np.where(y_>174,np.exp(-d*d)*.26*(.8+.2*np.sin(y_*1.9)),0)
    # crates, tanks and a tractor behind the ships
    for x0 in(6,262):
        z=x0
        for dx,ww,hh,mm in((0,26,22,Gn),(28,20,16,St),(8,18,14,St)):
            yb=174-hh if dx!=8 else 174-22-14;M.plate(z+dx,yb,ww,hh,mm,.44,.2);M.sunk(z+dx+4,yb+4,ww-8,hh-8,mm,.34);M.rivets(z+dx,yb,ww,hh,7,.2)
        for k_ in range(3):M.pipe(z+206+k_*14,150,z+206+k_*14,174,6,Rd if k_==1 else St,.46,.42,10)
        M.plate(z+150,162,44,12,Ye,.5,.2);M.plate(z+178,152,14,12,St,.42,.2);
        for k_ in(156,186):M.disc(z+k_,174,5,K,.6,.5);M.disc(z+k_,174,2,St,.7)
    M.grime(k=.07);P2=Pic(w,H);M.paint(P2,.5);p.put(P2,0,0)
    # the fighter: the game's own drawing in many tones
    s=q[12:228];co=np.array([x&63 for x in pal])[s];blue=(co==0x11);bl=(co==0x0f);H_=np.mgrid[:216,:256];keep=~blue&(H_[0]>92)&(H_[0]<184)&(H_[1]>5);
    top=np.interp(np.arange(256),[0,50,95,112,122,140,190,256],[130,128,108,104,92,104,116,116]);ship=keep&(H_[0]>top[None])&((s>0)|(H_[0]>126));bot=np.interp(np.arange(256),[0,48,60,100,140,170,200,256],[150,150,146,150,172,172,150,150]);ship&=H_[0]<bot[None]+6
    ship=binary_opening(ship,np.ones((2,2)))|(ship&(s>0)&~bl);lab,n=label(ship,np.ones((3,3)));sz=np.bincount(lab.ravel());ship&=sz[lab]>90;P_=np.pad(ship,3);ship=ero(dil(P_,iterations=2),iterations=2)[3:-3,3:-3]
    L=(rgb(s,pal)@np.array([.3,.55,.15]))/255;L=np.where(blue,.05,L);v=ship.astype(float);sm=gauss(L*v,.8)/np.maximum(gauss(v,.8),.02);l=L*.6+sm*.4;gz=gauss(np.minimum(edt(ship),5.),1.);gy,gx=np.gradient(gz);l=np.clip(l*.88+.05-(gx*-.05+gy*-.13)*1.0,0,.99);red=gauss(np.isin(co,[0x26,0x17]).astype(float),1.1)>.42
    HU=ramp("080a10","20242c","484c54","7c8084","b4b4ac","e4e0d0","ffffff",n=15);RE=ramp("180404","581008","a82818","e05838","ffb090",n=12);q2=np.zeros((216,256,4),"u1");t1=tone(l,HU,dith=.7);t2=tone(np.clip(l*1.15,0,.99),RE,dith=.7);q2[...,:3]=np.where(red[...,None],t2,t1);q2[...,3]=np.where(ship,255,0)
    e=ship&~np.roll(ship,1,0);q2[e,:3]=np.clip(q2[e,:3].astype(int)+46,0,255)
    for x in(0,256):
        for i in range(216):                               # a soft shadow under it
            pass
        sh=((x_-(x+128))/104)**2+((y_-183)/7)**2<1;p.c[sh]=(p.c[sh]*.42).astype("u1")
        # legs
        M=Metal(w,H,19);a=M.mat("080a10","20242c","484c54","7c8084","b4b4ac",n=8)
        for lx in(74,140,158):M.pipe(x+lx,150,x+lx,182,2,a,.5,.4);M.plate(x+lx-5,180,11,4,a,.55,.2)
        P3=Pic(w,H);M.paint(P3,.4);p.put(P3,0,0);p.put(q2,x,0)
    def f(O):
        a=np.zeros((21,21,4),"u1");d=np.hypot(*(np.mgrid[:21,:21]-10));v=np.clip(1-d/10.5,0,1);v=np.floor(v*6)/6;a[...,:3]=np.array([255,170,90])*v[...,None];a[...,3]=np.where(v>0,255,0);O.sprite("lamp",[a])
        for lx,ly in LM:O.add("lamp",8,8,lx-10,ly-10,40,70)
    O=Out(p,room=(0,w,0,H));O.save(83);show(p,83)
def ship():
    "the great ship from below, over the desert planet. The ship is a picture of its own, so that it can glide"
    bk=deep(71,"101840","301828");w=460;y,x=np.mgrid[:H,:W].astype(float);c=bk.c.astype(float)
    # the planet across the top: ground, air, then dark
    e=30-((x-192)/192)**2*7;g=noise(H,W,9,G(4),3,40);gr=y<e;l=np.clip(.50+.14*g+(y/30)*.30,0,.99);c[gr]=tone(l,ramp("3c1808","7c3c10","bc6c20","e8a040","fcd078","fff0b8",n=12),dith=.9)[gr];cl=gr&(noise(H,W,6,G(9),3,60)>.62);c[cl]=(255,236,200)
    d=y-e;air=(d>=0)&(d<16);k=np.exp(-np.maximum(d,0)/4.5);k=np.floor(k*9+by(H,W))/9;c[air]=np.clip(c[air]+k[air][...,None]*np.array([90,150,255]),0,255);bk=plain(c)
    M=Metal(w,300,23);A=M.mat("0a0c12","242832","484e5a","787e88","a8acb0","d4d6d4","f8f8f0",n=14);B=M.mat("06080e","161a22","2c323c","484e5a","6c727c","989ca4",n=12);K=M.mat("020306","080a12","12161e",n=4)
    y,x=np.mgrid[:300,:w].astype(float);tip=(204,176);Lp=lambda px:(tip[1]+(px-tip[0])*.86);R1=(330,96);R2=(w,14)
    left=poly(w,300,[(-20,Lp(-20)),(-20,-20),(258,-20),(258,86),tip]);right=poly(w,300,[(258,-20),(w,-20),(w,24),(330,96),tip,(258,86)])
    # plating: lines that run to the tip and across
    def plates(m,mat,l0,ax,ay,seed,cell=(26,17)):
        n=np.hypot(ax,ay);ux,uy=ax/n,ay/n;a=(x-tip[0])*ux+(y-tip[1])*uy;b=-(x-tip[0])*uy+(y-tip[1])*ux;r=G(seed);z=np.full(x.shape,l0);j=np.floor(b/cell[1]);i=np.floor((a+j*11)/cell[0]);k=np.sin(i*127.1+j*311.7+seed)*43758.5453;k=k-np.floor(k);z+=(k-.5)*.045
        fa,fb=np.mod(a+j*11,cell[0]),np.mod(b,cell[1]);z=np.where((fa<1)|(fb<1),l0-.085,z);z=np.where(((fa>=1)&(fa<2))|((fb>=1)&(fb<2)),z+.035,z);k2=np.sin(np.floor(a/9)*12.9+np.floor(b/6)*78.2+seed)*43758.5;k2=k2-np.floor(k2);z=np.where((k<.30)&(k2<.45)&(np.mod(a,9)>1)&(np.mod(b,6)>1),z-.05,z);z=np.where((k>.84)&(np.mod(b,3)<1),z-.06,z)
        M.l[m]=z[m];M.m[m]=mat
    plates(left,A,.70,-200,-172,3,(58,11));plates(right,B,.52,150,-96,5,(50,10))
    M.l[left]-=(.16*np.clip((y-40)/160,0,1))[left]*.5;M.l[right]-=.10*np.clip((x[right]-220)/200,0,1)
    # the ridge between both sides, the rim with its trench
    d=np.abs((x-258)*(tip[1]-86)-(y-86)*(tip[0]-258))/np.hypot(tip[1]-86,tip[0]-258);z=(d<1.6)&(left|right)&(y>86);M.l[z]=.92
    dl=(Lp(x)-y)*.757;z=left&(dl<9)&(dl>=0);M.l[z]=np.where(dl<1.2,.95,np.where(dl<3.4,.70,np.where(dl<5.6,.10+.25*((np.floor(x/3)*7919)%3==0),.60)))[z]
    dr=edt(right|left);z=right&(dr<8)&(y>20)&(x>206);M.l[z]=np.where(dr<1.5,.75,np.where(dr<3,.5,np.where(dr<5.5,.10,.42)))[z]
    # the hangar block
    blk=poly(w,300,[(206,-20),(206,60),(258,86),(w,46),(w,-20)]);un=poly(w,300,[(206,60),(258,86),(w,46),(w,30),(258,70),(212,48)]);plates(blk,B,.40,200,-30,9,(40,10));M.l[un]=.64;M.l[un&(np.mod(x*.95+y*.3,14)<1.2)]=.40
    hole=poly(w,300,[(214,-20),(214,44),(256,62),(256,-20)]);M.m[hole]=K;M.l[hole]=.3;z=hole&(np.mod(y-x*.42,9)<1.1);M.m[z]=B;M.l[z]=.55
    for i in range(7):
        for j in range(3):xx,yy=int(268+i*24),int(18-i*4+j*13);M.sunk(xx,yy,16,8,B,.24)
    M.n60*=.3;M.n9*=.5;M.n3*=.5;M.grime(k=.05);p=Pic(w,300);M.paint(p,.55);r=G(12);lit=np.argwhere((left&(dl>10)|right&(dr>9))&(M.m!=K))
    for i in r.permutation(len(lit))[:210]:yy,xx=lit[i];p.c[yy,xx]=[(255,240,170),(190,220,255),(255,210,130)][r.integers(0,3)]
    O=Out(p,origin=(38,42),room=(0,W,0,H));O.back(bk.c,0,0)
    for i in range(16):
        yy,xx=lit[r.integers(0,len(lit))];a=np.zeros((1,1,4),"u1");a[...]=(255,250,210,255)
        if "w" not in O.names:O.sprite("w",[a])
        O.add("w",7,8,xx-38,yy-42,r.integers(10,50),r.integers(20,90))
    O.save(84);q=bk.c.copy();s=p.c[42:42+H,38:38+W];m=p.a[42:42+H,38:38+W];q[m]=s[m];Image.fromarray(q).resize((W*2,H*2),0).save("../v/k84.png")
def team():
    k=Kit(41,("0c0602","34180a","703c14","b06c24","e4a848","ffe8a0"),("080402","20100a","442414","6c4020","98683c"));M=k.M;M.fill(0,0,W,H,k.D,.2)
    for j,y in enumerate(range(-6,H,38)):
        for i,x in enumerate(range(-10,W,34)):k.panel(x,y,34,38,k.D if (i+j)%3 else k.S,.28)
    for x0 in(6,330):
        M.sunk(x0,10,48,36,k.K,.12);k.lamps(x0+5,15,8,6);k.screen(x0+6,58,36,26,k.B);M.vent(x0,98,48,22,k.K,.25);k.dial(x0+13,140,9,k.Y);k.dial(x0+36,140,9,k.G);k.switches(x0+3,160,7,6);M.sunk(x0,176,48,30,k.K,.12);k.lamps(x0+5,181,8,4)
        M.pipe(x0+(54 if x0<100 else -7),-4,x0+(54 if x0<100 else -7),H+4,4,k.S,.45,.4,30)
    o=(64,-12);R=lambda x0,y0,x1,y1,c:oct_(x0+64,y0-12,x1+64,y1-12,c)
    plate(M,R(5,13,251,201,10),k.S,.50,.30,4);plate(M,R(12,20,244,194,7),k.D,.40,-.2,2)
    for x0,y0,x1,y1,c in((14,23,114,163,6),(126,30,234,50,4),(127,55,145,137,5),(151,56,233,136,6),(151,138,233,168,5),(20,174,236,193,5)):plate(M,R(x0-3,y0-3,x1+3,y1+3,c+2),k.S,.54,.28,3);plate(M,R(x0,y0,x1,y1,c),k.K,.16,-.5,1.6)
    for x,y in((9,17),(247,17),(9,197),(247,197),(120,30),(120,160),(120,95),(239,54),(239,137),(16,169),(240,169),(148,46)):M.disc(x+64,y-12,2.4,k.S,.72,.7);M.l[y-12,x+63:x+66]=.12
    M.vent(64+117,55,6,60,k.K,.25,3);M.grime(k=.06);p=Pic(W,H);M.paint(p,.5);c=p.c.astype(float)
    for x0,y0,x1,y1,c_ in((14,23,114,163,6),(151,56,233,136,6),(151,138,233,168,5)):s=R(x0+2,y0+2,x1-2,y1-2,c_);u=(((X-64-x0)%12<1)|((Y+12-y0)%12<1));c[s]=(12,10,16);c[s&u]=(26,20,24);h=s&((X+Y)%71<11)&((X+Y).astype(int)%2==0);c[h]+=(12,10,12)
    p.c=np.clip(c,0,255).astype("u1")
    def f(O):
        for i,(x,y,m,on) in enumerate(k.blink):
            if M.m[y,x]!=m:continue
            nm="b%d%d"%(m,on)
            if nm not in O.names:R_=M.R[m];a=np.zeros((2,2,4),"u1");a[...,:3]=R_[-2] if on else R_[2];a[...,3]=255;O.sprite(nm,[a])
            O.add(nm,7,8,x,y,k.r.integers(20,90),k.r.integers(20,160))
        radar(O,"r",12,58,36,26,(120,220,255),1);radar(O,"q",336,58,36,26,(120,220,255),2)
    full(p,86,f)
STONE=("06060e","141832","283460","445c94","7c98cc","c0d8f8","f4fcff")
def hall():
    vx,vy=192,116;r=G(6);c=np.zeros((H,W,3));u=X-vx;v=Y-vy
    # side walls of great blocks leaning in, lit from the far end
    wall=abs(u)>42-(-(v))*.32*-1*.0+np.interp(Y,[0,116],[92,52])
    t=np.clip((abs(u)-np.interp(Y,[0,116],[92,52]))/130,0,1);row=np.floor((Y-3*np.sign(u)*0+t*14)/29);col=np.floor((t*5.2)**.8*1.6+row*.5);k=np.abs(np.sin(row*12.98+col*78.23+np.sign(u))*43758.54)%1;fr=np.mod((Y+t*14)/29,1)*29;fc=np.mod((t*5.2)**.8*1.6+row*.5,1);n=noise(H,W,5,r,3)*.06+noise(H,W,20,r,2)*.05
    l=.60*np.exp(-t*2.1)+.10+(k-.5)*.12+n;l=np.where((fr<1.4)|(fc<.035),l*.35,l);l=np.where((fr>=1.4)&(fr<2.8),l+.13,l);edge=wall&(t<.018);l=np.where(edge,.95,l);A=tone(np.clip(l,.01,.99),ramp(*STONE,n=14),dith=.8);c[:]=(4,5,12);c[wall]=A[wall]
    # the far wall with the tall bright opening
    far=~wall&(Y<vy);d=abs(u);l=.10+.42*np.exp(-(d-24)/12)+noise(H,W,6,r,2)*.04;l=np.where(np.mod(Y+4,14)<1,l*.5,l);A=tone(np.clip(l,.01,.99),ramp("04060e","101830","24386c","4870b8","90c0f0",n=11),dith=.8);c[far]=A[far];op=(d<25)&(Y<vy-1);l=np.clip(.93-(d/25)**2*.40+.10*np.cos(d*1.6),0,.99);A=tone(l,ramp("1848c0","4890f8","98d0ff","e0f8ff","ffffff",n=11),dith=.9);c[op]=A[op]
    for x0 in(-26,25):z=(X>=vx+x0)&(X<vx+x0+2)&(Y<vy);c[z]=(200,232,255)
    # floor
    fl=Y>=vy;hw=np.interp(Y,[vy,H],[14,82]);dpt=1/np.maximum(v+4,1);l=.20+noise(H,W,4,r,2,14)*.03;A=tone(np.clip(l,.01,.99),ramp("06080c","141a24","283040","4c5870",n=9),dith=.8);c[fl]=A[fl]
    ai=fl&(abs(u)<hw);z=np.log(np.maximum(v+3,1))*9;l=.50+.44*np.exp(-v/34)*(1-.5*(abs(u)/hw))+noise(H,W,3,r,2,10)*.03;l=np.where(np.mod(z,2.4)<.12+2.0/np.maximum(v+6,1)*.6,l-.16,l);l=np.where((abs(abs(u)/hw-.5)<.012)|(abs(u)/hw<.012),l-.12,l);A=tone(np.clip(l,.01,.99),ramp("1c1c28","4c5060","848c9c","bcc8d4","ecf4fc","ffffff",n=13),dith=.8);c[ai]=A[ai];z=fl&(abs(abs(u)-hw)<1.2);c[z]=(230,236,248)
    st=(abs(u)<20-0)&(Y>=vy-4)&(Y<vy+2);c[st]=np.where((Y[st].astype(int)%2==0)[:,None],(150,160,130),(60,70,60))
    p=plain(c)
    # the people: rows from far to near, turned to the middle, light on their shoulders from the far end
    UN=[("0c1008","2c3820","586840","90a070","d0dcb0"),("100c08","3c2c1c","745838","b08c5c","ecd0a0"),("0a0c12","283040","545f74","909cb0","dce6f0"),("14080a","4c1c1c","903830","cc6c54","f8b898"),("0c0c0c","303030","606060","a0a0a0","f0f0f0")];HR=[(40,24,14),(24,18,16),(110,70,30),(70,60,54),(150,110,50)];rows_=[];y=vy+7.
    while y<H+26:rows_.append(y);y+=1.6+(y-vy)*.155
    for yb in rows_:
        s=(yb-vy)/ (H-vy);ht=4+27*s;wd=max(2.4,ht*.44);hwb=np.interp(yb,[vy,H,H+40],[14,82,112])
        for sd in(-1,1):
            x=hwb+wd*.7+r.uniform(0,1)
            while x<W/2+wd:
                xx=vx+sd*x;hh=ht*r.uniform(.92,1.06);R_=ramp(*UN[r.choice(5,p=[.36,.24,.22,.06,.12])],n=9);y0,y1,x0,x1=int(yb-hh),int(yb),int(xx-wd/2),int(xx+wd/2)
                if y0>=H or x0>=W or x1<0:x+=wd*1.1;continue
                yy,xq=np.mgrid[max(0,y0):min(H,y1),max(0,x0):min(W,x1+1)]
                if yy.size:
                    a=(xq-xx)/(wd/2);b=(yy-y0)/hh;hd=(a/.52)**2+((b-.13)/.13)**2<1;bo=(b>.23)&(abs(a)<np.clip(.55+(b-.23)*3,0,.98))&(b<.62);lg=(b>=.62)&(abs(a)<.62)&~((abs(a)<.10)&(b>.68));m=hd|bo|lg;to=-sd*a                         # to the middle
                    lum=.34+.38*np.clip(to,-.6,1)+.20*(b<.34)-.22*b;lum*=.55+.45*np.exp(-x/110.)+.12*s;C=R_[np.clip((lum*9+(by(*yy.shape,yy.flat[0],xq.flat[0])-.5)*.6).astype(int),0,8)]
                    if s>.12:hc=np.array(HR[r.integers(0,5)]);sk=np.array([222,164,122]);h2=hd&((b<.12)|(to<.05));C=np.where(hd[...,None],np.where(h2[...,None],hc*(.7+.9*np.clip(to+.4,0,1))[...,None],sk*(.55+.45*np.clip(to,0,1))[...,None]),C)
                    q=p.c[yy.min():yy.max()+1,xq.min():xq.max()+1];q[m]=np.clip(C,0,255)[m]
                x+=wd*r.uniform(1.0,1.16)
    # beams of light over everything
    y_,x_=Y,X;c=p.c.astype(float);b=np.exp(-(abs(u)/(18+np.maximum(v+116,0)*.42))**2)*np.clip(1-abs(v-0)/170,0,1)*.20;c+=b[...,None]*np.array([120,180,255]);p=plain(np.clip(c,0,255))
    def f(O):
        r=G(3);a=np.zeros((1,1,4),"u1");a[...]=(170,210,255,255);O.sprite("m",[a])
        for i in range(26):O.add("m",5,8,r.uniform(80,300),r.uniform(0,200),.12+.2*r.random(),.2,216,0)
        g=np.zeros((116,60,4),"u1");yy,xx=np.mgrid[:116,:60];v=np.clip(1-abs(xx-30)/30,0,1);v=np.floor(v*5+by(116,60))/5;g[...,:3]=np.array([80,130,200])*v[...,None];g[...,3]=np.where(v>0,255,0);O.sprite("g",[g]);O.add("g",8,8,162,0,34,70)
    full(p,87,f)
def stairs():
    r=G(8);M=Metal(W,H,51);B=M.mat("060804","1c2810","3c5020","6c8438","a8bc60","e4ec9c",n=11);S_=M.mat("06060e","141832","283460","445c94","7c98cc","c0d8f8",n=11);G_=M.mat("040a06","0c2410","1c4c20","3c8034","80b850","d0ec88",n=10);M.fill(0,0,W,H,S_,.12)
    def brick(x0,y0,w,h,mat,l,bw=11,bh=7,seed=0):
        y,x=np.mgrid[max(0,y0):min(H,y0+h),max(0,x0):min(W,x0+w)];j=(y-y0)//bh;u=x-x0+(j%2)*(bw//2);i=u//bw;k=np.abs(np.sin(i*12.98+j*78.23+seed)*43758.54)%1;fa,fb=u%bw,(y-y0)%bh;z=l+(k-.5)*.16;z=np.where((fa==0)|(fb==0),.10,z);z=np.where((fa==1)|(fb==1),z+.12,z);M.l[y,x]=z;M.m[y,x]=mat
    # side terraces
    for x0,y0,w in((-4,30,60),(330,30,60)):brick(x0,y0,w,190,S_,.20,16,11,x0)
    cx=64+121
    for i,dx in enumerate((-66,-32,0,32,66-0)):pass
    pil=[(cx-58-6,17),(cx-26-6,17),(cx+7,17),(cx+39,17),(cx-90,18),(cx+72,18)]
    for i,(x,w) in enumerate(pil):
        brick(int(x),-4,w,200,B if i<4 else S_,.40 if i<4 else .24,9,7,i);u=(X-x)/w;z=(X>=x)&(X<x+w)&(Y<196);M.l[z]+=(.26*np.exp(-np.minimum(X-x,x+w-1-X)/2.2)-.06)[z]
    # the stairs: seven broad steps down to the front
    for i in range(8):
        y=180+i*5 if i<8 else 0;y=int(180+i*4.6);hw=64+i*9;x0=int(cx-hw);M.fill(x0,y,2*hw,5,B,.36-.012*i);M.fill(x0,y,2*hw,1,B,.90-.05*i);M.fill(x0,y+1,2*hw,1,B,.60-.03*i)
        for x in range(x0+(i%2)*9,int(cx+hw),18):M.l[min(H,y+2):min(H,y+5),np.clip(x,0,W-1)]=.08
    for x0,y0,w,h in((40,150,40,70),(16,168,44,50),(-6,128,34,90),(290,150,42,70),(316,132,40,90),(350,160,40,60)):
        M.plate(x0,y0,w,h,S_,.34,.20);brick(x0+1,y0+4,w-2,h,S_,.28,13,8,x0);M.plate(x0-2,y0,w+4,5,S_,.62,.2)
    M.grime(k=.07);p=Pic(W,H);M.paint(p,.55);c=p.c.astype(float)
    for x in(cx-38,cx-6,cx+26):
        d=abs(X-x-1);z=(d<8.5)&(Y<180);l=np.clip(.94-(d/8.5)**2*.5+.08*np.cos(d*2.1),0,.99);A=tone(l,ramp("1840b0","4890f8","98d0ff","e0f8ff","ffffff",n=11),dith=.9);c[z]=A[z]
    for x in(cx-70,cx+60+0):
        d=abs(X-x);z=(d<3)&(Y<180);c[z]=np.where((d<1.2)[z][:,None],(200,232,255),(60,120,230))
    d=abs(X-cx);k=np.exp(-(d/90)**2)*np.clip(1.1-abs(Y-150)/190,0,1)*.24;c+=k[...,None]*np.array([90,150,255]);fall=np.clip((d-70)/170,0,1);c*=(1-.45*fall)[...,None]
    z=(Y>180)&(d<70+(Y-180)*2);w_=np.exp(-((np.minimum(abs(X-cx+38),np.minimum(abs(X-cx+6),abs(X-cx-26))))/7.)**2);c+=(z*w_*.42)[...,None]*np.array([120,170,230]);p=plain(np.clip(c,0,255));r=G(4)
    # plants in the boxes
    for x0,y0,w,s in((42,150,36,1),(18,168,40,2),(-4,128,30,3),(292,150,38,4),(318,132,36,5),(352,160,32,6)):
        for i in range(w//2+6):
            xx=x0+r.uniform(0,w);h=r.uniform(8,22);b=r.uniform(-.9,.9);yy=y0;C=ramp("04120a","0c3414","1c6424","48a038","a0d860",n=9);v=r.integers(2,7)
            for t in np.linspace(0,1,int(h*1.6)):
                a,q=int(xx+b*h*t*t*.9),int(yy-h*t*(1-.25*t));wd=1+int(2.2*np.sin(np.pi*min(1,t*1.1)))
                for e in range(wd):
                    if 0<=a+e<W and 0<=q<H:p.c[q,a+e]=C[min(8,v+(e==0)+int(t*2))]
    def f(O):
        q=G(3);a=np.zeros((1,1,4),"u1");a[...]=(190,220,255,255);O.sprite("m",[a])
        for i in range(24):O.add("m",5,8,q.uniform(90,290),q.uniform(0,200),.10+.2*q.random(),.2,216,0)
        g=np.zeros((180,24,4),"u1");yy,xx=np.mgrid[:180,:24];v=np.clip(1-abs(xx-12)/12,0,1);v=np.floor(v*4+by(180,24))/4;g[...,:3]=np.array([80,130,200])*v[...,None];g[...,3]=np.where(v>0,255,0);O.sprite("g",[g])
        for i,x in enumerate((cx-38,cx-6,cx+26)):O.add("g",8,8,x-11,0,30+i*7,80)
    full(p,88,f)
F=dict(m1=lambda:maps("p3_DE95",76),m2=lambda:maps("p6_DC1A",77),makers=makers,hangar=hangar,ship=ship,team=team,hall=hall,stairs=stairs)
if __name__=="__main__":
    for a in sys.argv[1:] or F:F[a]()
