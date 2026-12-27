"""The bar: level 5."""
from works import *
from people import form
def guests(r,c,rim,n=6):
    "people as dark shapes with a line of light: four pictures each, they nod, turn and drink"
    o=[]
    for i in range(n):
        kind=i%6;f=[];H=int(r.integers(26,34));sh=r.uniform(6,8.5)
        for t in range(6):
            a=np.zeros((40,34),bool);Y,X=np.mgrid[:40,:34];b=(0,0,1,1,1,0)[t];cx=17;hy=40-H+b
            a|=(np.hypot((X-cx)/4.2,(Y-hy-3)/(4.6 if kind!=1 else 6.5))<1)
            if kind==2:a|=(abs(X-cx)>2)&(abs(X-cx)<8)&(abs(Y-hy+1+abs(X-cx)*.7-3)<1.6)
            if kind==3:a|=(np.hypot((X-cx-4.5)/2.4,(Y-hy)/2.4)<1)|(np.hypot((X-cx+4.5)/2.4,(Y-hy)/2.4)<1)
            if kind==4:a|=(abs(X-cx)<6.5-(Y-hy)*.0)&(Y>hy)&(Y<hy+2)|(np.hypot((X-cx)/4.8,(Y-hy)/3.6)<1)
            if kind==5:a|=(Y>hy-8)&(Y<hy+3)&(abs(X-cx)<(Y-hy+9)*.42)
            a|=(Y>hy+7)&(abs(X-cx)<sh*np.sqrt(np.clip((Y-hy-6)/6.,0,1)))|(abs(X-cx)<1.8)&(Y>hy+4)&(Y<hy+10)
            if i%2==0:                                     # an arm with a glass
                up=(0,0,1,2,2,1)[t];ay=hy+17-up*3;a|=(abs(Y-(ay+3-(X-cx-5)*.4))<1.5)&(X>cx+4)&(X<cx+11);a|=(X>=cx+10)&(X<cx+13)&(Y>ay-4)&(Y<ay+2)
            q=np.zeros((40,34,4),"u1");q[a,:3]=hx(c);q[a,3]=255;e=a&(~np.roll(a,1,0)|~np.roll(a,1,1));q[e,:3]=hx(rim);o_=q;f.append(o_)
        o.append(f)
    return o
