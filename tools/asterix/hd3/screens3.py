"""Story pages, score pages and the end of the game."""
from screens2 import *
P64=np.array([[(i&3)*85,(i>>2&3)*85,(i>>4&3)*85] for i in range(256)],"u1")
def table(seed=3,dark=.0):
    a=blank(320);b=planks(np.ones((180,320),bool),G(seed),["000000","550000","550000","AA5500","FFAA55"],22,120,base=.50-dark,deep=60.);Y,X=np.mgrid[:180,:320];v=np.hypot((X-160)/190.,(Y-84)/120.);k=v+(by(180,320)-.5)*.5>1.02;dn(b,k,1);return b
def page(x0=28,x1=292,y0=1,y1=179,seed=4):
    "a sheet of parchment with worn edges"
    a=blank(320);r=G(seed);Y,X=np.mgrid[:PH,:320].astype(float);n=noise((PH,320),r,(5,9));e=noise((PH,320),r,(2.4,2.4))*1.3;d=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y))+e;S_=d>1.5;l=.84+n*.05+noise((PH,320),r,1.)*.02-.42*np.exp(-d/5.)-.05*(noise((PH,320),r,(12,16))>1.3)
    o=ramp(l,["AA5500","FFAA55","FFFFAA","FFFFAA","FFFFFF"],(.42,.60,.76,1.06),.16);sh=np.roll(np.roll(S_,3,0),3,1)&~S_;a[sh]=[*H("000000"),255];a[S_,:3]=o[S_];a[S_,3]=255;k=S_&~binary_erosion(S_);a[k,:3]=H("AA5500");return a
def frame(x0,y0,x1,y1,inner):
    "a picture in a carved frame, lying on the table"
    a=blank(320);Y,X=np.mgrid[:PH,:320];m=(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1);sh=np.roll(np.roll(m,4,0),4,1)&~m&((X+Y)%2==0);a[sh]=[*H("000000"),255];sh=np.roll(np.roll(m,3,0),3,1)&~m;a[sh]=[*H("000000"),255]
    d=np.minimum(np.minimum(X-x0,x1-1-X),np.minimum(Y-y0,y1-1-Y));lit_=np.minimum(X-x0,Y-y0)<=np.minimum(x1-1-X,y1-1-Y);c=np.zeros((PH,320,3),"u1")
    L1=["550000","FFFF55","FFAA00","FFAA00","AA5500","FFAA00","FFFFAA","550000"];L2=["550000","AA5500","AA5500","FFAA00","FFFF55","AA5500","550000","550000"]
    for i in range(8):c[(d==i)&lit_]=H(L1[i]);c[(d==i)&~lit_]=H(L2[i])
    k=(d==3)&((X+Y)%6<2);c[k]=H("AA0000");fr=m&(d<8);a[fr,:3]=c[fr];a[fr,3]=255;put(a,inner,x0+8,y0+8);return a
def huts():
    "what one sees through the glass: a village behind its fence (from the first forest)"
    r=pickle.load(open("../hd/room1.pkl","rb"))[0]
    return r
