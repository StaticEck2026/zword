"""World 3: the swamp at dusk, the camp and the wood at night, the green castle."""
from things import *;from living import *;from w1 import runners,frontlayer,rockfront,ends,SKYBIRDS,drip,FORT
import back2 as B2,back1 as B1,w1;from w2 import icicles;B={k:B2.B[k] for k in("swamp","camp","nightcastle","thicket")};B["hall"]=B1.B["hall"];B["above"]=B1.B["above"]
sq=lambda r,m:(lambda S,g_:brick(S,g_,r,21,11,34.,.26,moss=m))
SW=dict(ground=lambda S,r:rock(S,r,("000000","000055","555555","5555AA","AAAAAA"),14,11,40.,.36),blue=sq(("000055","5555AA","5555AA","AAAAFF","FFFFFF"),.12),green=sq(("000055","005500","55AA55","AAFF55","FFFFAA"),.9),cave=lambda S,r:rock(S,r,("000000","000000","000055","005555","555555"),16,11,60.,.06,.9),pillar=lambda S,r:brick(S,r,("550000","AA5555","AA5555","FFAAAA","FFFFFF"),12,8,50.,.2,moss=.35))
MUD=[19,103,104,105,106,107]
s0=Style(3,0,sky=[24,4,5,6,20,21,22,26,27,28,29],wall={"cave":[23,50,51,52,53,101],"pillar":[65,66,67,68,69,96]},solid={"ground":[1,2,3,7,8,9,10,11,12,13,14,15,16,17,18],"blue":[54,55,60],"green":[64]},deco={"mudfall":[44,45,56,57,58,59],"mud":MUD,"tree":[31,32,33,34,35,36,37,38,39,40,41,42,43,82,98,48,49,85,88,89,90,91,92,93,94,95,99,100],"pot":[70,71,72,73],"dome":[76,77,78,79,80,102],"door":[63,74,75]},live={25:"swampstone"},mats=SW,caps={"swamp":[1,7,10,13,16,54],"moss":[64]},fringe={"swamp":[1,7,10,13,16],"moss":[54,55,60,64]},backs=("swamp","swamp","hall"),holes=((60,220),(26,44),(18,28),3),seed=7)
def leaf(S,r,c,X_=30.,Y_=20.):
    "a dense roof of leaves: big round clumps, each of small leaves"
    h,w=S.shape;P=np.stack(np.meshgrid(np.arange(-1,w/X_+2),np.arange(-1,h/Y_+2)),-1).reshape(-1,2).astype(float);P[:,0]+=(P[:,1]%2)*.5;P+=r.uniform(-.34,.34,P.shape);Y,X=np.mgrid[:h,:w];p=np.stack([(X+noise((h,w),r,3)*2).ravel()/X_,(Y+noise((h,w),r,3)*2).ravel()/Y_],1);d,i=cKDTree(P).query(p,k=1);u=(p-P[i]);big=(.62-u[:,0]*.62-u[:,1]*.9-d**2*.35).reshape(h,w)
    Q=np.stack(np.meshgrid(np.arange(-1,w/4.4+2),np.arange(-1,h/3.2+2)),-1).reshape(-1,2).astype(float);Q+=r.uniform(-.45,.45,Q.shape);q=np.stack([X.ravel()/4.4,Y.ravel()/3.2],1);e,j=cKDTree(Q).query(q,k=2);v=q-Q[j[:,0]];sm=(r.uniform(-.20,.20,len(Q))[j[:,0]]-v[:,0]*.12-v[:,1]*.22-.20*((e[:,1]-e[:,0])<.12)).reshape(h,w)
    return rgba(ramp(big+sm-np.clip((depth(S,1)-10)/90.,0,.22)+edges(S)*.6,list(c),(.10,.34,.60,.86),.2),S)
