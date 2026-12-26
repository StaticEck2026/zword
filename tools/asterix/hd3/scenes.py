"""The pictures between the rounds: living backdrops, the game's own people in front of them."""
import sys,os;HD3=os.path.dirname(os.path.abspath(__file__));os.chdir(HD3+"/../hd2");sys.path[:0]=[HD3,HD3+"/../hd2"]
from living import *;import living as L,importlib,scene
W_={w:importlib.import_module("w%d"%w) for w in range(1,9)}
os.chdir(HD3);import masks,scr
def back(w,name,up=0,cam=0,skyup=0):
    q=W_[w];b=q.B[name]();getattr(q,"LIFE",{}).get(name,lambda b:0)(b);o=dict(sky=b["sky"][:180,:320].copy(),layers=[],movers=[],swarms=[])
    for f,a,*d in b["layers"]:
        a=a[:180];x=int(cam*f);i=(np.arange(320)+x)%a.shape[1];v=np.zeros((180,320,4),"u1");c=a[:,i] if not d else a
        if d:v=np.zeros_like(a)
        v[:180-up]=c[up:];v[180-up:]=c[-1:];o["layers"].append([v,d[0] if d else 0.,None])
    for m in b.get("movers",[]):
        m=list(m);m[8]-=cam*m[7];m[9]-=up if m[5] else skyup;m[7]=0.;o["movers"].append(m)
        if m[4]==3 and m[15]:m[15]=max(0,m[15]-up)
    for s in b.get("swarms",[]):
        s=list(s);s[6]=0.;s[1]=min(s[1],len(o["layers"]));o["swarms"].append(s)
    return o
def add_layer(o,a,amt=None,front=False,drift=0.):o.setdefault("front",[]) ;(o["front"] if front else o["layers"]).append([a,drift,amt])
def blades(surf,cols,seed,dens=.8,hh=(2,3,3,4,4,5,6),x0=0,x1=320):
    "grass that moves in the wind"
    a=blank(320);m=np.zeros((PH,320),"u1");R=random.Random(seed)
    for x in range(x0,x1):
        if R.random()<dens:
            h=R.choice(hh);c=R.choice(cols)
            for k in range(h):
                y=int(surf[x])-k
                if 0<=y<PH:a[y,x]=[*H(c[min(2,int(k/h*3))]),255];m[y,x]=min(2,int(k*.45))
    return a,m
GREEN=[("005500","55AA00","AAFF00"),("55AA00","55AA00","AAFF00"),("55AA00","AAFF00","AAFF55"),("005500","55AA00","55AA00")]
NIGHTG=[("000055","005500","55AA00"),("000000","005500","005555"),("005500","005555","55AA55")]
def soil(surf,seed,r=("550000","AA5500","AA5500","FFAA55"),sx=9,sy=7):
    S_=np.arange(PH)[:,None]>=surf[None]+4;return rock(S_,G(seed),["000000",r[0],r[1],r[2],r[3]],sx,sy,30.,.35)
def meadow(o,seed,g_=("55AA00","AAFF00","005500"),cols=GREEN,base=118,amp=1.2,dirt=None,bloom=True,roots_=()):
    surf=np.round(wave(320,base,amp,seed)).astype(float);a=soil(surf,seed) if dirt is None else dirt(surf)
    for x,w in roots_:scene.roots(a,surf-2,x,w,int(x))
    t=blank(320);scene.grassy(t,surf-3,g_[0],g_[1],g_[2],seed,9);k=(t[...,3]>0)&(np.arange(PH)[:,None]<surf[None]+4+(np.arange(320)*7%5>2)[None]);a[k]=t[k];add_layer(o,a);b,m=blades(surf-2,cols,seed+1,.6);add_layer(o,b,m)
    b,m=blades(surf+2,cols,seed+2,.9,(3,4,4,5,5,6,7));add_layer(o,b,m,True)
    if bloom:
        R=random.Random(seed)
        for i in range(13):
            x=R.randint(6,314);y=int(surf[x])-R.randint(4,8);c=R.choice(["FFFFFF","FFFF55","FF5555","FF55AA"])
            for dx,dy in((0,1),(1,0),(-1,0),(0,-1)):
                if 0<=x+dx<320:b[y+dy,x+dx]=[*H(c),255];m[y+dy,x+dx]=2
            b[y,x]=[*H("FFAA00"),255];m[y,x]=2
            for k in range(2,6):b[y+k,x]=[*H("005500"),255];m[y+k,x]=1
    return surf