def pic_village(w=136,h=96):
    a=blank(320)[:h,:w].copy();Y,X=np.mgrid[:h,:w].astype(float);r=G(5);n=noise((h,w),r,(5,5))*5+noise((h,w),r,1.6)*1.4;S_=X+n-10*np.sin(Y*.06)<38-Y*.12+(Y>70)*-4;wd=distance_transform_edt(S_);ld=distance_transform_edt(~S_)
    c=ramp(1.05-wd*.05+noise((h,w),r,(1.1,5))*.1,["0055AA","0055FF","00AAFF","55FFFF"],(.18,.55,.93),.3);g_=ramp(.55+noise((h,w),r,(6,8))*.13+noise((h,w),r,1.2)*.08,["005500","55AA00","55AA00","AAFF55"],(.2,.45,.86),.3);a[...,:3]=np.where(S_[...,None],c,g_);a[...,3]=255;e=~S_&(ld<1.5);a[e,:3]=H("550000");e=~S_&(ld>=1.5)&(ld<2.8);a[e,:3]=H("FFFFAA")
    R=random.Random(3);sp=[]
    for _ in range(160):
        x,y=R.randint(0,w-8),R.randint(8,h-1)
        if ld[y,x]>5 and all(abs(x-u)>6 or abs(y-v)>4 for u,v in sp):sp.append((x,y))
    for x,y in sorted(sp,key=lambda q:q[1]):t=g.pine(7,11,G(x*7+y),("005500","005500","55AA00","55AA00","AAFF55"),3) if (x+y)%3 else g.leaves(9,8,g.crownballs(9,8,G(x+y),8),g.SUN2,G(y),2.6,2.,outline="005500");put(a,t,x-3,y-9)
    # cracks in the ground where the standard stands
    px_,py=104,86
    for i in range(9):
        an=i*.7+.2;x,y=px_,py
        for s in range(R.randint(9,18)):
            x+=np.cos(an);y+=np.sin(an)*.6;an+=R.uniform(-.4,.4)
            if 0<=int(y)<h and 0<=int(x)<w:a[int(y),int(x),:3]=H("550000");a[min(h-1,int(y)+1),int(x),:3]=H("FFAA55" if s%3 else "AA5500")
    # the standard: pole, red cloth, a golden eagle on top
    def P_(pts,c):
        for x,y in pts:
            if 0<=y<h and 0<=x<w:a[y,x,:3]=H(c)
    for j in range(62):
        x=int(104+j*.20);y=86-j;P_([(x-1,y)],"550000");P_([(x,y)],"FFAA55");P_([(x+1,y)],"AA5500");P_([(x+2,y)],"550000")
    f=blank(64)[:40].copy();yy,xx=np.mgrid[:26,:28];wv=np.sin(xx*.35)*1.6;l=.60+np.sin(xx*.35+.6)*.20+noise((26,28),r,1.)*.03;S2=(yy+wv>2)&(yy+wv<23-(abs(xx%7-3)<2)*0);c=rgba(ramp(l,["550000","AA0000","FF0000","FF5555"],(.38,.60,.80),.2),S2);k=S2&((yy+wv<4)|(yy+wv>20)|(xx<2)|(xx>25));c[k,:3]=H("FFAA00");k=S2&(np.hypot(xx-13.5,yy+wv-12)<5)&(np.hypot(xx-13.5,yy+wv-12)>3.2);c[k,:3]=H("FFFF55")
    k=S2&(abs(yy+wv-12)<1)&(abs(xx-13.5)<2);c[k,:3]=H("FFFF55");put(a,c,101,30)
    E=spr("""
k..kkkk....kkkk..k
kkkyyyyk..kyyyykkk
kyyyoyyykkyyyoyyyk
.kyyoooyyyyoooyyk.
.kyoyoooyyoooyoyk.
..kyoyoyyyyoyoyk..
...kkyooyyooykk...
....kkyyooyykk....
......kyyyyk......
.....kyokoyk......
......kk.kk.......
""",y="FFFF55",o="FFAA00");put(a,E,107,14);h_=spr("kkk.\nkyyk\nkyok\n.kk.",y="FFFF55",o="FFAA00");put(a,h_,113,10)
    # the glass
    cx,cy,rr=41,41,33;d=np.hypot(X-cx,Y-cy);V=huts();q=np.zeros((180,120,4),"u1");s_=sky([(0,"00AAFF"),(12,"55AAFF"),(30,"AAFFFF")])[:,:120]
    for n_,x,up in(("coast",70,60),("village",150,60)):c=V[n_][:,x:x+120];z=np.zeros((180,120,4),"u1");z[:180-up]=c[up:];k=z[...,3]>0;s_[k]=z[k]
    gl=d<rr;ox,oy=int(cx-58),0;sx=np.clip(X.astype(int)-ox,0,119);sy=np.clip(Y.astype(int)-0+18,0,179);a[gl]=s_[sy,sx][gl];gg=blank(320);scene.grassy(gg,np.full(320,64)+np.round(np.sin(np.arange(320)*.2)),"55AA00","AAFF00","005500",3,10);k=gl&(gg[:h,:w,3]>0);a[k]=gg[:h,:w][k]
    sh=(d<rr)&(d>rr-5)&((X-cx)+(Y-cy)>0)&(by(h,w)>.5);dn(a,sh,1);hl=(abs(d-rr+5)<1.2)&((X-cx)<-8)&((Y-cy)<-8);a[hl,:3]=H("FFFFFF")
    for i,(q0,q1,c0,c1) in enumerate(((rr,rr+1.2,"000000","000000"),(rr+1.2,rr+3.6,"FFFF55","AA5500"),(rr+3.6,rr+4.8,"550000","550000"))):k=(d>=q0)&(d<q1);l=(X-cx)+(Y-cy)<0;a[k&l,:3]=H(c0);a[k&~l,:3]=H(c1)
    t=((X-cx)*-.7071+(Y-cy)*.7071);u=((X-cx)*.7071+(Y-cy)*.7071);k=(t>rr+4)&(abs(u)<4.5);a[k,:3]=H("550000");k=(t>rr+4)&(abs(u)<3.4);a[k,:3]=H("AA5500");k=(t>rr+4)&(u>-3)&(u<-.8);a[k,:3]=H("FFAA55");k=(t>rr+4)&(t<rr+9)&(abs(u)<4.5);a[k,:3]=H("FFAA00");return a
def cutbox(k,x0,y0,x1,y1,mask):
    p=pic(CR[k])[y0:y1,x0:x1];o=np.zeros(p.shape[:2]+(4,),"u1");m=mask[y0:y1,x0:x1];o[m,:3]=p[m];o[m,3]=255;return o
