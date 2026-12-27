"""The corridors of the battle station: levels 14 and 15."""
from metal import *
from pack import *
import caves
def deep(w,h,r,C,lamps=("80d0ff","ff6040")):
    "an endless shaft: ribs, decks and lights in the distance, repeats sideways"
    M=Metal(w,h,3);a=M.mat(*C,n=9);M.fill(0,0,w,h,a,.30)
    for x in range(0,w,96):
        M.add(x+30,0,36,h,.10);M.pipe(x+14,-4,x+14,h+4,7,a,.42,.30,rings=48);M.pipe(x+84,-4,x+84,h+4,4,a,.36,.22,rings=32)
        for y in range(-8,h,64):M.plate(x+33,y+4,30,56,a,.36,.07,True,3)
        for y in range(10,h,16):
            for q in range(3):
                if r.random()<.42:M.fill(x+38+q*8,y,3,2,a,.80 if r.random()<.7 else .97)
    for y in range(24,h,128):
        M.fill(0,y,w,13,a,.20);M.add(0,y,w,1,.30);M.add(0,y+1,w,1,.12);M.add(0,y+12,w,1,-.12)
        for x in range(4,w,12):M.add(x,y+4,7,5,.10)
    M.grime(k=.03);M.l=np.clip(M.l,.02,.99);p=Pic(w,h);M.paint(p,.6)
    for _ in range(w*h//9000):
        x,y=int(r.integers(4,w-4)),int(r.integers(4,h-4));shine(p,x,y,9,lamps[r.integers(len(lamps))],1,1,.7);p.c[y,x]=hx(lamps[0])
    return p.c
def lift_box(M,x,y,up,Y,W,K):
    "the cab of a lift: warning stripes around a lit door with its arrow"
    M.plate(x,y,32,48,Y,.60,.2)
    u,v=np.meshgrid(np.arange(32),np.arange(48));st=((u+v*(1 if up else -1))%10<5)&((u<6)|(u>25)|(v<6)|(v>41))&(u>0)&(u<31)&(v>0)&(v<47)
    a,b,c,d=M.box(x,y,32,48);M.m[b:d,a:c][st]=K;M.l[b:d,a:c][st]=.25
    M.sunk(x+6,y+6,20,36,W,.70,.25);M.fill(x+8,y+8,16,32,W,.78);M.add(x+8,y+8,16,6,.12);M.add(x+15,y+8,1,32,-.30);M.add(x+16,y+8,1,32,.10)
    for j in range(7):
        k=j if up else 6-j;M.fill(x+16-1-k,y+18+j,2*k+2,1,K,.22)
    M.fill(x+13,y+(25 if up else 12),6,6,K,.22)
    for i in range(3):M.fill(x+9+i*5,y+36,3,2,Y,.8)
def corridor(l):
    L=lev(l);k=kinds(L);m=L["m"];h,w=L["h"]*32,L["w"]*32;r=G(l);sol=up8(k==1);M=Metal(w,h,l)
    S=M.mat("0c0e16","1e222e","363c4a","555e6c","7c8894","a8b4bc","e4ecf0",n=9);D=M.mat("08080e","14141e","262834","3a3e4c","565c6c","8088a0",n=8);V=M.mat("0c0818","241440","402468","64388c","9060b4","c49cdc","f8ecff",n=9);Y=M.mat("301404","704008","b87814","f0b428","ffe880",n=7);W=M.mat("20242c","606870","a8b0b8","e0e8ec","ffffff",n=8);K=M.mat("000004","101018","28283a",n=5);B=M.mat("020818","0a2850","1868b0","48b8f8","c8f4ff",n=8);T=M.mat("080c14","182434","2c4458","48708c","70a4c0",n=8)
    plainb=set((4,6,7,8,0xb,0xc,0x33,0x34,0x35,0x36,0x37,0x31,0x2a,0x2c)) if l==14 else {4,6,7,8,0xb,0xc}
    shaft={9,0x1e,0x23,0x26,0x28,0x29,0x2f};lift=({0xf:0,0x11:1});door={0x10,5,0x38,0x14}
    con={0xd,0xe,0xa} if l==15 else set();void={0};solidb={1,2,3,0x12,0x13}
    wall=~np.isin(m,list(shaft|set(lift)|door|con|void|solidb));wall|=np.isin(m,[0x38,0x10])
    # --- the wall: tall panels, one or two per column of blocks
    kind={}
    for b in np.unique(m):
        v=L["im"]
    lit={0x19,0x1b};rib={0x22,0x24,0x27,0x2e,0x3d,0x17,0x18,0x42};gre={0x16,0x1f,0x3a,0x3c,0x25,0x15,0x40,0x44};slot={0x1d,0x30,0x3b,0x2b,0x32,0x20,0x7,0x36,0x2c}
    on=lambda x,y,q:(x*7+y//20*3+(x*x+y//20*5+q)%11)%4==0 or x%3==0
    for x,y,n in runs(wall,True):
        ids=m[y:y+n,x];X0,Y0,H=x*32,y*32,n*32;t="lit" if np.isin(ids,list(lit)).any() else "rib" if np.isin(ids,list(rib)).any() else "gre" if np.isin(ids,list(gre)).any() else "slot" if np.isin(ids,list(slot)).any() else "plain"
        M.fill(X0,Y0,32,H,D,.30);M.plate(X0,Y0,32,H,S,.46+(x%3)*.03,.15,True,0,.12)
        if t=="lit":
            M.sunk(X0+5,Y0+4,22,H-8,D,.22);
            for yy in range(Y0+8,Y0+H-14,20):
                for q in(9,18):M.lamp(X0+q,yy,5,16,W if on(x,yy,q) else B,.56 if on(x,yy,q) else .13)
                M.add(X0+6,yy+17,20,1,.18)
            for yy in range(Y0+16,Y0+H-8,60):None
        elif t=="rib":
            yy=Y0+3
            while yy<Y0+H-6:
                q=min(int(r.integers(18,40)),Y0+H-4-yy);M.plate(X0+3,yy,26,q,S,.50+r.uniform(-.05,.06),.16,True,3)
                if q>14:
                    if r.random()<.55:M.vent(X0+7,yy+4,18,min(q-8,11),D)
                    else:
                        for j in range(3):M.fill(X0+7+j*7,yy+q//2-1,4,3,(Y,B,W)[int(r.integers(3))] if r.random()<.5 else D,.8)
                yy+=q+1
        elif t=="gre":
            M.sunk(X0+3,Y0+4,12,H-8,D,.30);M.pipe(X0+7,Y0+5,X0+7,Y0+H-5,2.6,T,.55,.4,rings=26);M.pipe(X0+12,Y0+5,X0+12,Y0+H-5,1.7,S,.50,.3)
            yy=Y0+4
            while yy<Y0+H-8:
                q=min(int(r.integers(10,30)),Y0+H-4-yy);M.plate(X0+17,yy,12,q,S,.42+r.uniform(-.06,.12),.18);
                if q>12:M.fill(X0+20,yy+3,2,2,(B,Y,W)[int(r.integers(3))],.85);M.add(X0+23,yy+4,4,1,-.25);M.add(X0+20,yy+q-5,7,1,-.25)
                yy+=q
        elif t=="slot":
            yy=Y0+3
            while yy<Y0+H-6:
                q=min(int(r.integers(26,60)),Y0+H-3-yy);M.plate(X0+3,yy,26,q,S,.49+r.uniform(-.04,.05),.15,True,4)
                for j in range(6,min(q-6,18),4):M.add(X0+8,yy+j,16,2,-.28);M.add(X0+8,yy+j+2,16,1,.16)
                yy+=q+1
        else:
            yy=Y0+3
            while yy<Y0+H-6:
                q=min(int(r.integers(40,90)),Y0+H-3-yy);M.plate(X0+3,yy,26,q,S,.47+r.uniform(-.04,.05),.13,True,2);M.rivets(X0+3,yy,26,q,10,.16);yy+=q+1
        M.add(X0,Y0,1,H,-.2);M.add(X0+31,Y0,1,H,-.12)
    # tops of the walls: a dark gap with cables under each ceiling
    under=np.zeros_like(k==1);sc=k==1
    for x,y,n in runs(up32(wall)[::8,::8]&~sc&np.roll(sc,1,0)):
        X0,Y0,N=x*8,y*8,n*8;M.fill(X0,Y0,N,12,K,.35);M.pipe(X0,Y0+3,X0+N,Y0+3,2,D,.6,.35,rings=40);M.pipe(X0,Y0+8,X0+N,Y0+8,3,T,.42,.35,rings=64);M.fill(X0,Y0+12,N,1,S,.75);M.fill(X0,Y0+13,N,1,S,.28)
    # foot of the walls: a lit skirting
    for x,y,n in runs(up32(wall)[::8,::8]&~sc&np.roll(sc,-1,0)):
        X0,Y0,N=x*8,y*8+8,n*8;M.fill(X0,Y0-9,N,9,D,.30);M.add(X0,Y0-9,N,1,.32);
        for q in range(X0+3,X0+N-6,16):M.fill(q,Y0-6,9,2,W,.92);M.fill(q,Y0-4,9,1,W,.45)
    M.shade(sol,22,.30)
    # shafts: dark, with a light on their left side and rails
    for x,y,n in runs(np.isin(m,list(shaft|set(lift)|{0x12,0x13})),True):
        X0,Y0,H=x*32,y*32,n*32;M.fill(X0,Y0,32,H,K,.35);M.fill(X0,Y0,2,H,B,.25)
        for q,v in((2,.55),(3,.80),(4,.97),(5,.97),(6,.75),(7,.45),(8,.28)):M.fill(X0+q,Y0,1,H,B,v)
        for q in(14,26):M.fill(X0+q,Y0,2,H,D,.55);M.add(X0+q+1,Y0,1,H,-.25)
        for yy in range(Y0+4,Y0+H,16):M.fill(X0+12,yy,18,2,D,.40);M.add(X0+12,yy+1,18,1,-.2);M.fill(X0+1,yy,8,1,B,.35)
        for yy in range(Y0+20,Y0+H,48):M.glow.append((X0+5,yy,26,"40b0ff",3,40))
    for b,up in((0x23,0),(0x29,1)):
        for y,x in np.argwhere(m==b):
            X0,Y0=x*32,y*32;M.plate(X0+7,Y0+14,20,17,D,.35)
            for q in range(4):M.fill(X0+9+q*4,Y0+17,3,2,Y,.9)
            for j in range(4):
                q=j if up else 3-j;M.fill(X0+17-q-1,Y0+22+j,2*q+2,1,Y,.92)
    for y,x in np.argwhere(np.isin(m,list(lift))):lift_box(M,x*32,y*32,lift[int(m[y,x])],Y,W,K)
    # doors to the next part
    for y,x in np.argwhere(np.isin(m,list(door))):
        if y+1<L["h"] and True:
            X0,Y0=x*32,y*32
            if m[y,x] in(0x10,0x38,0x14) :
                M.plate(X0,Y0+6,32,42,S,.62,.2,True,5);M.sunk(X0+4,Y0+10,24,38,K,.10);
                for j in range(5):M.add(X0+5+j,Y0+11,1,37,.30-j*.06)
                M.fill(X0+8,Y0+2,16,3,B,.95);M.glow.append((X0+16,Y0+26,26,"60c0ff",14,20))
    # consoles
    for y,x in np.argwhere(np.isin(m,[0xd,0xe]) if l==15 else np.zeros_like(wall)):
        X0,Y0=x*32,y*32;M.plate(X0,Y0,32,48,V,.42,.2,True,4);M.sunk(X0+5,Y0+6,22,9,K,.2);M.fill(X0+7,Y0+8,14,5,B,.55);M.fill(X0+7,Y0+9,9,1,B,.97);M.fill(X0+7,Y0+11,12,1,B,.9)
        for j in range(3):
            for i in range(4):M.fill(X0+6+i*5,Y0+19+j*4,3,2,(Y,B,W,V)[(i*3+j)%4],.9)
        M.disc(X0+16,Y0+37,6,D,.5);M.disc(X0+16,Y0+37,3,Y,.85);M.glow.append((X0+16,Y0+16,24,"e080ff",20,20))
    M.grime(k=.05)
    # --- solids: decks and pillars
    sm=k==1;dk=np.zeros_like(sol)
    for x,y,n in runs(sm):pass
    hv=np.zeros_like(sm)
    for x,y,n in runs(np.isin(m,[1,3]),True):
        if n>=1:hv[y*4:(y+n)*4,x*4:x*4+4]=True
    M.m[sol]=D;M.l[sol]=.3
    for (x,y,w_,h_) in rects(sm&~hv):
        X0,Y0,W0,H0=x*8,y*8,w_*8,h_*8;M.fill(X0,Y0,W0,H0,V,.36)
        for j in range(H0):
            v=(.86,.98,.70,.52,.50,.47,.44,.40,.22,.36,.34,.31,.28,.24,.20,.12)
            M.fill(X0,Y0+j,W0,1,V if j>2 else S,v[min(j,15)] if H0<=16 else .3)
        for q in range(X0-X0%32,X0+W0,32):
            if H0>16 and q>=X0:
                for yy in range(Y0,Y0+H0-16,32):M.plate(q,yy,32,min(32,Y0+H0-16-yy),V,.30,.10,True,3);M.rivets(q,yy,32,min(32,Y0+H0-16-yy),9,.12)
            M.add(q,Y0+3,1,H0-3,-.20);M.add(q+1,Y0+3,1,H0-3,.12);M.sunk(q+8,Y0+10,16,4,D,.20) if q>=X0 and q+24<=X0+W0 else 0
            if q>=X0 and q+24<=X0+W0:M.fill(q+10,Y0+11,5,2,B,.95)
    for (x,y,w_,h_) in rects(hv&sm):
        X0,Y0,W0,H0=x*8,y*8,w_*8,h_*8
        for q in range(X0,X0+W0,16):M.pipe(q+7.5,Y0,q+7.5,Y0+H0,8,V,.50,.48,rings=0)
        for yy in range(Y0-Y0%32+6,Y0+H0,64):
            if yy>=Y0:M.plate(X0,yy,W0,9,D,.52,.2);M.rivets(X0,yy,W0,9,6,.25)
    p=Pic(w,h);M.paint(p);O=Out(p);O.solid=(k==1)|(k==2)
    O.back(deep(768,max(300,int(216+(h-216)*.4)+8),r,("04060e","0a1020","141e36","203050","34486c","506c90","80b0d0","d0f0ff")),.4,.4)
    O.sprite("blink",[np.dstack([np.full((3,3,3),hx("ff5030"),"u1"),np.full((3,3),255,"u1")])]);O.sprite("g",[glow(36,"60b0ff")]);O.sprite("mote",motes(("405070","a0c0e0")))
    for y,x in np.argwhere(np.isin(m,[0x28,0x26])):
        if y%3==0:O.add("g",8,8,x*32+5-36,y*32-20,30.,60)
    for x,y,n in runs(np.isin(m,list(gre)),True):
        for q in range(0,n,2):O.add("blink",7,8,x*32+23,(y+q)*32+int(r.integers(8,24)),r.uniform(20,60),r.uniform(30,120))
    for _ in range(6):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(.02,.10),6,232.,.9)
    O.save(l);return p,O.far[0][0]
if __name__=="__main__":
    for l in map(int,sys.argv[1:]):
        p,fa=corridor(l);b=np.tile(fa,(-(-p.h//fa.shape[0]),-(-p.w//768),1))[:p.h,:p.w];p.im(b).save(HERE+"/../v/c%02d.png"%l)