CA=dict(fence=lambda S,r:planks(S,r,("000000","550000","550000","AA5500","AA5500"),8,90,upright=True),logs=lambda S,r:planks(S,r,("550000","AA5500","AA5500","FFAA00","FFAA55"),13,60,upright=True),leafs=lambda S,r:leaf(S,r,("000055","0000AA","0055AA","0055FF","55AAFF")),dim=lambda S,r:leaf(S,r,("000000","000055","000055","0000AA","0055AA")))
SKY1=[1,84,85,86,12,13,14,16,30,31,40,44,47,55,60,65,68,69,70,71,73,74,75,80,81,82,83]
FENCE=[2,3,4,5,8,9,10,15,19,24,25,37,38,39]
base=dict(solid={"logs":[32,33,34,35,36],"leafs":[42,43,45,46,50,56,57,59,66,124,125,76,77,78,79]},live={11:"camp"},mats=CA,crisp=("fence","logs"),fringe={"straw":[32,33,34,35,36],"night":[42,43,45,46,50,56,57,59,66,124,125]},backs=("camp",))
MACH=[26,27,28,29,97,98,99,100,87,88,89,90,91,92,93,94,95,96,101,118,121];DRUM=[104,105,106,107,108,109,110,111,122,123]
s1=Style(3,1,sky=SKY1,wall={"fence~":FENCE,"fence":[0]},void=(),deco={"tower":[17,18,103],"tent":[20,21,22,23],"door":[112,113,114,115,116,117],"machine":MACH,"drum":DRUM},seed=8,**base)
s1b=Style(3,1,sky=SKY1,seed=9,**{**base,"backs":("thicket",)})
GC=dict(back=lambda S,r:brick(S,r,("000000","005500","555500","55AA55","AAAA55"),12,7,60.,.10,moss=.55),moss=lambda S,r:brick(S,r,("000000","555500","AAAA00","AAAA55","FFFFAA"),17,8,34.,.36,moss=.75),pillar=lambda S,r:rock(S,r,("000000","555500","AAAA55","FFFFAA","FFFFFF"),10,9,50.,.2))
WIN=[1,2,3,4,5,7,8,31,43,44,45,46,47,48,51,52,53,54,55,56,59,60,61,62,0]
s2=Style(3,2,sky=WIN,void=(),wall={"back":[6,9,10,11,18,64,34],"pillar":[32,33]},solid={"moss":[12,13,22,23,24,25]},deco={"spikes":[19],"spikesdown":[21],"jar":[27,28,29,30],"lattice":[35,40,41,42],"door":[14,15,16,17],"sconce":[63]},live={20:"grey"},mats=GC,fringe={"moss":[12,13,22,23,24,25]},backs=("nightcastle","nightcastle","hall"),seed=10)
s3=Style(3,3,sky=[42,8,11],wall={"outer":[43]},solid={"stone":[79,81],"slab":[48,49],"cloud~":[12,15,32]},deco={"door":[34,35,36,37,38,39]},mats=FORT,fringe={"tuft":[48,49,79,81]},backs=("above",),seed=11)
def pre2(c,S,Ls,Lw,idx):
    "windows: a frame of stone around every opening of the night"
    c.night=np.isin(Lw,(100,))&~S
s2.pre=pre2
def pre0(c,S,Ls,Lw,idx):
    "the grey between the leaves is no mud"
    m=c.m;t=np.isin(m,[b for b,q in c.st.deco.items() if q=="tree"]);L,n=label(m==19)
    for i in range(1,n+1):
        k=L==i
        if (binary_dilation(k)&t).any():m[k]=24;Lw[c.up(k)]=100
    k=np.isin(m,(44,45,56,57,58,59))&binary_dilation(t,np.ones((3,3)));m[k]=24;Lw[c.up(k)]=100
s0.pre=pre0
def pre1(c,S,Ls,Lw,idx):
    "a palisade has no holes: what shows the night inside it is closed"
    open_=(Lw==100)|((Lw==-1)&(Ls<0));L,n=label(open_)
    for i in range(1,n+1):
        k=L==i
        if not k[:TOP+40].any() and k.sum()<14*256:Lw[k]=idx["fence"]
    # and behind the night's black foot of the fence there is fence
