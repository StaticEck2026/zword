"""World 4: caves of gold and a Greek temple by the sea, sewers and roofs of Rome, ruins full of spiders."""
from things import *;from living import *;from w1 import runners,frontlayer,rockfront,ends,SKYBIRDS,drip,line
import back4 as B4;from w3 import urn;from w2 import tube;from land import cypress,umbrella;B=dict(B4.B)
MARBLE=("555555","AAAAAA","FFFFAA","FFFFFF","FFFFFF")
GR=dict(gold=lambda S,r:rock(S,r,("550000","AA5500","AA5500","FFAA00","FFFF55"),15,11,40.,.34),back=lambda S,r:rock(S,r,("000000","000055","005555","555555","55AAAA"),14,10,60.,.08,.9),marble=lambda S,r:brick(S,r,("555555","55AAAA","AAAAAA","FFFFAA","FFFFFF"),30,15,60.,.12,worn=.05),steps=lambda S,r:brick(S,r,("005555","55AAAA","AAAAAA","FFFFAA","FFFFFF"),16,8,50.,.2),cliff=lambda S,r:rock(S,r,("000055","005555","00AAAA","00AAAA","55FFAA"),17,9,60.,.12,.9),shelf=lambda S,r:brick(S,r,("000055","005555","55AAAA","AAFFFF","FFFFFF"),18,8,30.,.3,moss=.4),pillar=lambda S,r:brick(S,r,("000055","005555","00AAAA","55FFFF","AAFFFF"),18,9,60.,.1))
s0=Style(4,0,sky=[1,35,77,78,79,80,81],wall={"back":[58,59,64,65,66,67,68,69,70,71,72,73,82,83],"cliff":[49,50,53],"pillar":[36,37,38,39]},solid={"gold":[56,57,60,61,62,63,101,102,103,104,105,106],"marble":[11,14,15,16,17,99,100,4,5,6,7,10],"marble~":[2,3,8,9],"steps":[18,19,20,21],"shelf":[51,52]},deco={"face":[74,75],"barrel":[55],"temple":[24,25,26,27,28,29,30,31,32,33,34,85],"gate":[40,41,42,43,44,45,46,47,48]},live={54:"sandstone"},mats=GR,caps={"moss":[56,57,101,102]},fringe={"straw":[56,57,101,102],"tuft":[18,20,51,52],"rubble":[60,61]},backs=("greek","greek","goldhall"),holes=((70,200),(28,46),(22,34),3),seed=12)
EARTH=lambda S,r:rock(S,r,("000000","550000","550000","AA5500","AA5500"),14,10,60.,.05,.9)
RM=dict(earth=EARTH,blue=lambda S,r:brick(S,r,("000000","000055","5555AA","AAAAFF","FFFFFF"),18,8,34.,.32,moss=.3),house=lambda S,r:brick(S,r,("555500","AAAA55","AAAA55","FFFFAA","FFFFFF"),18,9,70.,.12,tone=.2),white=lambda S,r:brick(S,r,("555555","AAAAAA","FFFFFF","FFFFFF","FFFFFF"),30,8,60.,.1),tile=lambda S,r:roof(S,r,("550000","AA0000","AA0000","FF5500","FFAA55")),marble=lambda S,r:brick(S,r,MARBLE,40,8,60.,.1),ashlar=lambda S,r:brick(S,r,("AA5500","FFAA00","FFFF55","FFFFAA","FFFFFF"),28,15,50.,.24,worn=.12),wood=lambda S,r:planks(S,r,("550000","555500","AAAA00","AAAA55","FFFFAA"),6,60,upright=True),inner=lambda S,r:roof(S,r,("000000","000000","000055","555500","555500")))
SKY=[9,10,11,12,13,20,30,31,32,33,38,107,108,109,110,80,82,83,87,104,105,106]
s1=Style(4,1,sky=SKY,wall={"earth":[64,65,73,76],"earth~":[114],"house":[1,2,5,6,23,26,29],"inner":[55,56]},solid={"blue":[67],"blue~":[70,71,74,75,77,78,111],"white":[3,4],"tile":[21,22,24,25,27,28],"wood":[14,15,16,17,18,19],"marble":[81,86],"ashlar":[89,90,91,92,93,94,95,96,98,103]},deco={"spikesdown":[66],"hole":[68],"window":[34,35,36,37],"cypress":[40,41,42],"hedge":[51,52,53,54,85],"arcade":[43,44,45,46,49,50],"portal":[57,58,59,60,61,62,63],"column":[99,100,101],"picket":[84,97],"poison":[102],"shutter":[112,113]},live={88:"sandstone"},mats=RM,bg={70:65,71:77,74:64,75:65,77:65,78:64,111:64},crisp=("wood","marble","white","tile"),caps={"moss":[67]},fringe={"moss":[67],"tuft":[89,90,91,92,93,94,95,96,98,103,3,4],"rubble":[81]},backs=("rome","rome","sewer"),holes=((60,190),(22,36),(26,40),3,1),seed=13)
RU=dict(green=lambda S,r:brick(S,r,("000000","000000","005500","005555","55AA55"),13,7,60.,.05,moss=.5),grey=lambda S,r:brick(S,r,("000000","000000","555555","555555","AAAAAA"),15,7,60.,.05),room=lambda S,r:brick(S,r,("000000","005500","55AA55","55AA55","AAFFAA"),18,9,60.,.1,moss=.35),web=lambda S,r:brick(S,r,("000000","555500","555500","AAAA55","AAAA55"),14,8,60.,.05),pale=lambda S,r:rock(S,r,("000000","555500","AAAA55","FFFFAA","FFFFFF"),17,12,40.,.36),gold=lambda S,r:brick(S,r,("550000","AA5500","FFAA00","FFFF55","FFFFAA"),26,13,40.,.30))
WEB=[*range(1,33),35,*range(96,104)]
s2=Style(4,2,sky=[],void=(0,),wall={"green":[37,38,75,76,77,78,79,80,81,82],"grey":[48,49,60,61,83,88,90,91],"room":[33,34,92,93,94,95],"web":WEB},solid={"pale":[39,40,41,42,43,44,45,46,47],"gold":[84,85,86]},deco={"door":[52,53,54,55,56,57,58,59],"view":[62,63,64,65,66,67,68,69,70,71,72,73,74,87]},live={36:"grey"},mats=RU,fringe={"rubble":[39,40,41,42,43,44,45,46,47],"moss":[84,85,86]},backs=("dusk",),seed=14);s2.dark=True
def pre0(c,S,Ls,Lw,idx):
    slopes([2,3,8,9],"marble","cliff",{2,3,8,9},1.)(c,S,Ls,Lw,idx)
    for x in range(c.m.shape[1]):                         # through the temple one sees the coast
        for y in range(10):
            if int(c.m[y,x]) in(24,25,26,27,28,29,30,31,32,33,34,85):Lw[0 if y==0 else TOP+y*16:TOP+y*16+16,x*16:x*16+16]=100
