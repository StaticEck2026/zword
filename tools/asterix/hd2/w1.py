"""World 1: sea caves, the harbour town, the fortress."""
from things import *;from back1 import B
WET=("000055","0000AA","0055AA","0055FF","00AAFF")
ROCK=dict(rock=lambda S,r:rock(S,r,("000000","000055","0055AA","5555FF","AAAAFF"),16,11,34.,.30),brick=lambda S,r:brick(S,r,("000055","555555","AAAAAA","AAAAFF","FFFFFF"),17,8,30.,.32,moss=.5),wet=lambda S,r:brick(S,r,WET,17,8,40.,.25),dark=lambda S,r:rock(S,r,("000000","000000","000055","0000AA","5555AA"),17,12,60.,.10,.9),pillar=lambda S,r:brick(S,r,("000000","000055","555555","5555AA","AAAAFF"),12,7,40.,.1))
s0=Style(1,0,sky=[66,47,48,49],water=[10,11,14,15,24,25,32,33,64,65,67,70],wall={"dark":[27,28,29,30,31,37,38,39,40,41,42,43,44],"dark~":[50,51],"pillar":[13,17,35],"pillar~":[36],"wet":[68,79]},solid={"rock":[1,2,3,4,5,6,7,9,78],"brick":[71,72,56,57,58,60,62,63],"wet":[16]},deco={"spikes":[34],"door":[59,61]},live={55:"stone"},mats=ROCK,caps={"turf":[1,71],"algae":[16]},fringe={"grass":[1,71],"weed":[16],"moss":[2,3,4,5,6,7,9,72]},backs=("coast","deep"),holes=((30,120),(26,52),(20,36),3),seed=1)
TOWN=dict(tiles=lambda S,r:brick(S,r,('550000','AA0000','AA5555','FF5555','FFAAAA'),12,6,90.,.3),brick=lambda S,r:brick(S,r,("550000","AA5500","FFAA55","FFAA55","FFFFAA"),15,8,40.,.3),wall=lambda S,r:plaster(S,r,("555500","AAAA55","FFFFAA","FFFFAA","FFFFFF"),spots=("550000","AA5500","AA5500","FFAA55","FFAA55")),grey=lambda S,r:plaster(S,r,("555555","AAAAAA","AAAAAA","FFFFFF","FFFFFF"),base=.5),under=lambda S,r:roof(S,r,("550000","550000","AA0000","AA5555","FF5555")),beam=lambda S,r:planks(S,r,"brown",8,60))
s1=Style(1,1,sky=[27],wall={"grey":[28,29,30,48,49],"wall":[37,38,39,40,41,43,44]},solid={"tiles":[1,65,66,68,69,72,73,74,79,103,107,108,62,63,64,67,70,71,15,16,17,18,19,20],"tiles~":[3,4,5,6,7,8,9,10,11,12,13,14,50,51,52,54,94],"brick":[21,22,25,26,110],"beam":[36],"grey":[45,46,47]},deco={"dormer!":[],"front":[31,32,33,34,35,55,56,57,58,81,82,83,84,85,86,87,88,89,90,91,92],"door":[97,98,99,100,101,102]},live={96:"stone"},mats=TOWN,bg={50:28,51:28,52:28,54:28,13:37,14:37},crisp=("beam","grey","tiles","wall"),caps={"tiled":[1,3,4,5,6,7,8,9,10,11,12,13,14,50,51,52,54,94,72,74,79,103,107,108,73,62,63,64,67,70,71]},fringe={"tuft":[21,22,25,26,45,46,47,36]},backs=("town",),seed=2)
FORT=dict(outer=lambda S,r:brick(S,r,("555555","555555","AAAAAA","AAAAAA","FFFFFF"),19,8,60.,.10,moss=.45,tone=.13),stone=lambda S,r:brick(S,r,("000055","555555","AAAAAA","FFFFFF","FFFFFF"),17,8,30.,.28,moss=.4),moss=lambda S,r:brick(S,r,"olive",16,8,30.,.36,moss=.8),cell=lambda S,r:rock(S,r,("000000","000000","550000","555500","AA5500"),11,8,60.,.05,.9),slab=lambda S,r:brick(S,r,("000055","555555","AAAAAA","FFFFFF","FFFFFF"),30,8,60.,.1),wet=lambda S,r:brick(S,r,("000055","000055","0000AA","0055AA","0055FF"),17,8,60.,.1),cloud=lambda S,r:puffs(S,r))
s2=Style(1,2,sky=[42,8,11],water=[24,63],wall={"outer":[40,41,43,45,51,58],"cell":[9,13,14,16,17,18],"wet":[59,60,61]},solid={"moss":[4,5,6,7],"stone":[44,46,79,80,81],"slab":[48,49,50,56,57],"cloud~":[12,15,32]},deco={"barwin":[19,20,21,22],"lava":[23,83],"grate":[25,26,27,28,29,30],"door":[33,34,35,36,37,38,39,47],"wetdoor":[64,65,66,67,68,69],"archwin":[52,53,54,55],"ivy":[72,73,74,75,76],"ivyout":[77,78]},live={70:"stone"},mats=FORT,fringe={"moss":[4,5,6,7],"tuft":[44,46,48,49,50,56,57,79,80,81]},backs=("coast","deep"),seed=3)
@paints("wetdoor")
def _(c,m,x,y,w,h):own(c,m,x,y,w,h,c.back,key=[])
@paints((1,1,"front"))
def _(c,m,x,y,w,h):own(c,m,x,y,w,h,c.back,k=.8)
@paints("ivyout")
def _(c,m,x,y,w,h):ivy(c,m,x,y,w,h)
def dress0(c):
    r=c.rng
    def f(x,y):
        if (c.zone[max(0,y-3),x]==2):return
        if r.random()<.5:crystal(c,x,y+1)
        else:cave.mushroom(c.back,x,y+1,int(r.integers(3,8)),[("AA0000","FF5500"),("0055AA","55AAFF"),("5500AA","AA55FF")][int(r.integers(3))])
    scatter(c,.03,f,("rock","brick"));ceiling(c,.03,lambda x,t:root(c,x,t,int(r.integers(14,44)),("0055AA","00AAAA","000055","00AA55","55FFAA")) if c.zone[t+4,x]!=2 or c.wall[t+4,x] else None);ceiling(c,.012,lambda x,t:drip(c,x,t));seat(c,150,72,0,names=("dark",))