def pic_capture():
    x0,y0=72,88;w,h=160,96;t=tiles(CR["t3800"])[0]
    m=masks.cut(t,[(126,112,190,170)],(9,12,14,15,3,2,6,7,8,4));sk=sky([(0,"00AAFF"),(14,"55AAFF"),(36,"AAFFFF")])[:h,:w].copy();r=G(4)
    put(sk,g.cloud(54,20,G(3)),52,2);put(sk,g.cloud(40,15,G(8)),110,8)
    # palisade: round trunks with sharpened ends
    X=np.arange(w);Y=np.arange(h);x=30;R=random.Random(6)
    for row,(hh,cs) in enumerate((((54,66),["000000","550000","550000","555500","AA5500"]),((40,58),["000000","550000","AA5500","AA5500","FFAA55"]))):
        x=26-row*3
        while x<w:
            q=R.randint(8,11);tt=h-20-R.randint(*hh);S_=np.zeros((h,q),bool)
            for y in range(max(0,tt),h):z=min(1,(y-tt+1)/7.);hw=q/2*z;S_[y]=abs(np.arange(q)-q/2+.5)<=hw
            b=planks(S_,G(R.randint(0,9999)),cs,q+2,60,True,60.,.0,False,.66);u=(np.arange(q)-q/2+.5)/(q/2);k=S_&(np.arange(h)[:,None]<tt+8);b[k,:3]=np.where((u<.1)[None,:,None],H("FFFFAA" if row else "FFAA55"),H("FFAA55" if row else "AA5500"))[np.zeros((h,1),int),:].repeat(1,0).reshape(h,q,3)[k]
            b[S_&(u>.62)[None],:3]=H(cs[1]);b[:, 0][S_[:,0]]=[*H(cs[0] if row==0 else "550000"),255];put(sk,b,x,0);x+=q-(0 if row else 1)
        if row:
            for yy in(46,64):
                for xx in range(26,w):sk[yy:yy+3,xx,:3]=[H("FFAA55"),H("AA5500"),H("550000")]
    # stone gate post
    S_=np.zeros((h,30),bool);S_[2:]=1;b=brick(S_,G(5),["000000","555555","AAAA55","AAAAAA","FFFFAA"],13,8,60.,.1,moss=.35);put(sk,b,0,0);S2=np.zeros((h,7),bool);S2[:]=1;put(sk,planks(S2,G(9),["000000","550000","AA5500","AA5500","FFAA55"],8,60,True,60.,0,False),25,0)
    # cart with a barred cage
    b=planks(np.ones((28,40),bool),G(2),["000000","550000","AA5500","AA5500","FFAA55"],7,40);put(sk,b,126,34);k=np.zeros((h,w),bool)
    fill(sk,(np.arange(h)[:,None]>=36)&(np.arange(h)[:,None]<56)&(np.arange(w)[None]>=130),"000000")
    for xx in range(132,160,6):sk[36:56,xx,:3]=H("AAAAAA");sk[36:56,xx+1,:3]=H("555555")
    for yy in(42,50):sk[yy,130:,:3]=H("AAAAAA");sk[yy+1,130:,:3]=H("555555")
    sk[33,126:,:3]=H("550000");sk[34,126:,:3]=H("FFAA55");sk[62:65,124:,:3]=[[H("AAAAAA")],[H("555555")],[H("000000")]]
    YY,XX=np.mgrid[:h,:w];cx,cy=145,69;d=np.hypot(XX-cx,YY-cy);an=np.arctan2(YY-cy,XX-cx);fill(sk,d<13.5,"550000")
    wh=(d<12.6)&(d>8.6);sk[wh,:3]=ramp(.6-((XX-cx)+(YY-cy))/40.,["AA5500","FFAA00","FFFF55"],(.4,.7),.2)[wh];fill(sk,(d<=8.6),"000000");sp=(d<=8.6)&(abs(np.sin(an*4))<np.clip(1.6/np.maximum(d,.5),0,1)*1.3);fill(sk,sp,"AA5500");fill(sk,d<3.4,"550000");fill(sk,d<2.4,"FFAA00")
    surf=np.full(320,80.)+np.round(np.sin(np.arange(320)*.17));gr=blank(320);s_=soil(surf,3);t_=blank(320);scene.grassy(t_,surf-2,"55AA00","AAFF00","005500",5,8);k=(t_[...,3]>0)&(np.arange(PH)[:,None]<surf[None]+4);s_[k]=t_[k];put(sk,s_[:h,:w],0,0)
    put(sk,cutbox("t3800",72,88,232,184,m),0,0);b,_=blades(surf+2,GREEN,6,.8,(3,4,4,5));put(sk,b[:h,:w],0,0);return sk