s1.pre=pre1
@paints("mud")
def mud(c,m,x,y,w,h):
    k_=np.zeros((PH,c.w),bool);k_[y:y+h,x:x+w]=m.repeat(16,0).repeat(16,1);r=c.rng;Y,X=np.mgrid[:PH,:c.w];top=np.full(c.w,999)
    for q in range(x,x+w):z=np.flatnonzero(k_[:,q]);top[q]=z[0] if len(z) else 999
    n=noise((PH,c.w),r,(1.6,6))*.13+noise((PH,c.w),r,(5,16))*.12;l=.74-np.clip(Y-np.minimum(top,900)[None],0,70)/170.+n;o=ramp(l,("000000","000055","555500","555555","AAAA55"),(.02,.24,.54,.86),.3);c.level[k_,:3]=o[k_];c.level[k_,3]=255
    q=x;cells=c.up(np.isin(c.m,(103,105)))
    while q<x+w:
        if top[q]<PH and cells[top[q]+2,q]:
            e=q
            while e<x+w and top[e]==top[q] and cells[top[e]+2,e]:e+=1
            item(c,"surface",q,top[q],e-q,4);q=e
        else:q+=1
    # where it hangs from above it runs down
    f=k_&~np.roll(k_,-1,0);
    for q in range(x,x+w,1):
        if not cells[min(PH-1,top[q]+2),q] and top[q]<60 and r.random()<.08:
            b=np.flatnonzero(f[:,q])
            if len(b) and b[0]<PH-14:item(c,"drip",q,int(b[0]),PH-16,2)
@paints((3,0,"mudfall"))
def _(c,m,x,y,w,h):
    mud(c,m,x,y,w,h);k=m.repeat(16,0).repeat(16,1);key=c.key[y:y+h,x:x+w];v=c.level[y:y+h,x:x+w];q=k&key;v[q]=0
