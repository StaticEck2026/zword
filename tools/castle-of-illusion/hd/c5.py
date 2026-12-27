"""Level 6: Mizrabel's castle."""
from base import *
from draw import *
import back2
TEALS=[11,16,17,18,19,93,94,95,96,97];SHW=[13,14,15,51,87,88,89,90];WALL=[12]+list(range(1,10))+SHW;COLM=[26,27];WIN=list(range(28,40));DOOR=[61,62,63,64];BALC=[21,22,23,24,25,59,60,84,85,86];LAD=[20,91];OOZE=[50,80];WATER=[0,57]
STONE=("000055","005555","00AAAA","55FFAA","FFFFFF");PURP_=("000000","000055","5500AA","5555AA","AAAAFF")
def ashlar(S,r):
    "big dressed blocks, chipped, with moss and glints"
    o=brick(S,r,("000055","005555","55AAAA","AAFFFF","FFFFFF"),21,15,60.,.40,moss=.35,base=.46);h,w=S.shape;n=noise((h,w),r,.8);d=depth(S,1);k=S&(n>2.05);o[k,:3]=H("FFAAAA");k=S&(n<-2.0);o[k,:3]=H("005555");return o
def purple(S,r):
    o=brick(S,r,("000000","000055","5500AA","5555AA","AA55FF"),16,8,300.,.05,moss=.0,base=.40);h,w=S.shape;n=noise((h,w),r,(5,9));k=S&(n>1.1)&(o[...,:3]==H("5500AA")).all(2)&(by(h,w)<.6);o[k,:3]=H("550055");return o
MATS=dict(stone=ashlar,purple=purple)
def mk(n):
    w=n==1
    st=Style(5,n,sky=[99],water=WATER if w else [],wall={"purple":WALL+COLM+WIN+DOOR+BALC+LAD+OOZE+[78]+([] if w else WATER)},solid={"stone":TEALS},live={78:"castlestone"},mats=MATS,fringe={"rubble":[16,18,11,93,95],"moss":[17,97]},seed=76,name="castle",holes=((70,170),(17,27),(26,38),1,1))
    st.amount=.10;st.number=n;return st
