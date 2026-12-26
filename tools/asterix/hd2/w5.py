"""World 5: the bottom of the sea, the whale, the ship."""
from things import *;from living import *;from w1 import runners,frontlayer,rockfront,ends,SKYBIRDS,drip
import back5 as B5,back1 as B1,w1;from w4 import col;B={k:B5.B[k] for k in("reef","belly","atsea","aloft")};B["hall"]=B1.B["hall"];B["coast"]=B1.B["coast"]
SEA=dict(rock=lambda S,r:rock(S,r,("000055","555555","5555AA","AAAAAA","FFFFFF"),15,11,34.,.32),hill=lambda S,r:rock(S,r,("000055","555500","AA5500","FFAA00","FFFF55"),13,9,24.,.42),flesh=lambda S,r:rock(S,r,("AA0055","FF0055","FF55AA","FFAAFF","FFFFFF"),17,13,50.,.28,1.2),skin=lambda S,r:rock(S,r,("550055","AA0055","AA0055","FF0055","FF55AA"),15,12,60.,.1,1.1),gold=lambda S,r:rock(S,r,("000000","550000","555500","AA5500","FFAA00"),14,10,60.,.06,.95),wet=lambda S,r:brick(S,r,("000055","0055AA","0055FF","00AAFF","55FFFF"),16,8,60.,.1))
s0=Style(5,0,sky=[7],water=[11,112],wall={"skin":[1,2,3,10],"gold":[28,84,85,86,114],"wet":[29]},solid={"flesh":[4,8,9],"rock":[5,6,12,13,14,15,18,19,20,21,22,23,31,87,106,107,108,109,111,116,117],"hill":[33,35,36,39,99,100,102],"hill~":[32,34,37,38,101,103]},deco={"fleshdoor":[25,26],"door":[27,30],"wreck":[75,76,77,78,79,80,81,82],"octopus":[41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,68,69,70,71,72,73,74,83,88,89,90,91,92,93,94],"mine":[113]},live={24:"swampstone"},mats=SEA,bg={32:11,34:11,101:11,103:11,37:7,38:7},caps={"algae":[5,14,15,36,99]},fringe={"weed":[5,14,15,111],"flesh":[4,8,9]},backs=("coast","reef","hall"),holes=((60,190),(26,44),(18,30),3),seed=15);s0.holein=("gold","skin")
HULL=dict(hull=lambda S,r:planks(S,r,("550000","AA5500","FFAA00","FFAA55","FFFF55"),12,110),crate=lambda S,r:planks(S,r,("550000","AA5500","FFAA00","FFAA55","FFFFAA"),9,60,upright=True),beam=lambda S,r:planks(S,r,("000000","550000","AA5500","AA5500","FFAA55"),12,70,upright=True),inside=lambda S,r:planks(S,r,("000000","555500","555500","AA5500","AAAA55"),11,90),shade=lambda S,r:planks(S,r,("000000","000000","550000","555500","555500"),11,90),mast=lambda S,r:g_mast(S,r),wethull=lambda S,r:planks(S,r,("000055","005555","00AAAA","55AAAA","55FFAA"),12,110),ground=lambda S,r:planks(S,r,("000000","555500","AA5500","AA5500","FFAA55"),12,70,upright=True))
def g_mast(S,r):
    "a thick round pole, bark still on it"
    h,w=S.shape;d=distance_transform_edt(np.pad(S,((0,0),(1,1)),mode="constant"))[:,1:-1];L=np.zeros((h,w));R=np.zeros((h,w))
    run=np.zeros(h)
    for x in range(w):run=np.where(S[:,x],run+1,0);L[:,x]=run
    run=np.zeros(h)
    for x in range(w-1,-1,-1):run=np.where(S[:,x],run+1,0);R[:,x]=run
    u=np.where(S,(L-.5)/np.maximum(L+R-1,1),0);l=.98-u*.85+noise((h,w),r,(6,.7))*.10-.4*(np.mgrid[:h,:w][0]%58<2)+.2*(np.mgrid[:h,:w][0]%58==2);return rgba(ramp(l,("000000","550000","AA5500","AA5500","FFAA55"),(.10,.30,.62,.92),.22),S)