def pic_hall():
    w,h=160,96;t=tiles(CR["t4900"])[0];m=masks.cut(t,[(62,92,104,144)],(13,))|masks.cut(t,[(104,92,129,144)],(13,));q=masks.cut(t,[(142,84,168,136)],(13,3,1,10,14,12));q[84:97]&=~np.isin(t[84:97],(1,10,14,3))|(np.arange(256)[None]>150)&(t[84:97]!=13)&(np.arange(84,97)[:,None]>88)&np.isin(t[84:97],(1,3))&(np.arange(256)[None]<166);m|=q
    r=G(6);a=np.zeros((h,w,4),"u1");F=np.ones((h,w),bool);b=plaster(F,r,("000055","5555AA","5555AA","AAAAFF","AAAAFF"),base=.42,cracks=.5);a[:]=b;YY,XX=np.mgrid[:h,:w]
    # coffered ceiling, frieze
    c=planks(np.ones((20,w),bool),G(3),["000000","550000","550000","AA5500","FFAA55"],10,40);a[:20]=c
    for x in range(8,w,38):a[4:16,x:x+24]=[*H("000000"),255];a[4,x:x+24,:3]=H("FFAA00");a[4:16,x,:3]=H("FFAA00");a[15,x:x+24,:3]=H("AA5500");a[4:16,x+23,:3]=H("AA5500")
    a[20:22]=[*H("FFFFAA"),255];a[22:31]=[*H("AA0000"),255];key=["yyyyyyy.","y.....y.","y.yyy.y.","y.y.y.y.","y.yyy.y.","y.....yy"]
    for x in range(w):
        for j in range(6):
            if key[j][x%8]=="y":a[23+j,x,:3]=H("FFFF55")
    a[31]=[*H("FFFFAA"),255];a[32]=[*H("AA5500"),255];a[33:35]=[*H("000055"),255]
    # red curtain behind the throne
    l=.58+np.sin(np.arange(w)*.7)*.22+0*YY;S_=(XX>84+np.sin(YY*.1)*2)&(XX<158)&(YY>=33)&(YY<82);q=ramp(l,["550000","AA0000","FF0000","FF5555"],(.36,.60,.86),.2);a[S_,:3]=q[S_];k=S_&(YY<36);a[k,:3]=H("FFAA00")
    for x in(10,96):                                      # columns
        u=(XX-x)/7.;S_=(abs(u)<=1)&(YY>=20)&(YY<86);l=.66-u*.42+.12*np.sin((XX-x)*1.6);q=ramp(l,["555555","AAAAAA","FFFFFF","FFFFFF"],(.3,.56,.9),.2);a[S_,:3]=q[S_]
        for y0,hw in((20,10),(22,9),(24,8),(82,8),(84,9),(86,10),(88,11)):k=(YY>=y0)&(YY<y0+2)&(abs(XX-x)<=hw);a[k,:3]=np.where((XX<x+3)[...,None],H("FFFFFF"),H("AAAAAA"))[k];k&=(YY==y0+1);dn(a,k,1)
    # floor and the steps of the throne
    fl=(YY>=88);u=(XX-80)/(1+np.maximum(YY-86,0)*.10);k=((np.floor(u/9)+np.floor((YY-88)/3.5))%2==0);fill(a,fl&k,"FFFFAA");fill(a,fl&~k,"AA5555");fill(a,YY==88,"550000")
    for i,(x0,y0) in enumerate(((94,82),(90,85))):k=(XX>=x0)&(XX<156)&(YY>=y0)&(YY<y0+3 if i==0 else YY<90);a[k,:3]=H("FFFFFF" if i==0 else "AAAAAA");k=(XX>=x0)&(XX<156)&(YY==y0);a[k,:3]=H("FFFF55");k=(XX>=x0)&(XX<156)&(YY==y0+2);dn(a,k,1)
    k=(XX>=102)&(XX<148)&(YY>=80)&(YY<82);a[k,:3]=H("AA0000");
    # the golden chair
    for x in(126,144):
        a[60:81,x:x+2,:3]=H("FFAA00");a[60:81,x+2,:3]=H("AA5500");a[58:61,x-1:x+3,:3]=H("FFFF55")
        for j in range(12):a[70+j if 70+j<81 else 80,int(x+(9-j*1.4 if x<130 else -9+j*1.4)):int(x+(9-j*1.4 if x<130 else -9+j*1.4))+2,:3]=H("AA5500")
    a[66:71,122:149,:3]=[[H("FF5555")],[H("AA0000")],[H("AA0000")],[H("550000")],[H("FFAA00")]];a[50:58,144:147,:3]=H("FFAA00");a[48:50,143:148,:3]=H("FFFF55")
    sh=(YY==86)&(((XX>20)&(XX<48))|((XX>54)&(XX<80)));put(a,cutbox("t4900",48,56,208,152,m),0,0);return a
def props(o):
    "a candle, some coins, a quill: they lie where no picture covers them"
    b=blank(320);c=spr("""
....ww....
....sw....
...kwwk...
...kwsk...
...kwwk...
...kwsk...
...kwwk...
...kwsk...
...kwwk...
...kwsk...
..kkwskk..
.kyyooobk.
kyooooobbk
.kkkkkkkk.
""",w="FFFFFF",s="FFFFAA",y="FFFF55",o="FFAA00",b="AA5500");put(b,c,290,30)
    for x,y in((283,60),(296,66),(288,70),(24,150),(36,158),(29,160)):put(b,spr(""".kkkk.
kyyyok
kyoobk
kooobk
.kkkk.""",y="FFFF55",o="FFAA00",b="AA5500"),x,y)
    Y,X=np.mgrid[:PH,:320];u=(X-6)*.94+(Y-60)*.34;v=-(X-6)*.34+(Y-60)*.94;k=(u>0)&(u<34)&(abs(v)<5.5);l=.8-(v/5.5+.4)**2*.5;q=ramp(l,["AA5500","FFAA55","FFFFAA"],(.2,.6),.2);sh=np.roll(np.roll(k,3,0),2,1)&~k;fill(b,sh,"000000");b[k,:3]=q[k];b[k,3]=255;fill(b,k&~binary_erosion(k),"550000");k=k&(abs(u-17)<2.5);fill(b,k,"AA0000")
    add_layer(o,b);o["movers"].append(mover("torch",5,2,0.,291,25,ticks=6))
def story(n):
    "n = 0 one picture, 1 two, 2 three"
    a=table();o=dict(sky=a,layers=[],movers=[],swarms=[]);dx,dy=32,-11;props(o)
    add_layer(o,frame(16+dx,16+dy,168+dx,128+dy,pic_village()))
    if n:add_layer(o,frame(64+dx,80+dy,240+dx,192+dy,pic_capture()))
    if n>1:add_layer(o,frame(40+dx,48+dy,216+dx,160+dy,pic_hall()))
    return o