STYLES=[mk(0),mk(1)];style=lambda A:STYLES[int(A in(4,))]
MARB=("000055","5555AA","AAAAAA","FFFFFF","FFFFFF");GILT=("550000","AA5500","FFAA00","FFFF55","FFFFAA")
def column(c,x,y0,y1,bot,top):
    "a fluted column with a gilded capital"
    q=Cv(44,y1-y0);h=q.h;Y,X=np.mgrid[:h,:44];u=(X-21.5)/14.;k=abs(u)<=1;fl=np.cos(np.arcsin(np.clip(u,-1,1))*7.);l=.20+np.sqrt(np.clip(1-u*u,0,1))*.40-u*.42+fl*.15+noise((h,44),G(x),(9,1.2))*.03+(by(h,44)-.5)*.14
    q.a[k,:3]=np.stack([H(z) for z in MARB])[np.digitize(l,(.16,.42,.70,1.2))][k];q.a[k,3]=255;q.flat(k&(abs(u)>.94),"000055")
    r=G(x+7)
    for _ in range(h//40):                                   # cracks
        cx,cy=r.uniform(11,30),r.uniform(20,h-30)
        for j in range(int(r.uniform(6,16))):
            cx+=r.uniform(-1.4,1.4);yy=int(cy+j)
            if yy<h:q.a[yy,int(np.clip(cx,9,34))]=[*H("5555AA"),255]
    if top:
        q.puff(q.rect(6,0,38,6,1),GILT,3,out="550000");q.puff(q.rect(8,6,36,11,2),MARB,3,out="000055")
        for i in(12,21.5,31):q.puff(q.disc(i,12,3.4),GILT,3,out="550000")
    if bot:q.puff(q.rect(5,h-7,39,h+3,1),MARB,4,out="000055");q.puff(q.rect(7,h-13,37,h-7,2.5),GILT,3,out="550000");q.puff(q.rect(8,h-16,36,h-13,1),MARB,2,out="000055")
    put(c.back,q.a,x-6,y0)
def window(c,x,y,w,h):
    "a barred window in a frame of rough violet stone"
    q=Cv(w+8,h+10);W,HH=q.w,q.h;yy,xx=np.mgrid[:HH,:W];r=G(x*3+y);i=(q.rect(12,24,W-12,HH-13)|q.ell(12,9,W-12,42));B=("000055","5555AA","AAAAFF","FFFFFF","FFFFFF")
    for k in range(6):                                        # stones at the sides
        for sx in(3,W-14):t=22+k*8.5;q.puff(q.rect(sx+r.uniform(-1.5,0),t,sx+11+r.uniform(0,1.5),t+8.2,2),B,3.5,out="000055",grain=.12) if t<HH-12 else None
    for k in range(7):a=np.pi*(1+k/6.);q.puff(q.disc(W/2+np.cos(a)*(W/2-9),27+np.sin(a)*19,5.6),B,4,out="000055",grain=.12)
    q.puff(q.rect(0,HH-13,W,HH-4,2),B,4,out="000055",grain=.12);q.puff(q.poly((W/2-6,2),(W/2+6,2),(W/2+4,14),(W/2-4,14)),GILT,4,out="550000")
    q.a[i]=0;e=i&~binary_erosion(i);
    for t in np.linspace(12,W-12,5)[1:-1]:q.puff(i&(abs(xx-t)<1.6),STEELR,1.6)
    for t in range(30,HH-13,14):q.puff(i&(abs(yy-t)<1.4),STEELR,1.4)
    q.flat(e&(xx<W/2),"000000");x0,y0=x-4,y-4;ys=slice(max(0,y0),min(PH,y0+HH));xs=slice(max(0,x0),x0+W);qq=q.a[ys.start-y0:ys.stop-y0,xs.start-x0:];ii=i[ys.start-y0:ys.stop-y0,xs.start-x0:];qq=qq[:,:c.w-xs.start];ii=ii[:,:c.w-xs.start];xs=slice(xs.start,xs.start+qq.shape[1]);free=~c.S[ys,xs];v=c.back[ys,xs];z=c.zone[ys,xs];v[ii&~(qq[...,3]>0)]=0;z[ii]=c.nightzone;f=qq[...,3]>0;v[f]=qq[f]
    item(c,"beam",x+w//2-10,y+12,24)
def dooroak(c,x,y,w,h,r):
    q=Cv(w+22,h+14);W,HH=q.w,q.h;yy,xx=np.mgrid[:HH,:W];o=q.rect(1,30,W-1,HH)|q.ell(1,0,W-1,58);i=q.rect(11,32,W-11,HH)|q.ell(11,10,W-11,52);B=("000055","5555AA","AAAAFF","FFFFFF","FFFFFF")
    for k in range(9):
        a=np.pi*(1+k/8.);q.puff(q.disc(W/2+np.cos(a)*(W/2-6),30+np.sin(a)*24,6.4)&~i,B,4,out="000055",grain=.1)
    for t in range(30,HH,9):
        for sx in(0,W-11):q.puff(q.rect(sx,t,sx+11,t+8.4,1.5)&~i,B,3.5,out="000055",grain=.1)
    q.puff(i,("000000","550000","AA5500","FF5500","FFAA55"),6,out="000000",grain=.10)
    for t in np.arange(11,W-11,5.4):q.flat(i&(abs(xx-t)<.55),"550000")
    q.flat(i&(abs(xx-W/2)<1),"000000")
    for t in(24,HH-14):
        for s in(-1,1):q.puff(i&(abs(yy-t)<2)&((xx-W/2)*s>3),STEELR,2,out="000000");q.flat(q.disc(W/2+s*6,t,1),"FFFFFF")
    for s in(-1,1):q.puff(q.disc(W/2+s*4,HH-26,2.2),GOLD,2,out="550000")
    q.flat(q.poly((W/2-5,14),(W/2+5,14),(W/2,19)),"FFFF55");put(c.back,q.a,x-11,y-14)
def balcony(c,x,y,w,h,ytop):
    "gilded balustrade under heavy curtains"
    q=Cv(w,h+(y-ytop));o=y-ytop;Y,X=np.mgrid[:q.h,:w]
    # dark of the room behind, curtains at both sides
    if o>10:
        q.puff(q.rect(9,0,w-9,o+8),("000000","000000","550000","550000","AA0000"),30,out=None,hard=.7)
        for s in(0,1):
            for k in range(5):
                xx=9+k*5.2 if s==0 else w-9-(k+1)*5.2;hh=o+6-k*k*1.1;q.puff(q.rect(xx,-4,xx+6,hh,2),("550000","AA0000","FF0000","FF5555","FFAAAA"),3.4,out="550000")
            tx=22 if s==0 else w-22;q.puff(q.ell(tx-15,o*.52,tx+13,o*.52+5),GILT,2.5,out="550000")
        for k in range(int((w-10)//13)+1):q.puff(q.ell(4+k*13,-8,20+k*13,13),("550000","AA0000","FF0000","FF5555","FFAAAA"),6,out="550000");q.flat(q.ell(5+k*13,8,18+k*13,11.4)&(Y%2==0),"FFFF55")
        for sx in(3,w-9):q.puff(q.rect(sx,0,sx+6,o+10),MARB,3,out="550000");q.puff(q.rect(sx-1,o*.5,sx+7,o*.5+4,1),GILT,2,out="550000")
    q.puff(q.rect(0,o+0,w,o+6,2),GILT,3,out="550000")
    for i in np.arange(8,w-8,8.):q.puff(q.rect(i-1,o+6,i+1.6,o+22),GILT,1.6,out=None);q.puff(q.ell(i-3,o+9,i+3.4,o+18),GILT,3,out="550000")
    q.puff(q.rect(0,o+20,w,o+26,1.5),GILT,3,out="550000");q.puff(q.rect(3,o+26,w-3,o+h-3),("550000","AA5500","AA5500","FFAA00","FFFF55"),7,out="550000",grain=.05)
    for i in range(10,w-16,16):k=q.rect(i,o+29,i+11,o+h-6,1.5);q.puff(k,GILT,2.4,out="AA5500");q.flat(q.star((i+5.5),o+(23+h)/2,3.4,.4,4),"AA0000")
    q.puff(q.rect(0,o+h-5,w,o+h,1),GILT,2.4,out="550000")
    for sx in(0,w-9):q.puff(q.rect(sx,o-2,sx+9,o+h),GILT,4,out="550000");q.puff(q.disc(sx+4.5,o-5,4.6),GILT,4,out="550000")
    put(c.back,q.a,x,ytop)
def ghost(f):
    q=Cv(18,24);t=f*np.pi/2;Y,X=np.mgrid[:24,:18];m=q.ell(2,1,16,17)|(q.rect(2,9,16,21)&(Y<18.5+2.4*np.sin(X*1.25+t)));q.puff(m,("000055","5500AA","5555AA","5555AA","AAAAFF"),6,out=None);q.a[m&((X+Y)%2==0)&(Y>7)]=0;q.flat(q.ell(5,6,8,10)|q.ell(10,6,13,10)|q.ell(7,12,11,15),"000055");return q.a
add("spook",*[ghost(f) for f in range(4)])
def armour():
    q=Cv(26,50);S_=("000000","555555","AAAAAA","FFFFFF","FFFFFF");q.puff(q.rect(4,44,22,50,1),MARB,3,out="000055")
    for s in(-1,1):q.puff(q.rect(13+s*4-2.6,28,13+s*4+2.6,45,1.5),S_,2.6,out="000000");q.puff(q.ell(13+s*8-3,13,13+s*8+3,30),S_,3,out="000000")
    q.puff(q.ell(6,11,20,31),S_,6,out="000000");q.puff(q.rect(7,27,19,31,1),GOLD,2,out="000000");q.puff(q.ell(7.5,1,18.5,14),S_,5,out="000000");q.flat(q.rect(9,6,17,8),"000000");q.puff(q.poly((12,2),(14,2),(16,-3),(8,-2)),RED,2);q.puff(q.rect(23,2,25,48),BRN,1);q.puff(q.poly((24,-1),(26,6),(22,6)),STEELR,2);return q.a
def urn(cols):
    q=Cv(26,36);q.puff(q.rect(5,31,21,36,1),MARB,3,out="000055");q.puff(q.ell(3,7,23,30),cols,8,out=cols[0]);q.puff(q.rect(9,27,17,32,1),GOLD,2,out="550000");q.puff(q.rect(8,3,18,9,1),cols,4,out=cols[0]);q.puff(q.rect(6,0,20,4,1.5),GOLD,2,out="550000")
    for s in(-1,1):e=q.ell(13+s*10-4,8,13+s*10+4,19)&~q.ell(13+s*10-2,10,13+s*10+2,17);q.puff(e,GOLD,1.6,out="550000")
    q.flat((q.a[...,3]>0)&(abs(np.mgrid[:36,:26][0]-17)<1.6)&(abs(np.mgrid[:36,:26][1]-13)<9),"FFAA00");return q.a
def candelabra():
    q=Cv(30,46);q.puff(q.rect(13.5,10,16.5,42),GOLD,2,out="550000");q.puff(q.ell(7,40,23,46),GOLD,3,out="550000");q.puff(q.disc(15,26,3),GOLD,3,out="550000");q.puff(q.line([(4,12),(6,19),(15,21),(24,19),(26,12)],2.4),GOLD,1.5,out="550000")
    for x in(4,15,26):q.puff(q.rect(x-2,4 if x!=15 else 0,x+2,12),CREAM,2,out="AA5500")
    return q.a
def tapestry(r,h=70,col=None):
    C_=col or [RED,BLUE,PURP,GREEN][int(r.integers(4))];w=34;q=Cv(w,h);Y,X=np.mgrid[:h,:w];m=q.rect(3,4,31,h)&(Y<h-9+8*(1-abs(X-17)/14.));l=q.puff(m,C_,9,out=C_[0],grain=.05);e=m&~binary_erosion(m,iterations=2);q.flat(e&(Y>5),"FFAA00");q.flat(e&(Y>5)&((X+Y)%3==0),"FFFF55")
    k=int(r.integers(3))
    if k==0:q.puff(q.star(17,h*.42,9),GOLD,4,out="550000")
    elif k==1:q.puff(q.poly((9,h*.52),(8,h*.32),(13,h*.42),(17,h*.28),(21,h*.42),(26,h*.32),(25,h*.52)),GOLD,4,out="550000")
    else:q.puff(q.disc(17,h*.42,8.6)&~q.disc(21,h*.38,7.6),GOLD,4,out="550000")
    for t in(h*.68,h*.14):q.flat(m&(abs(Y-t)<.6)&(X>4)&(X<29),"FFFF55")
    q.puff(q.rect(0,1,w,5,1.5),GOLD,2,out="550000");return q.a
def portrait(r,k):
    "old pictures in heavy frames: a moonlit tower, a stormy sea, a rose"
    q=Cv(34,40);q.puff(q.rect(0,0,34,40,2),GILT,4,out="550000");i=q.rect(5,5,29,35);q.flat(i,"000055")
    if k==0:q.puff(q.disc(22,13,4),CREAM,4,part=i);q.flat(i&q.poly((9,35),(9,18),(13,12),(17,18),(17,35)),"000000");q.flat(i&(np.mgrid[:40,:34][0]>30),"005500");q.flat(q.rect(12,21,14,24),"FFFF55")
    if k==1:
        Y,X=np.mgrid[:40,:34];q.flat(i&(Y>24+2*np.sin(X*.7)),"0055AA");q.flat(i&(abs(Y-24-2*np.sin(X*.7))<.8),"AAFFFF");q.puff(q.poly((10,22),(24,22),(21,26),(13,26)),BRN,2);q.puff(q.poly((17,9),(24,20),(17,20)),WHT,2);q.puff(q.poly((16,12),(11,20),(16,20)),WHT,2)
    if k==2:q.flat(q.line([(17,33),(17,20)],1.4),"00AA00");q.puff(q.ell(17,24,24,28),LEAFG,2);q.puff(q.disc(17,15,6),RED,5,out="550000");q.flat(q.line([(14,14),(17,17),(20,13)],1),"550000")
    return q.a
def gargoyle():
    q=Cv(26,24);S_=("000055","5555AA","AAAAFF","FFFFFF","FFFFFF")
    q.puff(q.poly((6,10),(0,0),(12,6)),S_,2,out="000055");q.puff(q.poly((20,10),(26,0),(14,6)),S_,2,out="000055");q.puff(q.ell(5,7,21,24),S_,6,out="000055");q.puff(q.disc(13,8,5.6),S_,5,out="000055");q.puff(q.poly((8,5),(7,-1),(11,3)),S_,1.6);q.puff(q.poly((18,5),(19,-1),(15,3)),S_,1.6);q.flat(q.disc(11,8,1.1)|q.disc(15,8,1.1),"FFFF00");return q.a
def dress(c):
    m=c.m;r=c.rng;c.nightzone=1 if c.st.number==1 or getattr(c.st,"backnight",0) else 2;Y,X=np.mgrid[:PH,:c.w]
    # shadows beside columns and under ledges
    k=c.up(np.isin(m,[13]))&c.wall;dn(c.back,k&(by(PH,c.w)<.55));k=c.up(np.isin(m,[14,51,87,88,89,90]))&c.wall;dn(c.back,k&(by(PH,c.w)<.26))
    for x in range(m.shape[1]-1):
        k=np.flatnonzero(m[:,x]==26)
        for z in np.split(k,np.flatnonzero(np.diff(k)>1)+1) if len(k) else []:column(c,x*16,0 if z[0]==0 else TOP+int(z[0])*16,TOP+(int(z[-1])+1)*16,True,z[0]>0)
    ww=set()
    for y,x in np.argwhere(np.isin(m,[28,29])):
        y0=y-(m[y,x]==29)
        if (x,y0) in ww or not(m[max(0,y0),x]==28 or y0<0):continue
        ww.add((x,y0));window(c,x*16,TOP+y0*16,48,64)
    for y,x in np.argwhere(m==61):dooroak(c,x*16,TOP+y*16,32,48,r)
    for y,x in np.argwhere(m==21):
        j=x
        while m[y,j] not in(84,):j+=1
        t=y
        while t>0 and m[t-1,x] in(59,60):t-=1
        balcony(c,x*16-3,TOP+y*16,(j+1-x)*16+2,48,0 if t==0 else TOP+t*16)
    for k,x,y,w,h in groups(m,LAD):y0=0 if y==0 else TOP+y*16-3;ladder(c.back,x*16,y0,16,TOP+(y+h)*16-y0,r,side=("550000","AA5500","FFAA00"),rung=("550000","FF5500","FFAA55","FFFFAA"))
    # the seething stuff in the pits: all of it, not only its skin
    for k,x,y,w,h in groups(m,OOZE):
        X0,Y0,W=x*16,TOP+y*16,w*16;o=Y0+7;yy,xx=np.mgrid[o:PH,X0:X0+W];n=noise((PH-o,W),r,(1.5,8));l=.62-(yy-o)/34.+n*.12;z=np.stack([H(q) for q in("550000","555500","AAAA00","FFAA00")])[np.digitize(l+(by(PH-o,W)-.5)*.24,(.18,.40,.66))];f=~c.S[o:,X0:X0+W];c.level[o:,X0:X0+W][f]=np.dstack([z,np.full(z.shape[:2],255,"u1")])[f];item(c,"surface",X0,o-1,W,8);c.zone[o:,X0:X0+W]=1
        for i in range(w//5+1):item(c,"smoke",X0+int(r.uniform(8,W-8)),o-2,0,1)
    if c.st.number==1:
        w_=np.isin(m,WATER)
        for x in range(m.shape[1]):
            for y in np.flatnonzero(m[:,x]==57):X0=x*16;c.zone[TOP+y*16:TOP+y*16+4,X0:X0+16]=1
        for y in range(10):
            row=m[y]==57
            if row.any():
                f=np.flatnonzero(row)
                for z in np.split(f,np.flatnonzero(np.diff(f)>1)+1):item(c,"surface",int(z[0])*16,TOP+y*16+4,len(z)*16,0)
        c.water=["water"]
    # furniture on free walls
    busy=np.isin(m,COLM+WIN+DOOR+BALC+LAD+TEALS+WATER+OOZE+[78]);last=-60;prev=-1
    for x in range(2,m.shape[1]-3):
        if x*16-last<76:continue
        f=~busy[:,x-1:x+3].any(1);y=np.flatnonzero(f)
        if len(y)<5:continue
        for z in np.split(y,np.flatnonzero(np.diff(y)>1)+1):
            if len(z)>=5 and c.wall[TOP+int(z[0])*16+6:TOP+int(z[0])*16+76,x*16-2:x*16+36].all():
                k=int(r.integers(4));k=(k+1)%4 if k==prev else k;prev=k;yy=TOP+int(z[0])*16
                if k<2:s=tapestry(r);put(c.back,s,x*16,yy+8);last=x*16
                elif k==2:put(c.back,portrait(r,int(r.integers(3))),x*16,yy+20);last=x*16
                else:c.items.append(("torch",x*16+16,yy+36,0,0,0));last=x*16
                break
    T=[(x,y) for x,y in tops(c.S,60)];Ts=set(T);used=[]
    KIT=[urn(BLUE),candelabra(),urn(RED),gargoyle()];doors=np.isin(m,DOOR+LAD+COLM+BALC+[78])
    for i in range(c.w//30):
        if not T:break
        x,y=T[int(r.integers(len(T)))];n=int(r.integers(4));s=KIT[n];h_,w_=s.shape[:2]
        if x<24 or x>c.w-24 or (x-w_//2,y) not in Ts or (x+w_//2,y) not in Ts or any(abs(x-u)<110 for u in used) or doors[max(0,(y-TOP)//16-3):(y-TOP)//16+1,max(0,x//16-1):x//16+2].any() or c.back[y-h_:y,x-w_//2:x+w_//2,3].min()==0:continue
        g.paste(c.back,s,x,y);used.append(x)
        if n==1:
            for d in(-11,0,11):item(c,"torch",x+d,y-(42 if d else 46)+3,7 if d else 3)
    ceiling(c,.012,lambda x,t:chain(c,x,t,int(r.integers(14,36))))
    ends(c);c.swarms=[swarm(12,1,1,("FFFFAA","AAAAFF","FFFFFF"),.05,.03,9,.02,.03,w=400.)]
    for i in range(c.w//330+1):c.movers.append(mover("bat",1,0,1.,80+i*320,46+i*23%50,.7+.1*(i%3),120,9,.07,i,ticks=4,turned=2))
def night():
    s=back2.nightsky(5,236,44,17,stars=140,stops=[(0,"000000"),(22,"000055"),(80,"0000AA"),(112,"5500AA"),(136,"5555AA")]);L_=[];a=blank(FW(.05,1536));peaks(a,152,(34,78),(30,60),60,("000000","000055","5555AA","5555AA"),4,foot=152);L_.append((.05,a));a=blank(FW(.14,1536));w=a.shape[1];r=G(7);x=14
    peaks(a,168,(14,36),(30,60),44,("000000","000000","000055","5500AA"),9,foot=168);c=Cv(1,1,a);c.w,c.h=w,PH
    while x<w-60:                                              # the other towers of the castle
        h=r.uniform(50,96);q=r.uniform(16,24);c.puff(c.rect(x,150-h,x+q,PH),("000000","000055","000055","5555AA","AAAAFF"),q*.5,out="000000");c.puff(c.poly((x-4,152-h),(x+q+4,152-h),(x+q/2,152-h-q*1.7)),("000000","550055","5500AA","AA55AA","FFAAFF"),6,out="000000");c.flat(c.rect(x+q/2,152-h-q*1.7-8,x+q/2+1,152-h-q*1.7),"5555AA")
        for _ in range(4):yy,xx=int(r.uniform(156-h,146)),int(r.uniform(x+3,x+q-5));c.flat(c.rect(xx,yy,xx+2,yy+4),"FFFF55" if r.random()<.7 else "FFAA00")
        c.puff(c.rect(x-14,150-h*.4,x+q+16,PH),("000000","000000","000055","000055","5555AA"),6,out="000000")
        for i in range(int(x-14),int(x+q+14),7):c.puff(c.rect(i,146-h*.4,i+4,151-h*.4),("000000","000055","000055","5555AA","5555AA"),2,out="000000")
        x+=r.uniform(70,150)
    L_.append((.13,a));L_.append((.22,back2.mist(150,6,("000055","5555AA"),5),.12));from c4 import SP as _
    return dict(sky=s,layers=L_,movers=[mover("bat",0,1,.1,k*150,40+k*13,.4,520,8,.05,k,ticks=5) for k in range(3)]+[mover("nightcloud%d"%(i%2),0,0,.02,i*170,28+i*29%60,.08+.02*i,760,turned=0,ticks=30) for i in range(3)],swarms=[])
def hall():
    "a row of arches, behind it the great hall with its lights"
    s=blank(320);s[...,3]=255;Ly=[];a=blank(FW(.10,1536));w=a.shape[1];Y,X=np.mgrid[:PH,:w];r=G(3);l=.42-abs(Y-90)/260.+noise((PH,w),r,(9,18))*.05
    for x in range(50,w,100):l+=.5*np.exp(-(((X-x)/22.)**2+((Y-88)/40.)**2))
    q=l+(by(PH,w)-.5)*.26;a[...,3]=255
    for t,k in((.24,"000055"),(.52,"5500AA"),(.74,"5555AA"),(.92,"AAAAFF")):a[q>t,:3]=H(k)
    c=Cv(1,1,a);c.w,c.h=w,PH
    for x in range(50,w,100):                                  # tall coloured windows
        i=c.rect(x-10,58,x+10,124)|c.poly((x-10,59),(x+10,59),(x,38));c.flat(binary_dilation(i,iterations=2),"000000")
        for j,yy in enumerate(range(38,124,11)):
            for k in range(2):c.flat(i&(Y>=yy)&(Y<yy+10)&((X>=x)==bool(k))&(X!=x),["AAAAFF","FF55FF","55AAFF","FFFF55","AA55FF","55FFAA"][(j*2+k+x//100)%6])
    for y in range(140,PH):c.flat((Y==y)&(((X+(y//5)*0)//14+(y-140)//5)%2==0),"000055");c.flat((Y==y)&(((X)//14+(y-140)//5)%2==1),"5555AA" if y<150 else "5500AA")
    Ly.append((.10,a));b,_=back2.arcade(FW(.26,1536),5,None,("000000","000055","5500AA","5555AA","AAAAFF"),40,150,(84,120),(16,24),11,7);w=b.shape[1];c=Cv(1,1,b);c.w,c.h=w,PH
    k=np.argwhere((b[100,:,3]>0)&(np.roll(b[100,:,3],1)==0))[:,0]
    Ly.append((.26,b));M=[mover("spook",0,1,.18,i*230,52+i*31%60,.3*(-1)**i,560,12,.03,i,ticks=10) for i in range(3)]+[mover("bat",0,1,.2,k_*170,38+k_*17,.6*(-1)**k_,520,9,.05,k_,ticks=4) for k_ in range(3)]
    return dict(sky=s,layers=Ly,movers=M,swarms=[swarm(16,2,1,("AAAAFF","FFFFAA"),.03,-.05,8,.02,.04,par=.3)])
def water():
    "a drowned cellar"
    a=blank(320);Y,X=np.mgrid[:PH,:320];n=noise((PH,320),G(1),(5,26))*3;k=sum((Y+n-t+(by(PH,320)-.5)*22>0).astype(int) for t in(60,96,132,168));a[...,:3]=np.stack([H(q) for q in("55AAFF","0055FF","0055AA","0000AA","000055")])[k];a[...,3]=255;b,_=back2.arcade(FW(.2,1024),9,None,("000055","0000AA","0055AA","0055FF","55AAFF"),70,166,(70,110),(14,22),12,8);w=b.shape[1];r=G(4)
    for x in range(4,w-4,3):
        if r.random()<.5:
            q=float(x);h=int(r.uniform(8,34))
            for j in range(h):
                q+=np.sin(j*.35+x)*.6;yy=PH-1-j
                if 0<=q<w-1:b[yy,int(q)]=[*H("00AAAA"),255];b[yy,int(q)+1]=[*H("005555"),255]
    e=blank(FW(.3,1024));w=e.shape[1];YY,XX=np.mgrid[:PH,:w];l=np.zeros((PH,w))
    for i in range(9):x=r.uniform(0,w);u=XX-x-YY*.4;l=np.maximum(l,np.clip(1-abs(u)/(6+YY*.10),0,1)*np.clip(1.1-YY/170.,0,1))
    e[(l*.6>by(PH,w)+.2)&(YY%2==0)]=[*H("55FFFF"),255]
    return dict(sky=a,layers=[(.2,b),(.3,e)],movers=[mover("fish%d"%(i%5),0,2,.5,i*97,96+i*23%70,.4*(-1)**i,560,5,.04,i) for i in range(7)]+[mover("jelly",0,1,.3,60+i*170,110+i*17,.12,520,10,.02,i,ticks=12) for i in range(2)],swarms=[swarm(20,2,2,("AAFFFF","FFFFFF"),.0,-.3,4,.04,par=.4)])
B=dict(castle=hall,night2=night,water=water)
def backs(A):return ("night2","water") if A==4 else ("castle","night2")
L.number()
