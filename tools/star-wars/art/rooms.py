"""The three rooms of the last fights: 16 (the press), 21 (the core of the beam), 22 (the control room)."""
from works import *
from hangar import space
from ds import deep
def poly(w,h,pts):im=Image.new("1",(w,h));ImageDraw.Draw(im).polygon([tuple(p) for p in pts],fill=1);return np.asarray(im).copy()
def press():
    E_=64;w,h=384,320;r=G(16);M=Metal(w,h,16);t=mats(M)
    Ru=M.mat("0c0608","28140e","4c2818","784422","a86a38","d09c5c","f0d098",n=11);Gr=M.mat("080a0a","181e1c","303a34","4c5a4e","748470","a4b094","dce0c4",n=11);Rd=M.mat("0e0408","30100e","5c1e18","8c3626","b85c3c","e09868","ffd8a8",n=11);Br=M.mat("140a04","40240c","7c4c18","b8842c","e8c058","fff0b0",n=10)
    m=np.ones((10,8),bool);wallpanels(M,np.pad(m,((0,0),(2,2))),r,Ru,t,.6);M.l*=.78
    X0=E_+32;W=192                                                       # the hall between the two pressing walls
    for x in range(X0,X0+W,24):M.pipe(x+3,0,x+3,132,3.2,(Ru,Gr,Rd)[(x//24)%3],.40,.40,rings=26);M.pipe(x+10,0,x+10,132,2.,Ru,.30,.36,rings=40)
    # sunken hatches with light behind
    glows=[]
    for x,y,L_ in((34,34,60),(130,66,60),(162,34,60),(130,2,14),(162,2,14),(130,34,14),(34,98,14),(100,130,14)):
        X,Y=E_+x,y-0;M.plate(X-2,Y-3,28,L_+7,Gr,.44,.2,True,5);M.sunk(X+2,Y+1,20,L_-1,t.K,.3);q=np.linspace(.70,.10,max(2,L_-5)) if L_>20 else np.full(L_-5,.55)
        for j in range(L_-5):M.fill(X+4,Y+3+j,16,1,Rd if L_>20 else Gr,q[j]*(.62 if L_>20 else 1.))
        if L_>20:
            for a in range(3):M.fill(X+4,Y+12+a*16,16,2,Gr,.34)
            glows.append((X+12,Y+12))
    # beam across, then the old brick and the scrap that lies there
    M.fill(X0,128,W,10,Gr,.4);M.plate(X0,128,W,11,Gr,.52,.24);M.rivets(X0,128,W,11,12,.3);M.plate(X0,139,W,7,Ru,.34,.14);[M.pipe(X0,150,X0+W,150,3,Gr,.46,.42,rings=32)];M.pipe(X0,157,X0+W,157,2,Ru,.42,.4,rings=20)
    id_,jo,ux,uy=stones(100,W,22,r,14,.5);hv=np.random.default_rng(3).uniform(-.10,.10,id_.max()+1)[id_];z=.40+hv-(ux+uy)*.16;z=np.where(jo<1.6,.12,z);z=np.where((jo>=1.6)&(jo<2.8),z+.07,z)+noise(100,W,5,r,2)*.08;M.l[161:261,X0:X0+W]=z;M.m[161:261,X0:X0+W]=Rd
    for x in(32,56,64,88,96,120):M.pipe(X0+x,160,X0+x,222,3.4,Br,.44,.44,rings=24)
    # walls that press: heavy teeth, plates, stripes
    for s in(-1,1):
        a=0 if s<0 else X0+W;M.fill(a,0,96,h,Rd,.3)
        for y in range(-8,h,48):
            M.plate(a+(0 if s<0 else 24),y,72,48,Rd,.42,.2,True,4);M.rivets(a+(0 if s<0 else 24),y,72,48,10,.24);M.sunk(a+(12 if s<0 else 36),y+10,46,28,Rd,.28,.2)
            for q in range(4):M.pipe(a+(16 if s<0 else 40)+q*11,y+13,a+(16 if s<0 else 40)+q*11,y+35,3.4,Ru,.44,.44,rings=11)
        e=a+72 if s<0 else a
        M.plate(e,-2,24,h+4,t.S,.44,.2);
        for y in range(-4,h,16):
            for j in range(16):M.fill(e+4,y+j,16,1,Br if ((y+j)//8)%2 else t.K,.55-(j%8)*.02 if ((y+j)//8)%2 else .3)
        yy,xx=np.mgrid[:h,e+4:min(w,e+20)];st=((xx+yy)//9)%2;M.m[:,e+4:e+20]=np.where(st,Br,t.K);M.l[:,e+4:e+20]=np.where(st,.62-(xx-e)*.012,.34)
        ed=e+20 if s<0 else e
        for y in range(0,h,12):M.plate(ed,y,4,12,t.S,.62,.2)
    # scrap ledges to stand on
    M.shade(np.zeros((h,w),bool),20,.3)
    def ledge(x,y,first=False):
        X,Y=E_+x,y;M.fill(X+3,Y+14,26,18,t.K,.3);[M.pipe(X+a,Y+13,X+a,Y+34,2.4,Ru,.36,.4,rings=9) for a in(6,14,25)];M.fill(X,Y,32,15,t.D,.2)
        for i in range(8):M.fill(X+i*4,Y,3,3,St_,.86-(i%2)*.1);M.fill(X+i*4+3,Y,1,3,t.K,.3)
        M.fill(X,Y+3,32,2,Br,.62);
        for a,b,c,d,mm in((1,5,9,9,Br),(11,6,6,5,St_),(18,5,5,10,Gr),(24,5,7,6,Br),(11,12,6,3,Rd),(24,12,7,3,St_)):M.plate(X+a,Y+b,c,d,mm,.54,.24,False)
        M.disc(X+5,Y+9,2.4,t.K,.3,.2);M.disc(X+27,Y+8,2,t.K,.3,.2)
    St_=t.S
    for x,y in((160,96),(64,128),(160,160),(64,192)):ledge(x,y)
    M.grime(k=.12);p=Pic(w,h);M.paint(p,.6);O=Out(p,(E_,0),(-E_,w-E_,0,248));common(O,r);O.sprite("ember",[glow(20,"ff8030")])
    for x,y in glows:O.add("ember",8,8,x-E_-20,y-20,r.uniform(14,30),90.)
    # the brew: four pictures of its moving surface; a strip in front of who wades
    Rg=ramp("04140c","08301a","0c5024","1c7c2c","48ac34","90d848","d8f880",n=11);Yq,Xq=np.mgrid[:236,:W];fr=[];fro=[]
    base=noise(300,W,14,r,3,26);nn=np.concatenate([base,base[::-1]])
    junk=[(int(r.integers(6,W-20)),int(r.integers(12,150)),int(r.integers(6,17)),int(r.integers(4,8)),int(r.integers(3))) for _ in range(12)]
    for f in range(8):
        a=f/8*2*np.pi;wx=Xq+3*np.sin(Yq*.13+a)+2*np.sin(Yq*.05-a);wy=Yq+2.2*np.sin(Xq*.09+a)+1.3*np.sin(Xq*.21-a*2);v=np.sin(wx*.21+np.sin(wy*.31)*1.6)*np.sin(wy*.42+np.sin(wx*.11)*1.8);l=.40-.0011*Yq+v*.13+base[np.clip(wy.astype(int)+20,0,299),np.clip(wx.astype(int),0,W-1)]*.16;sp=(v>.80);l=np.where(sp,l+.30,l);top=2+np.rint(1.5*np.sin(Xq*.10+a)+1.0*np.sin(Xq*.23-a*2));d=Yq-top;l=np.where(d<1,.96,np.where(d<2,.78,np.where(d<4,l+.14,l)));c=tone(np.clip(l,.03,.98),Rg,dith=.8);im=np.zeros((236,W,4),"u1");k_=d>=0;im[k_,:3]=c[k_];im[k_,3]=255
        for i,(jx,jy,jw,jh,jc) in enumerate(junk):
            y=jy+int(round(1.4*np.sin(a+i)));q=[ramp("0c0c10","3c4044","84888c","d8dcd8",n=6),ramp("140804","50280c","a06428","ecc070",n=6),ramp("0c0a10","343048","706890","c0b8d8",n=6)][jc];im[y:y+jh,jx:jx+jw,:3]=q[2];im[y,jx:jx+jw,:3]=q[4];im[y+1:y+jh,jx,:3]=q[3];im[y+jh-1,jx:jx+jw,:3]=q[1];im[y+jh,jx-1:jx+jw+1,:3]=Rg[1]
        fr.append(im);q=np.zeros((9,W,4),"u1");kk=k_[:9]&(((Yq[:9]-top[:9])<1)|(by(9,W)<.52-(Yq[:9]-top[:9])*.035));q[kk,:3]=c[:9][kk];q[kk,3]=255;fro.append(q)
    O.sprite("brew",fr);O.sprite("brewf",fro);O.add("brew",12,8,32,-3,6.,0.);O.add("brewf",12,9,32,2,6.,0.)
    O.sprite("bub",[pix(z,dict(a="1c7c2c",b="90d848",c="e8ffa0")) for z in ("....\n.ab.\n.aa.\n....",".bb.\nbc.b\nb..b\n.bb.",".b.b\nb...\n...b\nb.b.","....\n....\n....\n....","....\n....\n....\n....","....\n....\n....\n....")])
    for i in range(9):O.add("bub",12,8,40+i*20+r.uniform(-6,6),-1+(i%3),9.,r.uniform(0,6))
    for i in range(4):O.add("steam",12,8,50+i*42,-36,8.,i*4.)
    k=kinds(lev(16))[:32,:32]==1;O.solid=k;O.save(16);show(p,O,"c16.png");return p,O
def core():
    E_=64;w,h=384,330;r=G(21);M=Metal(w,h,21);t=mats(M);Bl=M.mat("040814","0c1c38","184070","2c70a8","58a8d8","a4dcf4","f4ffff",n=13);Gn=M.mat("060a08","1a2418","36462c","5c7048","8ca06c","c4cc9c","f4f4dc",n=11);Pu=M.mat("0a0818","201c48","403c84","7070c4","b4b8f4","f4f4ff",n=10);P=M.mat("04060e","0c1422","1a263a","2e3e56","4c607c","7c94ac",n=11)
    Y,X=np.mgrid[:h,:w];cx=E_+128
    # the walls of the shaft at both sides, going away from us
    for s in(-1,1):
        def q(x):return cx+s*x
        d=(X-cx)*s;wall=(d>=112);M.m[wall]=P;M.l[wall]=(.10+.38*np.clip((d-112)/80,0,1))[wall]
        for y in range(-20,h+40,44):                                      # floors get smaller with the distance
            for x in range(112,192,16):
                z=(x-112)/80;yy=int(y+(1-z)*10);W_=15;M.plate(min(q(x),q(x+W_)),yy,W_,int(40),P,.22+.20*z,.12,True,2)
                for j in range(2):
                    for i in range(2):M.fill(min(q(x+3+i*6),q(x+3+i*6+3)),yy+8+j*13,3,8,Bl if r.random()<.75 else t.D,(.90-.25*(1-z)) if r.random()<.8 else .2)
        M.plate(min(q(108),q(116)),-2,8,h+4,t.S,.40,.2)
    def body(ys,prof,seg=6):
        "a turned body: prof gives half its width at each line"
        for i,hw in enumerate(prof):
            y=ys+i
            if not 0<=y<h:continue
            hw=int(round(hw));xs=np.arange(-hw,hw+1);u=xs/max(1,hw);f=np.floor((np.arcsin(np.clip(u,-1,1))/np.pi+.5)*seg*.9999);a=((f+.5)/seg-.5)*np.pi;l=.10+.60*np.clip(np.cos(a+.75),0,1)**1.3-.05*((i%26)==0);ed=np.r_[True,f[1:]!=f[:-1]];l=np.where(ed,l+.20,l);l=np.where(np.r_[False,ed[:-1]],l-.10,l);l[-2:]=.14;M.l[y,cx-hw:cx+hw+1]=l;M.m[y,cx-hw:cx+hw+1]=Bl
    # what carries the core, then the core itself
    pw=lambda a,b,n:np.linspace(a,b,n)
    body(0,np.r_[np.full(24,23),pw(23,14,8)],7);body(46,np.r_[pw(14,21,3),pw(21,30,44),pw(30,20,14),pw(20,13,5)],8);body(206,np.r_[pw(12,20,4),pw(20,31,46),np.full(80,31)],8)
    for y,hw in((22,24),(52,23),(84,29),(100,26),(214,23),(244,31),(276,32),(300,32)):M.add(cx-hw+1,y,2*hw-1,1,-.25);M.add(cx-hw+1,y+1,2*hw-1,1,.16)
    M.sunk(cx-6,76,14,22,t.D,.2);[M.fill(cx-4,79+j*4,10,2,(t.R,t.Y,Bl,t.G)[j%4],.8) for j in range(4)]
    for y in(4,216,232,252,266):[M.fill(cx-3,y+j*4,6,2,t.W if j%2 else Bl,.9) for j in range(3)]
    for yy in range(222,300,14):M.fill(cx-22,yy,3,6,Bl,.95);M.fill(cx+16,yy+3,3,4,Bl,.8)
    # the walkway above
    sol=np.zeros((h,w),bool)
    for a,b in((0,E_+96),(E_+160,w)):
        N=b-a;sol[48:62,a:b]=True;M.fill(a,48,N,14,Gn,.3)
        for j,v in enumerate((.95,.80,.62)):M.fill(a,48+j,N,1,Gn,v)
        for x in range(a,b,16):M.plate(x,51,16,8,Gn,.44,.2);M.fill(x+5,54,6,2,t.Y if (x//16)%3==0 else t.D,.85 if (x//16)%3==0 else .2)
        for j,v in enumerate((.90,.60,.2)):M.fill(a,59+j,N,1,t.S,v)
        for x in range(a+6,b-6,32):M.fill(x,38,1,10,t.S,.6);M.fill(x+1,38,1,10,t.S,.25)
        M.fill(a+2,37,N-4,1,t.S,.85);M.fill(a+2,38,N-4,1,t.S,.4);M.fill(a+2,43,N-4,1,t.S,.5)
    lad=[(40,64,56),(72,64,80),(168,64,80),(200,64,80)];k=kinds(lev(21))[:32]
    for x in(40,72,168,200):
        ys=np.flatnonzero(k[:,x//8]==3)*8;ladder(M,E_+x,int(ys.min())-1,16,int(ys.max()+8-ys.min())+1,Pu)
    # the two landings, seen a little from above
    for s in(-1,1):
        o=[(cx+s*x,y) for x,y in((112 if 0 else 190,176),(50,176),(56,200),(190,200))];o=[(cx+s*190,176),(cx+s*49,176),(cx+s*57,200),(cx+s*190,200)];q=poly(w,h,o);M.m[q]=Gn;l=.46+(Y-176)*.012;l=np.where(((X-cx)*s-(Y-176)*.33)%18<1,l-.16,l);l=np.where((Y-176)%8==0,l-.12,l);M.l=np.where(q,l,M.l);e=q&~np.roll(q,1,0);M.l[e]=.95;M.m[e]=t.S
        e=q&~np.roll(q,s,1);M.l[e]=.9
        a,b=(0,cx-57) if s<0 else (cx+58,w);N=b-a
        for j,v in enumerate((.99,.80,.52,.46,.42,.38,.30,.12)):M.fill(a,200+j,N,1,Gn if j>1 else t.S,v)
        for x in range(a+4,b-6,14):M.fill(x,203,8,2,t.Y,.80)
        for x in range(a,b,16):M.plate(x,208,14,6,t.S,.34,.2);M.pipe(x+7,214,x+7,220,2,t.D,.4,.4)
        M.disc(cx+s*46,189,4,Pu,.6,.4);M.pipe(cx+s*46,189,cx+s*56,189,1.6,t.S,.5,.3);sol[200:214,a:b]=True
    M.shade(sol&False,20,.3);M.grime(np.where(M.m>=0,1,0),.08);p=Pic(w,h);M.paint(p,.55);O=Out(p,(E_,0),(-E_,w-E_,0,h-20));common(O,r);O.sprite("viol",[glow(16,"60a0ff")]);O.sprite("big",[glow(46,"4090ff")])
    # far behind: the shaft goes down and down
    b=deep(768,520,r,("02030a","060a1a","0c142e","162448","26406c","4070a0","78b0e0","d8f4ff"));O.back(b,.35,.30)
    # the beam: light that rushes down
    for y0,y1 in((31,47),(113,207)):
        L_=y1-y0;fr=[]
        for f in range(8):
            Yb,Xb=np.mgrid[:L_,:21];u=abs(Xb-10)/(5.4+1.0*np.sin((Yb+f*0)*.0+f/8*2*np.pi));n=np.sin((Yb-f*8)*.196)*.5+np.sin((Yb*2-f*16)*.196+Xb*.5)*.3;v=np.clip(1.10-u,0,1)**.8*(.86+.18*n);a=np.zeros((L_,21,4),"u1");m=v>by(L_,21)*.30+.05;a[m,:3]=tone(np.clip(v,0,.98),ramp("0c2c80","1c5cd0","48a0f8","a8e4ff","ffffff","ffffff",n=9))[m];a[m,3]=255;fr.append(a)
        nm="beam%d"%y0;O.sprite(nm,fr);O.add(nm,0,8,128-10,y0,3.,0.)
    for y in(118,150,182):O.add("big",8,8,128-46,y-46,9.,110.)
    O.add("viol",8,8,128-16,24,9.,150.)
    for _ in range(26):O.add(("tipb","tipy","tip")[int(r.integers(3))],7,8,int(r.choice([-1,1]))*r.uniform(118,185)+128,r.uniform(0,300),r.uniform(20,80),r.uniform(20,90))
    for i in range(8):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(.02,.08),r.uniform(4,12),232.,1.)
    O.solid=k==1;O.save(21);show(p,O,"c21.png");return p,O
def globe(R_,r,kind):
    "a planet as the machine shows it: 0 lines only, 1 all of it, 2 half and half"
    n=2*R_+1;Y,X=np.mgrid[:n,:n]-R_;d=np.hypot(X,Y)/R_;m=d<=1;z=np.sqrt(np.clip(1-d*d,0,1));a=np.zeros((n,n,4),"u1");lon=np.arctan2(X/R_,np.maximum(z,.02));lat=np.arcsin(np.clip(Y/R_,-1,1));g=noise(n,n,7,r,3);l=np.clip(.16+.80*np.clip(-X/R_*.5-Y/R_*.5+z*.55,0,1),0,.98);c=np.where((g>.10)[...,None],tone(l,ramp("08140c","1c4824","4c9444","a4d870","ecffb0",n=9)),tone(l,ramp("040c24","0c3070","2070c0","60b8f0","d0f4ff",n=9)));wire=(abs(((lon/np.pi*8+.5)%1)-.5)<.5/np.maximum(z,.2)/R_*2.6)|(abs(((lat/np.pi*8+.5)%1)-.5)<.10)|(d>.93)
    w=np.where(wire[...,None],hx("ff5c38"),hx("481414")).astype("u1");s=m&(kind==1);a[s,:3]=c[s]
    if kind==0:a[m,:3]=w[m];
    if kind==2:q=m&(X<0);a[q,:3]=c[q];q=m&(X>=0);a[q,:3]=w[q]
    a[m,3]=255;rim=m&(d>.93)&(kind!=0)&~((kind==2)&(X>0));a[rim,:3]=hx("90dcff");return a
def ringed(r,col):
    a=np.zeros((34,40,4),"u1");Y,X=np.mgrid[:34,:40];u,v=X-19,Y-16;c,s=np.cos(.75),np.sin(.75);x,y=u*c+v*s,-u*s+v*c;e=np.hypot(x/18.5,y/6.);ring=(abs(e-1)<.09)|(abs(e-.80)<.05);d=np.hypot(u,v)/8.;l=np.clip(.2+.75*(-u/8*.5-v/8*.5+np.sqrt(np.clip(1-d*d,0,1))*.5),0,.98);b=tone(l+np.sin((v+u*.4)*1.1)*.06,ramp("180c20","5c3050","b47078","f0c090","fff4d0",n=9));q=ring&~((y<0)&(d<1));a[ring,:3]=hx(col);a[ring,3]=255;k=d<1;a[k,:3]=b[k];a[k,3]=255;f=ring&(y>0);a[f,:3]=hx(col);return a
def control():
    L=lev(22);w,h=512,256;r=G(22);M=Metal(w,h,22);t=mats(M);P=M.mat("06080c","141a22","2a323e","48545e","74828a","aab4b4","ecf0e8",n=12);Gn=M.mat("04100c","0c2c20","184c38","2c7454","58a880","a8dcb4","f0fff0",n=11);Rd=M.mat("100406","3c0c0c","7c2014","c04820","f08848","ffd498",n=10);Sc=M.mat("02040a","060c18","0c1828","182c44",n=9);Pu=M.mat("0c0818","28184c","543888","9070c8","d0b4f8","fff0ff",n=10)
    M.fill(0,0,w,h,P,.2)
    for x in range(0,w,32):M.plate(x,-6,32,38,P,.30,.14,True,3);M.fill(x+8,24,16,3,t.W,.9)
    # the great display
    M.plate(38,28,420,96,P,.5,.22,True,8);M.sunk(44,33,408,86,t.K,.3);M.fill(47,36,402,80,Sc,.28)
    Y,X=np.mgrid[36:116,47:449];q=np.full(X.shape,.24)+(1-abs(X-248)/220)*.10+(Y-36)*.0016;q=np.where((X%16==0)|(Y%16==4),q+.18,q);q=np.where(Y%2==0,q-.05,q);M.l[36:116,47:449]=q
    for x in(96,192,384):M.plate(x,30,15,92,P,.52,.24);M.fill(x+3,34,2,84,Pu,.75);M.fill(x+10,34,2,84,Pu,.6);[M.fill(x+6,yy,2,3,t.G if (yy//6)%3 else t.Y,.85) for yy in range(38,114,6)]
    for x in range(48,448,8):
        if r.random()<.8:M.fill(x,109,int(r.integers(2,7)),2,(Pu,Gn,Rd,t.W)[int(r.integers(4))],.62);M.fill(x,112,int(r.integers(2,7)),1,(Pu,t.B,t.W)[int(r.integers(3))],.55)
    # padded walls at both ends
    for X0 in(0,480):
        for y in range(32,160 if X0==0 else 128,16):M.plate(X0,y,32,16,t.W,.50,.22,True,4);M.sunk(X0+4,y+4,24,8,t.W,.40,.14)
    for x in(32,448):M.pipe(x+4,30,x+4,128,4,t.S,.5,.44,rings=10);M.pipe(x+12,30,x+12,128,3,t.S,.42,.44,rings=14)
    # rail and the row of small screens under it
    M.plate(30,122,454,10,t.S,.56,.26);M.rivets(30,122,454,10,16,.2);M.fill(32,132,450,3,t.K,.3);M.plate(32,135,450,26,Rd,.32,.16)
    for x in range(34,480,6):M.fill(x,137,1,22,Rd,.16);M.fill(x+1,137,1,22,Rd,.46)
    scr=[]
    for b in range(1,16):
        k=int(L["m"][4,b]);X0=b*32
        if k==0x11:M.plate(X0+6,137,21,21,P,.56,.24,True,4);M.fill(X0+9,140,15,15,t.B,.30);scr.append((X0+9,140));[M.fill(X0+10,142+j*3,int(r.integers(4,13)),1,(t.B,t.G,t.W)[int(r.integers(3))],.85) for j in range(4)];M.fill(X0+9,140,15,1,t.B,.6)
        elif k in(0x12,):
            M.sunk(X0+2,137,22,20,t.K,.3)
            for i in range(5):hh=int(r.integers(3,12));M.fill(X0+4+i*4,150-hh,2,hh,(Gn,t.B,t.Y)[i%3],.85)
            M.fill(X0+3,152,20,2,Gn,.75)
        else:
            for i in range(4):M.plate(X0+3+i*7,139,6,18,Rd,.52,.24)
    # desks: a long band with keys, lamps
    M.plate(30,161,436,9,P,.52,.24);
    for x in range(34,462,9):M.fill(x,164,int(r.integers(3,7)),2,(t.W,Rd,t.Y,t.B)[int(r.random()**1.6*4)],.8)
    M.fill(30,170,436,2,Rd,.75);M.plate(30,172,436,14,Gn,.34,.18)
    for x in range(38,460,16):M.fill(x,178,2,2,(Pu,Gn,t.R,Gn)[(x//16)%4],.95);M.fill(x+5,178,2,2,Gn,.6)
    M.fill(30,186,436,2,t.S,.7);M.fill(30,188,436,36,Gn,.16)
    for x in range(30,464,4):M.fill(x,190,2,33,Gn,.25)
    for i in range(4):                                                     # the stations
        X0=32+i*96;q=poly(w,h,[(X0+4,190),(X0+92,190),(X0+78,204),(X0+66,206),(X0+57,212),(X0+57,223),(X0+39,223),(X0+39,212),(X0+30,206),(X0+18,204)]);Yq,Xq=np.mgrid[:h,:w];l=.56-(Yq-190)*.013-(Xq-X0-48)*.0015;l=np.where(q&~np.roll(q,1,0),.92,l);l=np.where(q&~np.roll(q,-1,0),.16,l);M.l=np.where(q,l,M.l);M.m[q]=Gn;M.sunk(X0+22,193,52,8,t.K,.3)
        for j in range(12):M.fill(X0+24+j*4,195+(j%2)*2,3,2,(Pu,t.W,Pu,t.B,t.R)[int(r.integers(5))],.8)
        M.pipe(X0+48,212,X0+48,222,6,Gn,.44,.4,rings=5)
    # door on the left, tower on the right
    M.plate(0,160,32,64,P,.46,.2,True,4);M.sunk(3,164,26,60,t.K,.34);[M.fill(4,166+j,24,1,Sc,.2+j*.008) for j in range(57)];M.fill(6,162,8,2,Pu,.9);M.fill(0,221,32,3,Rd,.8)
    M.pipe(468,134,468,224,5,t.S,.5,.44,rings=12);M.pipe(477,134,477,224,4,t.S,.44,.44,rings=16);M.plate(483,135,29,89,P,.40,.2,True,3);M.plate(486,138,23,20,P,.56,.22,True,4);M.fill(489,141,17,13,t.B,.34);scr.append((489,141));M.vent(486,162,23,26,t.D,.36);M.disc(498,205,10,P,.54,.36);M.disc(498,205,6,t.D,.3,.3);M.disc(498,205,3,P,.7,.3)
    # the floor
    for j in range(32):M.fill(0,224+j,w,1,t.S if j<8 else P,(.80,.95,.88,.74,.62,.50,.36,.12)[j] if j<8 else .44-.006*j)
    for x in range(-4,w,64):M.plate(x,233,63,20,P,.42,.18,True,3);M.vent(x+8,238,47,10,t.D,.26)
    M.fill(0,254,w,2,t.K,.3);M.n60*=.3;M.n9*=.6;M.grime(k=.05);p=Pic(w,h);M.paint(p,.5);O=Out(p,(0,0),(0,w,0,h));common(O,r)
    def spr(n_,a,x,y):O.sprite(n_,[a]);O.add(n_,0,8,x,y)
    R_=14
    for i,(x,y,k) in enumerate(((66,32+3,0),(130,35,0),(130,67+2,2),(226,35,2),(290,35,1),(418,35,1),(418,69,1))):spr("g%d"%i,globe(R_,r,k),x,y)
    for i,(x,y,c) in enumerate(((60,68,"ff7048"),(252,68,"70c8ff"),(316,68,"ff7048"))):spr("r%d"%i,ringed(r,c),x,y)
    for t_ in range(24):x,y=288+t_//2*0+int(t_*.9),84-int(t_*.8);p.c[y,x]=hx("ff7048") if t_%4<3 else p.c[y,x]
    O.sprite("line",[np.dstack([np.full((1,92 if 0 else 78,3),hx("3c8cc8"),"u1"),np.full((1,78),255,"u1")])]);
    dn=[np.dstack([np.full((3,3,3),hx(c),"u1"),np.full((3,3),255,"u1")]) for c in("ff5030","ffe080")];O.sprite("dots",dn)
    for _ in range(26):
        x=int(r.integers(50,440));
        if any(a<=x<=a+16 for a in(94,190,382)):continue
        O.add(("tipb","tip","tipy","tipg")[int(r.integers(4))],7,8,x,int(r.integers(38,106)),r.uniform(20,90),r.uniform(30,120))
    sc=[]                                                                 # pictures that change on the small screens
    for f in range(6):
        a=np.zeros((13,13,4),"u1");a[...,:3]=hx("0c2c58");a[...,3]=255;a[::2,:,:3]=hx("0a244a")
        if f%3==0:
            for j in range(4):a[2+j*3,1:1+int(r.integers(4,12)),:3]=hx(("70e0ff","a0ffb0","ffffff")[j%3])
        elif f%3==1:
            for i in range(12):y=int(6+4*np.sin(i*.8+f));a[y,i,:3]=hx("80ffb0")
        else:
            for i in range(0,12,3):hh=int(r.integers(2,10));a[12-hh:12,i:i+2,:3]=hx("60c0ff")
        sc.append(a)
    O.sprite("scr",sc)
    for i,(x,y) in enumerate(scr):O.add("scr",0,8,x+1,y+1,r.uniform(26,60),r.uniform(0,6));O.add("cold",8,8,x+7-24,y+7-24,r.uniform(10,20),46.)
    for i in range(4):O.add("cold",8,8,32+i*96+48-24,176,r.uniform(20,40),50.)
    for x in(70,240,420):O.add("cold",8,8,x-24,50,r.uniform(20,40),40.)
    for i in range(6):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(.02,.08),r.uniform(4,12),232.,1.)
    O.back(np.zeros((8,8,3),"u1"),0,0);O.solid=kinds(L)[:32]==1;O.save(22);show(p,O,"c22.png");return p,O
if __name__=="__main__":
    for a in sys.argv[1:]:{"16":press,"21":core,"22":control}[a]()