HE=[38,39,40,42,46,47,49,52,56,57,61,63,67,69,71]
s1=Style(5,1,sky=[1,44,51,59,65],water=[115,121],wall={"inside":[9,10,11,20],"inside2":[15],"shade":[21,22,32,33,99],"mast":[6,7,8],"wethull":[119,122],"wethull~":[120,123]},solid={"hull":[28,29,30,31,35,36,41,43,45,48,50,58,60,66,68,124,125],"hull~":HE,"crate":[2,3,4,5,96,97,126],"beam":[12,13,14,127],"ground":[100,101,102,103,105,106,107,108]},deco={"spout":[16,17,18,19,89,90,91,92,93,94,95],"sail":[23,74,75,76,77,79,80,81,83,85,86,87,88],"rope":[24,25,26,27],"head":[70,72,73],"door":[104,116,117,118]},live={53:"swampstone"},mats={**HULL,"inside2":HULL["inside"]},bg={b:1 for b in HE},crisp=("hull","crate","beam","inside","shade","mast","wethull","ground"),fringe={"straw":[12,127],"rubble":[]},backs=("atsea","reef"),seed=16)
IN=dict(warm=lambda S,r:planks(S,r,("000000","550000","AA5500","AA5500","FFAA55"),11,90),dim=lambda S,r:planks(S,r,("000000","550000","555500","555500","AA5500"),11,90),olive=lambda S,r:planks(S,r,("555500","AAAA00","AAAA55","FFFF55","FFFFAA"),12,70,upright=True),beam=HULL["beam"],post=lambda S,r:g_mast(S,r))
s2=Style(5,2,sky=[],wall={"warm":[14,15,16,17,18,21,22],"dim":[34,35,36,37,38,39,40,41,42,43],"warm2":[24]},solid={"olive":[1,2,3],"beam":[25,26,27,28,29]},deco={"woodspike":[7,19,9,11],"woodspikedown":[20,23],"door":[30,31,32,33]},mats={**IN,"warm2":IN["warm"]},crisp=("olive","beam","warm","dim","warm2"),fringe={"straw":[1,25,28]},backs=("atsea","reef"),seed=17)
def pre1(c,S,Ls,Lw,idx):
    k=c.up(np.isin(c.m,[b for b,q in c.st.deco.items() if q in("sail","rope","head")]));Lw[k]=100
    k=c.up(np.isin(c.m,(6,7,8)));c.mast=k.copy()
    for x in range(c.m.shape[1]):                         # behind the masts is whatever is left or right of them
        for y in range(10):
            b=int(c.m[y,x])
            if b in(6,7,8):Lw[0 if y==0 else TOP+y*16:TOP+y*16+16,x*16:x*16+16]=-1
s1.pre=pre1
def mid1(c):
    pass
@paints((5,0,"mine"))
def _(c,m,x,y,w,h):
    r=c.rng
    for j,i in np.argwhere(m):
        cx,cy=x+i*16+7.5,y+j*16+7.5
        for k in range(16):
            an=k/16*2*np.pi+r.uniform(-.1,.1);n=8.4 if k%2==0 else 6.6
            for q in np.arange(3,n,.5):
                X,Y_=int(round(cx+np.cos(an)*q)),int(round(cy+np.sin(an)*q))
                if 0<=X<c.w and 0<=Y_<PH:c.level[Y_,X]=[*H("FF5555" if q>n-1.6 else "AA0055" if np.sin(an)<0 else "550055"),255]
        for Y_ in range(-5,6):
            for X in range(-5,6):
                d=np.hypot(X,Y_)
                if d<5.1:v=.62-X*.07-Y_*.08+(by(4,4)[Y_%4,X%4]-.5)*.2;c.level[int(cy+.5)+Y_,int(cx+.5)+X]=[*H(("000055","550055","AA0055","FF55AA")[int(np.clip(v*4,0,3))]),255]
        c.level[int(cy)-2,int(cx)-1]=[*H("FFFFFF"),255]
