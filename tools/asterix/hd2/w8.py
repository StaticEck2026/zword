"""World 8: the palace."""
from things import *;from living import *;from w1 import ends,SKYBIRDS
import back5 as B5;from w4 import col;B=dict(palace=B5.B["palace"])
def tiles(S,r):
    "a floor of cut stones, each with four sides"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];v=(Y-TOP)%16;u=X%16;t=(v<=u)&(v<=15-u);b=(v>u)&(v>15-u);l_=(~t)&(~b)&(u<8);o=((X//16+(Y-TOP)//16)%2==0);l=np.where(t,.94,np.where(l_,.66,np.where(b,.14,.36)))+noise((h,w),r,1.2)*.05;c=(u>=5)&(u<11)&(v>=5)&(v<11);l=np.where(c,.62-(u-8)*.03-(v-8)*.03,l)
    a=ramp(l,("000055","005555","00AAAA","55FFFF","FFFFFF"),(.10,.30,.60,.86),.2);d=ramp(l,("000000","555555","AAAAAA","FFFFFF","FFFFFF"),(.10,.30,.60,.86),.2);return rgba(np.where(o[...,None],a,d),S)
def carpet(S,r):
    "polished floor that mirrors what stands on it"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];q=(Y-(TOP+8*16));l=.40+q*.028+.10*np.cos((X-160)*(.10-q*.0015))+noise((h,w),r,(1,9))*.10;return rgba(ramp(l,("5500AA","5555AA","AA55FF","AAAAFF","FFAAFF"),(.22,.52,.80,1.0),.3),S)
def beam(S,r):
    h,w=S.shape;Y,X=np.mgrid[:h,:w];o=plaster(S,r,("000055","000055","5500AA","5500AA","AA55FF"),.44,60.,.1,.3);v=Y
    for y,co in((24,"FFAA00"),(25,"FFFF55"),(26,"FFAA00"),(27,"AA5500"),(33,"FFFF55"),(34,"AA5500")):o[y,S[y],:3]=H(co)
    k=S&(Y>=28)&(Y<33);f=(X%12);z=(abs(f-6)+abs(Y-30)<3);o[k,:3]=H("AA0000");o[k&z,:3]=H("FFFF55");o[k&(f==0),:3]=H("FFAA00");return o
PA=dict(tile=tiles,carpet=carpet,beam=beam)
s0=Style(8,0,sky=[7,8,9,10,12,13,14,15,16,17,18,19,20,21,22,23,25,26,27,28,29,30],void=(),wall={"beam":[31,32],"carpet":[4,5,6]},solid={"tile":[40,42]},deco={"thin":[1,2,3],"thick":[33,34,35,36,37,38,39],"spikes":[41]},mats=PA,crisp=("tile","carpet","beam"),fringe={},caps={},backs=("palace",),seed=31)
GR=("555555","AAAAAA","AAAAFF","FFFFFF","FFFFFF")
def pre(c,S,Ls,Lw,idx):
    k=c.up(np.isin(c.m,(1,2,3)+tuple(range(33,40))));Y=np.mgrid[:PH,:c.w][0];Lw[k&(Y<TOP+16)]=idx["beam"];Lw[k&(Y>=TOP+16)&(Y<TOP+8*16)]=100;Lw[k&(Y>=TOP+8*16)]=idx["carpet"]
s0.pre=pre
def pillar(a,x,w,t,b,cols,r,flutes=6):
    for i in range(w):
        u=(i+.5)/w;l=1.02-u*.95+(.14 if (i*flutes*2//w)%2 else -.12)
        for j in range(t,b):v=l+(by(4,4)[j%4,(x+i)%4]-.5)*.2;a[j,x+i]=[*H(cols[int(np.clip(v*5,0,4))]),255]
    for q,(d,hh) in enumerate(((5,4),(3,3),(1,3))):
        y0=t+(0,4,7)[q];box(a,x-d,y0+hh,w+2*d,hh,(cols[1],cols[2],cols[4]));y1=b-(0,4,7)[q];box(a,x-d,y1,w+2*d,hh,(cols[0],cols[2],cols[4]))
@paints((8,0,"thin"))
def _(c,m,x,y,w,h):pillar(c.back,x+1,14,TOP+16,TOP+9*16-2,GR,c.rng)
@paints((8,0,"thick"))
def _(c,m,x,y,w,h):
    r=c.rng;cx=x+w//2;V=("000055","5500AA","AA55FF","FFAAFF","FFFFFF");pillar(c.back,cx-15,30,0,TOP+8*16+2,V,r,8);box(c.back,cx-23,TOP+9*16,46,16,("000055","5500AA","AA55FF"));box(c.back,cx-25,TOP+8*16+3,50,4,("AA5500","FFAA00","FFFF55"));box(c.back,cx-25,TOP+9*16,50,3,("AA5500","FFAA00","FFFF55"))
    for yy in(44,TOP+7*16-6):
        for d,co in enumerate(("FFFF55","FFAA00","AA5500")):c.back[yy+d,cx-15:cx+15]=[*H(co),255]
def balustrade(c,x0,x1):
    "between two columns: a low rail of marble, pots, light curtains"
    r=c.rng;a=c.back;b=TOP+8*16;t=b-20
    if x1-x0<14:return
    for i in range(x0,x1):
        for d,co in enumerate(("FFFFFF","FFFFFF","AAAAFF","5555AA")):a[t+d,i]=[*H(co),255]
        for d,co in enumerate(("5555AA","AAAAFF","FFFFFF","AAAAFF")):a[b-1-d,i]=[*H(co),255]
    n=max(1,(x1-x0)//9)
    for k in range(n):
        X=x0+int((k+.5)*(x1-x0)/n)
        for j in range(t+4,b-4):
            hw=1 if j in(t+4,b-5) else int(1.4+1.6*np.sin((j-t-4)/(b-t-9)*np.pi))
            for i in range(-hw,hw+1):a[j,min(c.w-1,X+i)]=[*H("FFFFFF" if i<0 else "AAAAFF" if i<hw else "5555AA"),255]
    hs,am=sway(c)
    for X in range(x0+9,x1-7,24):                          # pots with flowers on the rail
        if r.random()<.55:
            for j in range(8):
                q=5-j//3
                for i in range(-q,q+1):a[t-8+j,X+i]=[*H("FFAA55" if i<-1 else "AA5500" if i<3 else "550000"),255]
            for i in range(-6,7):
                n=int(9-abs(i)*.7+r.integers(-2,3))
                for j in range(n):hs[t-9-j,X+i]=[*H(("55AA00","AAFF00","005500")[(i+j)%3]),255];am[t-9-j,X+i]=j//4
                if i%2==0:co=["FF55AA","FFFFFF","FFFF55","FF5555"][int(r.integers(4))];hs[t-10-n:t-8-n,X+i:X+i+2]=[*H(co),255];am[t-10-n:t-8-n,X+i:X+i+2]=2
    if x1-x0>30:                                           # curtains, tied at the columns
        co=[("AA0000","FF5555","FFAAAA"),("5500AA","AA55FF","FFAAFF"),("AA5500","FFAA00","FFFFAA")][int(r.integers(3))]
        for s_ in(0,1):
            for j in range(54):
                n=int(15-j*.24+3*np.sin(j*.1)) if j<44 else int(4+(j-44)*.5)
                for i in range(max(2,n)):
                    X=x0+i if s_==0 else x1-1-i;v=.5+.5*np.sin(i*1.25+j*.05);hs[36+j,X]=[*H(co[0] if v<.3 else co[1] if v<.78 else co[2]),255];am[36+j,X]=min(2,i*j//260)
            X=x0 if s_==0 else x1-5
            hs[36+43:36+46,X:X+5]=[*H("FFFF55"),255];am[36+43:36+46,X:X+5]=0
def d0(c):
    r=c.rng;m=c.m;k=np.isin(m[4],(1,2,3)+tuple(range(33,40)));q=np.r_[True,k,True];e=np.flatnonzero(np.diff(q.astype(int)))
    for i in range(0,len(e)-1,2):
        a_,b_=e[i]*16,e[i+1]*16;balustrade(c,a_-(2 if i else 0),min(c.w,b_+2))
        if b_-a_>56:
            X=(a_+b_)//2;n=int(r.integers(14,24));chain(c,X,TOP+16,n);item(c,"torch",X,TOP+16+n+3,2)
    ends(c);b=TOP+8*16
    c.movers+=[mover("peacock",1,0,1.,140+k*520,b+3,.10,160,0,.05,k,0,ticks=26,turned=2) for k in range(int(c.w/520))]
    c.movers+=[mover("butterfly" if k%2 else "butterfly2",0,1,1.,r.uniform(0,c.w),r.uniform(80,130),(.25+.1*(k%3))*(-1)**k,c.w+60.,9,.07,k,ticks=5) for k in range(10)]
    c.movers+=[mover("dove",0,1,1.,k*300,50+k*12,(.7+.1*k)*(-1)**k,c.w+300.,8,.05,k,ticks=5) for k in range(5)];c.swarms=[swarm(26,6,1,("FFAAAA",),-.25,.32,14,.03,sprite="petal",frames=2)]
STYLES={0:s0};DRESS={0:d0};BACKS={A:("palace",) for A in range(3)}
def l_palace(b):b["movers"]=clouds(5,0,.03,(4,60),(.05,.10),False,71)+flock("dove",6,2,.2,(40,90),.55,72)+[mover("eagle",0,1,.1,200,30,.3,460,10,.02,ticks=14)]
LIFE=dict(palace=l_palace)
