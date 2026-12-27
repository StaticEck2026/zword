"""Level 5: the clock tower."""
from base import *
from draw import *
from c1 import rects
BRK=[112,115,123,124];BRX=[63,111];MET=[51];BELT=[49,126];PIPE=[74,105,106,107,108,109,110];NIGHT=[76,113,114]
GAP=[122,117,120,121];WALL=[0,64,65,66,67,68,69,70,116,118,119];COG=list(range(2,23));HUB=[52,53,54,55,56,57,58,59,60,61,62];FACE=list(range(77,101))
BLUEB=("000055","0055AA","00AAFF","55FFFF","AAFFFF");WALLB=("000000","000055","005555","005555","55AAAA");BRASS=("550000","AA5500","AAAA55","FFFF55","FFFFFF");DBR=("000000","550000","555500","AA5500","AAAA55")
def bluebrick(S,r):return brick(S,r,BLUEB,16,8,30.,.42,moss=0.)
def wallbrick(S,r):return brick(S,r,WALLB,15,8,300.,.05,moss=.25,base=.50)
def plate(v):
    c=Cv(16,16);r=G(700+v);Y,X=np.mgrid[:16,:16];l=.50-(X+Y-15)*.016+noise((16,16),r,(.8,3))*.08;s=((X-Y)%8)<2;l=np.where(s,l+.22,l);o=np.stack([H(q) for q in("000000","555555","AAAAAA","FFFFFF")])[np.digitize(l+(BAY[Y%4,X%4]-.5)*.1,(.2,.48,.86))];c.a[...,:3]=o;c.a[...,3]=255;e=(X==15)|(Y==15);c.flat(e,"000055");c.flat(((X==0)|(Y==0))&~e,"FFFFFF" if v%3 else "AAAAAA")
    for x,y in((4,4),(11.5,4),(4,11.5),(11.5,11.5)):c.puff(c.disc(x,y,2.1),GOLD,2.1,out="000000")
    if r.random()<.3:c.flat(c.ell(6,9,9+r.uniform(0,4),11),"AA5500")
    return c.a
from c3 import tiles
MATS=dict(brick=bluebrick,wall=wallbrick,metal=tiles([plate(v) for v in range(6)],1),belt=lambda S,r:np.zeros(S.shape+(4,),"u1"))
st=Style(4,0,sky=GAP+COG,water=NIGHT,wall={"wall":WALL+[1,47,48,125]+HUB+FACE+PIPE+BRX},solid={"brick":BRK,"metal":MET,"belt":BELT},live={47:"screw"},mats=MATS,crisp=("metal","belt"),fringe={"rubble":[115,112,124]},seed=75,name="tower",holes=((22,44),(20,38),(17,30),1));st.amount=.10;st.number=0
STYLES=[st];style=lambda A:st
def wheel(r,n,tooth,cols,f,F,spokes=5,hub=.24):
    R=int(r+tooth+2);c=Cv(2*R,2*R);a=2*np.pi/n*f/F;m=gear(c,R,R,r,n,tooth,a);i=c.disc(R,R,r*.74)&~c.disc(R,R,r*.34)
    c.puff(m,cols,r*.22,out=cols[0],grain=.06)
    if spokes:
        for k in range(spokes):
            t=a+2*np.pi*k/spokes;h=c.disc(R+np.cos(t)*r*.60,R+np.sin(t)*r*.60,r*.17);c.a[h]=0;e=binary_dilation(h)&~h&m;c.flat(e,cols[0]);c.flat(np.roll(np.roll(e,1,0),1,1)&e,cols[3])
    c.puff(c.disc(R,R,r*hub),cols,r*hub,out=cols[0],tone=.12);c.puff(c.disc(R,R,r*.09),STEELR,3,out="000000")
    q=(c.disc(R,R,r*.88)&~c.disc(R,R,r*.84))&(c.a[...,3]>0);c.flat(q,cols[1]);return c.a