def pages():
    o=dict(sky=table(),layers=[],movers=[],swarms=[]);a=page();add_layer(o,a)
    lamp=spr("""
......kkk.....
....kkoyok....
.kkkooyyookkk.
kyooooooooookk
kkooooobbbbk.k
.kkbbbbbbbkkk.
...kkbbbkk....
..kobbbbbok...
..kkkkkkkkk...
""",o="FFAA00",y="FFFF55",b="AA5500");b=blank(320);put(b,lamp,7,150)
    ink=spr("""
.............kk
...........kkwk
.........kkwwk.
.......kkwswk..
......kwswwk...
.....kwswkk....
....kwswk......
...kkwkk.......
..kkbkkkk......
.knnbnnnnk.....
.klnbnnnnk.....
klnnnnnnnnk....
klnnnnnnnnk....
klnnnnnnnnk....
.kknnnnnkk.....
...kkkkk.......
""",w="FFFFFF",s="AAAAFF",b="AA5500",n="0000AA",l="5555FF");put(b,ink,300,140);add_layer(o,b);o["movers"].append(mover("torch",5,2,0.,0,144,ticks=6));return o
def board(o,x0,x1,y0,y1,seed=6):
    "a wooden notice board on two posts"
    a=blank(320);Y,X=np.mgrid[:PH,:320]
    for x in(x0+14,x1-14):S_=(abs(X-x)<5)&(Y>y0-7);b=planks(S_,G(x),["000000","550000","AA5500","AA5500","FFAA55"],11,60,True,60.,0.,False);k=b[...,3]>0;a[k]=b[k];fill(a,S_&(X-x==4),"550000");fill(a,(abs(X-x)<5)&(Y==y0-7),"FFAA55")
    e=noise((PH,320),G(seed),(4,1.5))*1.1;S_=(X>=x0+e)&(X<x1+e)&(Y>=y0)&(Y<y1);b=planks(S_,G(seed),["000000","550000","550000","AA5500","FFAA55"],15,150,base=.47);k=b[...,3]>0;sh=np.roll(np.roll(S_,3,0),3,1)&~S_;fill(a,sh&((X+Y)%2==0),"000000");a[k]=b[k];k=S_&~binary_erosion(S_);fill(a,k,"000000");k=S_&~np.roll(S_,1,0);fill(a,np.roll(k,1,0)&S_,"FFAA55");return a
def score():
    "the camp in the woods at night, where they rest and count"
    o=back(3,"camp",14,300);meadow(o,31,("005500","55AA00","000055"),NIGHTG,base=164,dirt=lambda s:soil(s,4,("000055","550000","555500","AA5500")),bloom=False);add_layer(o,board(o,58,262,28,142));n=len(o["layers"]);f=o["layers"].pop(-1);o["layers"].insert(-2,f);o["movers"]+=[mover("campfire",5,n,0.,24,150,ticks=5),mover("campfire",5,n,0.,284,151,ticks=6)];o["swarms"].append(swarm(16,n,3,("FFFF55","AAFF55"),.05,.02,12,.02,.045,par=0.,low=160,top=20));return o
def over():
    "evening: the way home"
    o=back(4,"dusk",8,120);meadow(o,33,("555500","AA5500","550000"),[("550000","555500","AA5500"),("555500","AA5500","FFAA55"),("000000","550000","AA5500")],base=166,dirt=lambda s:soil(s,4,("000000","550000","550000","AA5500")),bloom=False);f=board(o,66,254,8,154,9);o["layers"].insert(-2,[f,0.,None]);return o

def arena(A):
    "the arena of the last two rooms, seen from the place where the end of the game is played"
    import pack2
    w=W_[7];c=build(w.STYLES[0],A,post=w.DRESS[0],**getattr(w,"OPT",{}).get(A,{}));raw=np.fromfile("r7.%d.raw"%A,"u1").reshape(-1,180,320)[80]
    lv=ix(c.level);q=raw[30:150];best=max(range(lv.shape[1]-319),key=lambda x:((lv[30:150,x:x+320]==q)&(lv[30:150,x:x+320]<64)).sum());X=best;print("arena",A,X,((lv[30:150,X:X+320]==q)|(lv[30:150,X:X+320]>63)).mean())
    b=back(7,"arena",0,0);o=dict(sky=b["sky"],layers=b["layers"],movers=b["movers"],swarms=b["swarms"]);n=len(o["layers"]);add_layer(o,c.back[:180,X:X+320]);
    for m in c.movers:
        m=list(m)
        if m[4]==0 and m[7]==1. or m[4]==1:m[8]-=X*m[7];m[7]=0.;m[4]=n+(1 if m[4] else 0);o["movers"].append(m)
        elif m[4] in(2,3,4):m[8]-=X*m[7];m[7]=0.;m[4]=n+2;o["movers"].append(m)
    if hasattr(c,"hang"):add_layer(o,c.hang[:180,X:X+320])
    add_layer(o,c.level[:180,X:X+320]);
    for i in c.items:
        if i[0]=="flag":pass
    for s in getattr(c,"swarms",[]):s=list(s);s[6]=0.;s[1]=n+2;o["swarms"].append(s)
    if getattr(c,"front",None):add_layer(o,c.front[1][:180,X:X+320],None,True)
    return o