@paints((5,0,"octopus"))
def _(c,m,x,y,w,h):
    key=np.unique(c.st.pix[11]);k=m.repeat(16,0).repeat(16,1);P=c.px[y:y+h,x:x+w];o=enh(P,c.st.pal,key,c.rng);o[~k]=0;R_=c.st.pal[P];b=by(h,w)[:h,:w]
    pk=(R_==np.array([255,85,170])).all(2)&k;d=distance_transform_edt(k&~np.isin(P,key));Y,X=np.mgrid[:h,:w];nx=gaussian_filter((k&~np.isin(P,key)).astype(float),4);gy,gx=np.gradient(nx);l=.62+(gx+gy)*5.+noise((h,w),c.rng,1.6)*.07
    q=ramp(l,("AA0055","FF0055","FF55AA","FFAAFF"),(.22,.44,.86),.3);o[pk,:3]=q[pk];put(c.level,o,x,y)
@paints((5,0,"fleshdoor"))
def _(c,m,x,y,w,h):
    r=c.rng;z=np.zeros((PH,c.w,4),"u1");inn=arch(z,x,y+h,w,h,r,("AA0055","FF0055","FF55AA","FFAAFF"),("000000","550000","550055"));k=z[...,3]>0;c.back[k]=z[k]
    for i in range(3,w-3,5):
        n=int(r.integers(8,22))
        for j in range(n):
            for d in range(3 if j<n-3 else 1):
                Y_=y+5+j;X=x+i+d
                if inn[Y_,X]:c.back[Y_,X]=[*H(("FF55AA","FF0055","AA0055")[d]),255]