def hall(w,h,r):
    "the rooms further back: arch behind arch, warm and blue light, smoke; repeats sideways"
    M=Metal(w,h,8);A=M.mat("0a0610","1a0e1e","341a2c","5a2c34","8c4a3c","c47c4c","f0b868",n=11);B=M.mat("060818","0c1438","183068","2c589c","5090c8","a0d0f0",n=9)
    Y,X=np.mgrid[:h,:w];M.fill(0,0,w,h,A,.2);sm=noise(h,w,3,r)*.02+noise(h,w,20,r,2)*.04;sm=np.where(X>w-40,sm*(w-X)/40,sm);M.l=.36-abs(Y-150)/h*.30+sm
    for i in range(w//128):
        x=i*128+64;bl=i%3==1;cx=x;rr=44;top=70+(i%2)*8;ins=(abs(X-cx)<rr)&(Y>top+rr-np.sqrt(np.clip(rr*rr-(X-cx)**2,0,None)));e=ins&~ero(ins,iterations=4);M.m[ins]=B if bl else A;q=np.hypot(X-cx,(Y-150)*.8);M.l[ins]=(.26+.46*np.exp(-(q/38)**2)+sm)[ins];M.l[e]-=.08;rim=dil(ins,iterations=3)&~ins;M.l[rim]+=.12
        in2=(abs(X-cx)<20)&(Y>top+38-np.sqrt(np.clip(400-(X-cx)**2,0,None)));M.l[in2]+=.16;r2=dil(in2,iterations=1)&~in2;M.l[r2]-=.10
        M.pipe(i*128,0,i*128,h,9,A,.22,.20);M.fill(i*128-12,96,24,6,A,.34);M.fill(max(0,i*128-12),102,24,2,A,.12)
        if i==0:M.pipe(w-1,0,w-1,h,9,A,.22,.2)
    for x in range(0,w,16):M.add(x,212,15,3,.06)
    p=Pic(w,h);M.paint(p,.7);return p.c
def tavern(l=5):
    L=lev(l);m=L["m"];w,h=L["w"]*32,292;r=G(55);k=kinds(L);M=Metal(w,h,5);t=mats(M)
    A=M.mat("100810","28141e","48242a","704034","a06844","d09c64","f4d09c",n=11);Br=M.mat("100810","30141c","5c2824","8c4a34","c07c50",n=8);Wd=M.mat("0c0508","2c100c","582414","8c4420","c47c3c","f0c078",n=9);Fl=M.mat("0c0810","241824","443038","6c4c48","9c7460","d0a880","f8dcac",n=11);Gd=M.mat("1c0c04","5c3008","a8661c","e4ac40","fce890","fffff0",n=9);N1=M.mat("30040c","a01828","f85038","ffb060","fff4c8",n=8);N2=M.mat("04103c","1050b0","30a8f0","a0f0ff","ffffff",n=8);Cu=M.mat("14080c","4c1c20","8c3830","cc6844","f8ac78",n=8)
    B=lambda *b:np.isin(m[:8],b)
    adobe(M,0,w,0,226,A,Br,r,0);Y,X=np.mgrid[:h,:w];M.l[:226]=M.l[:226]*.62-.02
    # vaults: round openings to the rooms behind
    keep=np.zeros(w,bool)
    for y,x in np.argwhere(~B(0,0x12,0x13,0x1a,0x25,0x28,0x29,0x2a,0x2e,0x2f,0x30,0x31,0x35,0x27,0x21,0x1b,0x1d,0x15,0x38,0x34,0x37,0x40,0x41,0x43,0x22,0x19,0x47,0x48,0x3e,0x3f,0x39,0x14,0x1f,0x1e,0x0b,0x01,0x02,0x04,0x05,0x06,0x07,0x08,0x09,0x0a,0x4a,0x4b,0x4c,0x4d,0x03,0x24,0x23)):keep[max(0,x*32-4):x*32+36]=True
    arcs=[];x=72
    while x<w-60:
        if not keep[x-46:x+46].any():arcs.append(x);x+=128 if len(arcs)%3 else 150
        else:x+=8
    for i,cx in enumerate(arcs):
        rr=40;top=84;ins=(abs(X-cx+.5)<rr)&(Y>=top+rr-np.sqrt(np.clip(rr*rr-(X-cx+.5)**2,0,None)))&(Y<196);j=dil(ins,iterations=6)&~ins&(Y<200);ii,e,dx,dy=stones(120,96,13,r,10,.6);z=np.full((h,w),.4);a0=max(0,cx-48);z[top-8:top+112,a0:a0+96]=np.where(e<1.,.14,.52+r.uniform(-.1,.1,ii.max()+1)[ii]-dy*.2-dx*.12);M.l[j]=z[j];M.m[j]=Br;M.m[ins]=-1;ed=ins&(X<cx-rr+4+0)&(X>=cx-rr);M.m[ed]=A;M.l[ed]=.16
        M.plate(cx-rr-8,194,2*rr+16,7,Br,.62,.2)
    # ribs under the ceiling
    M.fill(0,0,w,50,Wd,.18);[M.plate(x,40,30,12,Wd,.44,.2) for x in range(0,w,30)];M.fill(0,52,w,2,t.K,.2)
    for j in range(20):M.add(0,54+j,w,1,-.16*(1-j/20))
    glows=[];lamps=[]
    # hanging lamps
    for y,x in np.argwhere(B(0x1f,0x24)):
        X0,Y0=x*32+15,y*32;low=y>2;M.pipe(X0,50,X0,Y0+4,1.6,t.D,.6,.4,rings=5)
        for j in range(17):
            hw=3+int(np.sqrt(j)*3.1);M.fill(X0-hw,Y0+4+j,2*hw+1,1,Cu,.40)
            for q in range(-hw,hw+1):M.l[Y0+4+j,X0+q]=.62-.30*q/hw-.10*(abs(q)==hw)-(j>14)*.15
        M.fill(X0-11,Y0+21,23,2,Cu,.86);M.fill(X0-8,Y0+23,6,4,N1,.93);M.fill(X0+3,Y0+23,6,4,N1,.93);lamps.append((X0,Y0+26,0))
    # neon pillars
    for x,y,n in runs(B(0x16,0x20,0x49),True):
        X0,Y0,H0=x*32+10,max(50,y*32),n*32;e=min(224,y*32+H0);M.pipe(X0+10,Y0,X0+10,e,9,t.D,.40,.36)
        for q,v in((3,.45),(4,.7),(5,.95),(6,.99),(7,.99),(8,.95),(9,.7),(10,.45)):M.fill(X0+2+q-2,Y0+4,1,e-Y0-8,N1,v)
        for yy in(Y0,e-9):M.plate(X0-2,yy,25,9,Gd,.55,.2)
        for yy in range(Y0+36,e-20,40):M.plate(X0,yy,21,5,t.D,.5,.2)
        [glows.append((X0+6,yy,34,"ff6038",6,40)) for yy in range(Y0+20,e-6,46)]
    for x,y,n in runs(B(0x26,0x36,0x42,0x4e,0x1c),True):
        X0,Y0,H0=x*32+14,max(50,y*32+(8 if m[y,x] in(0x36,0x4e,0x1c) else 0)),0;e=(y+n)*32;q_=np.flatnonzero(k[(y+n)*4:28,x*4+1]==2);e=min(224,e+q_[0]*8) if len(q_) else 224;M.pipe(X0+7,Y0,X0+7,e,8,A,.44,.44,rings=0);M.fill(X0+5,Y0+6,3,e-Y0-10,N2,.72);M.fill(X0+6,Y0+6,1,e-Y0-10,N2,.98);M.plate(X0-3,Y0-1,21,7,Br,.6,.2);M.plate(X0-3,e-7,21,7,Br,.5,.2);[glows.append((X0+6,yy,22,"40a0ff",4,30)) for yy in range(Y0+20,e-6,40)]
    # wall lamps
    for y,x in np.argwhere(B(0x18,0x17)):X0,Y0=x*32+(4 if m[y,x]==0x18 else 20),y*32+14;M.plate(X0-4,Y0+4,9,12,Gd,.45,.2,True,2);M.disc(X0,Y0,5,N1,.93,.10);glows.append((X0,Y0,40,"ffa040",4,4));lamps.append((X0,Y0,1))
    M.shade(np.zeros((h,w),bool));M.grime(k=.03)
    # stage and platforms
    k2=[(x,y,n) for (x,y,n) in runs(k[:28]==2) if y*8<224];seats=[]
    for x,y,n in sorted(k2,key=lambda q:q[1]):
        X0,Y0,W0=x*8,y*8,n*8
        if n<3:                                            # steps
            M.fill(X0,Y0,W0,224-Y0,Br,.30);M.fill(X0,Y0,W0,2,Br,.86);M.fill(X0,Y0+2,W0,3,Br,.55);continue
        bar=(Y0==160 and W0>200);bot=192 if Y0==160 else 224
        if Y0==160 and not bar:bot=224
        M.fill(X0+2,Y0+9,W0-4,bot-Y0-9,Wd,.26)
        for q in range(X0+2,X0+W0-8,16):M.plate(q,Y0+10,16,bot-Y0-10,Wd,.34,.12);M.add(q+7,Y0+14,2,bot-Y0-18,-.12)
        for j in range(12):M.add(X0+2,Y0+9+j,W0-4,1,-.20*(1-j/12))
        mt=Gd if bar else Wd;M.fill(X0,Y0,W0,9,mt,.5)
        for j,v in enumerate((.88,.99,.80,.62,.56,.46,.36,.26,.10)):M.fill(X0,Y0+j,W0,1,mt,v*(1. if bar else .92))
        for q in range(X0+14,X0+W0-4,30):M.add(q,Y0+2,1,6,-.25);M.add(q+1,Y0+2,1,6,.12)
        if bar:
            for q in range(X0+10,X0+W0-10,14):M.fill(q,Y0+13,6,2,N1,.8)
            glows.append((X0+W0//2,Y0+16,16,"ff7040",W0-20,4))
    def seat(X0,right):
        "an upholstered bench end"
        c=X0+16;s=1 if right else -1
        for j,rr in((0,9),(11,9)):M.disc(c+s*1,200+j+2,rr,t.R,.54,.42);M.fill(c-5+s,199+j,4,2,t.R,.93)
        M.plate(c-14 if s>0 else c-12,215,27,8,t.R,.56,.2,True,3);M.plate(c-9,222,18,3,t.D,.4,.2)
    def table(X0,Y0):
        c=X0+16;M.pipe(c,Y0+16,c,Y0+30,3,t.D,.55,.42);M.plate(c-9,Y0+28,19,4,t.D,.5,.2);M.fill(c-15,Y0+12,31,2,N1,.98);M.fill(c-13,Y0+14,27,3,Wd,.6);M.fill(c-10,Y0+17,21,1,Wd,.25)
        for q,g_,z in((-9,t.G,6),(-2,t.B,8),(6,Gd,5)):M.fill(c+q,Y0+12-z,3,z,g_,.72);M.fill(c+q,Y0+12-z,1,z,g_,.95);M.fill(c+q,Y0+12-z,3,1,g_,.98)
        glows.append((c,Y0+10,20,"ff9060",20,2))
    for y,x in np.argwhere(B(0x04,0x06,0x4c)):table(x*32,y*32)
    for y,x in np.argwhere(B(0x05,0x07,0x09,0x4b,0x4d)):
        if y==6:seat(x*32,m[y,x] in(7,0x4d))
        else:
            c=x*32+16;[M.disc(c,y*32+10+j,8,t.R,.54,.42) for j in(0,10)];M.plate(c-13,y*32+23,26,8,t.R,.56,.2,True,3)
    for y,x in np.argwhere(B(0x0a)):seat(x*32-6,False);seat(x*32+6,True)
    for y,x in np.argwhere(B(0x01,0x4a)):
        c=x*32+16;Y0=y*32
        if y==5:M.pipe(c,Y0+16,c,Y0+31,2.4,t.S,.55,.4);M.plate(c-9,Y0+10,19,6,t.R,.62,.22,True,2);M.fill(c-7,Y0+11,12,1,t.R,.95);M.plate(c-7,Y0+29,15,3,t.D,.5,.2)
    # the stage of the band
    M.fill(384,176,96,10,Wd,.5);[M.fill(384,176+j,96,1,Wd,v) for j,v in enumerate((.90,.99,.78,.60,.54,.46,.38,.30,.20,.10))];[M.add(384,187+j,96,1,-.14*(1-j/9)) for j in range(9)]
    for q in range(390,476,14):M.fill(q,181,6,2,N2,.85)
    for q in(388,430,466):M.plate(q,150,12,26,t.D,.4,.2,True,2);M.disc(q+6,158,4,t.D,.24,.2);M.disc(q+6,168,4.5,t.D,.24,.2)
    M.fill(376,54,4,132,t.R,.4);[M.pipe(q,54,q,186-(q-374)*2,2.5,t.R,.42,.4) for q in(374,378)];[M.pipe(q,54,q,186-(488-q)*2,2.5,t.R,.42,.4) for q in(486,490)]
    # the door
    X0,Y0=0,160;M.plate(X0,Y0,64,64,Br,.5,.2,True,6);M.sunk(X0+5,Y0+6,54,58,t.D,.14)
    for a in(0,1):
        M.plate(X0+7+a*26,Y0+8,24,56,t.S,.40,.2,True,2)
        for j in range(5):M.sunk(X0+10+a*26,Y0+12+j*10,18,7,t.D,.3);M.fill(X0+11+a*26,Y0+17+j*10,16,1,t.S,.7)
    M.fill(X0+24,Y0+2,16,3,N1,.95);glows.append((32,Y0+2,14,"ff5030",14,2))
    # the floor
    yy,xx=np.mgrid[224:h,:w];pz=(yy-224);v=(xx-w/2)*(1+pz*.0);row=np.digitize(pz,(3,10,21,38,60));off=(row%2)*22;jt=(((xx+off)%44)<1)|np.isin(pz,(3,10,21,38));z=.50+noise(h-224,w,3,r,1,12)*.05+noise(h-224,w,22,r,2,60)*.10-pz*.0035;z=np.where(jt,z-.24,z);z=np.where(np.isin(pz,(4,11,22,39)),z+.09,z);z=np.where(pz<2,.88,z);M.l[224:h]=z;M.m[224:h]=Fl
    p=Pic(w,h);M.n60*=.4;M.paint(p,.5)
    # the shining machine behind the bar, the band
    ship(p,L,(832,72,960,160),{0x2b,0x2c,0x2d,0x3a,0x3b,0x3c,0x3d,0x23},ramp("200c10","60281c","a85c28","e4a844","fce890","ffffff",n=12),ramp("1c0808","54180c","9c3c18","dc7c30","fcc860","fffff0",n=12),(0,88),3,.10,5,True)
    im=L["im"]
    b=im[128:176,384:480].astype(float);v=b.max(2)*(b[...,0]>=b[...,2]*.9);xx=np.arange(96)[None];yb=np.arange(48)[:,None];s=np.zeros((48,96),bool)
    for a,e in((6,24),(31,49),(55,74)):
        q=(v>0)&(xx>=a)&(xx<e)&(yb>4);bx=(b.min(2)>200)&(((xx>=22)&(xx<35))|(xx>=69))&(yb>22)&(yb<33);q&=~bx;q=ero(dil(np.pad(q,8),iterations=4),iterations=4)[8:-8,8:-8]|q
        for y in range(48):
            z=np.flatnonzero(q[y])
            if len(z) and y<30:q[y,z[0]:z[-1]+1]=True
        lab,n=label(q);sz=np.bincount(lab.ravel());sz[0]=0;s|=lab==sz.argmax()
    f=form(s,5.);lab,n=label(s);hd=np.zeros_like(s)
    for i,o_ in enumerate(find_objects(lab),1):hd[o_]|=(lab[o_]==i)&(np.arange(o_[0].start,o_[0].stop)[:,None]<o_[0].start+9)
    vv=v/255;l=.34+f*.8+vv*.22;skn=ramp("30180c","7c4c34","c88c68","f0c4a0","fff0dc",n=9);suit=ramp("08080c","1c1c28","38384c","606078","9898a8",n=9);brs=ramp("5c3008","c88020","fcd860","ffffe0",n=6);c=np.where(hd[...,None],tone(np.clip(l+.12,.02,.98),skn),tone(np.clip(.22+f*.9,.02,.98),suit));ins=s&(b.min(2)>150)&~hd;ed_=s&(vv>.75)&~hd&~ins;l=np.where(ed_,l+.10,l);c=np.where((s&~hd)[...,None],tone(np.clip(.20+f*.9+ed_*.42,.02,.98),suit),c);c=np.where(ins[...,None],tone(np.clip(.35+f+vv*.4,.02,.98),brs),c);p.c[128:176,384:480][s]=c[s]
    for i,o_ in enumerate(find_objects(lab),1):
        yy,xx_=np.nonzero(hd[o_]);cx_=int(xx_.mean())+o_[1].start+384;cy=o_[0].start+128+4
        for q in(-2,1):p.c[cy:cy+2,cx_+q]=(16,10,20)
        p.c[cy+3,cx_-1:cx_+1]=(140,80,60)
    for q in glows:shine(p,q[0],q[1],q[2],q[3],q[4],q[5],.55)
    for x_,y_,kd in lamps:
        if kd==0:shine(p,x_,232,34,"ffb060",30,2,.42)
    # reflections on the floor
    q=p.c[190:224,:][::-1].astype(float);fl=p.c[226:260].astype(float);a=(np.linspace(.26,.02,34))[:,None,None];ok=p.a[190:224][::-1];p.c[226:260]=np.where(ok[...,None],np.minimum(255,fl*(1-a)+q*a*1.6),fl).astype("u1")
    O=Out(p,(0,0),(0,w,46,262));O.solid=(k==1)|(k==2);O.back(hall(768,300,r),.45,.6);common(O,r)
    for i,f_ in enumerate(guests(r,"140a14","a05c3c")):O.sprite("p%d"%i,f_)
    for i,f_ in enumerate(guests(G(9),"0c0810","5c7cb8")):O.sprite("q%d"%i,f_)
    O.sprite("n0",[np.dstack([np.full((3,4,3),hx("ff6048"),"u1"),np.full((3,4),255,"u1")])]);O.sprite("n1",[np.dstack([np.full((3,4,3),hx("60c0ff"),"u1"),np.full((3,4),255,"u1")])]);O.sprite("n2",[np.dstack([np.full((3,4,3),hx("ffe060"),"u1"),np.full((3,4),255,"u1")])]);O.sprite("redbig",[glow(44,"ff5838")]);O.sprite("blubig",[glow(40,"3090ff")])
    # guests in the vaults: in front of the depth, behind the wall's edge
    for i,cx in enumerate(arcs):
        for j in range(int(r.integers(2,4))):O.add(("p%d" if (i%3)!=1 else "q%d")%int(r.integers(6)),0,8,cx-34+j*21+r.uniform(-3,3),155+r.uniform(0,3),r.uniform(16,34),r.uniform(0,6))
        O.add("smoke",0,8,cx-10+r.uniform(-14,14),130,r.uniform(12,18),i*2.3)
    for x in range(790,1070,46):
        if not 826<x+17<966:O.add("p%d"%int(r.integers(6)),0,8,x,122,r.uniform(16,34),r.uniform(0,6))
    for x_,y_,kd in lamps:
        if kd==0:O.add("cone",8,8,x_-46,y_,30.+r.uniform(0,30),70.)
        else:O.add("warm",8,8,x_-26,y_-26,r.uniform(3,6),60.)
    for x_,c in((222,"redbig"),(648,"redbig"),(744,"redbig")):O.add(c,8,8,x_-44,110,24.,60.)
    for i in range(18):O.add("n%d"%int(r.integers(3)),7,8,r.uniform(858,928),r.uniform(84,150),r.uniform(12,40),r.uniform(12,50))
    for i in range(6):O.add("n%d"%(i%3),7,8,470+(i%3)*7,144+(i//3)*7,22.,26.)
    for i,c in enumerate(("redbig","blubig","redbig")):O.add(c,8,8,376+i*30,104,7.+i*3,70.)
    for i in range(10):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(-.10,-.03),r.uniform(4,12),232.,1.)
    O.save(5);return p,O
if __name__=="__main__":
    from people import form
    p,O=tavern();show(p,O,"c05.png",46,262,2,2)