def theatre(broken=False):
    "the great round theatre from above, streets and gardens around it"
    a=blank(320);Y,X=np.mgrid[:180,:320].astype(float);r=G(4);F=np.ones((180,320),bool);pv=brick(F,G(8),["555500","AA5500","AAAA55","FFAA55","FFFFAA"],9,5,200.,.0,bevel=.4,base=.58);a[:]=pv
    cx,cy=160,64;rx,ry=108,40;H1=62                                                 # upper rim, height of the outer wall
    sh=(((X-cx+16)/(rx+14))**2+((Y-cy-H1-3)/(ry+6))**2<1)&(X<cx+20);dn(a,sh,1)
    def city_(rows):
        for x,y,w,h,t in rows:
            if t=="h":house(a,x,y,w,h,("AA5555","FFFFAA","FFFFFF"),("550000","AA0000","FF5555"),G(x+y))
            elif t=="t":temple(a,x,y,w,h,("AAAAAA","FFFFAA","FFFFFF"))
            elif t=="c":g.paste(a,cypress(8,h,G(x+y)),x,y)
            else:g.paste(a,g.leaves(w,h,g.crownballs(w,h,G(x),12),g.SUN2,G(x),outline="005500"),x,y)
    city_([(4,22,26,16,"h"),(34,16,20,12,"h"),(58,14,30,14,"t"),(96,10,18,10,"h"),(210,12,34,14,"t"),(250,16,22,14,"h"),(280,22,30,17,"h"),(20,40,16,14,"u"),(300,46,18,15,"u"),(286,44,16,13,"u"),(8,60,0,22,"c"),(16,64,0,22,"c")])
    R=random.Random(4)
    # inside: rows of seats going down to the sand
    dx=(X-cx);bowl=(dx/rx)**2+((Y-cy)/ry)**2<1
    ax,ay,acy=40,12,cy+17                                                             # the sand
    best=np.full((180,320),-1.)
    for k in np.linspace(0,1,260):                                                    # rings between rim and sand
        x_=rx+(ax-rx)*k;y_=ry+(ay-ry)*k;c_=cy+(acy-cy)*k;m=(dx/x_)**2+((Y-c_)/y_)**2<1;best[m]=k
    an=np.arctan2((Y-(cy+(acy-cy)*np.clip(best,0,1)))/ry,dx/rx);ring=best*15;seat=(ring%1);l=.52+.25*(seat<.45)-.22*(seat>.82)+.20*np.cos(an-2.2)*-1+noise((180,320),r,1.)*.03;st=(np.abs(((an/np.pi*12)%1)-.5)>.455);l=np.where(st,l-.22,l);c=ramp(l,["550000","AA5500","FFAA55","FFFFAA"],(.30,.50,.74),.2);a[bowl,:3]=c[bowl]
    for b0,b1 in((.36,.40),(.68,.72)):k=bowl&(best>b0)&(best<b1);a[k,:3]=ramp(l,["550000","550000","AA5500"],(.3,.6),.2)[k]
    crowd=bowl&(best>.03)&(best<.97)&(seat>.40)&(seat<.80)&~st&(G(9).random((180,320))<.46);cs=np.stack([H(z) for z in("FF5555","FFFFFF","55AAFF","FFFF55","AA0000","55AA00","FFAAAA","5555FF")]);a[crowd,:3]=cs[G(3).integers(0,8,(180,320))][crowd]
    sn=(dx/ax)**2+((Y-acy)/ay)**2<1;a[sn,:3]=ramp(.6+noise((180,320),r,(2,7))*.12-(Y-acy)/60,["AA5500","FFAA55","FFFF55","FFFFAA"],(.2,.45,.75),.3)[sn];k=sn&~binary_erosion(sn);a[k,:3]=H("550000");k=sn&((dx/(ax-2))**2+((Y-acy-1)/(ay-1))**2>1);a[k&(Y<acy),:3]=H("AA5500")
    # the rim: top of the wall
    rim=((dx/(rx+5))**2+((Y-cy)/(ry+3.5))**2<1)&~bowl;ph=np.arctan2((Y-cy)/ry,dx/rx);a[rim,:3]=ramp(.7-.25*np.cos(ph+2.2)*-1+noise((180,320),r,1)*.04,["AA5500","FFAA55","FFFFAA","FFFFFF"],(.3,.55,.86),.2)[rim];jo=rim&((np.abs(((ph/np.pi*26)%1)-.5)>.46));a[jo,:3]=H("AA5500")
    # far inner wall seen under the rim
    k=bowl&(((dx/rx)**2+((Y-cy-4)/ry)**2)>1)&(Y<cy+4);a[k,:3]=H("AA5500");ar=k&(np.abs(((ph/np.pi*34)%1)-.5)<.3);a[ar,:3]=H("550000")
    # the outer wall: three rows of arches
    X_=np.clip(dx/(rx+5),-1,1);top=cy+(ry+3.5)*np.sqrt(1-X_**2);bot=top+H1*(1-.10*np.abs(X_)**4);wall=(np.abs(dx)<=rx+5)&(Y>top-1)&(Y<bot)
    th=np.arcsin(X_)/np.pi*2;v=(Y-top)/np.maximum(bot-top,1);u=th*17;fu=(u%1)-.5;row=np.floor(v*3.25).astype(int);fv=(v*3.25)%1;lx=.70-.42*(X_*.9+.1)-.05*v;br=courses(180,320,G(12),7,4);lx=lx+G(1).uniform(-1,1,br[4])[br[0]]*.07-(br[3]<.6)*.16
    pil=np.abs(fu)>.36;lx=np.where(pil,lx+.12-.24*((fu>0)*1.),lx);arch_=(np.abs(fu)<.27)&(row<3)&(fv>.30)&(fv<.93)&((fv>.46)|((fu/.27)**2+((.46-fv)/.16)**2<1));edge=(np.abs(fu)<.36)&(row<3)&(fv>.20)&~arch_&((fv<.46))&((fu/.36)**2+((.46-fv)/.26)**2<1)
    lx=np.where(edge,lx+.16,lx);lx=np.where((fv<.13)&(row<4),lx+.22,lx);lx=np.where((fv>=.13)&(fv<.19),lx-.35,lx);c=ramp(lx,["550000","AA5500","FFAA55","FFFFAA","FFFFFF"],(.16,.42,.68,1.0),.18);a[wall,:3]=c[wall];k=wall&arch_;a[k,:3]=np.where(((fu<-.12)&(fv<.8))[...,None],H("AA5500"),H("550000"))[k];k=wall&arch_&(fu>-.10);a[k,:3]=H("000000")
    k=wall&(row==1)&arch_&(np.abs(fu+.02)<.07)&(fv>.55);a[k,:3]=H("AAAAAA");k&=(fv<.65);a[k,:3]=H("FFFFFF")              # statues
    e=(np.abs(dx)<=rx+5)&(np.abs(Y-bot)<1.2);a[e,:3]=H("550000")
    for i in range(23):                                                                # poles with little flags along the rim
        t=np.pi+(i+.5)/23*np.pi;x=int(cx+(rx+2)*np.cos(t));y=int(cy+(ry+2)*np.sin(t));a[y-8:y,x]=[*H("550000"),255]
        if i%2==0:a[y-8:y-5,x+1:x+5,:3]=H("AA0000" if i%4 else "FFAA00");a[y-8,x+1:x+5,:3]=H("FF5555" if i%4 else "FFFF55")
    o=dict(sky=a,layers=[],movers=[],swarms=[])
    if broken:
        n1=noise((180,320),G(21),(4,4))*5;gap=(np.abs(dx-62+n1-(Y-110)*-.10)<20+np.clip(Y-80,0,60)*.10)&(Y>cy+6)&(wall|rim|(bowl&(best<.5)&(Y>cy+10)));gs=gap&~binary_erosion(gap,np.ones((3,3)))
        b=brick(gap,G(5),["000000","550000","AA5500","AA5500","FFAA55"],8,5,14.,.8);a[gap]=b[gap];a[gs,:3]=H("FFFFAA");k=gs&(np.roll(gap,-1,1));a[k,:3]=H("550000")
    # streets in front
    city_([(6,176,34,20,"h"),(44,178,24,15,"h"),(74,182,30,14,"t"),(108,181,20,13,"h"),(134,182,26,13,"h"),(168,182,20,12,"h"),(196,181,34,14,"t"),(290,152,16,13,"u"),(306,158,18,16,"u"),(300,176,0,24,"c"),(312,178,0,26,"c"),(262,181,26,15,"h"),(16,146,0,24,"c"),(26,150,0,22,"c"),(6,152,0,22,"c")])
    if broken:
        f=blank(320);R=random.Random(8)
        for i in range(34):
            x=R.gauss(222,22);y=R.uniform(148,170);w=R.randint(4,10);h_=R.randint(3,7);s_=rock(np.ones((h_,w),bool),G(i),["550000","AA5500","FFAA55","FFFFAA","FFFFFF"],9,7,60.,.1)
            put(f,s_,x,y);f[min(179,int(y)+h_),max(0,int(x)):int(x)+w]=[*H("550000"),255]
        for x,y,w,h_ in((196,142,50,28),(238,140,54,30),(214,130,52,30),(232,122,40,24),(206,120,30,20)):
            c=g.leaves(w,h_,g.crownballs(w,int(h_*1.2),G(x),16),("AA5555","AAAAAA","FFFFAA","FFFFFF","FFFFFF"),G(x+1),4.,3.,rough=.12);put(f,c,x-w/2,y-h_/2+8)
        add_layer(o,f);o["swarms"]=[swarm(26,1,4,("FFFFFF","FFFFAA","AAAAAA","FFFFFF"),.10,-.32,7,.04,par=0.,w=90,top=60,low=150)];o["swarms"][0]=tuple(o["swarms"][0]);o["smoke_x"]=184
    o["movers"]+=flock("pigeon",7,len(o["layers"]),0.,(20,70),.62,3)+flock("speck",8,len(o["layers"]),0.,(50,110),-.4,8)
    return o