def bigtree(x,foot,tw,cw,ch,seed,ramp_=g.SUN,trunk=("000000","550000","AA5500","AA5500","FFAA55"),out="005500",top=-14):
    s=G(seed);a=blank(320);h=foot-top;bk=g.bark(tw,h-ch+22,s,flare=int(tw*.55),knots=1,fd=8.,ramp=trunk);nz=N.noise((bk.shape[0],1),G(seed+1),(9,0))[:,0]*.7+N.noise((bk.shape[0],1),G(seed+2),(1.8,0))[:,0]*.7
    for y in range(bk.shape[0]):bk[y]=np.roll(bk[y],int(round(nz[y]*min(1,(bk.shape[0]-1-y)/12.))),0)
    k_=(bk[...,:3]==0).all(2)&(bk[...,3]>0)&~binary_erosion(bk[...,3]>0,np.ones((3,3)),2);bk[k_,:3]=H(trunk[1]);g.paste(a,bk,x,foot);g.paste(a,g.leaves(cw,ch,g.crownballs(cw,ch,s,46),ramp_,s,outline=out,amb=-.20),x,top+ch);return a
def scroll(x0=26,x1=294,y0=129,y1=178,seed=5):
    "a strip of parchment, rolled up at both ends"
    a=blank(320);r=G(seed);Y,X=np.mgrid[:PH,:320];n=noise((PH,320),r,(3,7));e=noise((PH,320),r,(.8,2.4));S_=(X>=x0+6)&(X<x1-6)&(Y>=y0+2+(e>1.1))&(Y<y1-2-(e<-1.1));l=.74+n*.06+noise((PH,320),r,1.)*.03
    l-=.30*np.exp(-(X-x0-6)/7.)+.30*np.exp(-(x1-6-X)/7.)+.10*np.exp(-(Y-y0-2)/3.)+.22*np.exp(-(y1-3-Y)/3.);o=ramp(l,["AA5500","FFAA55","FFFFAA","FFFFAA","FFFFFF"],(.34,.56,.80,1.02),.18);a[S_,:3]=o[S_];a[S_,3]=255
    k=S_&~binary_erosion(S_);a[k,:3]=H("AA5500")
    for x in(x0+5,x1-6):                                  # the rolls
        u=(X-x)/7.;m=(abs(u)<=1)&(Y>=y0)&(Y<y1);l=.80-(u+.35)**2*.75+n*.05;o=ramp(l,["550000","AA5500","FFAA55","FFFFAA"],(.10,.42,.72),.18);a[m,:3]=o[m];a[m,3]=255
        for y,c in((y0-3,"AA5500"),(y0-2,"FFAA55"),(y0-1,"550000"),(y1,"FFAA55"),(y1+1,"550000")):
            if 0<=y<PH:q=(Y==y)&(abs(X-x)<3);fill(a,q,c)
        ro=(((X-x)/7.)**2+((Y-y1+1)/2.)**2<1)&(Y<y1+1);fill(a,ro,"AA5500");ro=(((X-x)/4.)**2+((Y-y1+1)/1.2)**2<1);fill(a,ro,"550000")
    dn(a,(S_)&((X==x0+13)|(X==x0+14)|(X==x1-14)),1);return a
PM=masks.cards();CR=masks.R
def people(i,dx=32,dy=6):
    p=scr.pic(CR["card%d"%i]);a=blank(320);m=PM[i];y,x=np.nonzero(m);k=(x+dx>=0)&(x+dx<320)&(y+dy>=0)&(y+dy<PH);a[y[k]+dy,x[k]+dx,:3]=p[y[k],x[k]];a[y[k]+dy,x[k]+dx,3]=255
    return a
def shadow(o,i,y=119,dark=1):
    "a soft shadow on the ground under everybody"
    a=people(i);k=np.flatnonzero((a[y-14:y+2,:,3]>0).any(0));return k
def dust(o,spots):
    for x,y,p in spots:o["swarms"].append(list(swarm(7,len(o["layers"]),4,("FFFFFF","AAFFFF","AAAAFF","FFFFFF"),-.16,-.10,1.5,.05,par=0.,w=26,top=y-9,low=y)));o["swarms"][-1][0]=5