@paints((5,0,"wreck"))
def _(c,m,x,y,w,h):
    "an old ship on the bottom, blue with depth"
    r=c.rng;b=c.m[(y-TOP)//16:(y+h-TOP)//16,x//16:(x+w)//16];hull=np.isin(b,(76,77,78,79,80,81));mast=m&~hull;a=c.back;cols=("000055","0055AA","0055AA","5555AA","55AAFF")
    k=np.zeros((PH,c.w),bool);k[y:y+h,x:x+w]=hull.repeat(16,0).repeat(16,1)
    if k.any():
        k=N.soften(k,r,None,3.,.3,False);o=planks(k,r,cols,9,80);
        for _ in range(3):yy,xx=np.nonzero(k);i=int(r.integers(len(xx)));Y,X=np.mgrid[:PH,:c.w];o[((X-xx[i])/r.uniform(7,14))**2+((Y-yy[i])/5.)**2+noise((PH,c.w),r,2)*.2<1]=0
        q=o[...,3]>0;a[q]=o[q]
    for i in range(mast.shape[1]):
        q=np.flatnonzero(mast[:,i])
        if len(q):
            X=x+i*16+6;t=y+q[0]*16+int(r.integers(0,30));lean=r.uniform(-.10,.10);e=y+q[-1]*16+18
            for j in range(max(0,t),min(PH,e)):
                xx=int(X+lean*(e-j))
                for d,co in enumerate(("55AAFF","5555AA","0055AA","000055")):
                    if 0<=xx+d<c.w and a[j,xx+d,3]==0:a[j,xx+d]=[*H(co if j%9 else "000055"),255]
            if t<120:
                hs,am=sway(c);yy=t+int(r.integers(8,20))        # rags of the sail
                for u in range(int(r.integers(18,34))):
                    n=int(r.integers(8,30))
                    for j in range(n):
                        xx=int(X+4+u+lean*(e-yy));
                        if xx<c.w and yy+j<PH and r.random()>j/n*.5 and hs[yy+j,xx,3]==0:hs[yy+j,xx]=[*H("55AAAA" if u%5 else "005555"),255];am[yy+j,xx]=min(3,j//8+1)
@paints((5,1,"spout"))
def _(c,m,x,y,w,h):
    "water that breaks into the hold: columns one can swim up, and falls over the beams"
    r=c.rng;k=m.repeat(16,0).repeat(16,1);b=c.m[(y-TOP)//16:(y+h-TOP)//16,x//16:(x+w)//16];P=c.st.pal[c.px[y:y+h,x:x+w]].astype(int);wat=k&((P[...,2]>=P[...,0]+60)|(P.sum(2)>700));wat=binary_dilation(binary_dilation(wat,np.ones((3,3))),np.ones((3,3)))&k
    sh=np.isin(b,(19,));hd=np.isin(b,(16,17,18));fl=np.isin(b,(89,90,91,92,93,94,95));L,n=label(hd)
    for a_,e_ in find_objects(L):                         # jets that push up through the bottom, with boiling foam on top: all of it is moved by the game
        q=np.flatnonzero(sh[a_.stop,e_]) if a_.stop<len(b) else ()
        if not len(q):continue
        i0,i1=e_.start+q[0],e_.start+q[-1]+1;d=a_.stop
        while d<len(b) and sh[d,i0:i1].all():d+=1
        item(c,"jet",x+i0*16,y+a_.start*16,(i1-i0)*16,(e_.stop-e_.start)*16,PH if d==len(b) else y+d*16)
        for g in(slice(a_.start,a_.stop),e_),(slice(a_.stop,d),slice(i0,i1)):sh[g]=hd[g]=False;wat[g[0].start*16:g[0].stop*16,g[1].start*16:g[1].stop*16]=False
    Y,X=np.mgrid[:h,:w];l=.45+noise((h,w),r,(5,1.2))*.16;o=ramp(l,("0055AA","00AAFF","55FFFF","AAFFFF"),(.2,.48,.72),.3);z=c.level[y:y+h,x:x+w];z[wat]=np.dstack([o,np.full((h,w),255,"u1")])[wat]
    for i in range(b.shape[1]):                           # the falling parts are moved by the game
        q=np.flatnonzero(sh[:,i])
        for s_ in np.split(q,np.flatnonzero(np.diff(q)>1)+1) if len(q) else ():
            if i and sh[s_[0],i-1]:continue
            n=1
            while i+n<b.shape[1] and sh[s_[0],i+n]:n+=1
            item(c,"fall",x+i*16+1,y+s_[0]*16-4,n*16-2,len(s_)*16+4,0)
    for i in range(w):                                    # foam on top of everything
        q=np.flatnonzero(wat[:,i])
        for s_ in np.split(q,np.flatnonzero(np.diff(q)>1)+1) if len(q) else ():
            for j in range(3+(i//3)%2):
                if j<len(s_):z[s_[j],i]=[*H("FFFFFF" if j<2 else "AAFFFF"),255]
    L,n=label(hd)
    for o_ in find_objects(L):item(c,"surface",x+o_[1].start*16+2,y+o_[0].start*16+2,(o_[1].stop-o_[1].start)*16-4,3)
    for j,i in np.argwhere(fl):
        q=wat[j*16:j*16+16,i*16:i*16+16]
        if b[j,i] in(91,) :item(c,"surface",x+i*16,y+j*16+int(np.argmax(q.any(1))),16,3)
        elif b[j,i] in(89,90,94,95):item(c,"fall",x+i*16+2,y+j*16,12,16,0)
@paints((5,1,"sail"))
def _(c,m,x,y,w,h):
    r=c.rng;P=c.st.pal[c.px[(0 if y<=TOP else y):y+h,x:x+w]].astype(int) if False else None;y0=0 if y<=TOP else y;H_=y+h-y0;k=np.zeros((PH,c.w),bool);k[y:y+h,x:x+w]=m.repeat(16,0).repeat(16,1);k[:y]|=k[y][None] if y<=TOP else False
    cl=c.st.pal[c.px].astype(int);white=(cl.sum(2)==765);red=(cl==[255,0,0]).all(2);k&=(white|red);hs,am=sway(c);Y,X=np.mgrid[:PH,:c.w]
    u=((X-x)%74)/74.;l=.72-.30*np.cos(u*2*np.pi)*.6-np.clip((abs(Y-90)-40)/220.,0,.3)+noise((PH,c.w),r,(9,3))*.05+.12*np.sin(Y*.05+X*.02)
    ow=ramp(l,("AAAAAA","FFFFAA","FFFFFF","FFFFFF"),(.40,.58,.8),.3);or_=ramp(l,("550000","AA0000","FF0000","FF5555"),(.34,.56,.92),.3);st_=((X-x)//37%2==1)&False
    q=k&white;hs[q,:3]=ow[q];q=k&red;hs[q,:3]=or_[q];hs[k,3]=255;seam=k&(((X-x)%37==0)|((Y%46==0)&((X%4)!=0)));hs[seam,:3]=darker(hs[seam,:3]);lo=np.zeros((PH,c.w));
    e=np.clip(3-(np.where(k,X-x,99))//10,0,3);am[k]=e[k];bt=k&~np.roll(k,-1,0)
    for xx in range(x,x+w,18):                            # reef points
        for yy in range(30,160,46):
            if k[yy:yy+8,min(c.w-1,xx+4)].all():
                for j in range(7):hs[yy+j,xx+4]=[*H("AA5500"),255];am[yy+j,xx+4]=min(3,j//2)
@paints((5,1,"rope"))
def _(c,m,x,y,w,h):
    key=c.st.key;k=m.repeat(16,0).repeat(16,1)&~np.isin(c.px[y:y+h,x:x+w],list(key));hs,am=sway(c)
    for j,i in np.argwhere(k):
        for d,co in enumerate(("FFFFAA","AA5500")):
            if x+i+d<c.w and y+j<PH:hs[y+j,x+i+d]=[*H(co if (j//2)%2 or d else "FFAA55"),255];am[y+j,x+i+d]=1 if 20<y+j<140 else 0
@paints((5,1,"head"))
def _(c,m,x,y,w,h):own(c,m,x,y,w,h,c.level)
WOOD=("550000","AA5500","FFAA55","FFFFAA")
def wspike(a,x,y,w,h,down,r):
    for j in range(h):
        t=(j+1)/h;q=max(.6,w/2*t);yy=y+j if not down else y+h-1-j
        for i in range(w):
            u=(i+.5-w/2)/q
            if abs(u)<=1 and 0<=yy<PH and 0<=x+i<a.shape[1]:
                v=.72-u*.45+(by(4,4)[yy%4,(x+i)%4]-.5)*.2-(.25 if (j+i//3)%7==0 else 0)+(.3 if t<.22 else 0);a[yy,x+i]=[*H(WOOD[int(np.clip(v*4,0,3))]),255]
@paints((5,2,"woodspike"))
def _(c,m,x,y,w,h):
    r=c.rng
    for i in range(m.shape[1]):
        q=np.flatnonzero(m[:,i])
        if len(q):
            Y0=y+q[0]*16;n=len(q)*16;wspike(c.level,x+i*16,Y0,16,min(n,20),False,r)
            for j in range(20,n):
                for p in range(1,15):v=.8-p*.05+(by(4,4)[j%4,p%4]-.5)*.2;c.level[Y0+j,x+i*16+p]=[*H(WOOD[int(np.clip(v*4,0,3))]),255]
            if n>20:c.level[Y0+22:Y0+25,x+i*16:x+i*16+16]=[*H("555555"),255];c.level[Y0+22,x+i*16:x+i*16+16]=[*H("AAAAAA"),255]
@paints((5,2,"woodspikedown"))
def _(c,m,x,y,w,h):
    for j,i in np.argwhere(m):
        X,Y_=x+i*16,y+j*16;wspike(c.level,X,Y_+6,16,10,True,c.rng)
        for q in range(6):
            for p in range(16):c.level[Y_+q,X+p]=[*H("000000" if q in(0,5) else ("555555","AAAAAA","FFFFFF","AAAAAA","555555")[p*5//16]),255]
        if j==0 and not c.S[Y_-3,X+8]:                    # it hangs on a rope
            for q in range(0,Y_):c.back[q,X+7:X+9]=[[*H("FFAA55" if q%4<2 else "AA5500"),255],[*H("550000"),255]]
def porthole(c,x,y,z=2,R=10):
    "a round window with a frame of bronze; under the waterline one sees fish"
    Y,X=np.mgrid[:PH,:c.w];d=np.hypot(X-x,Y-y);fr=(d<R+3.5)&(d>=R-.5);l=.55-(X-x)*.03-(Y-y)*.03+.25*(np.arctan2(Y-y,X-x)*4/np.pi%1<.18);o=ramp(l,("550000","AA5500","FFAA00","FFFFAA"),(.25,.5,.85),.25);c.back[fr,:3]=o[fr];c.back[fr,3]=255;inn=d<R-.5;c.back[inn]=0;c.wall[inn]=False;c.zone[inn]=z
    c.back[int(y)-R:int(y)+R+1,x]=[*H("AA5500"),255];c.back[y,x-R:x+R+1]=[*H("AA5500"),255];item(c,"beam",x,y,2*R,0)
def ports(c,y,every,z,names):
    ok=c.up(np.isin(c.m,[b for b,n in c.st.wall.items() if n in names]));last=-99
    for x in range(24,c.w-24):
        if x-last>=every and ok[y-20:y+34,x-18:x+19].all() and (c.back[y-16:y+17,x-16:x+17,3]>0).all():porthole(c,x,y,z);last=x+int(c.rng.integers(0,30))
def cargo(c,x,y):
    r=c.rng;q=r.random()
    if any(i[0]=='door' and i[1]-14<x<i[1]+i[3]+14 for i in c.items):return
    if q<.4:                                               # barrel
        for j in range(20):
            hw=6+int(np.sin(j/19*np.pi)*2.4)
            for i in range(-hw,hw+1):
                u=i/hw;v=.8-abs(u)*.35-u*.3+(by(4,4)[j%4,i%4]-.5)*.2-(.25 if i%4==0 else 0);co=WOOD[int(np.clip(v*4,0,3))] if j not in(3,4,15,16) else ("000000","555555","AAAAAA","FFFFFF")[int(np.clip(v*4,0,3))];c.back[y-j,x+i]=[*H(co),255]
    elif q<.7:                                             # sacks
        for k in range(int(r.integers(2,4))):g.paste(c.back,g.stone(13,int(r.integers(9,13)),r,("550000","AA5500","FFAA55","FFFFAA","FFFFAA")),x+k*9-9,y+1)
    else:                                                  # a coil of rope
        for k in range(4):
            for i in range(-7,8):c.back[y-1-k*2,x+i]=[*H("FFAA55" if (i+k)%4 else "AA5500"),255];c.back[y-k*2,x+i]=[*H("550000"),255]
def d0(c):
    r=c.rng;whale=c.A in(1,4);T=c.A
    if whale:
        ceiling(c,.03,lambda x,t:c.wall[t+3,x] and drip(c,x,t));c.swarms=[swarm(16,2,4,("FFFFFF","FFAAFF","FFAAFF"),0,-.5,4,.05)]
        for k in range(5):c.movers.append(mover("jelly",0,0,1.,80+k*130,40+k*17,(.25+.05*k)*(-1)**k,900,9,.03,k,ticks=22))
        def slime(x,t):
            if not c.wall[t+3,x]:return
            n=int(r.integers(10,34));s=np.zeros((n,7,4),"u1")
            for j in range(n):
                e=1 if j<n-5 else 2 if j<n-1 else 1
                for i in range(-e,e+1):s[j,3+i]=[*H("FFAAFF" if i<0 else "FF55AA" if i==0 else "AA0055"),255]
            swing(c,s,x-3,t,16.)
        ceiling(c,.03,slime)
    else:
        frontlayer(c,rockfront(("000000","000055","0055AA","0055AA","5555AA")),(120,300));seat(c,110,72,0,names=("gold",));ends(c)
        c.swarms=[swarm(20,2,4,("FFFFFF","AAFFFF","AAFFFF"),0,-.6,4,.05),swarm(24,1,1,("AAFFFF","55FFFF"),.05,-.1,6,.03)] if T in(0,3) else [swarm(10,1,3,("FFFFAA","AAFFFF"),.05,.03,9,.02,.045)]
        if T in(0,3):
            for k in range(5):
                x,y,v=r.uniform(0,c.w),r.uniform(40,140),r.choice([-1,1])*r.uniform(.4,.8);c.movers+=[mover("minnow" if k%2 else "minnow2",0,1,1.,x+r.uniform(-26,26),y+r.uniform(-12,12),v,c.w+80.,3,.04,k*2+i*.2,ticks=9) for i in range(8)]
            c.movers+=[mover("fish%d"%(k%5),0,1 if k%3 else 2,1. if k%3 else 1.3,r.uniform(0,c.w),r.uniform(30,150),r.choice([-1,1])*r.uniform(.4,.9),c.w+300.,r.uniform(2,7),.03,k,ticks=8) for k in range(9)]+[mover("turtle",0,0,1.,300,60,.3,c.w+100.,10,.012,ticks=18),mover("ray",0,0,1.,900,110,-.45,c.w+100.,12,.02,ticks=14)]
    runners(c,"crab",.7,.25,("rock",),(40,100),way=1,every=(0,1),clear=20);runners(c,"snail",.4,.004,("rock",),(30,50),way=1,every=(0,1),clear=20)
    if T==1:SKYBIRDS(c,3,"bigull",(24,60),2)
def masts(c):
    "masts stand free in the air: round wood, with iron rings"
    k=c.mast&~c.S;o=g_mast(k,c.rng);q=o[...,3]>0;c.back[q]=o[q]
def d1(c):
    r=c.rng;masts(c);T=c.A;hold=T in(5,6,11,12)
    if hold:
        ports(c,62,120,2,("inside","inside2"));seat(c,150,84,0,names=("inside","inside2"));ends(c);runners(c,"rat",.9,.9,("beam",));ceiling(c,.03,lambda x,t:drip(c,x,t))
        def lamp(x,t):
            if c.wall[t+4,x] and (c.back[t+4,x-8:x+9,3]>0).all():
                n=int(r.integers(14,30));chain(c,x,t,n);item(c,"torch",x,t+n+4,2)
        ceiling(c,.010,lamp);ends(c);c.swarms=[swarm(12,1,1,("AA5500","AAAA55"),.05,.03,8,.02,.05,w=c.w*1.),swarm(8,2,4,("FFFFFF","AAFFFF"),0,-.4,4,.05)]
        ceiling(c,.006,lambda x,t:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(16,40)),0,0,r.uniform(0,6),max(1,t),ticks=14)))
        scatter(c,.014,lambda x,y:cargo(c,x,y) if c.wall[y-12,x-8:x+9].all() and not (c.level[y-18:y-1,x-10:x+11,3]>0).any() else None,("beam",))
    else:
        SKYBIRDS(c,4,"bigull",(28,80),2);c.movers+=[mover("bigull",0,0,1.,k*170,40+k*19,(.8+.1*k)*(-1)**k,c.w+300.,8,.04,k,ticks=8) for k in range(5)];c.swarms=[swarm(18,1,1,("FFFFFF","AAFFFF"),-1.1,.35,5,.04)] if T in(7,13) else []
        G_=[(x,y) for x,y in tops(c.S,26) if y<150]
        for k in range(4):
            if G_:x,y=G_[int(r.integers(len(G_)))];c.movers.append(mover("peck",5,1,1.,x-4,y-6,ticks=int(r.integers(18,40)),swing=0,phase=r.uniform(0,9),turned=int(r.integers(0,2))))
        if T in(7,13):
            scatter(c,.012,lambda x,y:cargo(c,x,y) if c.zone[y-12,x]==1 and not (c.level[y-18:y-1,x-10:x+11,3]>0).any() and not c.wall[y-12,x] else None,("hull",),40,12)
            for x in np.flatnonzero((c.mast&~c.S)[40]):
                if not c.mast[40,x-1] and r.random()<.5:item(c,"flag",x+16,26,num("redflag" if r.random()<.6 else "blueflag"),0)
            # shrouds from the mast to the deck
def d2(c):
    r=c.rng;ports(c,62,130,1 if c.A==17 else 2,("warm","warm2","dim"));seat(c,150,80,0,names=("warm","dim","warm2"));ends(c);runners(c,"rat",.9,.9);ceiling(c,.02,lambda x,t:drip(c,x,t));c.swarms=[swarm(16,1,1,("FFAA55","AA5500"),.06,.03,8,.02,.05,w=c.w*1.)]
    for x in range(60,c.w-40,8):                          # hooks and lamps from the ceiling
        if r.random()<.05 and c.wall[2:60,x-6:x+7].all() and not c.S[2:60,x].any() and not any(abs(i[1]-x)<40 for i in c.items):n=int(r.integers(24,44));chain(c,x,0,n);item(c,"torch",x,n+4,2)
    ends(c)
    for k in range(4):c.movers.append(mover("spider",3,1,1.,float(r.uniform(40,c.w-40)),24,.02,float(r.uniform(16,50)),0,0,r.uniform(0,6),1,ticks=14))
    scatter(c,.014,lambda x,y:cargo(c,x,y) if c.wall[y-12,x-8:x+9].all() and not (c.level[y-18:y-1,x-10:x+11,3]>0).any() else None)
STYLES={0:s0,1:s1,2:s2};DRESS={0:d0,1:d1,2:d2}
BACKS={**{A:("coast","reef","hall") for A in(0,2,3)},1:("coast","reef","belly"),4:("coast","reef","belly"),**{A:("atsea","reef") for A in(5,6,7,11,12,13,17,18,19,20)},**{A:("aloft","reef") for A in(8,9,10,14,15,16)}}
def l_reef(b):
    w1.life_deep(b);b["movers"]+=[mover("turtle",0,2,.4,60,56,.22,700,8,.014,ticks=18),mover("ray",0,1,.25,380,110,-.35,760,12,.02,ticks=14),mover("shark",0,1,.18,220,84,.42,1100,5,.02,ticks=12)]
def l_belly(b):b["movers"]=[mover("jelly",0,1,.4,k*110,40+k*18,(.2+.04*k)*(-1)**k,480,8,.03,k,ticks=22) for k in range(4)]+[mover("minnow",0,2,.4,k*17,90+k*5%23,.5,460,3,.05,k,ticks=9) for k in range(8)];b["swarms"]=[swarm(18,2,4,("FFFFFF","FFAAFF"),0,-.4,4,.05,par=.4)]
def l_atsea(b):b["movers"]=clouds(5,0,.02,(50,72),(.04,.08),True,41)+clouds(6,0,.05,(4,40),(.09,.2),False,42)+[mover("galley",0,2,.10,110,86,.2,640,1.2,.05,turned=0),mover("fargalley",0,1,.05,330,92,-.10,560,1.,.05,turned=1),mover("fargalley",0,1,.05,520,95,.09,560,1.,.05,turned=0)]+flock("gull",8,2,.2,(30,80),.5,43)+[mover("dolphin",2,3,.24,x,140,v,46,16,phase=p,every=e) for x,v,p,e in((60,.8,0,480),(84,.8,14,480),(300,-.8,300,660))]
def l_aloft(b):b["movers"]=clouds(5,0,.02,(70,110),(.04,.08),True,44)+clouds(6,0,.05,(10,70),(.12,.26),False,45)+[mover("fargalley",0,1,.05,330,132,-.10,560,1.,.05,turned=1),mover("fargalley",0,1,.05,120,134,.08,560,1.,.05,turned=0)]+flock("gull",9,2,.2,(40,110),.5,46)+[mover("bigull",0,2,.4,k*130,50+k*24,(.7+.1*k)*(-1)**k,480,7,.04,k,ticks=8) for k in range(4)]
LIFE=dict(reef=l_reef,belly=l_belly,atsea=l_atsea,aloft=l_aloft,coast=w1.life_coast,hall=w1.life_hall)