def drip(c,x,t):
    e=np.flatnonzero(c.S[t+4:,x]);item(c,"drip",x,t,int(e[0])+t+4 if len(e) else 179)
def dress1(c):
    r=c.rng
    # the dormer windows keep their place: framed openings with a warm light
    for y,x in np.argwhere(c.m==15):
        X,Y_=x*16+2,TOP+y*16+8;arch(c.level,X,Y_+30,28,30,r,("550000","AA5555","FFAAAA","FFFFFF"),("550000","AA5500","FFAA00"));inn=np.zeros((PH,c.w),bool);inn[Y_+4:Y_+30,X+4:X+24]=True;q=c.level[...,:3].copy();k=inn&((np.arange(c.w)[None]-X-14)%30==0);bars(c.level,inn&np.isin((q//85*[1,4,16]).sum(2),[(H(z)//85*[1,4,16]).sum() for z in("550000","AA5500","FFAA00")]),X,Y_+30,28,30,7,("550000","550000"))
def dress2(c):
    r=c.rng;seat(c,120,70,0,names=("cell",));ceiling(c,.012,lambda x,t:chain(c,x,t,int(r.integers(12,34))) if c.wall[t+3,x] and c.st.wall.get(int(c.m[max(0,(t+4-TOP)//16),x//16]))=="cell" else None);ceiling(c,.010,lambda x,t:drip(c,x,t) if c.wall[t+3,x] else None)
STYLES={0:s0,1:s1,2:s2};DRESS={0:dress0,1:dress1,2:dress2}
BACKS={A:(("coast","deep","hall") if A<6 or A==20 else ("town",) if A<8 else ("above","deep") if A==14 else ("coast","deep")) for A in range(21)}
from living import *
def life_coast(b):
    b["movers"]=clouds(5,0,.02,(46,66),(.04,.08),True,1)+clouds(6,0,.05,(4,40),(.09,.2),False,2)+[mover("ship",0,2,.12,120,84,.2,620,1.,.06,turned=0),mover("boat",0,2,.10,420,96,-.06,560,1.,.05,turned=0)]+[mover("gull",0,3,.15,x,y,v,460,3,.03,x,ticks=8,turned=0) for x,y,v in((10,40,.4),(46,33,.44),(80,46,.38),(250,58,-.34),(300,24,.5))]+[mover("dolphin",2,3,.24,x,122,v,46,15,phase=p,every=e,turned=2) for x,v,p,e in((60,.8,0,520),(82,.8,14,520),(300,-.8,300,700),(520,.9,120,610))]+[mover("nearbat",0,4,.6,200,60,0.,460)][:0]
def life_deep(b):
    r=random.Random(4);M=[]
    for k in range(4):
        x,y,v=r.uniform(0,460),r.uniform(40,120),r.choice([-1,1])*r.uniform(.25,.5)
        M+=[mover("minnow" if k%2 else "minnow2",0,1,.2,x+r.uniform(-26,26),y+r.uniform(-12,12),v,460,3,.04,k*2+i*.2,ticks=9) for i in range(9)]
    M+=[mover("fish%d"%(k%5),0,2,.45,r.uniform(0,500),r.uniform(30,135),r.choice([-1,1])*r.uniform(.3,.8),520,r.uniform(2,7),.03,k,ticks=8) for k in range(7)]
    M+=[mover("bigfish",0,1,.25,90,70,-.18,900,6,.012,0,ticks=16),mover("jelly",3,2,.5,150,30,.012,60,5,.02,1,ticks=22),mover("jelly",3,2,.5,420,60,.010,70,4,.02,3,ticks=26),mover("jelly",3,1,.2,260,20,.009,50,4,.02,5,ticks=24),mover("horse",5,2,.4,230,96,high=3,often=.04,ticks=24)]
    b["movers"]=M;b["swarms"]=[swarm(16,1,1,("AAFFFF","55FFFF"),0,-.35,3,.05,par=.3),swarm(9,2,4,("FFFFFF","AAFFFF","AAFFFF"),0,-.6,4,.05,par=.6)]
def life_hall(b):b["movers"]=[mover("bat",0,1,.2,k*90,40+k*11,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(6)]+[mover("nearbat",0,2,.5,k*150,50+k*14,.8*(-1)**k,520,12,.047,k*2,ticks=4) for k in range(3)];b["swarms"]=[swarm(14,2,3,("FFFFAA","55AAFF"),.05,.02,8,.02,.045,par=.45)]
def life_town(b):
    b["movers"]=clouds(5,0,.02,(50,70),(.04,.08),True,3)+clouds(6,0,.05,(2,40),(.09,.2),False,5)+[mover("ship",0,1,.05,60,94,.14,560,1.,.06,turned=0)]+flock("pigeon",7,3,.25,(36,62),.62,3)+flock("pigeon",5,4,.5,(20,50),-.8,8,520)+[mover("swallow",0,4,.5,k*70,24+k*5,1.5*(-1)**k,480,14,.05,k,ticks=5) for k in range(4)]+[mover("ox",0,4,.42,40,152,.14,900,ticks=10,turned=1)]
def life_above(b):b["movers"]=clouds(4,0,.02,(60,90),(.05,.1),True,2)+clouds(5,1,.08,(16,70),(.2,.45),False,1)+[mover("eagle",0,2,.25,80,46,.5,700,9,.02,0,ticks=14),mover("eagle",0,2,.25,480,70,-.4,640,7,.025,2,ticks=14)]+flock("gull",6,2,.2,(40,80),.45,6)
LIFE=dict(coast=life_coast,deep=life_deep,hall=life_hall,town=life_town,above=life_above)
SKYBIRDS=lambda c,n=5,name="bird",y=(30,66),slot=2:c.movers.extend([mover(name,0,slot,1.3,60+i*9+(i%2)*4,y[0]+(i*7)%(y[1]-y[0]),2.0,1400,5,.045,i,ticks=5) for i in range(n)])
def runners(c,name,p,v,names=None,long=(60,150),every=(500,1100),way=4,slot=1,dy=None,clear=16):
    "small beasts that run along the ground now and then"
    T=tops(c.S,clear);H_={}
    for x,y in T:H_.setdefault(y,[]).append(x)
    h=SP[name][0].shape[0]
    for y,xs in H_.items():
        xs=np.array(xs)
        for r in np.split(xs,np.flatnonzero(np.diff(xs)>1)+1):
            if len(r)<long[0]:continue
            if names and c.st.solid.get(int(c.m[min(9,(y+2-TOP)//16),r[len(r)//2]//16]),"").rstrip("~") not in names:continue
            for k in range(max(1,int(len(r)/200))):
                if c.rng.random()>p:continue
                n=min(len(r)-20,c.rng.uniform(*long));x=r[0]+c.rng.uniform(0,len(r)-n-16);s=1 if c.rng.random()<.5 else -1
                c.movers.append(mover(name,way,slot,1.,x,y-h+(0 if dy is None else dy),v*s if way==4 else v,n,0,.05,c.rng.uniform(0,900) if way==4 else c.rng.uniform(0,2),c.rng.uniform(*every),ticks=5,turned=2))
def frontlayer(c,f,p=(70,200),h=30):
    "things very near to us at the lower edge"
    w=int((c.w-320)*1.35)+330;a=np.zeros((PH,w,4),"u1");x=c.rng.uniform(20,80)
    while x<w:f(a,x,c.rng);x+=c.rng.uniform(*p)
    a[:PH-h]=0;c.front=(1.35,a)
def rockfront(cols=("000000","000000","000055","0055AA","5555AA")):
    def f(a,x,r):h=int(r.integers(8,17));g.paste(a,g.stone(int(h*r.uniform(1.4,2.)),h,r,cols),x,PH+3)
    return f
def ends(c):
    "torches get their flame and their holder"
    c.items=[(i[0],i[1],i[2],i[3],num("torch") if i[3]!=1 else num("campfire"),num("stand") if i[3]==0 else 0) if i[0]=="torch" else i for i in c.items]
d0,d1,d2=dress0,dress1,dress2
def dress0(c):
    d0(c);r=c.rng;indoor=c.A not in(2,5);frontlayer(c,rockfront());ends(c);runners(c,"crab",.5,.25,("rock","brick","wet"),(50,110),way=1,every=(0,1),clear=20)
    c.movers+=[mover("nearbat",0,0,.9,200+k*170,44+k*13,(1.+.2*k)*(-1)**k,900,14,.047,k*2,ticks=4) for k in range(3)] if indoor else []
    if not indoor:SKYBIRDS(c,4,"bigull")
    c.swarms=[swarm(10,1,3,("AAFFFF","0055AA"),.05,.03,9,.02,.045,w=c.w*1.)]
def dress1(c):
    d1(c);r=c.rng;ends(c);T=[(x,y) for x,y in tops(c.S,30) if y<120];c.swarms=[]
    for k in range(c.w//150):
        if T:x,y=T[int(r.integers(len(T)))];c.movers.append(mover("peck",5,1,1.,x-4,y-6,ticks=int(r.integers(18,40)),swing=0,phase=r.uniform(0,9),turned=int(r.integers(0,2))))
    # washing lines from house to house, high enough to walk under them
    x=60
    while x<c.w-90:
        n=int(r.integers(56,96));free=~c.S[TOP:,x:x+n]
        if free[10:60].all() and (c.zone[60,x:x+n]==1).all() and not c.wall[30:70,x+6:x+n-6].all():line(c,x,int(r.integers(34,46)),n);x+=n+r.integers(60,200)
        else:x+=24
    SKYBIRDS(c,3,"pigeon",(26,50))
def line(c,x,y,n):
    h,a=sway(c);r=c.rng
    for i in range(n):h[int(y+np.sin(np.pi*i/n)*7),x+i]=[*H("555500"),255]
    i=6
    while i<n-14:
        w=int(r.integers(6,12));hh=int(r.integers(8,15));col=[("FFFFFF","AAAAFF"),("FF5555","AA0000"),("55AAFF","0055AA"),("FFFF55","FFAA00"),("AAFFAA","55AA55")][int(r.integers(5))];s=np.zeros((hh,w,4),"u1");s[...,3]=255;s[...,:3]=H(col[0]);s[:,w*2//3:,:3]=H(col[1]);s[hh-1,::2]=0;k=int(r.integers(0,3))
        if k==0:s[hh//2:,w//2-1:w//2+1]=0
        elif k==1:s[4:,:2]=0;s[4:,-2:]=0
        yy=int(y+np.sin(np.pi*(i+w/2)/n)*7)
        for j in range(hh):
            if yy+j<PH:q=s[j,:,3]>0;h[yy+j,x+i:x+i+w][q]=s[j][q];a[yy+j,x+i:x+i+w][q]=min(3,j//4)
        i+=w+int(r.integers(2,7))
def dress2(c):
    d2(c);ends(c);r=c.rng;runners(c,"rat",.8,.9,("moss",));c.swarms=[swarm(12,1,1,("555500","AA5500"),.06,.03,8,.02,.05,w=c.w*1.)]
    def spider(x,t):
        if c.st.wall.get(int(c.m[max(0,(t+4-TOP)//16),x//16]))=="cell" and c.wall[t+3,x]:c.movers.append(mover("spider",3,1,1.,x-5,t+4,.02,float(r.uniform(16,40)),0,0,r.uniform(0,6),max(1,t),ticks=14))
    ceiling(c,.008,spider)
    # flags where the wall ends against the sky
    for x in range(30,c.w-30,8):
        col=c.S[:,x];y=int(np.argmax(col)) if col.any() else 0
        if 60<y<150 and (c.zone[y-40:y,x-3:x+24]==1).all() and not c.wall[y-40:y-1,x-3:x+24].any() and c.S[y+2,x-3:x+6].all() and r.random()<.12:
            for k in range(34):c.back[y-k,x-1:x+1]=[[*H("AA5500"),255],[*H("550000"),255]]
            item(c,"flag",x+1,y-34,num("redflag"),0);break
    if c.A in(8,9,10,11,12,13,16,17,18,19):SKYBIRDS(c,3,"crow",(26,56),3)
DRESS={0:dress0,1:dress1,2:dress2}