def card0():
    o=dict(sky=pickle.load(open("../hd/sky.pkl","rb"))[0][:180].copy(),layers=[],movers=clouds(6,0,0.,(2,44),(.09,.2),False,2)+clouds(4,0,0.,(40,60),(.04,.08),True,3),swarms=[]);r=pickle.load(open("../hd/room1.pkl","rb"))[0]
    for n,x,up in(("coast",60,36),("village",150,34),("woods",300,30)):
        a=np.zeros((180,320,4),"u1");c=r[n][:,x:x+320];a[:180-up]=c[up:];a[180-up:]=c[-1:];add_layer(o,a)
    o["movers"]+=flock("bird",5,2,0.,(34,56),.7,4)+[mover("ship",0,1,0.,40,60,.12,560,1.,.06,turned=0)]
    add_layer(o,bigtree(52,120,34,128,66,3));add_layer(o,bigtree(278,120,40,150,72,8,g.SUN2));meadow(o,3,roots_=((52,34),(278,40)))
    o["movers"]+=[mover("butterfly",0,6,0.,60,96,.3,460,7,.05,1,ticks=6),mover("boar",4,5,0.,-30,110,1.3,380,phase=300,every=1300,ticks=5)];o["swarms"]+=[swarm(12,7,1,("55AA00","FFAA00","AAFF00"),-.2,.32,9,.03,par=0.,sprite="leaf0",frames=4,low=122)];return o
def card1():
    o=back(1,"coast",34,700);R=random.Random(4)
    for x0,s,f,sd in((0,1,(("000055","0000AA","5555AA","5555FF","AAAAFF")),21),(320,-1,("000000","000055","555555","5555AA","AAAAFF"),22)):
        a=blank(320);Y,X=np.mgrid[:PH,:320];n=noise((PH,1),G(sd),(9,0))[:,0]*7+noise((PH,1),G(sd+3),(2.5,0))[:,0]*2.5;w=(118 if s>0 else 104)-np.arange(PH)*(.16 if s>0 else .30)+n+18*np.exp(-(118-np.arange(PH)).clip(0)/9.);S_=(X<w[:,None]) if s>0 else (X>320-w[:,None]);S_&=Y<124;add_layer(o,rock(S_,G(sd),list(f),19,14,60.,.35));k=o["layers"][-1][0]
        for y in range(8,110,11):                         # grass and moss on the ledges
            for q in range(R.randint(4,14)):
                x=int(w[y] if s>0 else 319-w[y])-s*R.randint(0,18);yy=y+R.randint(-2,2)
                if 0<=x<320 and k[yy,x,3]:
                    for t in range(R.randint(2,5)):k[max(0,yy-t),x]=[*H(["005500","55AA00","AAFF00"][min(2,t)]),255]
    def path(surf):S_=np.arange(PH)[:,None]>=surf[None];return rock(S_,G(9),["000055","0055AA","5555AA","55AAFF","AAAAFF"],13,8,40.,.3)
    meadow(o,14,dirt=path,base=119,bloom=False);o["movers"]+=[mover("eagle",0,len(o["layers"])-4,0.,60,26,.4,460,8,.02,0,ticks=14),mover("lizard",4,5,0.,0,118,.9,330,phase=500,every=1500,ticks=6)]
    for i in(-1,-2):                                      # a stony path has less grass
        a,_,m=(o["layers"]+[])[i] if i==-1 else o["front"][0];R2=random.Random(5)
        for x in range(320):
            if 70<x<262 and R2.random()<.72:a[:,x]=0
    return o
def card2():
    o=back(2,"snow",42,300)
    for x,h,sd in((30,112,1),(74,84,2),(262,120,3),(300,92,4),(214,70,5)):a=blank(320);g.paste(a,W_[2].snowpine(int(h*.5),h,G(sd),("005500","005555","55AA55","AAFFFF","FFFFFF")) if hasattr(W_[2],"snowpine") else __import__("back2").snowpine(int(h*.5),h,G(sd),("005500","005555","55AA55","AAFFFF","FFFFFF")),x,120);add_layer(o,a)
    surf=wave(320,118,1.4,6);a=blank(320);ground(a,surf-3,("5555AA","AAAAFF","FFFFFF","FFFFFF"),6,16);b=soil(surf+6,5,("555555","AAAAAA","AAAAAA","FFFFFF"));k=b[...,3]>0;a[k]=b[k];add_layer(o,a)
    a=blank(320);ground(a,surf+1.5+np.round(np.sin(np.arange(320)*.21)),("AAAAFF","FFFFFF","FFFFFF","FFFFFF"),8,14);a[126:]=0;add_layer(o,a,None,True)
    b,m=blades(surf+2,[("55AA55","AAFFFF","FFFFFF"),("005500","55AA55","AAFFFF")],8,.16,(4,5,6,7));add_layer(o,b,m,True)
    o["movers"]+=[mover("hare",4,9,0.,20,109,1.1,360,phase=200,every=1100,ticks=5)];o["swarms"]=[swarm(70,99,1,("FFFFFF","FFFFFF","AAFFFF"),-.25,.42,5,.03,par=0.),swarm(26,99,2,("FFFFFF",),-.4,.7,7,.03,par=0.)];return o