F_=6
add("cog",*[wheel(33,10,8,BRASS,f,F_) for f in range(F_)]);add("cogback",*[wheel(33,10,8,BRASS,F_-1-f,F_) for f in range(F_)])
FARB=("000000","000055","550000","555500","AA5500");FARS=("000000","000055","005555","5555AA","AAAAFF");MIDB=("000000","550000","AA5500","AAAA55","FFFF55")
for n,(r_,t_,k_,c_) in dict(farcog0=(46,16,6,FARS),farcog1=(30,12,5,FARB),farcog2=(20,10,4,FARS),midcog0=(38,14,6,MIDB),midcog1=(22,10,5,MIDB)).items():
    add(n,*[wheel(r_,t_,k_,c_,f,4) for f in range(4)]);add(n+"b",*[wheel(r_,t_,k_,c_,3-f,4) for f in range(4)])
def pendulum(f):
    c=Cv(70,96);a=np.sin(f/12*2*np.pi)*.36;x,y=35+np.sin(a)*80,np.cos(a)*80;c.puff(c.line([(35,0),(x,y)],2.4),BRASS,1.5,out=None);c.puff(c.disc(x,y,11),BRASS,9,out="550000");c.puff(c.disc(x,y,6),GOLD,5);return c.a
add("pendulum",*[pendulum(f) for f in range(12)])
def hands(f):
    c=Cv(61,61);a=2*np.pi*f/12-np.pi/2;b=np.pi*2*.24+2*np.pi*f/144-np.pi/2
    for an,l,w in((b,16,4),(a,25,3)):
        p=(30.5+np.cos(an)*l,30.5+np.sin(an)*l);s=c.line([(30.5-np.cos(an)*5,30.5-np.sin(an)*5),p],w);c.flat(np.roll(np.roll(s,1,0),1,1)&~s,"AAAAFF");c.puff(s,("000000","000055","0000AA","0055FF","55AAFF"),2,out=None)
    c.puff(c.disc(30.5,30.5,3.6),GOLD,3,out="000055");return c.a
add("hands",*[hands(f) for f in range(12)])
def belt(v,w,left):
    "rollers under a ribbed band"
    fr=[]
    for f in range(4):
        q=Cv(16,16);Y,X=np.mgrid[:16,:16];s=(X+(f*4 if left else -f*4)+(Y*(1 if left else -1)))%16;q.flat(q.rect(0,0,16,7),"555555");q.flat((Y<7)&(s%8<4),"AAAAAA");q.flat((Y<7)&(s%8==1),"FFFFFF");q.flat(Y==0,"FFFFFF");q.flat((Y==0)&(s%8>4),"AAAAAA");q.flat(Y==6,"000000");q.flat((Y==7),"550000");q.puff(q.disc(8,11,4.6),BRASS,4,out="550000");a=(f*np.pi/4)*(-1 if left else 1)
        for k in range(3):t=a+k*2.094;q.flat(q.disc(8+np.cos(t)*2.4,11+np.sin(t)*2.4,.8),"550000")
        q.flat((Y>=13)&(q.a[...,3]==0),"555555");q.flat(Y==15,"000055");fr.append(q.a)
    return fr
