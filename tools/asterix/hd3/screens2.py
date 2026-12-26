"""Title and world map."""
from scenes import *
from scipy.ndimage import binary_propagation,zoom
from scr import *
import scr
RR_=CR
def cons(a,dx=32,dy=-6):
    "a console picture (192x256x..) at its place on the wide one"
    o=np.zeros((180,320)+a.shape[2:],a.dtype);o[0:180,dx:dx+256]=a[-dy:-dy+180];return o
def tone(p):return np.digitize(p.astype(int).sum(-1),(100,300,600))   # olive tones 0..3: black, 555500, AAAA55, FFFFAA
def title():
    p=pic(RR_["t5730"]);b=pic(RR_["t5520"]);OL=H("555500")
    hole=np.zeros((192,256),bool);k=(p==0).all(-1);hole[10:70,20:58]=k[10:70,20:58];hole[28:70,190:226]=k[28:70,190:226];hole=cons(hole)
    hole=hole.astype(bool)
    o=dict(sky=sky([(0,"0055FF"),(16,"00AAFF"),(40,"55AAFF"),(60,"AAFFFF"),(84,"FFFFFF")]),layers=[],swarms=[],movers=clouds(6,0,0.,(4,30),(.10,.22),False,2))
    a=blank(320);peaks(a,70,(10,26),(20,40),30,("5555AA","55AAFF","AAAAFF","AAFFFF"),4,foot=70);sea(a,60,("0055AA","0055FF","00AAFF","55AAFF"),3,y1=80);add_layer(o,a);o["movers"]+=flock("speck",6,1,0.,(14,50),.5,4)+[mover("ship",0,1,0.,40,44,.14,460,1.,.06,turned=0)]
    Y,X=np.mgrid[:PH,:320].astype(float);r=G(3);FULL=np.ones((180,320),bool)
    lamp=lambda x,y,q:np.exp(-(((X-x)/q)**2+((Y-y)/q)**2));l=.36+.52*lamp(45,64,62)+.52*lamp(275,64,62)+.10*lamp(160,50,90)-.12*np.exp(-(((X-160)/100)**4+((Y-102)/18)**4))-.22*np.clip((Y-118)/50,0,1)
    n,u,v,j,c=courses(180,320,G(11),22,11);f=noise((180,320),r,1.1);t=r.uniform(-1,1,c)[n]*.09;bev=.13*(v<.2)+.09*(u<.1)-.14*(v>.8)-.1*(u>.9);ch=(r.uniform(0,1,c)[n]<.12)*.9*(abs(u-.5)>.36);q=np.where(j+f*.35-ch<.75,l-.30,l+t+bev+f*.035+noise((180,320),r,(8,14))*.05)
    w=rgba(ramp(q,["000000","550000","555500","AA5500","AAAA55","FFFFAA"],(.13,.33,.50,.74,1.02),.16),FULL)
    m=(noise((180,320),G(8),(4,6))+.8*(v<.3)>2.1);w[m,:3]=ramp(q,["000000","005500","005500","55AA00","55AA00"],(.2,.36,.6,.9),.2)[m]
    whole=w.copy();e=binary_dilation(hole,np.ones((3,3)),1)&~hole
    # broken edge: light below and right of the hole, shade above and left; cracks running away
    up=np.roll(hole,-2,0)|np.roll(hole,-2,1);lo=np.roll(hole,2,0)|np.roll(hole,2,1)
    ring=binary_dilation(hole,np.ones((3,3)),2)&~hole;w[ring&lo,:3]=H("AAAA55");w[e&lo,:3]=H("FFFFAA");w[ring&up&~lo,:3]=H("550000");w[e&up&~lo,:3]=H("000000")
    L_,k_=label(hole)
    for i in range(1,k_+1):
        if (L_==i).sum()<200:continue
        ys,xs=np.nonzero(L_==i);cy,cx=ys.mean(),xs.mean()
        for z in range(9):
            an=z/9*6.28+r.uniform(-.3,.3);x,y=cx,cy;s=0
            while s<int(r.integers(9,22)):
                x+=np.cos(an);y+=np.sin(an);an+=r.uniform(-.35,.35)
                if not(0<=int(y)<120 and 0<=int(x)<320):break
                if not hole[int(y),int(x)]:s+=1;w[int(y),int(x),:3]=H("000000")
    w[hole]=0
    # inside of the wall, seen at the upper left of the opening
    th=hole&~np.roll(np.roll(hole,3,0),3,1);w[th]=[*H("550000"),255];th2=hole&~np.roll(np.roll(hole,1,0),1,1);w[th2]=[*H("000000"),255]
    # banners and torches
    for x in(5,289):
        yy,xx=np.mgrid[:96,:26];wob=np.sin(yy*.09+xx*.05)*1.2;S_=(yy<96-abs(xx-12.5)*.9);l_=.60+np.sin(xx*.55+yy*.03)*.17-.1*(yy/96)+noise((96,26),r,1.)*.03;c_=ramp(l_,["550000","AA0000","FF0000","FF5555"],(.38,.62,.86),.2);bn=rgba(c_,S_)
        ed=S_&((xx<2)|(xx>23)|(yy<3)|(yy>91-abs(xx-12.5)*.9));bn[ed,:3]=ramp(l_,["AA5500","FFAA00","FFFF55"],(.5,.72),.2)[ed]
        for (gy,gx,rr) in((34,12.5,8.2),):
            d=np.hypot(yy-gy,xx-gx);k2=(abs(d-rr)<1.3);bn[k2,:3]=ramp(l_,["AA5500","FFAA00","FFFF55"],(.5,.72),.2)[k2];k2=(abs(d-rr)<2.6)&(d>rr)&((np.arctan2(yy-gy,xx-gx)*4).astype(int)%2==0);bn[k2,:3]=H("FFAA00")
        for gy in(56,62,68):k2=(abs(yy-gy)<1)&(abs(xx-12.5)<7-abs(gy-56)*.2);bn[k2,:3]=H("FFAA00")
        for a_ in(w,whole):
            put(a_,np.where(bn[...,3:]>0,np.concatenate([np.zeros((96,26,3),"u1"),bn[...,3:]],2),0).astype("u1"),x+2,7);put(a_,bn,x,5);box(a_,x-3,6,32,3,("550000","AA5500","FFAA55"))
    for x in(45,275):
        for a_ in(w,whole):
            for i,(hw,c0) in enumerate(((4,"FFAA55"),(4,"AA5500"),(3,"AA5500"),(2,"AA5500"),(2,"550000"),(2,"AA5500"),(1,"550000"),(1,"AA5500"),(1,"550000"))):a_[74+i,x-hw:x+hw]=[*H(c0),255];a_[74+i,x+hw-1]=[*H("550000"),255]
        o["movers"].append(mover("campfire",5,4,0.,x-8,62,ticks=5))
    o["layers"].append([w,0.,None])
    plug=np.zeros_like(whole);near=binary_dilation(hole,np.ones((3,3)),24);plug[near]=whole[near]
    pl=plug.copy();pl[:,160:]=0;pr=plug.copy();pr[:,:160]=0
    # the marble head: the game's own drawing in the colours of stone
    t_=tone(b);bg=(b==OL).all(-1);bx=np.zeros_like(bg);bx[56:124,96:172]=1;out=binary_propagation(bg&bx&~binary_dilation(~bx,np.ones((3,3))),mask=None) if 0 else None
    sd=np.zeros_like(bg);sd[50:128,90]=1;sd[50:128,175]=1;sd[50,90:176]=1;lim=np.zeros_like(bg);lim[50:124,90:176]=1;out=binary_propagation(sd,mask=bg&lim|sd);bust=lim&~out;bust[:52]=0
    B_=np.zeros((192,256,4),"u1");R_=np.stack([H(c) for c in("000000","555555","AAAAAA","FFFFFF")]);B_[bust,:3]=R_[t_][bust];B_[bust,3]=255
    yy,xx=np.mgrid[:192,:256];sh=bust&(t_==2)&((xx-128)*.8+(yy-90)*.5+by(192,256)*22>24);B_[sh,:3]=H("5555AA");sh=bust&(t_==1)&((xx-128)*.6+(yy-90)*.5+by(192,256)*22>40);B_[sh,:3]=H("000055")
    B_=cons(B_);sh_=blank(320);k=np.roll(np.roll(B_[...,3]>0,2,0),4,1)&~(B_[...,3]>0);sh_[k]=[*H("000000"),255];sh_[~by(180,320).__gt__(.25)]=0;q=blank(320);put(q,sh_,0,0);put(q,B_,0,0)
    # the name of the game: its own letters, lit from above
    G_=(p==H("FFAA00")).all(-1);E_=(p==H("AA5500")).all(-1);ys=np.nonzero(G_)[0];y0,y1=ys.min(),ys.max();lg=np.zeros((192,256,4),"u1");f_=(np.arange(192)-y0)/(y1-y0);l_=1.02-f_[:,None]*.95+np.zeros((192,256));l_+=.25*(G_&~np.roll(G_,1,0))-.12*(G_&~np.roll(G_,-1,0));c_=ramp(l_,["FF5500","FFAA00","FFFF00","FFFFAA"],(.16,.52,.92),.3);lg[G_,:3]=c_[G_];lg[E_,:3]=H("550000");lg[G_|E_,3]=255;lg=cons(lg);d=blank(320)
    k=lg[...,3]>0
    for i in(3,2,1):d[np.roll(np.roll(k,i,0),i,1)]=[*H("000000" if i>1 else "AA0000"),255]
    put(d,lg,0,0)
    # soldiers: the game's row, in colour, across the whole width
    SO=[]
    for first in(1,30,58):
        key=next(k for k in RR_ if k[0]=="t" and int(k[1:])>5300 and int(tiles(RR_[k])[1][16,0])==first)
        s=pic(RR_[key])[128:192,64:96];t_=tone(s);bg=(s==OL).all(-1);w3=np.concatenate([bg]*3,1);sd=np.zeros_like(w3);sd[0]=1;out=binary_propagation(sd&w3,mask=w3)[:,32:64];yy,xx=np.mgrid[:64,:32]
        P=lambda *c:np.stack([H(z) for z in c]);steel=P("000000","555555","AAAAAA","FFFFFF");wood=P("000000","550000","AA5500","FFAA55");skin=P("000000","AA5500","FFAA55","FFFFAA");helm=P("000000","AA5500","FFAA00","FFFFAA");shield=P("000000","550000","AA0000","FFFF55");dark=P("000000","550000","AA5500","AAAA55")
        c=skin[t_];z=lambda m,q:c.__setitem__(m,q[t_][m]);z(yy<15,steel);z((yy>=12)&((xx<7)|((xx>=8)&(xx<13)&(yy<20))),wood);z((yy>=15)&(yy<24)&(xx>=13),helm);z((yy>=37)&(yy<58)&(xx>=12)&(xx<27),shield);z((yy>=30)&(xx>=27),steel);z((xx<12)&(yy>=16),dark);z(yy>=58,P("000000","550000","AA5500","FFAA55"));z((yy>=24)&(yy<37)&(xx>=20),steel)
        s4=np.dstack([c,np.where(out,0,255).astype("u1")]);so=blank(320)
        for i in range(-1,10):put(so,s4,i*32,122)
        SO.append(so)
    return o,dict(plugl=pl,plugr=pr,bust=q,logo=d,soldiers=SO)
