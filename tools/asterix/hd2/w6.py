"""World 6: Egypt - the desert, the temple, the pyramid, the flight."""
from things import *;from living import *;from w1 import runners,frontlayer,ends,SKYBIRDS,drip,FORT
import back5 as B5,back1 as B1,back2 as B2,w1;from w4 import col;B={k:B5.B[k] for k in("desert","tombs")};B["above"]=B1.B["above"];glyph=B5.glyph
SAND=("AA5500","AA5500","FFAA00","FFAA55","FFFFAA")
def ashlar(S,r,cols=("550000","AA5500","FFAA55","FFFF55","FFFFFF"),sx=26,sy=16):return brick(S,r,cols,sx,sy,60.,.16,worn=.16)
def signs(cols,ink,sx=14):
    "smooth wall with columns of signs cut into it"
    def f(S,r):
        o=plaster(S,r,cols,.5,60.,.15,.3);h,w=S.shape;q=np.zeros_like(o)
        for x in range(4,w-8,sx):
            for y in range(3,h-8,10):glyph(q,x,y,r,ink)
            if (x//sx)%2==0:q[:,x-4]=[*H(ink),255]
        k=(q[...,3]>0)&S;o[k,:3]=q[k,:3];e=np.roll(np.roll(k,1,0),1,1)&~k&S;o[e,:3]=H(cols[3]);return o
    return f
EG=dict(sand=lambda S,r:sand(S,r,SAND),packed=lambda S,r:sand(S,r,("550000","AA5500","AA5500","FFAA00","FFAA55")),earth=lambda S,r:rock(S,r,("000000","550000","550000","AA5500","AA5555"),18,13,60.,.12,.9),ashlar=ashlar,brickwork=lambda S,r:brick(S,r,("550000","AA5500","AA5500","FFAA00","FFAA55"),13,7,50.,.2),far=lambda S,r:brick(S,r,("550000","AA5500","AA5500","FFAA00","FFAA55"),18,8,300.,.1),
 green=lambda S,r:brick(S,r,("000000","005500","555500","55AA00","AAAA55"),22,12,70.,.10,moss=.1),pillar=lambda S,r:signs(("555500","AAAA00","AAAA55","FFFF55","FFFFAA"),"555500",12)(S,r),signs=signs(("005500","555500","555500","AAAA00","AAAA55"),"AAAA55"),
 tomb=lambda S,r:brick(S,r,("000000","550000","AA5500","AA5500","FFAA55"),24,14,70.,.10,worn=.2),lapis=lambda S,r:brick(S,r,("000055","0000AA","0055AA","0055FF","55AAFF"),10,8,90.,.05),jade=lambda S,r:brick(S,r,("000000","005500","00AA55","55AAAA","55FFAA"),12,8,90.,.05),bars=lambda S,r:bronze(S,r))
def bronze(S,r):
    h,w=S.shape;Y,X=np.mgrid[:h,:w];l=.5+.45*np.cos(((Y-TOP)%8-2)/8*2*np.pi)+noise((h,w),r,1.)*.08-.35*((X%16)<2);return rgba(ramp(l,("550000","AA5500","FFAA00","FFFF55","FFFFFF"),(.12,.4,.75,1.02),.25),S)
s0=Style(6,0,sky=[1,8,9,10,11,12,14,16,35,36,37,38,39,40,41,42,43,44],wall={"earth":[13,15,17,18,19,20,21,22,23,24,25,26],"brickwork2":[83],"earth2":[70,71,72,73,74,75],"sand2":[82]},solid={"sand":[2,3,4,5,6,7,84],"packed":[29,30,32,34],"brickwork":[65,66,67,68,69,78]},deco={"spikes":[27],"spikesdown":[28],"pillars":[47,54,55,60,61],"basin":[76],"door":[79,80,81]},live={77:"sandstone"},mats={**EG,"brickwork2":EG["earth"],"earth2":EG["earth"],"sand2":EG["packed"]},caps={"sand":[2,3,4,5,6,7,84]},fringe={"sand":[2,3,4,5,6,7,84],"rubble":[29,30]},backs=("desert","tombs","tombs"),holes=((70,210),(26,44),(18,30),3),seed=18);s0.holein=("earth",)
s1=Style(6,1,sky=[],wall={"green":[1,2,9,52,58],"pillar":[23,24,25,55,57],"signs":[10,11,12,13,14,15,16,17,18,19,20,21,22,53,54]},solid={"ashlar":[3,4,5,6,7,8]},deco={"statue":[26,27,28,29,30,31,32,33,34,35,36,37],"jar":[42,43],"spikes":[45,46],"niche":[38,39,40,41],"door":[44,47,48,49,50]},live={51:"sandstone"},mats=EG,crisp=("signs","pillar"),fringe={"rubble":[3,4,5,6,7,8]},backs=("desert","tombs","tombs"),holes=((190,420),(34,54),(40,64),3,True),seed=19);s1.holein=("green",)
s2=Style(6,2,sky=[1,8,9,10,11],wall={"far":[18,19,20,21],"tomb":[33,34,35,36,37,38],"jade":[51,52,53,54,55,56,57,58,59,60,61,73],"lapis":[62,63,64,65,66,67,70,71,72],"earth":[14,15,16,17]},solid={"sand":[2,3,4,5,6,7],"ashlar":[27,28,29,30,31,32],"bars":[74]},deco={"steps":[12,13],"door":[22,23,24,25,39,40,41,42,43,44,45,46,47,48,49,50,75,76]},live={26:"sandstone"},mats=EG,crisp=("bars","jade","lapis"),caps={"sand":[2,3]},fringe={"sand":[2,3],"rubble":[27,28,29,30]},backs=("desert","tombs","tombs"),holes=((150,360),(30,50),(34,56),3,True),seed=20);s2.holein=("tomb",)
s3=Style(6,3,sky=[42,8,11],wall={"outer":[43]},solid={"stone":[79,81],"slab":[48,49],"cloud~":[12,15,32]},deco={"door":[34,35,36,37,38,39]},mats=FORT,fringe={"tuft":[48,49,79,81]},backs=("above",),seed=21)
def pre0(c,S,Ls,Lw,idx):
    "the half blocks at the edge of the ruined pillars are open"
    pass
@paints((6,0,"pillars"))
def _(c,m,x,y,w,h):
    r=c.rng;key=list(c.st.key);y0=0 if y<=TOP else y;P=~np.isin(c.px[y:y+h,x:x+w],key)&m.repeat(16,0).repeat(16,1);k=P.sum(0)>=h*.5
    for q in np.split(np.arange(w),np.flatnonzero(np.diff(k.astype(int)))+1):
        if not k[q[0]] or len(q)<6:continue
        x0=x+int(q[0]);n=len(q);rows=np.flatnonzero(P[:,q[len(q)//2]]);b=y+int(rows[-1])+1;cols=("550000","AA5500","FFAA55","FFFF55","FFFFFF")
        for j in range(y0,min(PH,b+2)):
            if c.S[j,x0+n//2] and j>=b:continue
            for i in range(n):
                u=(i+.5)/n;v=.92-u*.82+(by(4,4)[j%4,(x0+i)%4]-.5)*.2-(.3 if j%28==27 else 0)+(.12 if i%4<2 else -.06);c.back[j,x0+i]=[*H(cols[int(np.clip(v*5,0,4))]),255]
        for yy in range(y0+34,b-26,44):                    # painted rings and signs
            for d,co in((0,"0055AA"),(1,"0055AA"),(2,"FFFF55"),(3,"AA0000"),(4,"AA0000")):c.back[yy+d,x0+1:x0+n-3]=[*H(co),255];c.back[yy+d,x0+n-3:x0+n]=[*H("550000"),255]
            if n>=12:glyph(c.back,x0+n//2-4,yy+8,r,"550000");glyph(c.back,x0+n//2-4,yy+16,r,"550000")
        box(c.back,x0-2,b,n+4,5,("550000","AA5500","FFAA55"));c.zone[y0:b,x0:x0+n]=np.where(c.zone[y0:b,x0:x0+n]==0,1,c.zone[y0:b,x0:x0+n])
@paints((6,0,"basin"))
def _(c,m,x,y,w,h):
    "a cool pool in the shade"
    pool(c,m,x,y,w,h,("0000AA","0055AA","00AAFF","55FFFF"),3)
    for i in range(x+4,x+w-4,3):
        if c.rng.random()<.4:
            n=int(c.rng.integers(8,22))
            hs,am=sway(c)
            for j in range(n):hs[y+3-j,i]=[*H("55AA00" if j<n-3 else "AA5500"),255];am[y+3-j,i]=min(3,j//6)
@paints((6,1,"statue"))
def _(c,m,x,y,w,h):
    "a stone king who sits in his wall, gold and blue"
    L,n=label(m)
    for sl in find_objects(L):
        X0=x+sl[1].start*16;Y0=y+sl[0].start*16;W_=(sl[1].stop-sl[1].start)*16;H_=(sl[0].stop-sl[0].start)*16;cx=X0+W_/2-.5;a=c.back;r=c.rng
        Y,X=np.mgrid[:PH,:c.w];d=(((X-cx)/(W_*.56))**2+((Y-Y0-H_*.44)/(H_*.60))**2);k=(d<1)&(Y<Y0+H_)&c.wall;rim=k&(d>.86);a[k]=[*H("000000"),255];a[rim]=[*H("AA5500"),255];a[rim&(X+Y<cx+Y0+H_*.44),:3]=H("FFAA55")
        G_=("550000","AA5500","FFAA00","FFFF55","FFFFFF");Bl=("000055","0055AA","0055AA","55AAFF","AAFFFF")
        def part(k,cols,kx=.02,b0=.6):
            k=k&(Y<Y0+H_);l=b0-(X-cx)*kx-(Y-Y0)/H_*.22+(by(PH,c.w)-.5)*.2;o=ramp(l,cols,(.14,.34,.6,.84),0.);a[k,:3]=o[k];a[k,3]=255
        s=H_/64.;t=Y0+4*s;v=(Y-t)/s;u=abs(X-cx)/s
        part((v>40)&(u<18-np.clip(46-v,0,9)*.8),G_,.016)                       # shoulders
        hood=(v>2)&(v<46)&(u<np.where(v<10,6+np.sqrt(np.clip(100-(10-v)**2,0,None))*.55-3,11.5+(v-10)*.12))&~((v>34)&(u<4.5));part(hood&(((Y-Y0)//3)%2==0),G_,.022);part(hood&(((Y-Y0)//3)%2==1),Bl,.022)
        face=(u/7.4)**2+((v-22)/10.5)**2<1;part(face,("AA5500","AA5500","FFAA55","FFAA55","FFFFAA"),.034,.66)
        part((v>31)&(v<44)&(u<2.2-(v-31)*.04),Bl,.05)                         # beard
        for sg in(-1,1):
            ex=cx+sg*3.4*s;q=(abs(X-ex)<2.6*s)&(abs(v-20)<1.2);a[q]=[*H("FFFFFF"),255];q=(abs(X-ex)<1.*s)&(abs(v-20)<1.2);a[q]=[*H("000000"),255];q=(abs(X-ex)<3.2*s)&(abs(v-17.6)<.8);a[q]=[*H("000055"),255]
        a[(abs(X-cx-.5*s)<.9*s)&(v>20)&(v<26)]=[*H("AA5500"),255];a[(u<2.8)&(abs(v-28.4)<.7)]=[*H("550000"),255];part((u<1.6)&(v>-3)&(v<6),("AA0000","AA0000","FF0000","FF5555","FFAA55"),.03)
        for sg in(-1,1):                                    # crook and flail
            q=(abs((X-cx)*sg/s-(v-48)*-.9-2)<1.3)&(v>38)&(v<58);part(q&(((Y-Y0)//2)%2==0),G_,.0,.9);part(q&(((Y-Y0)//2)%2==1),Bl,.0,.6)
@paints((6,1,"jar"))
def _(c,m,x,y,w,h):
    "a drum of bronze"
    for j,i in np.argwhere(m[:,::1]):
        if i and m[j,i-1] and (i-(np.flatnonzero(~np.r_[False,m[j,:i]])[-1]))%2==1:continue
        X=x+i*16;Y_=y+j*16;W_=32 if i+1<m.shape[1] and m[j,i+1] else 16
        for q in range(16):
            for p in range(W_):
                u=(p+.5)/W_;v=.5+.62*np.cos((u-.30)*3.6)-.25+(by(4,4)[(Y_+q)%4,(X+p)%4]-.5)*.2+(.2 if q in(2,12) else 0)-(.35 if q in(4,14) else 0);k=0 if (q in(0,15) and p in(0,W_-1)) else 255
                if k:c.level[Y_+q,X+p]=[*H(("550000","AA5500","FFAA00","FFFF55","FFFFFF")[int(np.clip(v*5,0,4))]),255]
        for p in range(4,W_-6,8):glyph(c.level,X+p,Y_+6,c.rng,"550000")
@paints((6,1,"niche"))
def _(c,m,x,y,w,h):arch(c.back,x,y+h,w,h,c.rng,("555500","AAAA00","FFFF55","FFFFAA"),("000000","000055","0055AA"))
@paints((6,2,"steps"))
def _(c,m,x,y,w,h):
    "steps cut into the sandstone, to climb on"
    k=np.zeros((PH,c.w),bool);k[y:y+h,x:x+w]=m.repeat(16,0).repeat(16,1);r=c.rng;o=EG["packed"](k,r);c.back[k]=o[k];Y,X=np.mgrid[:PH,:c.w]
    for yy in range(y,y+h,8):
        d=np.rint(noise((1,c.w),r,(0,6))[0]*.9).astype(int)
        for i in range(x,x+w):
            for q,co in((0,"FFFFAA"),(1,"FFFF55"),(2,"FFAA55"),(5,"AA5500"),(6,"550000")):
                j=yy+q+d[i]
                if 0<=j<PH and k[j,i] and (i+yy)%19>1:c.back[j,i]=[*H(co),255]
def trickle(c,p,n=2,names=None):
    "sand that runs out of a joint in the ceiling"
    r=c.rng;done=0
    def f(x,t):
        nonlocal done
        if done>=n or not c.wall[t+4,x-3:x+6].all() or any(i[0]=='door' and i[1]-8<x<i[1]+i[3]+8 for i in c.items):return
        b=t
        while b<PH and not c.S[b,x]:b+=1
        if b-t<40 or b>=PH-2:return
        done+=1;item(c,"fall",x,t,3,b-t-1,2)
        for i in range(-13,16):                            # the little heap below
            hh=int(max(0,6-abs(i-1)*.45+r.uniform(-.5,.5)))
            for j in range(hh):
                if 0<=x+i<c.w and c.S[b+1,min(c.w-1,x+i)] and not c.S[b-1-j,x+i]:c.back[b-1-j,x+i]=[*H("FFFFAA" if j==hh-1 else "FFFF55" if i<3 else "FFAA00"),255]
    ceiling(c,p,f)
def treasure(c,x,y):
    "jars, gold, a small obelisk, a cat of stone"
    r=c.rng;q=r.random();a=c.back
    if any(i[0]=="door" and i[1]-14<x<i[1]+i[3]+14 for i in c.items):return
    if q<.45:
        for k in range(int(r.integers(1,4))):
            co=[("AA0000","FF5555","FFAAAA"),("0055AA","55AAFF","AAFFFF"),("AA5500","FFAA55","FFFFAA")][int(r.integers(3))];X=x+k*10-8;n=int(r.integers(12,20))
            for j in range(n):
                hw=2 if j>n-4 else 1+int(3.6*np.sin((j+2)/(n-1)*np.pi))
                for i in range(-hw,hw+1):v=i/max(1,hw);a[y-1-j,X+i]=[*H(co[2] if v<-.3 else co[1] if v<.4 else co[0]),255]
                if j in(n//2,n//2+2):a[y-1-j,X-hw:X+hw+1]=[*H("FFFFFF" if j==n//2 else co[0]),255]
            a[y-1-n,X-2:X+3]=[*H(co[1]),255]
    elif q<.65:
        for j in range(8):
            for i in range(-12+int(j*1.6),13-int(j*1.6)):a[y-1-j,x+i]=[*H(("FFFFFF","FFFF55","FFAA00","AA5500")[int(r.choice([0,1,1,1,2,2,3]))]),255]
    elif q<.8:
        for j in range(44):
            hw=int(5-j*.05) if j<38 else max(0,int(4-(j-38)*.8))
            for i in range(-hw,hw+1):a[y-1-j,x+i]=[*H(("FFFFAA" if i<0 else "FFAA55" if i<2 else "AA5500") if j<38 else ("FFFFFF" if i<0 else "FFFF55")),255]
        for j in range(8,36,8):glyph(a,x-3,y-j-4,r,"AA5500")
    else:
        s=g.parse("""
.k..k....
.kkkk....
.kyky....
.kkkk....
..kkk....
..okkk...
..kkkkk..
..kkkkkk.
..kkkkkkk
..kk.kkkk
..kk.kkkkk
.kkkkkkkkk""") if hasattr(g,"parse") else None
        if s is None:
            for j,l in enumerate(".k..k....|.kkkk....|.kyky....|.kkkk....|..kkk....|..okkk...|..kkkkk..|..kkkkkk.|..kkkkkkk|..kk.kkkk|..kk.kkkkk|.kkkkkkkkk".split("|")):
                for i,z in enumerate(l):
                    if z!=".":a[y-12+j,x-4+i]=[*H({"k":"000055","y":"FFFF55","o":"FFAA00"}[z]),255]
def deserted(c):
    r=c.rng;SKYBIRDS(c,3,"vulture",(28,56),3);runners(c,"lizard",.8,.8,("sand",),(50,150),(300,900));runners(c,"snake",.5,.25,("sand",),(40,110),(500,1200));runners(c,"scarab",.7,.2,("sand",),(30,90),way=1,every=(0,1),clear=20)
    def plant(x,y):
        if c.wall[y-10,x] or c.zone[y-20,x]!=1:return
        q=r.random()
        if q<.25:
            p=palm(int(r.integers(38,66)),r);g.paste(c.back,p,x,y+3);scatterdots(c,x,y)
        elif q<.55:                                        # dry bush
            for k in range(9):
                an=r.uniform(-1.2,1.2)
                for j in range(int(r.integers(5,11))):c.back[y-1-j,int(np.clip(x+np.sin(an)*j,0,c.w-1))]=[*H("AA5500" if k%3 else "555500"),255]
        elif q<.75:                                        # bones
            for k in range(5):
                for j in range(6-abs(k-2)):c.back[y-1-j,x-8+k*4+(1 if j>3 else 0)]=[*H("FFFFFF" if j>1 else "AAAAAA"),255]
            c.back[y-1,x-11:x+12]=[*H("FFFFFF"),255]
        else:box(c.back,x-6,y,12,int(r.integers(8,26)),("AA5500","FFAA55","FFFFAA"))
    scatter(c,.016,plant,("sand",),40,12)
def scatterdots(c,x,y):
    for k in range(10):
        i=int(np.clip(x+c.rng.integers(-9,12),0,c.w-1));n=int(c.rng.integers(3,8));hs,am=sway(c)
        for j in range(n):hs[y+1-j,i]=[*H("55AA00" if k%2 else "005500"),255];am[y+1-j,i]=j//4
def dune(a,x,r):
    w=int(r.integers(40,100));h=int(r.integers(7,16));x=int(x);u=np.arange(-w,w+1);t=PH-h*np.exp(-(u/(w*.5))**2)
    for i,y in zip(u,t):
        X=x+i
        if 0<=X<a.shape[1]:
            for j in range(int(y),PH):a[j,X]=[*H("AA5500" if j-y<1.5 else "550000" if (X+j)%2 or j-y>5 else "AA5500"),255]
def d0(c):
    r=c.rng;frontlayer(c,dune,(110,280));under=c.A in(0,2)
    if under:
        seat(c,130,72,0,names=("earth",));ceiling(c,.03,lambda x,t:root(c,x,t,int(r.integers(10,40))) if c.wall[t+3,x] else None);trickle(c,.05,6);runners(c,"scarab",.9,.35,None,(50,140),way=1,every=(0,1),clear=20);runners(c,"rat",.5,.9)
        c.movers+=[mover("bat",0,0,1.,200+k*230,46+k*17,(.9+.15*k)*(-1)**k,c.w+200.,14,.05,k*2,ticks=4) for k in range(6)];c.swarms=[swarm(16,1,1,("FFAA55","AA5500"),.05,.05,8,.02,.05,w=c.w*1.)];scatter(c,.010,lambda x,y:treasure(c,x,y) if c.wall[y-12,x-8:x+9].all() and y<PH-4 and not (c.level[y-46:y-1,x-14:x+15,3]>0).any() else None,None,20)
    else:deserted(c);c.swarms=[swarm(22,5,1,("FFFFAA","FFAA55"),1.3,.02,5,.03)]
    ends(c)
def d1(c):
    r=c.rng;seat(c,96,72,0,names=("green",));ends(c);trickle(c,.03,5);runners(c,"scarab",.9,.35,None,(40,120),way=1,every=(0,1),clear=20);runners(c,"lizard",.5,.8,None,(50,130))
    ceiling(c,.016,lambda x,t:chain(c,x,t,int(r.integers(12,34))) if c.wall[t+3,x] else None);c.movers+=[mover("bat",0,0,1.,200+k*260,44+k*15,(.9+.15*k)*(-1)**k,c.w+200.,14,.05,k*2,ticks=4) for k in range(5)];c.swarms=[swarm(18,1,1,("FFFF55","AAAA55"),.05,.04,8,.02,.05,w=c.w*1.)]
    scatter(c,.014,lambda x,y:treasure(c,x,y) if c.wall[y-12,x-8:x+9].all() and y<PH-4 and not (c.level[y-46:y-1,x-14:x+15,3]>0).any() and c.m[(y-20-TOP)//16,x//16] in(1,2,9) else None,None,24)
    ceiling(c,.006,lambda x,t:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(16,40)),0,0,r.uniform(0,6),max(1,t),ticks=14)))
def d2(c):
    r=c.rng;out=c.A in(9,13)
    if out:deserted(c)
    n0=len(c.movers);seat(c,120,72,0,names=("tomb",));trickle(c,.03,5);runners(c,"scarab",.9,.35,("ashlar",),(40,120),way=1,every=(0,1),clear=20)
    ceiling(c,.006,lambda x,t:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(16,40)),0,0,r.uniform(0,6),max(1,t),ticks=14)) if c.wall[t+3,x] else None);c.swarms=[swarm(16,1,1,("FFAA55","FFFF55"),.05,.04,8,.02,.05,w=c.w*1.)]
    if not out:c.movers+=[mover("bat",0,0,1.,120+k*200,44+k*17,(.9+.15*k)*(-1)**k,c.w+200.,14,.05,k*2,ticks=4) for k in range(3)]
    scatter(c,.016,lambda x,y:treasure(c,x,y) if c.wall[y-12,x-8:x+9].all() and y<PH-4 and not (c.level[y-46:y-1,x-14:x+15,3]>0).any() and int(c.m[(y-20-TOP)//16,x//16]) in(33,34,35,36,37,38) else None,("ashlar",),24)
    ends(c)
def d3(c):
    for k in range(3):c.movers.append(mover("bigull",0,1,1.,k*400,50+k*20,.9*(-1)**k,1600,6,.04,k,ticks=8))
STYLES={0:s0,1:s1,2:s2,3:s3};DRESS={0:d0,1:d1,2:d2,3:d3};BACKS={**{A:("desert","tombs","tombs") for A in range(17)},17:("above",)}
def l_desert(b):
    b["movers"]=[mover("farcloud%d"%k,0,0,.03,k*150,26+k*13,.05+.02*k,560,turned=0) for k in range(4)]+[mover("camel",0,2,.18,x,130+y,.16,620,1,.10,k,ticks=14,turned=0) for k,(x,y) in enumerate(((60,0),(92,1),(126,0),(160,1)))]+[mover("vulture",0,2,.12,k*150,40+k*14,(.35+.06*k)*(-1)**k,480,12,.022,k,ticks=16) for k in range(3)]+flock("speck",6,1,.08,(50,84),.4,51)
    b["swarms"]=[swarm(20,5,1,("FFFFFF","FFFFAA"),1.1,.03,5,.03,par=.4,low=172,top=120)]
def l_tombs(b):b["movers"]=[mover("bat",0,2,.3,k*120,50+k*16,(.8+.12*k)*(-1)**k,480,12,.05,k,ticks=5) for k in range(4)];b["swarms"]=[swarm(18,1,1,("FFFF55","FFAA55"),.05,-.05,8,.02,.04,par=.3)]
LIFE=dict(desert=l_desert,tombs=l_tombs,above=w1.life_above)