def card3():
    o=back(3,"thicket",30,200);T=("000000","000000","550000","AA5500","AA5555");C=["000000","000055","005500","0055AA","55AAAA"]
    add_layer(o,bigtree(44,120,36,150,70,13,C,T,"000055"));add_layer(o,bigtree(268,120,44,170,76,18,C,T,"000055"));meadow(o,4,("005500","55AA00","000055"),NIGHTG,dirt=lambda s:soil(s,4,("000055","550000","555500","AA5500")),bloom=False,roots_=((44,36),(268,44)))
    n=len(o["layers"]);o["movers"]+=[mover("owl",5,n,0.,86,34,ticks=40,swing=1),mover("fox",4,n-1,0.,-20,109,1.,390,phase=600,every=1500,ticks=6)];o["swarms"]+=[swarm(14,n,3,("FFFF55","AAFF55"),.05,.02,12,.02,.045,par=0.,low=120,top=50)];return o
def card4():
    o=back(4,"greek",34,520);S_=lambda x,w,h:None
    for x in(38,196,290):                                 # columns of a ruined temple
        a=blank(320);h=[128,60,128][(38,196,290).index(x)];X=np.arange(320);w=9
        for y in range(118-h,119):
            if y<0:continue
            hw=w+1.5*(y-118+h)/h+(4 if y>112 or (h==128 and y<6) else 2 if y>109 else 0);k=abs(X-x)<=hw;u=(X-x)/hw;l=.62-u*.5+.16*np.sin((X-x)*1.55)*(y<109)+(.2 if y in(110,113) else 0)-(.3 if y==112 else 0)
            if h==60 and y<118-h+5 and (X[0]*0+1):k&=((X*7+y*3)%9)<(y-(118-h))*2.4
            q=np.digitize(l+(by(PH,320)[y]-.5)*.2,(.22,.46,.74));c=np.stack([H(z) for z in("555555","AAAA55","FFFFAA","FFFFFF")])[q];a[y,k,:3]=c[k];a[y,k,3]=255
        R=random.Random(x)
        for t in range(3):                                # ivy
            xx=x+R.randint(-8,8)
            for y in range(R.randint(66,96) if h>60 else 80,118):
                if a[y,min(319,xx),3] and R.random()<.8:a[y,min(319,xx)]=[*H(R.choice(["005500","55AA00","AAFF00"])),255]
                xx+=R.choice([-1,0,0,1])
        add_layer(o,a)
    def flags(surf):S_=np.arange(PH)[:,None]>=surf[None]-1;return brick(S_,G(7),["555500","AA5500","AAAA55","FFFFAA","FFFFFF"],26,8,40.,.3,moss=.4)
    meadow(o,24,dirt=flags,base=118,amp=.4,bloom=True);R=random.Random(3)
    for a in(o["layers"][-1][0],o["front"][0][0]):
        for x in range(320):
            if R.random()<.45:a[:,x]=0
    a=o["layers"][-2][0];b=flags(np.full(320,117.));k=(b[...,3]>0)&~((np.arange(320)*13%37<9)[None]&(np.arange(PH)[:,None]<120));a[k]=b[k]
    o["movers"]+=[mover("lizard",4,7,0.,0,113,.8,330,phase=300,every=1300,ticks=6),mover("butterfly2",0,7,0.,60,90,.3,460,7,.05,1,ticks=6)];return o
