"""World 7: the arena."""
from things import *;from living import *;from w1 import ends,SKYBIRDS,frontlayer
import back5 as B5;B=dict(arena=B5.B["arena"])
MARBLE=("555555","AAAAAA","AAAAFF","FFFFFF","FFFFFF")
AR=dict(marble=lambda S,r:brick(S,r,("5555AA","AAAAAA","AAAAFF","FFFFFF","FFFFFF"),32,16,300.,.05,.6,worn=.10,tone=.12,base=.62),shade=lambda S,r:plaster(S,r,("000055","555555","5555AA","AAAAAA","FFFFFF"),.42,50.,.1,.6),terrace=lambda S,r:tiers(S,r),wall=lambda S,r:brick(S,r,("550000","AA5500","FFAA55","FFAA55","FFFFAA"),24,11,200.,.12,worn=.12),paint=lambda S,r:plaster(S,r,("550000","AA0000","AA0000","FF5555","FFAAAA"),.62,40.,.1,1.2),sand=lambda S,r:sand(S,r,("AA5500","FFAA00","FFAA55","FFFF55","FFFFAA"),40.),gold=lambda S,r:plaster(S,r,("550000","AA5500","FFAA00","FFFF55","FFFFFF"),.5))
def tiers(S,r):
    "stone steps to sit on"
    h,w=S.shape;Y,X=np.mgrid[:h,:w];q=(Y-2)%16;l=np.where(q<3,.95,np.where(q<5,.7,.34-q*.012))+noise((h,w),r,(1,5))*.07-.2*((X+Y//16*17)%46<1);return rgba(ramp(l,("000055","555555","AA5555","FFAA55","FFFFAA"),(.12,.32,.62,.86),.22),S)
s0=Style(7,0,sky=[0],void=(),wall={"terrace":[85,86,41,56,57,77,79,81],"marble":[12,13,14,15,16,17,18,19,20,21,22,26,27,28,29,30,31,34,35,45,63,66,69,72],"shade":[23,24,25,58,59,60],"wall":[2,5],"paint":[1,4],"gold":[36,37,38,73]},solid={"sand~":[3,87]},deco={"gate":[6,7,8,9,10,11],"drape":[61,62,64,65,67,68,70,71],"box":[75,76,78,80,82,83]},mats=AR,crisp=("marble","shade","terrace","paint","gold"),caps={"sand":[3,87]},fringe={"sand":[3,87]},backs=("arena",),seed=30)
def pre(c,S,Ls,Lw,idx):
    "the ground begins in the middle of its blocks; behind it goes the wall"
    k=c.up(np.isin(c.m,(3,87)));Y=np.mgrid[:PH,:c.w][0];t=TOP+9*16+8;S[k&(Y<t)]=False;Ls[k&(Y<t)]=-1;S[k&(Y>=t)]=True;Ls[k&(Y>=t)]=idx["sand"];Lw[k]=idx["wall"];Lw[c.up(np.isin(c.m,(6,7,8,9,10,11)))]=idx["wall"]
    Lw[c.up(np.isin(c.m,(75,76,78,80,82,83)))]=idx["terrace"]
s0.pre=pre;s0.wob=.45
@paints((7,0,"gate"))
def _(c,m,x,y,w,h):
    r=c.rng;x+=6;w-=6;h-=3
    inn=arch(c.back,x,TOP+9*16+8,w,h+8,r,("550000","AA5500","FFAA55","FFFFAA"),("000000","000000","550000"),False);bars(c.back,inn,x,TOP+9*16+8,w,h+8,7);item(c,"eyes",x+w//2,y+h//2+4,w-26,h-22)
@paints((7,0,"drape"))
def _(c,m,x,y,w,h):
    "the red cloth on the box of honour"
    P=c.st.pal[c.px].astype(int);k=np.zeros((PH,c.w),bool);X0=max(0,x-16);X1=min(c.w,x+w+16);k[y:y+h+4,X0:X1]=True;k&=(P[...,0]>=80)&(P[...,1]==0)&(P[...,2]==0);k=N.soften(k,c.rng,None,1.5,.0,False)
    Y,X=np.mgrid[:PH,:c.w];cx=(X0+X1)/2.;d=Y-y+((X-cx)/(w/2.))**2*22;l=.55+.30*np.sin(d*.62+np.sin(X*.09)*1.2)-abs(X-cx)/w*.2+noise((PH,c.w),c.rng,1.5)*.05;o=ramp(l,("550000","AA0000","FF0000","FF5555"),(.24,.48,.84),.3);hs,am=sway(c);hs[k,:3]=o[k];hs[k,3]=255;am[k]=np.clip((Y[k]-y)//18,0,2)
    e=k&~np.roll(k,-2,0);hs[e]=[*H("FFAA00"),255];e=k&~np.roll(k,-1,0);hs[e&(X%3==0)]=[*H("FFFF55"),255]
@paints((7,0,"box"))
def _(c,m,x,y,w,h):
    "the ledge of the box and those who sit there (as the game draws them)"
    b=c.m[:4];P=c.st.pal[c.px].astype(int);Y,X=np.mgrid[:PH,:c.w]
    who=np.isin(c.m,(77,78,79,80,81,82))[:4];z=np.zeros((10,c.m.shape[1]),bool);z[:4]=who;ys=np.flatnonzero(z.any(1));xs=np.flatnonzero(z.any(0));x0,x1,y0,y1=xs[0]*16,xs[-1]*16+16,TOP+ys[0]*16,TOP+ys[-1]*16+16
    box(c.back,x0-26,y1+0,x1-x0+52,y1-y0+22,("550000","550000","AA0000"))           # a red tent over the seats
    for i in range(x0-26,x1+26):
        for j in range(y0-24,y1):
            if (i-x0)%12<3 and 0<=j:c.back[j,i]=[*H("AA5500" if (i-x0)%12 else "FFAA00"),255]
    px=c.px[y0:y1,x0:x1];gy=list(np.unique(c.st.pix[41]));cy=[v for v in np.unique(c.st.pix[75])];q=enh(px,c.st.pal,gy,c.rng);q[np.isin(px,cy)&(np.mgrid[y0:y1,x0:x1][0]>=TOP+2*16-8)]=0;q[~z[(y0-TOP)//16:(y1-TOP)//16,x0//16:x1//16].repeat(16,0).repeat(16,1)]=0;put(c.back,q,x0,y0)
    k=np.zeros((PH,c.w),bool);k[y:y+h,x:x+w]=m.repeat(16,0).repeat(16,1);k&=((P==[170,255,255]).all(2)|(P==[85,170,255]).all(2))
    ys=np.flatnonzero(k.any(1))
    if len(ys):
        t,bt=ys[0],ys[-1]+1
        for j in range(t,bt):c.back[j,x-4:x+w+4]=[*H("FFFFFF" if j<t+2 else "FFFFAA" if j<t+4 else "FFAA00" if j%2 else "AA5500"),255]
def garland(c,x,y,w):
    hs,am=sway(c);r=c.rng
    for i in range(w):
        yy=int(y+3+np.sin(np.pi*(i+.5)/w)*9)
        for j in range(-2,4):
            if r.random()<.86:hs[yy+j,x+i]=[*H(("AAFF55","55AA00","55AA00","005500")[int(np.clip(j+2+r.integers(-1,2),0,3)) if j<2 else 3]),255];am[yy+j,x+i]=1 if 8<i<w-8 else 0
        if r.random()<.12:hs[yy,x+i:x+i+2]=[*H(["FF5555","FFFFFF","FFFF55"][int(r.integers(3))]),255]
    for X in(x-1,x+w-3):
        for j in range(17):
            for d in range(4):hs[y+j,X+d]=[*H("FFAA00" if j<3 else ("FF5555","FF0000","AA0000","AA0000")[d]),255];am[y+j,X+d]=j//7
def panel(c,x,y,w,h):
    "a gilded relief"
    r=c.rng;box(c.back,x,y+h,w,h,("AA5500","FFAA00","FFFF55"));box(c.back,x+2,y+h-2,w-4,h-4,("550000","550000","AA5500"));cx=x+w//2
    for s in(-1,1):
        for q in range(3):
            for t in np.arange(0,1,.02):
                an=t*4.6+q;R=(1-t)*5.2+.6;X=cx+s*(5+q*9+np.cos(an)*R);Y=y+h/2+np.sin(an)*R*.9
                if x+3<X<x+w-3 and y+2<Y<y+h-2:c.back[int(Y),int(X)]=[*H("FFFF55" if t<.5 else "FFAA00"),255]
    for j in range(-4,5):
        n=3-abs(j)//2
        for i in range(-n,n+1):c.back[y+h//2+j,cx+i]=[*H("FFFFFF" if i+j<-2 else "FFFF55" if i<1 else "FFAA00"),255]
def moulding(c):
    "edges of the balustrade: a line of light on top, a shadow under it"
    k=c.up(np.isin(c.m,[b for b,n in c.st.wall.items() if n=="marble"]))
    t=k&~np.roll(k,1,0);t[:2]=False
    for d,co in((0,"FFFFFF"),(1,"FFFFFF"),(2,"AAAAFF"),(3,"5555AA"),(4,"AAAAAA")):q=np.roll(t,d,0)&k;c.back[q,:3]=H(co)
    b=k&~np.roll(k,-1,0)
    for d,co in((0,"000055"),(1,"5555AA"),(2,"FFFFFF"),(3,"FFFFFF"),(4,"AAAAFF")):q=np.roll(b,-d,0)&k;c.back[q,:3]=H(co)
def band(c):
    "a painted frieze under the balustrade"
    k=c.up(np.isin(c.m,(1,4)));Y,X=np.mgrid[:PH,:c.w];t=TOP+5*16
    if not k.any():return
    t=int(np.flatnonzero(k.any(1))[0])
    for d,co in((0,"550000"),(1,"FFAA00"),(2,"FFFF55"),(3,"AA5500"),(12,"AA5500"),(13,"FFFF55"),(14,"FFAA00"),(15,"550000")):c.back[t+d,k[t+d],:3]=H(co)
    M=["..####..","..#.....","..#.###.","..#...#.","..#####.",".......","#######."]
    for i in range(c.w):
        for j,l in enumerate(("#######.","#.....#.","#.###.#.","#.#...#.","#.#####.","#.......","########")):
            if l[i%8]=="#" and k[t+4+j,i]:c.back[t+4+j,i,:3]=H("FFFFAA")
def d0(c):
    r=c.rng;moulding(c);band(c);m=c.m
    for j in range(10):
        i=0
        while i<m.shape[1]:
            b=int(m[j,i])
            if b in(13,):                                  # a garland between two tassels
                e=i
                while e+1<m.shape[1] and int(m[j,e]) not in(21,):e+=1
                garland(c,i*16+9,TOP+j*16+1,(e-i)*16-2);i=e+1;continue
            if b==26:
                e=i
                while e+1<m.shape[1] and int(m[j,e]) not in(30,):e+=1
                panel(c,i*16+7,TOP+j*16-1,(e-i)*16+2,25);i=e+1;continue
            i+=1
    ends(c);P=np.isin(m,(85,86));busy=[]
    for j in range(4):
        x=4+j*5
        while x<c.w-12:
            y=TOP+j*16+2
            if all(P[j,min(m.shape[1]-1,(x+d)//16)] for d in(2,9)):
                n=int(r.integers(12));c.movers.append(mover("fan%d"%n,3,0,1.,x+r.uniform(-1,1),y,r.uniform(.05,.12),1,1.3,.0,r.uniform(0,6),0,ticks=int(r.integers(9,34)),swing=0,turned=int(r.integers(0,2))));x+=int(r.integers(12,16))
            else:x+=6
    for i in range(m.shape[1]):                            # flags on the towers between the stands
        if m[0,i]==45:item(c,"flag",i*16+10,3,num("redflag" if (i//8)%2 else "blueflag"),0)
    SKYBIRDS(c,3,"dove",(24,44),3);c.movers+=[mover("dove",0,1,1.,k*330,34+k*9,(.7+.1*k)*(-1)**k,c.w+300.,7,.05,k,ticks=5) for k in range(4)]
    c.swarms=[swarm(26,2,1,("FF5555","FFFFFF","FFAAAA"),.18,.30,12,.03),swarm(14,5,1,("FFFFAA","FFAA55"),1.0,.02,5,.03)]
STYLES={0:s0};DRESS={0:d0};BACKS={A:("arena",) for A in range(3)}
def l_arena(b):b["movers"]=clouds(4,0,.02,(4,40),(.05,.10),True,61)+flock("speck",6,0,.05,(10,40),.4,62)
LIFE=dict(arena=l_arena)