@paints((3,0,"tree"))
def _(c,m,x,y,w,h):
    b=c.m[(y-TOP)//16:(y+h-TOP)//16,x//16:(x+w)//16];tr=m&np.isin(b,(31,32,33,34,35,36,37,40,41,42,43,82,98,48,49));r=c.rng;L,n=label(tr,np.ones((3,3)));done=[]
    for i,o in enumerate(find_objects(L),1):
        q=L[o]==i
        if q.sum()<3:continue
        cx=x+(o[1].start+o[1].stop)*8;y0=y+o[0].start*16;y1=y+o[0].stop*16;tw=int((o[1].stop-o[1].start)*16*.72);leafy_=(m&~tr)[:o[0].stop].any() and y0<TOP+40
        if y0<=TOP+20:y0=-20
        t=g.bark(tw,y1-y0+3,r,flare=int(tw*.55),ramp=("000000","550000","AA5500","AA5555","FFAA55") if not r.random()<.4 else ("000000","000055","555500","AA5500","FFAA55"),knots=2);
        if y0>0:                                          # a broken trunk
            e=(noise((1,t.shape[1]),r,(0,1.4))[0]*3+5).astype(int)
            for j in range(t.shape[1]):t[:max(0,e[j]),j]=0
        g.paste(c.back,t,cx,y1+3);done.append((cx,y1,tw))
        for d in(-1,1):root(c,int(cx+d*tw*.3),int(max(8,y0+20)),int(r.integers(10,26)),("005500","55AA00","000000","55AA55","AAFF55"))
    lf=m&~tr
    if lf.any():
        L,n=label(lf|tr)
        for i,o in enumerate(find_objects(L),1):
            q=(L[o]==i)&lf[o]
            if not q.any():continue
            ys,xs=np.nonzero(q);x0,x1,yy=x+(o[1].start+xs.min())*16,x+(o[1].start+xs.max()+1)*16,y+(o[0].start+ys.max()+1)*16;H_=yy-y-o[0].start*16
            if done:yy=min(yy,int(max(b_[1] for b_ in done)*.50))
            if y+o[0].start*16<=TOP+4:
                ww=int((x1-x0)*1.25)+20;hh=yy+22;l=g.leaves(ww,hh,g.crownballs(ww,hh,r,int(ww/3.6),(.12,.2)),["000055","005500","55AA00","55AA55","AAFF55"],r,outline="000000",amb=-.1);l=l[hh-yy-6:] if hh-yy-6>0 else l;put(c.back,l[-(yy+4):],int((x0+x1)/2-ww/2),0)
            else:ww=x1-x0+8;hh=H_+6;put(c.back,g.leaves(ww,hh,g.crownballs(ww,hh,r,14),["000055","005500","55AA00","55AA55","AAFF55"],r,outline="000000"),x0-4,yy-hh+2)
def urn(w,h,r,cols,rim,iron=False):
    "a big round pot"
    a=np.zeros((h,w,4),"u1");Y,X=np.mgrid[:h,:w];cx=(w-1)/2;t=np.clip((Y-4)/(h-5.),0,1);half=np.where(Y<3,w*.36,np.where(Y<6,w*.29,(w/2-.6)*np.clip(np.sin(np.pi*(t*.86+.13))**.55,0,1)));u=(X-cx)/np.maximum(half,.5);m=abs(u)<=1
    l=np.sqrt(np.clip(1-u*u,0,1))*.55-u*.45-.25*t+.18+noise((h,w),r,1.3)*.05;l=np.where((Y<3),l+.18,l);l=np.where((Y==3)|(Y==6),l-.35,l);l=np.where((abs(Y-h*.5)<1.2)&~iron,l-.22+.4*((X//3)%2),l);l+=.5*np.exp(-(((X-cx+w*.2)/2.6)**2+((Y-h*.42)/2.6)**2));o=ramp(l,cols,(.10,.34,.62,.90),.22);a[m,:3]=o[m];a[m,3]=255;e=m&~np.pad(m,1)[1:-1,:-2];a[(m&(abs(u)>.93))]=[*H(cols[0]),255];return a
def pots(c,m,x,y,w,h,cols,iron,f=None):
    for j in range(0,m.shape[0]-1):
        for i in range(m.shape[1]-1):
            b=c.m[(y-TOP)//16+j,x//16+i]
            if m[j,i] and b==(70 if iron else 27):put(c.level,urn(32,32,c.rng,cols,None,iron),x+i*16,y+j*16);f and f(x+i*16+16,y+j*16+3)
@paints((3,0,"pot"))
def _(c,m,x,y,w,h):pots(c,m,x,y,w,h,("000000","000055","0000AA","5555AA","FFFFFF"),True,lambda X,Y_:item(c,"smoke",X-3,Y_,0,1))
@paints((3,2,"jar"))
def _(c,m,x,y,w,h):pots(c,m,x,y,w,h,("550000","AA5500","FFAA55","FFFF55","FFFFFF"),False)
@paints((3,0,"dome"))
def _(c,m,x,y,w,h):
    k=m.repeat(16,0).repeat(16,1)&~c.key[y:y+h,x:x+w];r=c.rng;Y,X=np.mgrid[:h,:w];ky=k.copy();ks=np.flatnonzero(ky.any(1));cx=np.nonzero(ky)[1].mean();u=(X-cx)/(w*.5);t=(Y-ks[0])/max(1,ks[-1]-ks[0]);l=.95-u*.5-t*.55+noise((h,w),r,1.5)*.05
    o=ramp(l,("550000","AA0000","FF5500","FFAA00","FFFF55"),(.12,.4,.7,.98),.2);a=np.dstack([o,np.where(k,255,0).astype("u1")])
    for _ in range(9):px,py,q=r.uniform(4,w-4),r.uniform(3,h-3),r.uniform(1.3,3);z=(((X-px)/q)**2+((Y-py)/(q*.75))**2<1)&k;a[z,:3]=H("FFFFAA");z2=z&~np.roll(np.roll(z,1,0),1,1);a[z&~np.roll(z,-1,0),:3]=H("FFAA55")
    put(c.level,a,x,y)
    for i in range(-5,6):                                 # the stalk below, into the mud
        for j in range(0,4):
            if y+h+j<PH:c.back[y+h+j,int(x+cx+i)]=[*H("FFFFAA" if i<1 else "AAAA55"),255]
@paints((3,1,"tower"))
def _(c,m,x,y,w,h):
    r=c.rng;a=c.back;w_=max(w,16);x0=x+w//2-10;y1=y+h
    for i in(0,18):
        for j in range(y-4,y1):a[j,x0+i:x0+i+3]=[[*H("AA5500"),255],[*H("550000"),255],[*H("000000"),255]]
    for j in range(y+2,y1,6):a[j,x0:x0+20]=[*H("AA5500"),255];a[j+1,x0:x0+20]=[*H("550000"),255]
    for i in range(14):a[max(0,y-4-i//2):y-3-i//2,x0-4+i:x0+25-i]=[*H("550000" if i%3 else "AA5500"),255]
    if y1-y>20:item(c,"torch",x0+10,y+6,2)
@paints((3,1,"tent"))
def _(c,m,x,y,w,h):
    r=c.rng;X0=x+w/2;H_=int(h*1.15);W_=int(max(w,h*1.1)*.62);a=c.back
    for j in range(H_):
        yy=y+h-1-j
        if not 0<=yy<PH:continue
        q=W_*(1-j/H_)**.92+1
        for i in range(int(-q),int(q)+1):
            xx=int(X0+i)
            if not 0<=xx<c.w:continue
            u=i/q;door_=abs(i)<(1-j/H_*1.9)*5 and j<H_*.5;stripe=(int((u+1)*4)%2==0);v=.75-u*.55-(.16 if abs((u+1)*4%1)<.12 else 0)+(by(4,4)[yy%4,xx%4]-.5)*.22
            a[yy,xx]=[*H("FFAA00" if door_ and abs(i)<3 else "FF5500" if door_ else ("550000","AA5500","AAAA55","FFFFAA")[int(np.clip(v*4,0,3))] if stripe else ("550000","550000","AA0000","FF5555")[int(np.clip(v*4,0,3))]),255]
    for j in range(8):
        yy=y+h-H_-j
        if 0<=yy<PH:a[yy,int(X0)]=[*H("AA5500"),255]
    item(c,"flag",int(X0)+1,y+h-H_-8,num("pennant"),0)
@paints((3,1,"machine"),(3,1,"drum"))
def _(c,m,x,y,w,h):
    k=m.repeat(16,0).repeat(16,1);P=c.px[y:y+h,x:x+w];rgb_=c.st.pal[P].astype(int);sky_=(rgb_==[0,0,85]).all(2)|(rgb_==[0,0,170]).all(2);k=k&~sky_;r=c.rng;Y,X=np.mgrid[:h,:w];grey=(rgb_.max(2)-rgb_.min(2)<10)&k;v=rgb_.sum(2)/765.
    o=enh(P,c.st.pal,(),r);o[~k]=0
    drum=m.sum()>0 and np.isin(c.m[(y-TOP)//16:(y+h-TOP)//16,x//16:(x+w)//16],DRUM).any()
    g1=gaussian_filter(v*grey,(2.5,.6) if drum else 1.)/np.maximum(gaussian_filter(grey.astype(float),(2.5,.6) if drum else 1.),.05)
    if drum:l=g1*.9+.06-.35*((Y%15)==0)+.2*((Y%15)==1)+noise((h,w),r,(4,.6))*.05;q=ramp(l,("000000","550000","AA5500","FFAA55","FFFFAA"),(.10,.30,.60,.9),.2);o[grey,:3]=q[grey]
    else:
        l=g1*1.05+noise((h,w),r,(.7,2.5))*.07;q=ramp(l,("000000","550000","AA5500","FFAA55","FFFFAA"),(.12,.34,.62,.92),.2);b=grey&(v>.2);o[b,:3]=q[b]
        dark=grey&(v<=.2);z=ramp(.2+noise((h,w),r,1.6)*.12+.12*((X+Y)%9==0),("000000","000055","555500"),(.22,.5),.2);o[dark,:3]=z[dark]
    put(c.level,o,x,y)
@paints((3,2,"lattice"))
def _(c,m,x,y,w,h):
    r=c.rng;X0,Y0=x,y;k=np.zeros((PH,c.w),bool);k[y:y+h,x:x+w]=m.repeat(16,0).repeat(16,1);c.back[k]=0;c.wall[k]=False;c.zone[k]=1;wood=("550000","AA5500","FFAA55","550000");a=c.back
    def bar(p,q,t=3):
        n=int(max(abs(q[0]-p[0]),abs(q[1]-p[1]))*2)
        for s_ in np.linspace(0,1,n+1):
            X,Y_=p[0]+(q[0]-p[0])*s_,p[1]+(q[1]-p[1])*s_
            for d in range(t):
                i,j=(int(X)+d,int(Y_)) if abs(q[1]-p[1])>=abs(q[0]-p[0]) else (int(X),int(Y_)+d)
                if 0<=i<c.w and 0<=j<PH:a[j,i]=[*H(wood[min(d+(1 if d else 0),3)] if t>2 else wood[1-d]),255]
    for j,i in np.argwhere(m):
        X,Y_=x+i*16,y+j*16
        if c.m[(Y_-TOP)//16,X//16]==35:bar((X,Y_),(X+15,Y_+15),2);bar((X+15,Y_),(X,Y_+15),2)
        bar((X,Y_),(X+16,Y_),3);bar((X,Y_),(X,Y_+16),3)
    bar((x+w-3,y),(x+w-3,y+h));bar((x,y+h-3),(x+w,y+h-3));item(c,"beam",x+w//2,y+h//2,w,1)
@paints((3,2,"sconce"))
def _(c,m,x,y,w,h):
    for j,i in np.argwhere(m):torch(c,x+i*16+8,y+j*16+8,0)
def frames(c):
    "stone around the openings in the wall of the castle"
    k=c.night.copy();k&=~c.S;L,n=label(k);r=c.rng
    for o in find_objects(L):
        y0,y1,x0,x1=o[0].start,o[0].stop,o[1].start,o[1].stop
        if y0<=TOP+2 or (y1-y0)<14:continue
        w,h=x1-x0,y1-y0;z=np.zeros((PH,c.w,4),"u1");inn=arch(z,x0-2,y1+1,w+4,h+4,r,("000000","555500","AAAA55","FFFFAA"),("000000","000000","000000"));q=np.zeros((PH,c.w),bool);q[max(0,y0-6):y1+4,max(0,x0-6):x1+6]=True;fr=(z[...,3]>0)&~inn&~c.S
        gap=q&~c.wall&~inn&~c.S;o_=c.st.mats["back"](np.ones((PH,c.w),bool),r);c.back[gap]=o_[gap];c.wall|=gap;c.back[fr]=z[fr];kk=inn&~c.S;c.back[kk]=0;c.wall&=~kk;c.zone[kk]=1
        if w>40:bars(c.back,inn,x0-2,y1+1,w+4,h+4,12,("AA5500","550000"))
        item(c,"beam",x0+w//2,y0+h//2,w,1)
def d0(c):
    r=c.rng;ends(c);ceiling(c,.02,lambda x,t:drip(c,x,t));ceiling(c,.05,lambda x,t:root(c,x,t,int(r.integers(12,48)),("005500","55AA00","000055","55AA55","AAFF55")))
    seat(c,170,72,0,names=("cave",));ends(c);runners(c,"frog",.8,.55,None,(40,90),(300,900));runners(c,"rat",.3,.9,("blue","green"),(60,150));runners(c,"snail",.35,.004,None,(40,60),way=1,every=(0,1))
    def f(x,y):
        q=r.random()
        if q<.45:cave.mushroom(c.back,x,y+1,int(r.integers(4,11)),[("AA0000","FF5500"),("5500AA","AA55FF"),("00AA55","AAFFAA")][int(r.integers(3))])
        elif q<.6 and c.zone[y-20,x]==1 and not c.wall[y-20,x]:g.paste(c.back,B2.deadtree(int(r.integers(26,60)),r,("000000","550000","AA5555")),x,y+3)
        elif q<.8:g.paste(c.back,g.stone(int(r.integers(8,18)),int(r.integers(6,12)),r,("000000","000055","555555","AAAAAA","AAFFAA")),x,y+2)
    scatter(c,.03,f)
    def reeds(a,x,r):
        for _ in range(int(r.integers(5,12))):
            X=int(x+r.integers(-16,16));h=int(r.integers(10,34));lean=r.uniform(-.2,.2)
            for k in range(h):
                i=int(X+lean*k*k/h)
                if 0<=i<a.shape[1]:a[PH-1-k,i]=[*H("000000" if k<h*.4 else "005500" if k<h*.75 else "005555"),255]
            if r.random()<.4:
                for k in range(6):
                    i=int(X+lean*h)
                    if 0<=i<a.shape[1]-1:a[PH-1-h-k,i:i+2]=[*H("550000" if k<5 else "AA5500"),255]
    frontlayer(c,reeds,(60,190),44);c.swarms=[swarm(26,1,3,("FFFF55","AAFF55","55AA00"),.05,.03,12,.022,.04),swarm(12,2,3,("FFFF55","FFFFAA"),-.05,.02,14,.02,.03,par=1.2)]
    c.movers+=[mover("dragonfly",0,1,1.,120+k*310,60+k*17%50,(.9+.2*k)*(-1)**k,1100,12,.06,k,ticks=2) for k in range(5)]+[mover("nearbat",0,0,.9,200+k*330,44+k*13,(1.+.2*k)*(-1)**k,1200,14,.047,k*2,ticks=4) for k in range(3)]
def d1(c):
    r=c.rng;c.swarms=[swarm(16,1,3,("FFFF55","AAFF55"),.05,.03,12,.022,.03),swarm(10,1,1,("FFAA00","FF5500","FFFF55"),.14,-.35,6,.04,.03)]
    if c.A in(6,8):
        c.swarms.append(swarm(18,2,6,("0055AA","55AAFF"),-.2,.4,10,.03,sprite="leaf0",frames=4));T=[(x,y) for x,y in tops(c.S,24)]
        for k in range(3):
            if T:x,y=T[int(r.integers(len(T)))];c.movers.append(mover("owl",5,1,1.,x-4,y-8,ticks=34,swing=0,phase=r.uniform(0,5),turned=0))
        c.movers+=[mover("nearbat",0,2,1.,100+k*170,40+k*24,(1.1+.2*k)*(-1)**k,700,14,.05,k,ticks=4) for k in range(3)];return
    T=[]
    def fire(x,y):
        if c.items and any(abs(x-i[1])<110 for i in c.items if i[0]=="torch" and i[3]==1):return
        if r.random()<.5 and not (c.level[y-14:y-1,x-10:x+11,3]>0).any():item(c,"torch",x,y-8,1);item(c,"smoke",x,y-16,1,1)
    scatter(c,.05,fire,("logs",),40,10);ends(c);runners(c,"rat",.6,.9,("logs",));runners(c,"hare",.2,.8,("logs",),(60,140))
    # torches along the top of the palisade, a sleeping owl now and then
    F=c.up(np.isin(c.m,(2,15,24,5)));last=-99
    for x in range(20,c.w-20):
        if x-last>70 and F[:,x].any() and r.random()<.05:
            y=int(np.argmax(F[:,x]))
            if y>40:
                if r.random()<.6:item(c,"torch",x,y+18,0)
                else:c.movers.append(mover("owl",5,0,1.,x-4,y-6,ticks=40,swing=0,phase=r.uniform(0,5),turned=0))
                last=x
    ends(c);c.movers+=[mover("nearbat",0,3,1.,160+k*300,40+k*14,(1.+.2*k)*(-1)**k,1400,14,.047,k*2,ticks=4) for k in range(4)]
def d2(c):
    r=c.rng;frames(c);seat(c,190,72,0,names=("back",));ends(c);runners(c,"rat",.8,.9,("moss",));c.swarms=[swarm(14,1,1,("AAAA55","55AA55"),.06,.03,8,.02,.05,w=c.w*1.)]
    ceiling(c,.012,lambda x,t:chain(c,x,t,int(r.integers(12,34))) if c.wall[t+3,x] else None);ceiling(c,.012,lambda x,t:drip(c,x,t));ceiling(c,.03,lambda x,t:root(c,x,t,int(r.integers(10,40)),("005500","55AA00","000000","55AA55","AAFF55")) if c.wall[t+3,x] else None)
    ceiling(c,.006,lambda x,t:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(16,40)),0,0,r.uniform(0,6),max(1,t),ticks=14)))
    c.movers+=[mover("nearbat",0,0,.9,200+k*330,44+k*13,(1.+.2*k)*(-1)**k,1200,14,.047,k*2,ticks=4) for k in range(4)]
    # hangings on the wall between the pillars
    last=0
    for x in range(40,c.w-40,8):
        if x-last<130:continue
        q=c.wall[44:104,x-10:x+11]&~c.S[44:104,x-10:x+11]
        if q.all() and not any(abs(i[1]-x)<34 for i in c.items if i[0] in("torch","beam","smoke")) and (c.back[44:104,x-10:x+11,3]>0).all() and np.isin(c.m[(44-TOP)//16:(104-TOP)//16+1,(x-10)//16:(x+11)//16+1],(6,9,10,11,18)).all():
            col=[("550000","AA0000","FF0000","FFAA00"),("000055","0000AA","0055FF","FFFF55")][int(r.integers(2))];h,a=sway(c)
            for j in range(56):
                for i in range(-9,10):
                    if j>46 and abs(i)>9-(j-46)*(1 if False else .9)-0 :continue
                    v=col[3] if abs(i)>=8 or j in(0,1) or abs(abs(i)+abs(j-24)*.8-6)<1 else col[2] if (i+j//9)%6<2 else col[1] if (i+j//9)%6<5 else col[0];h[46+j,x+i]=[*H(v),255];a[46+j,x+i]=min(3,j//18)
            last=x
def d3(c):
    for k in range(3):c.movers.append(mover("bigull",0,1,1.,k*400,50+k*20,.9*(-1)**k,1600,6,.04,k,ticks=8))
STYLES={0:s0,1:s1,2:s2,3:s3};ROOMSTYLE={6:s1b,8:s1b};DRESS={0:d0,1:d1,2:d2,3:d3}
BACKS={**{A:("swamp","swamp","hall") for A in range(5)},5:("camp",),7:("camp",),6:("thicket",),8:("thicket",),**{A:("nightcastle","nightcastle","hall") for A in(9,10,11,12,13,14,16)},15:("above",)}
def l_swamp(b):b["movers"]=clouds(5,0,.03,(20,60),(-.08,-.04),True,21)[:0]+[mover("heron",5,2,.32,120,136,ticks=46,swing=1),mover("heron",5,2,.32,390,140,ticks=60,swing=1,turned=1),mover("eagle",0,1,.14,90,40,.35,640,8,.02,0,ticks=16)]+flock("crow",6,1,.2,(40,76),.6,9)+[mover("frog",2,4,.4,x,158,.5,30,10,phase=x,every=300+x) for x in(60,240,430)]+[mover("bat",0,3,.3,k*110,36+k*9,(.6+.1*k)*(-1)**k,480,9,.05,k,ticks=4) for k in range(4)];b["swarms"]=[swarm(30,2,3,("FFFF55","AAFF55","AAFFAA"),.04,.02,10,.02,.045,par=.3)]
def l_camp(b):b["movers"]=clouds(4,0,.03,(20,60),(.05,.1),True,31)[:0]+[mover("campfire",5,2,.16,x,y,ticks=6) for x,y in((70,138),(226,136),(380,140))]+[mover("bat",0,2,.2,k*90,30+k*11,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(5)]+[mover("owl",0,3,.36,300,50,.0,460)][:0];b["swarms"]=[swarm(22,2,3,("FFFF55","AAFF55"),.04,.02,10,.02,.04,par=.3),swarm(1,0,5,("FFFFFF","AAFFFF"),2.4,1.3,0,0,.004,par=.05,top=10,low=70)]
def l_night(b):b["movers"]=[mover("bat",0,2,.2,k*90,40+k*9,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(6)];b["swarms"]=[swarm(16,2,3,("FFFF55","AAFF55"),.04,.02,10,.02,.04,par=.2)]
def l_thick(b):b["movers"]=[mover("bat",0,1,.2,k*90,40+k*14,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(5)];b["swarms"]=[swarm(30,2,3,("FFFF55","AAFF55","AAFFAA"),.04,.02,10,.02,.045,par=.35),swarm(14,1,6,("0055AA","55AAFF"),-.15,.3,8,.03,par=.34,sprite="leaf0",frames=4)]
def l_above(b):w1.life_above(b)
LIFE=dict(swamp=l_swamp,camp=l_camp,nightcastle=l_night,thicket=l_thick,above=l_above)