def night_(a,cols=("000000","000055","000055","005555","0055AA","5555AA")):
    v=a[...,:3].astype(float)@[.32,.5,.18]/255;o=a.copy();q=ramp(v,list(cols),(.16,.34,.52,.70,.90),.10);k=a[...,3]>0;o[k,:3]=q[k];return o
def feastmask():
    m=np.zeros((192,256),bool);m[16:119,16:112]=1;m[76:97,92:116]=1;m[60:97,140:238]=1;m[20:68,174:220]=1;m[0:46,199:205]=1;m[97:]&=False;m[97:119,16:50]=1;m[97:106,92:116]=1;return m
def banquet():
    "the feast under the stars: huts of the village, tall trees, a fire"
    from back2 import nightsky
    o=dict(sky=nightsky(3,192,30,15,170),layers=[],movers=[],swarms=[]);v=pickle.load(open("../hd/room1.pkl","rb"))[0]
    a=blank(320);peaks(a,116,(20,48),(40,84),60,("000055","0000AA","0000AA","5555AA"),4);add_layer(o,a);c=v["village"][:,140:460];z=blank(320);z[:180-40]=c[40:];z[140:]=c[-1:];z=night_(z);add_layer(o,z)
    NT=["000000","000055","005500","0055AA","55AAAA"];TR=("000000","000000","550000","AA5500","AA5555")
    add_layer(o,bigtree(12,124,30,120,56,13,NT,TR,"000055",-34));add_layer(o,bigtree(296,124,40,130,66,18,NT,TR,"000055",-26))
    Y,X=np.mgrid[:PH,:320];q=blank(320);yb=3+np.sin(X*.08)*1.6;k=(X>222)&(X<300)&(abs(Y-yb)<2+(X-216)*.04);fill(q,k,"AA5500");fill(q,k&(Y>yb+.6),"550000");g.paste(q,g.leaves(64,20,g.crownballs(64,24,G(4),24),NT,G(5),outline="000055"),246,3);add_layer(o,q)
    surf=meadow(o,41,("005500","55AA00","000055"),[("005500","55AA00","AAFF00"),("005500","55AA00","AAAA55"),("000055","005500","55AA00")],base=120,amp=1.,dirt=lambda s:soil(s,4,("550000","AA5500","AA5500","FFAA55")),bloom=False,roots_=((12,30),(296,40)))
    # light of the fire on the ground
    gr=o["layers"][-2][0];d=np.hypot((X-158)/110.,(Y-116)/16.);k=(d<1)&(by(180,320)>d)&(gr[...,3]>0)&(Y<130);gr[k,:3]=lighter(gr[k][:,:3],1)
    # the long table with a cloth, legs, bowls
    t=blank(320);S_=(X>=80)&(X<272)&(Y>=90)&(Y<97);p=planks(S_,G(6),["000000","550000","AA5500","FFAA55","FFFFAA"],6,60,True and False,60.,0.,base=.66);t[S_]=p[S_];fill(t,(X>=80)&(X<272)&(Y==97),"000000")
    for x in(90,130,176,222,262):S_=(abs(X-x)<3)&(Y>97)&(Y<116);p=planks(S_,G(x),["000000","550000","550000","AA5500","FFAA55"],8,40,True,60.,0.,False);t[S_]=p[S_];fill(t,(X-x==2)&S_,"000000")
    for x0,x1 in((104,150),(190,244)):                     # benches
        S_=(X>=x0)&(X<x1)&(Y>=108)&(Y<111);p=planks(S_,G(x0),["000000","550000","AA5500","AA5500","FFAA55"],4,40,False,60.,0.,False);t[S_]=p[S_]
        for x in(x0+4,x1-6):S_=(X>=x)&(X<x+3)&(Y>=111)&(Y<118);fill(t,S_,"AA5500");fill(t,S_&(X==x+2),"550000")
    # a dark row of people's backs stays behind the table; the cloth hangs over its edge
    cl=(X>=140)&(X<214)&(Y>=90)&(Y<97+3*(1+np.sin(X*.5))*.6+3);l=.62+np.sin(X*.5)*.2;c=ramp(l,["AA5555","FFAAAA","FFFFFF"],(.4,.62),.2);t[cl,:3]=c[cl];t[cl,3]=255;k=cl&~binary_erosion(cl);k[:91]=0;t[k,:3]=H("AA0000")
    bowl=spr("""
.gGg...
kwwwwwk
.kwssk.
..kkk..
""",g="AA0000",G="FF5555",w="FFAA55",s="AA5500");jug=spr("""
.kkk..
kyooKk
.kobk.
kyoobk
kyoobk
.kkkk.
""",y="FFFF55",o="FFAA00",b="AA5500",K="AA5500")
    for i,x in enumerate((112,128,150,170,186,204,226,246,258)):q=bowl if i%3 else jug;put(t,q,x,91-q.shape[0]+1)
    o["front"].insert(0,[t,0.,None]);n=len(o["layers"])
    for dx,dy,k in((0,0,3),(-9,3,2),(9,3,0)):o["movers"].append(mover("campfire",5,n,0.,151+dx,78+dy,phase=k,ticks=4))
    f=blank(320)
    for x,y,w in((146,91,26),(150,88,18)):S_=(X>=x)&(X<x+w)&(Y>=y)&(Y<y+3);fill(f,S_,"AA5500");fill(f,S_&(Y==y+2),"550000")
    add_layer(o,f)
    o["swarms"]=[tuple(swarm(18,n,1,("FFFF55","FFAA00","FF5500","FFFFAA"),.12,-.7,6,.06,par=0.,w=34,top=10,low=86)),tuple(swarm(16,n,2,("555555","5555AA","AAAAAA","555555"),.10,-.4,5,.04,par=0.,w=30,top=0,low=66)),tuple(swarm(14,n,3,("FFFF55","AAFF55"),.05,.02,12,.02,.045,par=0.,low=130,top=40))];o["swarm_x"]={0:142,1:144}
    o["movers"]+=[mover("bat",0,2,0.,k*110,30+k*12,(.5+.1*k)*(-1)**k,460,9,.05,k,ticks=4) for k in range(4)];return o
if __name__=="__main__":
    from PIL import Image
    def live(o,mask,k,dx,dy,drop):
        t=tiles(CR[k])[0];p=pic(CR[k]);m=mask&~np.isin(t,drop);y,x=np.nonzero(m);a=blank(320);y2,x2=y+dy,x+dx;q=(y2>=0)&(y2<180)&(x2>=0)&(x2<320);a[y2[q],x2[q],:3]=p[y[q],x[q]];a[y2[q],x2[q],3]=255;return a
    b=banquet();L_=[flat(b,[live(b,feastmask(),"e1859",32,-4,(2,))]),flat(theatre()),flat(theatre(True)),flat(arena(1)),flat(arena(2)),flat(story(2))]
    C=Image.new("RGB",(3*644,2*364))
    for i,a in enumerate(L_):C.paste(Image.fromarray(a[...,:3]).resize((640,360),0),(i%3*644,i//3*364))
    C.save("a.png")