def card5():
    o=back(5,"atsea",44,0);surf=wave(320,116,1.5,8);a=blank(320);k=np.arange(PH)[:,None];w=soil(surf,3)
    b=sand((k>=surf[None]-5),G(4));add_layer(o,b);
    f=blank(320);R=random.Random(5)                        # shells, stones, a starfish
    for i in range(16):
        x=R.randint(4,312);y=int(surf[x])+R.randint(-3,8);c=R.choice([("FFFFFF","AAAAFF"),("FFAAAA","AA5555"),("FFFFAA","AA5500"),("AAAAAA","555555")]);f[y,x:x+3]=[*H(c[0]),255];f[y+1,x:x+4]=[*H(c[1]),255]
    add_layer(o,f);q=sand((k>=surf[None]+5),G(6));add_layer(o,q,None,True);b,m=blades(surf+8,[("555500","AAAA55","FFFFAA"),("005500","55AA00","AAFF55")],12,.10,(7,9,11,13));add_layer(o,b,m,True);n=len(o["layers"])
    o["movers"]+=[mover("crab",1,n,0.,220,107,.25,60,ticks=10),mover("bigull",0,n,0.,60,34,.9,520,6,.04,0,ticks=8)];return o
def card6():
    o=back(6,"desert",36,60);surf=wave(320,117,2.,8);a=blank(320);back5=__import__("back5");back5.dunes(a,surf-6,("AA5500","FFAA00","FFAA55","FFFF55"),8);add_layer(o,a);a=blank(320);back5.dunes(a,surf+4,("AA5500","FFAA55","FFFF55","FFFFAA"),11);add_layer(o,a,None,True)
    b,m=blades(surf+7,[("555500","AAAA55","FFFF55"),("005500","55AA00","AAAA55")],3,.07,(6,8,10));add_layer(o,b,m,True);n=len(o["layers"]);a=blank(320);g.paste(a,palm(112,G(5)),286,122);o["layers"].insert(-1,[a,0.,None]);o["movers"]+=[mover("scarab",4,n+1,0.,0,110,.6,330,phase=200,every=1300,ticks=6)];return o
def card7():
    o=back(8,"palace",30,150)
    a=blank(320);k=np.arange(PH)[:,None]*np.ones((1,320));S_=(k>=78)&(k<112);b=plaster(S_,G(5),("AA5555","FFAAAA","FFAAAA","FFFFFF","FFFFFF"),spots=("550000","AA5555","FFAA55","FFFFAA","FFFFFF"));a[S_]=b[S_]
    for x in range(-10,330,46):box(a,x,112,9,44,("AA5555","FFFFAA","FFFFFF"));box(a,x-2,71,13,5,("AA5555","FFFFAA","FFFFFF"))
    box(a,0,79,320,5,("AA5555","FFFFAA","FFFFFF"));fill(a,k==84,"AA5555");add_layer(o,a);R=random.Random(8)
    for x in range(12,320,46):
        q=g.leaves(26,16,g.crownballs(26,18,G(x),12),g.NEAR,G(x),outline="005500");a=blank(320);g.paste(a,q,x+4,78);
        for i in range(12):
            y=R.randint(64,74);z=x+4+R.randint(-10,10)
            if a[y,min(z,319),3]:a[y:y+2,z:z+2]=[*H(R.choice(["FF55AA","FFFFFF","FF5555","FFFF55"])),255]
        add_layer(o,a)
    def tiles_(surf):S_=np.arange(PH)[:,None]>=110;return brick(S_*np.ones((1,320),bool),G(4),["AA5500","FFAA55","FFFFAA","FFFFAA","FFFFFF"],22,6,60.,.2,worn=.04)
    add_layer(o,tiles_(0));a=tiles_(0);a[:122]=0;add_layer(o,a,None,True);b,m=blades(np.full(320,124.),GREEN,5,.10,(3,4,5));add_layer(o,b,m,True);n=len(o["layers"]);o["movers"]+=[mover("peacock",1,n-1,0.,240,98,.15,60,ticks=24),mover("dove",0,n,0.,60,40,.7,500,6,.04,0,ticks=6)];return o
CARDS=[card0,card1,card2,card3,card4,card5,card6,card7]
def flat(o,extra=()):
    "how it looks at the start, without the things that move"
    a=o["sky"].copy()
    for l,*_ in o["layers"]+[[e] for e in extra]+o.get("front",[]):l=l[:,:320];k=l[...,3]>0;a[k]=l[k]
    return a
if __name__=="__main__":
    from PIL import Image;from multiprocessing import Pool
    def one(i):o=CARDS[i]();return flat(o,[people(i)]) if i!=1 else flat(o,[people(i)])
    with Pool(4) as p:Q=p.map(one,range(8),1)
    s=scroll();C=Image.new("RGB",(4*644,2*364))
    for i,a in enumerate(Q):k=s[...,3]>0;a[k]=s[k];C.paste(Image.fromarray(a[...,:3]).resize((640,360),0),(i%4*644,i//4*364))
    C.save("a.png")