add("belt49",*belt(0,16,False));add("belt126",*belt(0,16,True));L.number()
def shaft(c,x,y,h,w=12,cols=BRASS,ring=16):
    q=Cv(w+4,h);q.puff(q.rect(2,0,w+2,h+9),cols,w*.5,out=cols[0]) if False else None;Y,X=np.mgrid[:h,:w+4];u=(X-(w+3)/2)/(w/2);k=abs(u)<=1;l=.30+np.sqrt(np.clip(1-u*u,0,1))*.5-u*.34+(by(h,w+4)-.5)*.16;o=np.stack([H(z) for z in cols])[np.digitize(l,(.10,.34,.62,.9))];q.a[k,:3]=o[k];q.a[k,3]=255;q.flat(k&(abs(u)>.86),cols[0])
    for y0 in range(4,h,ring):q.puff(q.rect(0,y0,w+4,y0+6,1.5),cols,2.6,out=cols[0])
    put(c.back,q.a,x+8-(w+4)//2,y)
def screwshaft(c,x,y,h):
    "a worm: it seems to turn"
    q=Cv(16,h);Y,X=np.mgrid[:h,:16];u=(X-7.5)/7.;k=abs(u)<=1;ph=(Y+np.arcsin(np.clip(u,-1,1))*3.)%8;l=.36+np.sqrt(np.clip(1-u*u,0,1))*.3-u*.26+np.where(ph<4,.26,-.22);o=np.stack([H(z) for z in BRASS])[np.digitize(l+(by(h,16)-.5)*.1,(.12,.36,.66,.94))];q.a[k,:3]=o[k];q.a[k,3]=255;put(c.back,q.a,x,y)
def face(c,x,y,w,h):
    "the dial"
    q=Cv(w,h);R=min(w,h)/2;cx,cy=w/2,h/2;q.puff(q.disc(cx,cy,R-.5),GOLD,5,out="550000");q.puff(q.disc(cx,cy,R-5),("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF"),9,out="550000",hard=.6);q.flat(q.disc(cx,cy,R-8)&~q.disc(cx,cy,R-8.9),"AAAAFF")
    from things import chain as _
    N={i:t for i,t in enumerate(("XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI"))}
    for i in range(60):a=i*np.pi/30;q.flat(q.disc(cx+np.sin(a)*(R-7),cy-np.cos(a)*(R-7),.8 if i%5 else 1.4),"000055" if i%5==0 else "5555AA")
    GL={"I":[(0,0,0,6)],"V":[(-2,0,0,6),(2,0,0,6)],"X":[(-2,0,2,6),(2,0,-2,6)]}
    for i,t in N.items():
        a=i*np.pi/6;px,py=cx+np.sin(a)*(R-14),cy-np.cos(a)*(R-14)-3;wd=sum(2.6 if z=="I" else 5.4 for z in t);u=px-wd/2
        for z in t:
            m_=1.3 if z=="I" else 2.7
            for ax,ay,bx,by_ in GL[z]:q.flat(q.line([(u+m_+ax,py+ay),(u+m_+bx,py+by_)],1.2),"000055")
            u+=2*m_
    q.flat(q.star(cx,cy,10,.3,8),"AAAAFF");put(c.back,q.a,x,y)
def hub(c,x,y,w):
    "a wheel seen from its edge"
    q=Cv(w,20);k=16;q.puff(q.rect(12,2,w-12,18,2),BRASS,6,out="550000")
    for i in range(12,w-12,9):q.puff(q.rect(i+1,0,i+6,20,1),BRASS,3,out="550000",tone=.05)
    q.puff(q.poly((12,6),(0,9.5),(12,13)),STEELR,3,out="000000");q.puff(q.poly((w-12,6),(w,9.5),(w-12,13)),STEELR,3,out="000000");q.puff(q.rect(w/2-10,1,w/2+10,19,3),GOLD,6,out="550000");q.puff(q.disc(w/2,10,4),STEELR,4,out="000000");put(c.back,q.a,x,y)
def pipe(c,groupmask,x0,y0):
    "brass pipes one can walk along: one long tube, collars where it bends"
    k=groupmask;pts=np.argwhere(k);cc=Cv(1,1,c.level);cc.w,cc.h=c.w,PH;S=set(map(tuple,pts))
    m=np.zeros((PH,c.w),bool)
    B={105:"lr",106:"ud",107:"lu",108:"ru",109:"rd",110:"ld",74:"d",72:"r",73:"l"}
    J=[]
    for y,x in pts:
        b=int(c.m[y,x]);X,Y=x*16,TOP+y*16;top=b in(105,107,108,109,110)
        cx,cy=X+8,Y+(5 if b in(105,109,110) else 5)
        for d in B[b]:
            if d=="l":m[cy-5+0:cy+5,X:cx+4]=True
            if d=="r":m[cy-5:cy+5,cx-4:X+16]=True
            if d=="u":m[Y:cy+5,cx-5:cx+5]=True
            if d=="d":m[cy-5+(5 if b==74 else 0):Y+16,cx-5:cx+5]=True
        if b in(107,108,109,110):J.append((cx,cy))
        if b==74:J.append((cx,cy+1))
        if b in(72,73):J.append((X+(3 if b==72 else 13),cy))
    cc.puff(m,BRASS,5,out="550000",grain=.05)
    for x,y in J:cc.puff(cc.disc(x,y,7),GOLD,6,out="550000");cc.puff(cc.disc(x,y,2.4),STEELR,2,out="550000")
def dress(c):
    m=c.m;r=c.rng
    X_=np.isin(m,BRX)
    if X_.any():
        k=c.up(X_);z=k|c.S;o=bluebrick(z,G(8*7+c.A+50));c.back[k]=o[k];c.zone[k]=1
    # windows into the night
    for k,x,y,w,h in groups(m,NIGHT):
        X,Y,W,HH=x*16,TOP+y*16,w*16,h*16
        if y==0:HH+=Y;Y=0
        q=Cv(W+16,HH+16);yy,xx=np.mgrid[:HH+16,:W+16];o=q.rect(0,0,W+16,HH+16,3);i=(q.rect(7,W/2+7,W+9,HH+9)|q.ell(7,7,W+9,W+9)) if y else q.rect(7,-9,W+9,HH+9);q.puff(o&~i,("000000","555555","AAAAAA","AAAAFF","FFFFFF"),5,out="000055",grain=.12)
        for t in range(0,HH+16,11):q.flat((yy==t)&((xx<7)|(xx>W+8))&o&~i,"555555")
        for t in np.linspace(7,W+9,4)[1:-1]:q.puff(i&(abs(xx-t)<1.2),STEELR,1.4)
        for t in range(24,HH+6,18):q.puff(i&(abs(yy-t)<1.2),STEELR,1.4)
        q.puff(q.rect(0,HH+9,W+16,HH+16,1.5),("000000","555555","AAAAAA","FFFFFF","FFFFFF"),3,out="000055")
        ys,xs=slice(max(0,Y-8),min(PH,Y+HH+8)),slice(max(0,X-8),X+W+8);qq=q.a[max(0,8-Y) if Y<8 else 0:][:ys.stop-ys.start,max(0,8-X):][:, :xs.stop-xs.start];ii=i[max(0,8-Y) if Y<8 else 0:][:ys.stop-ys.start,max(0,8-X):][:, :xs.stop-xs.start];free=~c.S[ys,xs];v=c.back[ys,xs];zz=c.zone[ys,xs];f=qq[...,3]>0;v[ii&~f]=0;zz[ii]=2;v[f]=qq[f];zz[~ii]=1
        item(c,"beam",X+W//2-8,Y+8,W-8)
    for k,x,y,w,h in groups(m,COG):
        for i in range(max(1,round(w/6))):
            xs=np.flatnonzero(m[y:y+h,:]==12) if False else None
        for yy,xx in np.argwhere(m==12):
            if y<=yy<y+h and x<=xx<x+w:
                n="cog" if (xx//5)%2 else "cogback";s=SP[n][0].shape[0]
                if (xx,yy) not in c.__dict__.setdefault("cogs",set()):c.cogs.add((xx,yy));c.movers.append(mover(n,5,0,1.,xx*16+8-s//2,TOP+yy*16+8-s//2,0,0,ticks=5,swing=0,turned=0))
    for x in range(m.shape[1]):
        for ids,f in(((1,),screwshaft),((57,),lambda c,x,y,h:shaft(c,x,y,h))):
            k=np.flatnonzero(np.isin(m[:,x],ids+((54,60) if ids==(57,) else ())))
            for z in np.split(k,np.flatnonzero(np.diff(k)>1)+1) if len(k) else []:
                y0=0 if z[0]==0 else TOP+int(z[0])*16;f(c,x*16,y0,TOP+(int(z[-1])+1)*16-y0)
    for ids in((52,53,54,55,56),(58,59,60,61,62)):
        for k,x,y,w,h in groups(m,ids):
            for i in range(0,w,5):hub(c,(x+i)*16-3,TOP+y*16-2,min(5,w-i)*16+6)
    for k,x,y,w,h in groups(m,FACE):
        fy,fx=np.argwhere(m[y:y+h,x:x+w]==88)[0] if (m[y:y+h,x:x+w]==88).any() else (h//2,w//2);face(c,x*16-1,TOP+y*16-1,82,82);c.movers.append(mover("hands",5,0,1.,x*16+40-30,TOP+y*16+40-30,0,0,ticks=40,swing=0,turned=0))
    for k,x,y,w,h in groups(m,PIPE+[72,73]):
        z=np.zeros(m.shape,bool);z[y:y+h,x:x+w]=k[y:y+h,x:x+w] if k.shape==m.shape else k;pipe(c,z,x,y)
    for y,x in np.argwhere(np.isin(m,BELT)):
        n="belt%d"%m[y,x];put(c.level,SP[n][0],x*16,TOP+y*16);c.movers.append(mover(n,5,0,1.,x*16,TOP+y*16,0,0,ticks=4,swing=0,turned=0)) if False else c.beltcells.append((x,y)) if hasattr(c,"beltcells") else setattr(c,"beltcells",[(x,y)])
    B_=getattr(c,"beltcells",[])
    for x,y in B_:c.movers.append(mover("belt%d"%m[y,x],5,1,1.,x*16,TOP+y*16,0,0,ticks=4,swing=0,turned=0))
    for k,x,y,w,h in groups(m,[48,125]):y0=0 if y==0 else TOP+y*16-3;ladder(c.back,x*16,y0,16,TOP+(y+h)*16-y0,r,side=("550000","AAAA55","FFFFAA"),rung=("000000","555555","AAAAAA","FFFFFF"))
    # chains and pendulums, steam out of the joints
    ceiling(c,.012,lambda x,t:chain(c,x,t,int(r.integers(14,40))))
    last=-300
    free=c.wall&~c.S
    for x in range(60,c.w-60,8):
        t=np.flatnonzero(c.S[:120,x]);t=int(t[-1]) if len(t) else 0
        if c.A!=40 and x-last>330 and t<56 and not c.S[t+3:t+100,x-30:x+30].any() and not np.isin(m[max(0,(t-TOP)//16):min(10,(t-TOP)//16+7),x//16-2:x//16+3],COG+HUB+FACE+NIGHT+PIPE+[1]).any():
            c.movers.append(mover("pendulum",5,0,1.,x-35,t+1,0,0,ticks=7,swing=0,turned=0));last=x
    for y,x in np.argwhere(np.isin(m,[107,108,109,110,74])):
        if r.random()<.4:item(c,"smoke",x*16+8,TOP+y*16-2,0,1)
    seat(c,260,64,0,clear=12,names=("wall",));ends(c)
    c.swarms=[swarm(12,1,1,("FFFFAA","AAAA55","55AAAA"),.05,.04,9,.02,.03,w=400.)]
    for i in range(c.w//360+1):c.movers.append(mover("bat",1,0,1.,80+i*340,46+i*23%60,.7+.1*(i%3),120,9,.07,i,ticks=4,turned=2))
def machines():
    "the works of the great clock"
    s=blank(320);s[...,3]=255;Ly=[];a=blank(FW(.10,1536));w=a.shape[1];Y,X=np.mgrid[:PH,:w];r=G(3);a[...,3]=255;l=.47-abs(Y-88)/300.+noise((PH,w),r,(9,18))*.05
    for x in range(90,w,210):l+=.62*np.exp(-(((X-x)/46.)**2+((Y-84)/42.)**2))
    q=l+(by(PH,w)-.5)*.28;a[...,:3]=0
    for t,k in((.22,"000055"),(.50,"0000AA"),(.72,"0055AA"),(.95,"55AAFF")):a[q>t,:3]=H(k)
    c=Cv(1,1,a);c.w,c.h=w,PH
    for x in range(90,w,210):                                 # the great dials let the moonlight in
        d=c.disc(x,84,37);c.flat(d&~c.disc(x,84,34),"000000");i=c.disc(x,84,34);c.puff(i,("5555AA","AAAAFF","AAAAFF","FFFFFF","FFFFFF"),24,hard=.4)
        for k in range(12):t=k*np.pi/6;c.flat(c.line([(x+np.cos(t)*26,84+np.sin(t)*26),(x+np.cos(t)*32,84+np.sin(t)*32)],2.4),"000055")
        c.flat(c.line([(x,84),(x+14,70)],3)|c.line([(x,84),(x-4,58)],2)|c.disc(x,84,3),"000055")
    for x in range(20,w,70):c.flat(c.rect(x,0,x+5,PH),"000000");c.flat(c.rect(x+1,0,x+2,PH),"000055")
    for y in(26,150):c.flat(c.rect(0,y,w,y+5),"000000");c.flat(c.rect(0,y+1,w,y+2),"000055")
    Ly.append((.10,a));b=blank(FW(.30,1536));w=b.shape[1];c=Cv(1,1,b);c.w,c.h=w,PH;x=30
    while x<w-20:
        c.puff(c.rect(x,0,x+11,PH),("000000","000055","555555","5555AA","AAAAFF"),5,out="000000")
        for y in range(8,PH,24):c.puff(c.rect(x-2,y,x+13,y+6,1),("000000","550000","AA5500","AAAA55","FFFF55"),3,out="000000")
        x+=r.uniform(120,210)
    for y in(8,166):
        c.puff(c.rect(0,y,w,y+10),("000000","000055","555555","5555AA","AAAAFF"),5,out="000000")
        for i in range(4,w,12):c.puff(c.disc(i,y+5,1.6),STEELR,1.6)
    Ly.append((.30,b));M=[]
    for i,(n,x,y) in enumerate((("farcog0",10,30),("farcog1b",92,14),("farcog2",134,64),("farcog0b",190,84),("farcog1",270,40),("farcog2b",330,96),("farcog0",372,20),("farcog1b",452,84),("farcog0b",500,24),("farcog2",590,60))):M.append(mover(n,5,1,.18,x,y,0,0,ticks=6+i%3*2,swing=0,turned=0))
    for i,(n,x,y) in enumerate((("midcog0",40,84),("midcog1b",112,72),("midcog0b",300,18),("midcog1",380,58),("midcog0",560,90),("midcog1b",640,70),("midcog0b",760,30),("midcog1",850,40),("midcog0",980,86))):M.append(mover(n,5,2,.34,x,y,0,0,ticks=5+i%2*2,swing=0,turned=0))
    M+=[mover("bat",0,1,.2,k*140,40+k*17,.6*(-1)**k,520,9,.05,k,ticks=4) for k in range(3)];return dict(sky=s,layers=Ly,movers=M,swarms=[swarm(14,2,1,("55AAFF","FFFFAA"),.03,-.06,8,.02,.04,par=.3)])
def night():
    s=sky([(0,"000000"),(26,"000055"),(82,"0000AA"),(120,"0055AA"),(146,"5555AA")],stars=130,seed=4);moon(s,238,52,19);Ly=[];r=G(5)
    a=blank(FW(.05,1536));peaks(a,150,(18,46),(34,66),52,("000055","0000AA","0055AA","5555AA"),4,foot=150);Ly.append((.05,a))
    a=blank(FW(.14,1536));w=a.shape[1];t=wave(w,152,5,3);x=0
    while x<w:                                                 # roofs of the town, lights in the windows
        q=int(r.uniform(12,24));h=int(r.uniform(12,34));y=int(t[int(x)])+8;box(a,int(x),y,q,h,("000000","000055","5555AA"),r)
        for i in range(2,q-3,5):
            for j in range(4,h-3,7):
                if r.random()<.5:a[y-h+j:y-h+j+3,int(x)+i:int(x)+i+2]=[*H("FFFF55" if r.random()<.7 else "FFAA00"),255]
        gable(a,int(x),y-h+1,q,max(5,int(q*.6)),("000000","550055","5555AA"));x+=q*r.uniform(.7,1.2)
    ground(a,t+8,("000000","000055","005555","005555"),3,24);Ly.append((.12,a))
    return dict(sky=s,layers=Ly,movers=[mover("nightcloud%d"%(i%2),0,0,.02,i*170,28+i*29%60,.07+.02*i,760,turned=0,ticks=30) for i in range(4)]+[mover("bat",0,1,.1,k*150,60+k*13,.4,520,8,.05,k,ticks=5) for k in range(2)],swarms=[])
for i,(w,h) in enumerate(((70,16),(98,22))):
    c_=Cv(w,h);r_=G(i+3)
    for j in range(11):t=r_.uniform(-1,1);d=h*.26*(1.3-abs(t)*.7);c_.puff(c_.disc(w/2+t*(w/2-d-1),h*.64-(1-t*t)*h*.22*r_.random(),d),("000055","0000AA","5555AA","AAAAFF","FFFFFF"),d,grain=.07)
    c_.puff(c_.rect(3,h*.62,w-3,h*.92,h*.15),("000055","0000AA","5555AA","5555AA","AAAAFF"),4);add("nightcloud%d"%i,c_.a)
L.number()
B=dict(tower=machines,night=night)
def backs(A):return ("tower","night")

#ARENA
ARENA=np.zeros((10,16),int);ARENA[:,[0,15]]=112;ARENA[9]=115
for x_ in(2,11):ARENA[2:6,x_:x_+3]=76
abacks=("tower","night");astyle=lambda:STYLES[0]