def map_():
    p=pic(RR_["map0_0"]);src=p.astype(int);sea_=(p==H("AAAAAA")).all(-1);land=(p==H("AAAA55")).all(-1)|(p==H("555500")).all(-1)|(p==H("AA5500")).all(-1);sea_[:,:24]=0
    M=np.full((180,320),-1);y0,y1,x0,x1=24,176,24,208
    for y in range(180):
        for x in range(320):
            cx,cy=x-32,y+6
            if x0<=cx<x1 and y0<=cy<y1 and not(cx>=150 and cy<82):M[y,x]=1 if sea_[cy,cx] else 0
    r=G(5);n=noise((180,320),r,2.2)*1.1;n2=noise((180,320),r,(5,5))*2.;Y,X=np.mgrid[:180,:320].astype(float);x_=X+n+n2;y_=Y+n*.8+n2*.8;D=np.zeros((180,320),int)
    D[(x_<62)&(y_<62)]=1;D[(y_<18)&(x_<104)]=1;D[(((x_-44)/26)**2+((y_-9)/8.)**2<1)]=0;D[(x_<17)&(y_<112)]=1;D[(y_>90)&(y_<104)&(x_<60)]=1;D[(y_>93)&(y_<101)&(x_<20)]=1;D[(x_<30)&(x_>22)&(y_>88)&(y_<92)]=0
    D[(x_>232)&(x_<276)&(y_>62)&(y_<82)]=1;D[((x_-228)/40)**2+((y_-70)/15)**2<1]=1;D[(x_>232)&(x_<252)&(y_>113)&(y_<143)]=1;D[(abs(x_-(222+(y_-150)*.8))<4.5)&(y_>150)]=1;D[(((x_-306)/9)**2+((y_-62)/14.)**2<1)]=1
    K=M<0;M=np.where(K,D,M)
    band=binary_dilation(K,np.ones((3,3)),4)&binary_dilation(~K,np.ones((3,3)),4);z=gaussian_filter((M==1).astype(float),2.2)>.46;M=np.where(band,z.astype(int),M)
    # the seam between the drawn part and what I added
    S_=M==1;a=blank(320);wd=distance_transform_edt(S_);ld=distance_transform_edt(~S_)
    # sea: light near the coast, dark far out, lines of waves
    l=1.05-wd*.050+noise((180,320),r,(1.1,5))*.09;c=ramp(l,["0055AA","0055FF","00AAFF","55FFFF"],(.18,.55,.93),.3);a[...,:3]=c;a[...,3]=255;w_=noise((180,320),r,(.45,3.4))>2.15;a[w_&(wd>3),:3]=H("55AAFF")
    # land: green in the north, yellow in the south
    k=np.clip((Y-52)/86+n2*.05+noise((180,320),r,(7,10))*.09,0,1);h=noise((180,320),r,(6,8));l=.55+noise((180,320),r,1.4)*.07+h*.10;gr=ramp(l,["55AA00","55AA00","AAAA55","AAFF55"],(.3,.62,.86),.35);sa=ramp(l,["AA5500","FFAA55","FFFF55","FFFFAA"],(.26,.5,.84),.35);mix=k+(by(180,320)-.5)*.42>.52;c=np.where(mix[...,None],sa,gr);L_=~S_;a[L_,:3]=c[L_]
    e=L_&(ld<1.5);a[e,:3]=H("550000");e2=L_&(ld>=1.5)&(ld<2.6);a[e2,:3]=H("FFFFAA");e3=L_&np.roll(S_,-2,0)&(ld<2.6);a[e3,:3]=H("550000")
    # mountains
    R=random.Random(4)
    def hill(x,y,h,w,snow=False,warm=False):
        cs=("AA5500","FFAA55","FFFFAA") if warm else ("555555","AAAAAA","FFFFFF") if snow else ("555500","AA5500","FFAA55")
        for j in range(h):
            hw=max(0,int((j+.6)/h*w/2+.5))
            for i in range(-hw,hw+1):
                yy,xx=y-h+j,x+i
                if 0<=yy<180 and 0<=xx<320 and L_[yy,xx]:
                    q=0 if i>hw*.15+((yy*5+xx*3)%3-1)*.8 else 1;v=cs[q] if not(snow and j<h*.45) else("AAAAFF" if q==0 else "FFFFFF");a[yy,xx,:3]=H("550000" if i==hw or (j==0) else v)
    for x,y in((110,68),(118,64),(126,61),(134,60),(142,60),(150,62),(158,65),(114,60),(130,55),(146,56)):hill(x+R.randint(-1,1),y,R.randint(8,12),R.randint(9,12),True)       # Alps
    for x,y in((50,73),(58,75),(66,77),(74,79)):hill(x,y,7,9)                                                                                                             # Pyrenees
    for x,y in((40,116),(50,120),(60,118),(72,121),(84,117),(96,122),(46,127)):hill(x,y,7,10,False,True)                                                               # Atlas
    for x,y in((214,98),(224,96),(236,97),(248,95),(262,97),(276,94),(290,98),(300,90)):hill(x,y,8,10)                                                                    # Taurus
    for x,y in((170,78),(176,84),(182,90)):hill(x,y,7,8)
    for x,y in((146,78),(150,86)):hill(x,y,5,6)
    def tree_(x,y,kind):
        S={"o":["..g..",".GgD.","GggDD",".gDD.","..b.."],"p":["..G..","..g..",".GgD.",".ggD.","GggDD","..b.."],"a":["G.g.G",".GgD.","g.b.D","..b..","..b.."]}[kind]
        for j,q in enumerate(S):
            for i,c in enumerate(q):
                if c!="." and 0<=y-5+j<180 and 0<=x+i<320 and L_[y-5+j,x+i]:a[y-5+j,x+i,:3]=H({"g":"55AA00","G":"AAFF00","D":"005500","b":"550000"}[c])
    T=[]
    for _ in range(900):
        x,y=R.randint(8,308),R.randint(12,168)
        if L_[y,x] and ld[y,x]>4 and L_[max(0,y-6):y+1,x:min(319,x+5)].all() and all(abs(x-u)>5 or abs(y-v)>4 for u,v in T) and not(56<x<112 and 104<y<166) and np.hypot(x-77,y-32)>13 and (a[y-5:y+1,x:x+5,:3]!=H("FFFFFF")).any(-1).all():
            if y<58 and R.random()<.55:tree_(x,y,"p" if y<30 or R.random()<.5 else "o");T.append((x,y))
            elif 58<=y<112 and R.random()<.16:tree_(x,y,"o");T.append((x,y))
            elif y>=128 and x>118 and R.random()<.10:tree_(x,y,"a");T.append((x,y))
    # small landmarks: village, temple, round theatre, pyramids
    def pt(x,y,t,cs):
        for j,q in enumerate(t):
            for i,c in enumerate(q):
                if c in cs and 0<=y+j<180 and 0<=x+i<320:a[y+j,x+i,:3]=H(cs[c])
    pt(131,79,[".wwwww.","wskskws","wwwwwww","wskskws","kkkkkkk"],dict(w="FFFFAA",s="FFAA55",k="AA5500"))
    pt(176,92,["...w...","..wws..",".wwwss.","w.w.w.s","w.w.w.s","kkkkkkk"],dict(w="FFFFFF",s="AAAAAA",k="555555"))
    for x,y,h in((196,156,9),(206,159,7),(188,160,5)):
        for j in range(h):
            for i in range(-j,j+1):
                if L_[y-h+j,x+i]:a[y-h+j,x+i,:3]=H("550000" if i==j or j==0 else "AA5500" if i>j*.25 else "FFFFAA" if j%3 else "FFAA55")
    for x,y in((54,38),(60,44)):pass
    # compass
    cx,cy=80,146;d=np.hypot(X-cx,Y-cy);an=np.arctan2(Y-cy,X-cx)
    for r0,c0 in((15.5,"550000"),(14.4,"FFAA00"),(13.3,"550000")):fill(a,(d<r0),c0)
    fill(a,d<12.4,"FFFFAA");fill(a,(d<12.4)&(d>10.6)&((an*16/np.pi).round()%2==0),"AA5500")
    for i in range(8):
        t=i*np.pi/4;u=(X-cx)*np.cos(t)+(Y-cy)*np.sin(t);v=-(X-cx)*np.sin(t)+(Y-cy)*np.cos(t);ln=12 if i%2==0 else 7.5;k=(u>0)&(u<ln)&(abs(v)<(1-u/ln)*(3.0 if i%2==0 else 2.));fill(a,k,"AA0000" if (i%2==0) else "0055AA");fill(a,k&(v>0),"FF5555" if (i%2==0) else "55AAFF")
    fill(a,d<1.6,"FFFF55")
    # frame of little stones
    fr=(X<8)|(X>=312)|(Y<8)|(Y>=172);t=blank(320);q=(np.where((Y<8)|(Y>=172),X,Y)).astype(int);z=np.where(Y<8,Y,np.where(Y>=172,179-Y,np.where(X<8,X,319-X))).astype(int);tri=abs(q%12-6);c=np.where((z==0)|(z==7),0,np.where(z<=tri,1,2));j=G(2).random((180,320))
    cols=np.stack([H(v) for v in("550000","AA0000","FFAA00")]);t[...,:3]=cols[c];hi=(c==2)&(j<.35);t[hi,:3]=H("FFFF55");hi=(c==1)&(j<.35);t[hi,:3]=H("FF5500");t[(z==1)&(z<=7),:3]=H("AA5500");t[(z==6),:3]=H("AA5500");a[fr,:3]=t[fr][:,:3];fill(a,(z==8)&~fr,"000000") if 0 else None
    dn(a,~fr&((X<10)|(Y<10)),1)
    # the board with the two heroes: wood with a bronze edge
    S_=(X>=182)&(X<280)&(Y>=1)&(Y<76);b=planks(np.ones((75,98),bool),G(7),["000000","550000","550000","AA5500","FFAA55"],11,60,base=.40);a[4:79,185:283][...]=np.where(True,darker(a[4:79,185:283]),0);a[1:76,182:280]=b;xx,yy=X-182,Y-1;ed=np.minimum(np.minimum(xx,97-xx),np.minimum(yy,74-yy))
    for i,c0 in enumerate(("550000","FFFF55","FFAA00","AA5500","000000")):fill(a,S_&(ed==i),c0)
    lowr=S_&(ed>=1)&(ed<=2)&((xx>94)|(yy>71));fill(a,lowr,"AA5500")
    for x in(185,276):
        for y in(4,72):fill(a,np.hypot(X-x,Y-y)<3.4,"550000");fill(a,np.hypot(X-x,Y-y)<2.5,"FFAA00");fill(a,np.hypot(X-x+.6,Y-y+.6)<1.2,"FFFFAA")
    o=dict(sky=a,layers=[],swarms=[],movers=[])
    # ships
    return o
SHIP={}
if __name__=="__main__":
    from PIL import Image
    o,q=title();C=Image.new("RGB",(4*324,3*184))
    A=flat(o,[q["plugl"],q["plugr"],q["bust"],q["soldiers"][0]]);B=flat(o,[q["logo"],q["soldiers"][1]]);m=map_()["sky"]
    C=Image.new("RGB",(1290,1090));[C.paste(Image.fromarray(x[...,:3]).resize((w,w*9//16),0),at) for x,w,at in((A,640,(0,0)),(B,640,(645,0)),(m,1280,(0,365)))];C.save("a.png")