s0.pre=pre0;s0.holein=("back",);s1.holein=("earth",)
def pre1(c,S,Ls,Lw,idx):
    if c.A in(8,11):Lw[Lw==100]=idx["earth"];return
    k=c.up(np.isin(c.m,(51,52,53,54,85,40,41,42,84,97,99,100,101)));Lw[k]=100
    k=c.up(np.isin(c.m,(43,44,45,46,49,50,34,35,36,37,112,113)));Lw[k]=idx["house"];k=c.up(np.isin(c.m,(57,58,59,60,61,62,63)));Lw[k]=idx["inner"]
s1.pre=pre1
def col(a,x,y0,y1,w,cols,r):
    "a fluted column with head and foot"
    for i in range(w):
        u=(i+.5)/w;l=.95-u*.85+(.12 if (i*5//w+i)%2 else -.10)
        for j in range(y0,y1):
            if not 0<=j<PH or not 0<=x+i<a.shape[1]:continue
            v=l+(by(4,4)[j%4,(x+i)%4]-.5)*.2-(.35 if (j-y0)%27==26 else 0);a[j,x+i]=[*H(cols[int(np.clip(v*len(cols),0,len(cols)-1))]),255]
    for k,(d,q) in enumerate(((3,3),(2,2),(1,2))):
        pass
    box(a,x-3,y0+4,w+6,4,cols[-3:]);box(a,x-1,y0+7,w+2,3,(cols[0],cols[1],cols[2]));box(a,x-3,y1,w+6,4,cols[-3:]);box(a,x-1,y1-4,w+2,2,(cols[0],cols[1],cols[2]))
@paints((4,0,"temple"))
def _(c,m,x,y,w,h):
    r=c.rng;a=c.back;b=c.m[(y-TOP)//16:(y+h-TOP)//16,x//16:(x+w)//16];cols=("555555","AAAAAA","FFFFAA","FFFFFF","FFFFFF");ye=y if y>TOP else 0
    a[ye:y+h,x:x+w]=0
    # the hall behind the columns: dark under the roof, open to the sea below
    Y,X=np.mgrid[:PH,:c.w];k=(X>=x)&(X<x+w)&(Y>=y+14)&(Y<y+40);l=.9-(Y-y-14)/26.;q=k&(l>by(PH,c.w)*.8);fill(a,q,"550000");fill(a,k&(l-.25>by(PH,c.w)*.8),"000000")
    if not hasattr(c,"hang"):sway(c)
    red=np.isin(b,(31,32,33,34,30));run=[]
    ks=np.isin(b,(26,)).any(0);xs=[i for i in range(len(ks)) if ks[i]]
    hs,am=sway(c);edges_=[x+i*16 for i in xs]
    for e,f in zip(edges_,edges_[1:]):                    # banners between the columns, moved by the wind
        q0,q1=e+16,f;mid=(q0+q1)//2;ww=max(10,int((q1-q0)*.52));x0=mid-ww//2;n=y+h-26-(y+18)
        for j in range(n):
            for i in range(ww):
                if j>n-9 and abs(i-ww/2)>(n-j)*.5+ww*.22:continue
                fold=np.sin(i/ww*np.pi*5+j*.03);v=.55+fold*.28+(by(4,4)[j%4,i%4]-.5)*.2-.18*(i/ww);co=("550000","AA0000","FF0000","FF5555")[int(np.clip(v*4,0,3))]
                if i in(1,ww-2) or n-14<=j<n-12:co="FFAA00" if fold>-.3 else "AA5500"
                if abs(i-ww/2)+abs(j-n*.42)*.8<6 and abs(i-ww/2)+abs(j-n*.42)*.8>3.6:co="FFFF55"
                hs[y+18+j,x0+i]=[*H(co),255];am[y+18+j,x0+i]=min(3,int(j*4/n))
        box(a,q0-2,y+19,q1-q0+4,2,("550000","AA5500","FFAA55"));item(c,"torch",mid,y+20,2)
    for e in edges_:col(a,e+1,y+14,y+h,13,cols,r)
    # frieze and roof edge
    box(a,x-3,y+15,w+6,15+(y-ye),("AAAAAA","FFFFAA","FFFFFF"));fr=a[max(0,y-2):y+15,max(0,x-3):x+w+3];fr[0:2]=[*H("FFFFFF"),255];fr[3]=[*H("AAAAAA"),255];fr[-2:]=[*H("555555"),255];fr[-3]=[*H("AAAAAA"),255]
    for i in range(2,fr.shape[1]-8,13):
        fr[5:12,i:i+8]=[*H("55AAAA"),255];fr[5,i:i+8]=[*H("555555"),255];fr[6:12,i]=[*H("555555"),255];fr[7:11,i+2:i+6]=[*H("FFFFAA"),255];fr[9:11,i+3:i+5]=[*H("AA5500"),255]
@paints((4,0,"gate"))
def _(c,m,x,y,w,h):
    r=c.rng;a=c.back;wood=planks(np.ones((h+8,w),bool),r,("000000","005555","005555","55AAAA","55AA55"),13,80,upright=True);k=wood.copy();mid=w//2
    for j in(8,h//2-14,h-14):k[j:j+5]=[*H("555555"),255];k[j]=[*H("FFFFFF"),255];k[j+4]=[*H("000000"),255];k[j+1:j+4:2,4::11]=[*H("AAAAAA"),255]
    k[:,mid-1:mid+1]=[*H("000000"),255];k[:,mid+1]=[*H("55AAAA"),255];k[:,:4]=[*H("000055"),255];k[:,-4:]=[*H("000055"),255];put(a,k[:h],x,y)
    # the great lock
    cx,cy=x+mid,y+h//2+2
    for j in range(-14,17):
        half=13 if j<4 else int(13-(j-4)*1.05)
        for i in range(-half,half+1):
            e=abs(i)>=half-1 or j in(-14,-13);v="FFFFAA" if e and i<half//2 else "AA5500" if e else "FFAA00" if (i+j)%7<4 else "FFAA55";a[cy+j,cx+i]=[*H(v),255]
    for j in range(-6,8):
        for i in range(-4,5):
            if i*i+(j+2)**2<14 or (j>0 and abs(i)<=1+(j>4)):a[cy+j,cx+i]=[*H("000000"),255]
@paints((4,0,"face"))
def _(c,m,x,y,w,h):
    "a stone mask that spits water"
    r=c.rng;a=c.back
    for i in range(0,w,32):
        cx=x+i+16;s=urn(30,26,r,("005555","00AAAA","55AAAA","AAFFFF","FFFFFF"),None,True);put(a,s,cx-15,y+h-24)
        for d in(-6,6):
            for j in range(3):a[y+h-15+j,cx+d-2:cx+d+3]=[*H("000055" if j else "005555"),255]
        a[y+h-8:y+h-3,cx-4:cx+5]=[*H("000000"),255];z=np.flatnonzero(c.S[y+h:,cx]);n=int(z[0]) if len(z) else 0
        if n>10:item(c,"fall",cx-3,y+h-5,7,n+5,0)
@paints((4,0,"barrel"))
def _(c,m,x,y,w,h):
    for j,i in np.argwhere(m):
        X,Y_=x+i*16,y+j*16
        for q in range(16):
            for p in range(1,15):
                u=(p-7.5)/7.;v=.85-abs(u)*.5-u*.3+(by(4,4)[q%4,p%4]-.5)*.2-(.3 if p%4==0 else 0);co=("550000","AA5500","FFAA55","FFFFAA")[int(np.clip(v*4,0,3))] if q not in(3,4,11,12) else ("000000","555555","AAAAAA","FFFFFF")[int(np.clip(v*4,0,3))];c.level[Y_+q,X+p]=[*H(co),255]
@paints((4,1,"hole"))
def _(c,m,x,y,w,h):
    for j,i in np.argwhere(m):
        X,Y_=x+i*16+8,y+j*16+8;Y,Q=np.mgrid[:PH,:c.w];d=np.hypot(Q-X,Y-Y_);o=(d<10)&(d>=6.6);l=.55-(Q-X)*.05-(Y-Y_)*.05;q=ramp(l,("000000","555555","AAAAAA","FFFFFF"),(.2,.5,.8),.25);c.back[o,:3]=q[o];c.back[o,3]=255;c.back[d<6.6]=[*H("000000"),255];item(c,"eyes",X,Y_,4,4)
        if c.rng.random()<.6:
            z=np.flatnonzero(c.S[Y_+8:,X]);item(c,"fall",X-3,Y_+4,6,(int(z[0]) if len(z) else 60)+4,1)
@paints((4,1,"window"))
def _(c,m,x,y,w,h):
    r=c.rng
    for i in range(0,w,32):
        for j in range(0,h,32):
            if not m[j//16,i//16]:continue
            X,Y_=x+i,y+j;arch(c.back,X+3,Y_+30,26,29,r,("555500","AAAA55","FFFFAA","FFFFFF"),("000000","000055","550000"))
            for s_ in(-1,1):                              # wooden shutters
                a=c.back;X0=X-6 if s_<0 else X+30
                for q in range(22):
                    a[Y_+7+q,X0:X0+8]=[*H("550000" if q%4==3 else "AA5500"),255];a[Y_+7+q,X0+(1 if s_<0 else 0)]=[*H("FFAA55" if q%4 else "AA5500"),255]
            if r.random()<.6:                             # flowers on the sill
                box(c.back,X+4,Y_+33,24,5,("550000","AA5500","FFAA55"))
                for q in range(5,27,3):item(c,"flower",X+q,Y_+28,int(r.integers(3,7)),num("bloom%d"%int(r.integers(4))),0) if q%2 else None;c.back[Y_+27+int(r.integers(0,2)),X+q]=[*H("55AA00"),255]
                for q in range(5,27):c.back[Y_+28,X+q]=[*H("55AA00" if r.random()<.7 else "005500"),255]
            elif r.random()<.4:c.movers.append(mover("dove",5,0,1.,X+10,Y_+24,ticks=30,swing=0,turned=0,phase=r.uniform(0,9)))
@paints((4,1,"shutter"))
def _(c,m,x,y,w,h):
    for i in range(0,w,16):arch(c.back,x+i+1,y+h,14,h,c.rng,("550000","AA5500","FFAA55","FFFFAA"),("550000","AA5500","AA5500"),False)
@paints((4,1,"cypress"))
def _(c,m,x,y,w,h):
    r=c.rng;L,n=label(m)
    for i in range(w//16):
        if m[:,i].any():
            hh=int((m.shape[0]-np.argmax(m[:,i]))*16*1.2)
            if hh>26:g.paste(c.back,cypress(max(9,int(hh*.36)),hh,r),x+i*16+8,y+h+2)
            else:g.paste(c.back,g.leaves(24,16,g.crownballs(24,20,r,9),g.NEAR,r,outline="005500"),x+i*16+8,y+h+2)
@paints((4,1,"hedge"))
def _(c,m,x,y,w,h):
    r=c.rng
    for q in range(3):hh=int(h*(1.05-q*.28));ww=w+10+q*6;g.paste(c.back,g.leaves(ww,hh,g.crownballs(ww,hh,r,int(max(10,ww*hh/90)),(.14,.24)),("000000","005500","55AA00","55AA00","AAFF00"),r,outline="005500"),x+w/2,y+h+2)
@paints((4,1,"arcade"))
def _(c,m,x,y,w,h):
    "house doors between flat pillars, awnings of cloth above some"
    r=c.rng;a=c.back;b=c.m[(y-TOP)//16:(y+h-TOP)//16,x//16:(x+w)//16];P=c.st.mats["ashlar"](np.ones((h,w),bool),r);k=m.repeat(16,0).repeat(16,1);v=a[y:y+h,x:x+w];v[k]=P[k]
    dr=np.isin(b,(45,46)).any(0);xs=np.flatnonzero(dr);hs,am=sway(c)
    for q in np.split(xs,np.flatnonzero(np.diff(xs)>1)+1) if len(xs) else ():
        X=x+int(q[0])*16;W_=len(q)*16;rows=np.isin(b[:,q[0]],(45,46));H_=int(rows.sum()*16);inn=arch(a,X+1,y+h,W_-2,H_-1,r,("550000","AA5500","FFAA55","FFFFAA"),("000000","000000","550000"),False);le=planks(np.ones((PH,c.w),bool),r,[("550000","AA5500","AA5500","FFAA55","FFAA55"),("000055","0055AA","5555AA","55AAFF","AAAAFF"),("550000","AA0000","AA0000","FF5555","FFAAAA"),("005500","005555","55AA55","55AA55","AAFFAA")][int(r.integers(4))],7,80,upright=True);k_=inn.copy();k_[:,1:]&=inn[:,:-1];a[k_]=le[k_]
        for yy in(y+h-H_+14,y+h-12):
            z_=k_[yy];a[yy,z_]=[*H("555555"),255];a[yy+1,z_&k_[yy+1]]=[*H("000000"),255]
        a[y+h-H_//2-2:y+h-H_//2,X+W_-9:X+W_-7]=[*H("FFFF55"),255]
        if r.random()<.55:
            co=[("AA0000","FF5555","FFFFFF"),("0055AA","55AAFF","FFFFFF"),("AA5500","FFAA00","FFFFAA")][int(r.integers(3))]
            for j in range(13):
                for i in range(-4-j//3,W_+4+j//3):
                    t_=(i+400)//6%2;e=j>=10
                    if e and (i%6 in(0,5) or j==12 and i%6 in(1,4)):continue
                    cc=(co[1] if j<7 else co[0]) if t_ else (co[2] if j<7 else "AAAAAA")
                    if 0<=X+i<c.w:hs[y+h-H_-4+j,X+i]=[*H(cc),255];am[y+h-H_-4+j,X+i]=1 if e else 0
@paints((4,1,"portal"))
def _(c,m,x,y,w,h):
    r=c.rng;wood=planks(np.ones((h,w),bool),r,("000000","550000","AA5500","AA5500","FFAA55"),12,80,upright=True);mid=w//2
    for j in(5,h-12):wood[j:j+5]=[*H("AA5500"),255];wood[j]=[*H("FFFF55"),255];wood[j+4]=[*H("550000"),255];wood[j+2,3::9]=[*H("FFFFAA"),255]
    wood[:,mid-1:mid+1]=[*H("000000"),255];put(c.back,wood,x,y);cy=y+h//2+4;cx=x+mid
    for j in range(-11,12):
        for i in range(-13,14):
            e=abs(i)>11 or abs(j)>9;c.back[cy+j,cx+i]=[*H(("FFFFFF" if i<0 or j<0 else "555555") if e else "AAAAAA" if (i+j)%5 else "FFFFFF"),255]
            if i*i+(j+2)**2<12 or (0<j<7 and abs(i)<=1):c.back[cy+j,cx+i]=[*H("000000"),255]
@paints((4,1,"column"))
def _(c,m,x,y,w,h):
    for i in range(m.shape[1]):
        q=np.flatnonzero(m[:,i])
        if len(q):col(c.back,x+i*16+1,y+q[0]*16,y+q[-1]*16+16,14,("555555","AAAAAA","FFFFFF","FFFFFF"),c.rng)
@paints((4,1,"picket"))
def _(c,m,x,y,w,h):spikes(c,m,x,y,w,h)
@paints("view")
def view_(c,m,x,y,w,h):
    "a window without panes: the evening outside"
    r=c.rng;z=np.zeros((PH,c.w,4),"u1");inn=arch(z,x+1,y+h,w-2,h,r,("000000","555500","AAAA55","FFFFAA"),("000000","000000","000000"));k=z[...,3]>0;c.back[k]=z[k];c.back[inn]=0;c.zone[inn]=1;c.wall&=~inn
    if r.random()<.6:bars(c.back,inn,x+1,y+h,w-2,h,9,("AA5500","550000"))
    item(c,"beam",x+w//2,y+h//2,w,0)
def d0(c):
    r=c.rng;out=c.A in(2,3,6,7);c.swarms=[swarm(16,1,3,("FFFFAA","FFAA55"),.05,.02,9,.02,.045)]
    seat(c,150,72,0,names=("back",));seat(c,120,60,0,names=("cliff",));ends(c);ceiling(c,.03,lambda x,t:root(c,x,t,int(r.integers(10,40)),("AA5500","FFAA55","550000","55AA00","AAFF00")));ceiling(c,.012,lambda x,t:drip(c,x,t));runners(c,"lizard",.8,.8,None,(50,130),(400,1000))
    def f(x,y):
        q=r.random()
        if out and q<.35 and c.zone[y-30,x]==1 and not c.wall[y-20,x] and not (c.back[y-20:y-2,x-8:x+9,3]>0).any():h=int(r.integers(30,64));g.paste(c.back,umbrella(int(h*1.2),h,r) if r.random()<.5 else cypress(int(h*.26),h,r),x,y+3)
        elif out and q<.6:put(c.back,urn(16,18,r,("550000","AA5500","FFAA55","FFFFAA","FFFFFF"),None),x-8,y-16)
        elif not out and q<.5:crystal(c,x,y+1,("AA5500","FFAA00","FFFFAA"))
        elif not out and q<.8:cave.mushroom(c.back,x,y+1,int(r.integers(4,10)),("00AAAA","55FFFF"))
    scatter(c,.022,f,("gold",))
    if out:SKYBIRDS(c,4,"bigull",(26,64),2);c.movers+=[mover("swallow",0,1,1.,k*200,26+k*6,1.5*(-1)**k,1200,14,.05,k,ticks=5) for k in range(6)]
    else:c.movers+=[mover("nearbat",0,0,.9,120+k*230,44+k*13,(1.+.2*k)*(-1)**k,1100,14,.047,k*2,ticks=4) for k in range(3)]
    frontlayer(c,rockfront(("000000","550000","AA5500","AA5500","FFAA55")))
def d1(c):
    r=c.rng
    if c.A in(8,11):
        c.swarms=[swarm(14,1,1,("555500","AA5500"),.06,.03,8,.02,.05,w=c.w*1.)];seat(c,140,72,0,names=("earth",));ends(c);runners(c,"rat",1.,.9,("blue",));ceiling(c,.02,lambda x,t:drip(c,x,t));ceiling(c,.012,lambda x,t:chain(c,x,t,int(r.integers(10,30))) if c.wall[t+3,x] else None);ceiling(c,.03,lambda x,t:root(c,x,t,int(r.integers(10,34)),("005500","55AA00","000000","55AA55","AAFF55")) if c.wall[t+3,x] else None)
        c.movers+=[mover("nearbat",0,0,.9,120+k*330,44+k*13,(1.+.2*k)*(-1)**k,1500,14,.047,k*2,ticks=4) for k in range(4)];return
    c.swarms=[swarm(9,2,6,("FFAAAA","FFFFFF"),-.35,.4,10,.03,sprite="leaf1",frames=4)]
    T=[(x,y) for x,y in tops(c.S,30) if y<150]
    for k in range(c.w//130):
        if T:x,y=T[int(r.integers(len(T)))];c.movers.append(mover("peck",5,1,1.,x-4,y-6,ticks=int(r.integers(18,40)),swing=0,phase=r.uniform(0,9),turned=int(r.integers(0,2))))
    SKYBIRDS(c,4,"pigeon",(26,60),3)
    x=40
    while x<c.w-90:
        n=int(r.integers(56,96));q=~c.S[24:80,x:x+n]
        if q.all() and not c.wall[30:70,x+6:x+n-6].any() and (c.wall[36,x-14:x].any() and c.wall[36,x+n:x+n+14].any()):line(c,x,int(r.integers(34,46)),n);x+=n+int(r.integers(90,240))
        else:x+=16
    def f(x,y):
        if c.level[y+2,x,3]==0:return
        if r.random()<.5:put(c.back,urn(14,16,r,("550000","AA5500","FFAA55","FFAA55","FFFFAA"),None),x-7,y-15)
        else:item(c,"smoke",x,y-3,0,1) if c.A in(10,13) and r.random()<.5 else None
    scatter(c,.012,f)
    # pots with little trees on the roofs
def cobweb(c,cx,cy,R):
    r=c.rng;an=np.sort(np.linspace(0,2*np.pi,13)[:-1]+r.uniform(-.12,.12,12));a=c.back;P=[]
    def ln(p,q,co,sag=0.):
        n=int(max(abs(q[0]-p[0]),abs(q[1]-p[1])))+1
        for i in range(n+1):
            t=i/n;X=int(round(p[0]+(q[0]-p[0])*t));Y_=int(round(p[1]+(q[1]-p[1])*t+sag*4*t*(1-t)))
            if 0<=X<c.w and 0<=Y_<PH and not c.S[Y_,X] and (c.wall[Y_,X]):a[Y_,X]=[*H(co if (i+X)%5 else "FFFFAA"),255]
    E_=[(cx+np.cos(t)*R*1.05,cy+np.sin(t)*R) for t in an]
    for e in E_:ln((cx,cy),e,"FFFFFF")
    k=.10
    while k<.96:
        for i in range(12):
            if r.random()<.07:continue
            p,q=E_[i],E_[(i+1)%12];p=(cx+(p[0]-cx)*k,cy+(p[1]-cy)*k);q=(cx+(q[0]-cx)*k,cy+(q[1]-cy)*k);m_=((p[0]+q[0])/2+(cx-(p[0]+q[0])/2)*.10,(p[1]+q[1])/2+(cy-(p[1]+q[1])/2)*.10);ln(p,m_,"FFFFAA");ln(m_,q,"FFFFAA")
        k+=.115
    for _ in range(7):
        t,d=r.uniform(0,6.3),r.uniform(.3,.9)*R;X,Y_=int(cx+np.cos(t)*d),int(cy+np.sin(t)*d)
        if 0<=X<c.w-1 and 0<=Y_<PH-1 and c.wall[Y_,X]:a[Y_,X]=[*H("FFFFFF"),255]
def d2(c):
    r=c.rng;c.swarms=[swarm(16,1,1,("AAAA55","555500"),.06,.03,8,.02,.05,w=c.w*1.)];L,n=label(np.isin(c.m,WEB))
    for i,o in enumerate(find_objects(L),1):
        if (L[o]==i).sum()<12:continue
        cx,cy=(o[1].start+o[1].stop)*8,TOP+(o[0].start+o[0].stop)*8;R=min((o[1].stop-o[1].start)*8,80);cobweb(c,cx,cy,R);c.movers.append(mover("spider",3,1,1.,cx-5+int(r.integers(-30,31)),cy-30,.012,float(r.uniform(30,60)),0,0,r.uniform(0,6),0,ticks=12))
    seat(c,150,72,0,names=("green","grey","room"));ends(c);runners(c,"rat",.7,.9);runners(c,"lizard",.3,.7);ceiling(c,.016,lambda x,t:root(c,x,t,int(r.integers(10,40)),("005500","55AA00","000000","55AA55","AAFF55")));ceiling(c,.012,lambda x,t:drip(c,x,t));ceiling(c,.012,lambda x,t:chain(c,x,t,int(r.integers(12,34))))
    for _ in range(c.w//160):                             # little webs in the corners under the ceiling
        ceiling(c,.002,lambda x,t:(cobweb(c,x,t,int(r.integers(12,22))),c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(14,34)),0,0,r.uniform(0,6),max(1,t),ticks=14))))
    c.movers+=[mover("nearbat",0,0,.9,120+k*330,44+k*13,(1.+.2*k)*(-1)**k,1500,14,.047,k*2,ticks=4) for k in range(3)]
STYLES={0:s0,1:s1,2:s2};DRESS={0:d0,1:d1,2:d2};BACKS={**{A:("greek","greek","goldhall") for A in range(8)},**{A:("rome","rome","sewer") for A in range(8,14)},**{A:("dusk",) for A in range(14,21)}}
def l_greek(b):b["movers"]=clouds(5,0,.02,(40,74),(.04,.08),True,31)+[mover("ship",0,1,.05,120,95,.16,560,1.,.06,turned=0),mover("boat",0,1,.05,360,104,-.08,560,1.,.05,turned=0)]+flock("gull",7,3,.2,(30,80),.5,17)+[mover("dolphin",2,3,.24,x,146,v,40,12,phase=p,every=e) for x,v,p,e in((90,.8,0,560),(112,.8,14,560),(330,-.8,300,720))]+[mover("swallow",0,4,.5,k*80,24+k*7,1.5*(-1)**k,480,14,.05,k,ticks=5) for k in range(4)]
def l_gold(b):b["movers"]=[mover("bat",0,1,.2,k*90,40+k*11,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(6)];b["swarms"]=[swarm(18,1,3,("FFFFAA","FFAA55"),.05,.05,8,.02,.045,par=.3)]
def l_sewer(b):b["movers"]=[mover("bat",0,1,.2,k*90,40+k*9,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(5)]
def l_rome(b):b["movers"]=clouds(5,0,.02,(52,74),(.04,.08),True,33)+clouds(6,0,.05,(2,36),(.09,.2),False,35)+flock("pigeon",8,2,.2,(40,70),.6,13)+flock("pigeon",5,4,.5,(24,60),-.8,18,520)+[mover("swallow",0,4,.5,k*70,24+k*7,1.5*(-1)**k,480,14,.05,k,ticks=5) for k in range(4)]
def l_dusk(b):b["movers"]=flock("crow",8,2,.2,(30,80),.5,23)+[mover("bat",0,3,.3,k*90,40+k*9,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(5)]
LIFE=dict(greek=l_greek,goldhall=l_gold,sewer=l_sewer,rome=l_rome,dusk=l_dusk)
