"""The end: the lost city at night, seen through a stone frame. 768 x 432."""
from title import *;from hero import S as ST;import hero,eight
def pose(*a,**k):hero.pose(*a,**k);return eight.flat(eight.LAST[0])
W,H=768,432
WARM=gr("0e0a14 281a26 54321f 8e5a28 c68a3c ecbc68 fff0c0",19);COOL=gr("080a16 141a34 28305a 45507e 6c7aa4 9caac8 d4def0",19);DIM=gr("08080f 1a1520 3a2620 63402a 8e6236 b88a50 dcb67c",19)
yy,xx=np.mgrid[0:H,0:W];BB=np.tile(B4,(H//4,W//4))-.5
def nz(f,s=0):return FN[(yy*f+s*31)&255,(xx*f+s*57)&255]
class Pic:
    def __init__(s):s.o=np.zeros((H,W,4),"u1");s.v=np.zeros((H,W))
    def fill(s,k,v,R=WARM,grain=.12,seed=0):
        v=np.nan_to_num(v)+nz(5,seed)*grain+nz(2,seed+3)*grain*.7;s.v=np.where(k,v,s.v);s.o[k,:3]=R[np.clip(v*len(R)+BB*.8,0,len(R)-1).astype(int)][k];s.o[k,3]=255
    def edge(s,k,c="0a0710"):
        p=np.pad(k,1);e=k&~(p[2:,1:-1]&p[:-2,1:-1]&p[1:-1,2:]&p[1:-1,:-2]);s.o[e,:3]=hexs(c)[0]
def P_(pts):
    im=Image.new("L",(W*2,H*2));ImageDraw.Draw(im).polygon([(x*2,y*2) for x,y in pts],fill=255);return np.array(im.resize((W,H),Image.BOX))>127
def rough(k,seed,a=2.2):
    d=nd.distance_transform_edt(k)-nd.distance_transform_edt(~k);return d+nd.gaussian_filter(np.random.default_rng(seed).normal(0,1,(H,W)),2.6)*a*5.5>.4
def column(p,x,y0,y1,r,R=WARM,base=.40,amp=.46,flutes=7,lx=-.45,seed=0,taper=.88,cap=True,crack=0):
    t=np.clip((yy-y0)/max(1,y1-y0),0,1);rr=r*(taper+(1-taper)*t);u=(xx+.5-x)/rr;k=(abs(u)<1)&(yy>=y0)&(yy<y1);a=np.arcsin(np.clip(u,-1,1));v=base+amp*np.cos(a-np.arcsin(lx)).clip(0)**1.3-.16
    f=a/np.pi*flutes*2;v=v+(.10*np.cos(f*np.pi*1.0) if r>4 else 0);
    if r>9:
        dr=((yy-y0+seed*5)%max(18,int(r*1.9)));v=v-np.where(dr<1.2,.16,0)+np.where((dr>=1.2)&(dr<2.2),.05,0)
    p.fill(k,v,R,seed=seed);
    if cap:
        h=max(2,r*.42);q=max(1.5,r*.30)
        for a0,a1,w,b in((y0-h,y0,1.18,.06),(y0-h-q,y0-h,1.42,.12),(y1,y1+h*.8,1.25,.04),(y1+h*.8,y1+h*1.6,1.5,.08)):
            u=(xx+.5-x)/(r*w);k2=(abs(u)<1)&(yy>=a0)&(yy<a1);p.fill(k2,base+.18+b-.22*(u-lx*.7)**2*np.sign(1)+np.where(yy<a0+1,.16,0)-np.where(yy>=a1-1,.22,0),R,seed=seed+1);k|=k2
    return k
def bricks(k,p,v,R,bh=9,bw=18,seed=0,ox=0,oy=0):
    r=((yy-oy)//bh).astype(int);x=(xx-ox+(r%2)*bw//2);c=(x//bw).astype(int);tone=FN[(r*37+seed)&255,(c*53+seed*3)&255]*.20;jy=(yy-oy)%bh;jx=x%bw
    vv=v+tone-np.where((jy<1)|(jx<1),.20,0)+np.where((jy>=1)&(jy<2)&(jx>=1),.07,0);p.fill(k,vv,R,seed=seed);return vv
def city():
    p=Pic();r=np.random.default_rng(4);ALL_=np.ones((H,W),bool)
    # sky: deep above, a glow over the roofs; clouds in bands
    SKY=gr("050818 0a1230 142450 23407a 3f68a0 6c94bc a8c0cc",23);cl=nz(1,3)*.5+FN[(yy*4)&255,(xx*1+40)&255]*.35;v=.06+(yy/260.)**1.5*.62+np.clip(cl,0,1)*.22*np.clip((yy-20)/90,0,1);p.fill(ALL_,v,SKY,.03)
    mx,my=470,72;d=np.hypot(xx-mx,yy-my);k=d<190;v2=v+.40*np.clip(1-d/170,0,1)**2;p.fill(k,v2,SKY,.03);M=gr("5a6a8a 9cb0c8 d8e4ea fcfcf0",9);k=d<24;m=.80-.012*(xx-mx+yy-my)+nz(6,9)*.32;p.fill(k,m,M,.05)
    for i in range(150):
        x,y=r.integers(150,618),int(r.uniform(36,190)**1);c=r.choice([0x6c94bc,0xa8d0f0,0xffffff,0xffe8b0],p=[.5,.3,.12,.08])
        if d[y,x]>34:p.o[y,x,:3]=(c>>16,c>>8&255,c&255)
    # far hills and the roofs of the city
    hl=196-16*np.sin(xx/61.+1)-9*np.sin(xx/23.)-nz(2,2)*8;p.fill(yy>hl,.20+.12*(yy-hl)/60,COOL,.06,4)
    x=150
    while x<620:
        w=int(r.integers(9,24));h=int(r.integers(10,40));t=200-h;k=(xx>=x)&(xx<x+w)&(yy>=t)&(yy<250);p.fill(k,.24+.10*((xx-x)/w<.35)+.02*(h>28),COOL,.07,x)
        if r.random()<.55:k2=P_([(x-2,t),(x+w/2,t-w*.42),(x+w+2,t)]);p.fill(k2,.34-.16*(xx>x+w/2),COOL,.05,x)
        for j in range(3):
            if r.random()<.6:a,b=int(r.integers(x+2,x+w-3)),int(r.integers(t+4,t+h));p.o[b:b+3,a:a+2,:3]=(250,190,90)
        x+=w+int(r.integers(-3,6))
    # the temple in the middle on its steps
    cx=384;b=230
    for i in range(6):
        y0=b+i*5;w=112+i*9;k=(abs(xx-cx)<w)&(yy>=y0)&(yy<y0+5);p.fill(k,.50+i*.02-.0016*(xx-cx)+np.where(yy==y0,.16,0)-np.where(yy==y0+4,.24,0),DIM,.10,i)
    k=(abs(xx-cx)<88)&(yy>=158)&(yy<b);p.fill(k,.12+.30*np.exp(-((xx-cx)/26.)**2-((yy-222)/34.)**2),WARM,.05,3)
    k=(abs(xx-cx)<11)&(yy>=186)&(yy<b)|(np.hypot(xx-cx,yy-186)<11);p.fill(k,.62+.25*(yy-176)/60,gr("7a3408 d87818 ffc040 fff0a8",9),.05)
    for i in range(6):column(p,cx-90+i*36,160,b-3,7.5,DIM,.42,.44,3,seed=i,lx=.35 if i<3 else .1)
    k=(abs(xx-cx)<108)&(yy>=136)&(yy<153);p.fill(k,.50+np.where(yy<138,.18,0)+np.where((yy>=141)&(yy<148)&(((xx-cx)%12)<5),-.16,0)-np.where(yy>150,.2,0),DIM,.10,5)
    k=P_([(cx-116,137),(cx,98),(cx+116,137)]);p.fill(k,.62,DIM,.10,6);k2=P_([(cx-92,133),(cx,103),(cx+92,133)]);p.fill(k2,.22+.12*np.exp(-((xx-cx)/40.)**2),DIM,.10,7)
    for q in(-34,0,34):column(p,cx+q,120 if q else 112,131,4,DIM,.40,.4,0,cap=False,seed=q+40)
    k=np.hypot((xx-cx),(yy-118))<6;p.fill(k,.75-.03*(xx-cx+yy-118),DIM)
    # a terrace of bushes and walls left and right of the steps
    for i in range(170):
        x=r.uniform(150,618);y=r.uniform(232,268);
        if abs(x-cx)<112+(y-230)*1.6:continue
        q=r.uniform(4,9);dd=np.hypot(xx-x,(yy-y)*1.2)
        G=gr("060c0c 0e2018 1c3c22 366030 6a9040 a8c060",9);k=dd+nz(9,i)*5<q;p.fill(k,.34-.045*((xx-x)+(yy-y)),G,.25,i)
    # ground: flagstones in perspective
    gy=262;k=yy>=gy;z=60./np.maximum(yy-gy+14,1);u=(xx-cx)*z/12.;w_=z*24;row=np.floor(w_*1.15);cu=np.floor(u+(row%2)*.5);fu=(u+(row%2)*.5)%1;fw=(w_*1.15)%1;tn=FN[(row.astype(int)*41)&255,(cu.astype(int)*67)&255]*.22
    li=np.exp(-((xx-cx)/250.)**2)*.10;v=.33+li+tn+(yy-gy)*.0008-np.where((fu<.05*z**-0.1)|(fw<.09),.18,0)+np.where((fw>.9),.05,0);v-=np.where(nz(2,8)>.34,.16,0);p.fill(k,v,DIM,.16,8)
    # left: a long hall running away from us
    vx,vy=384,226          # vanishing point
    def per(x0,y0,t):return (x0+(vx-x0)*t,y0+(vy-y0)*t)
    k=P_([(150,60),per(150,60,.62),per(150,330,.62),(150,330)]);p.fill(k,.13+.10*np.exp(-((xx-200)/50.)**2),WARM,.08,9)
    for i,t in enumerate((.60,.50,.385,.24,.05)):
        q=1-t;x,y0=per(120,96,t);_,y1=per(120,326,t);column(p,x+26*q+8,y0+8*q,y1-6*q,17*q,WARM,.44,.50,5,lx=.35,seed=i+3,crack=1)
    k=P_([(120,30),per(120,30,.66),per(120,92,.66),(120,92)]);t=(yy-(30+(vy-30)*(xx-120)/(vx-120)))/(62*(1-(xx-120)/(vx-120.)));p.fill(k,.56+np.where(t<.14,.2,0)-np.where((t>.14)&(t<.2),.24,0)-np.where(t>.90,.26,0)+np.where((t>.36)&(t<.74)&(np.floor(np.log(np.maximum(1-(xx-120)/264.,.05))*16)%2==0),-.17,0)-.10*(xx-120)/170,WARM,.12,10)
    k=P_([(120,-6),(214,14),(290,146),per(120,30,.66),(120,30)]);bricks(k,p,.26+.0006*(yy),DIM,7,15,11)
    for i in range(5):
        a=320+i*9;k=P_([(120,a),per(120,a,.60+.0*i),(300-0*i,a*.0+per(120,a+9,.60)[1]),(120,a+11)]);tt=(yy-(a+(vy-a)*(xx-120)/(vx-120.)));p.fill(k,.66-.05*i+np.where(tt<1.5,.18,0)-np.where(tt>7*(1-(xx-120)/264.),.24,0),WARM,.12,i+12)
    # right: tall free columns, a house with lit windows before them
    for i,x in enumerate((516,560,604)):column(p,x,98,252,11,DIM,.42,.46,5,lx=-.5,seed=i+21)
    k=(xx>=496)&(yy>=62)&(yy<86);k=rough(k,31,1.6);p.fill(k,.50+np.where(yy<66,.16,0)-np.where((yy>=68)&(yy<70),.2,0)-np.where(yy>82,.24,0)-.10*((xx%14)<4)*((yy>=72)&(yy<80)),DIM,.14,31)
    k=P_([(520,196),(640,120),(640,330),(520,298)]);
    ry=(yy-(298+(330-298)*(xx-520)/120.));vv=bricks(k,p,.40-.0008*(yy-120)+.10*(xx<524),WARM,8,17,33);k2=P_([(508,204),(640,112),(640,128),(516,210)]);p.fill(k2,.52+np.where(((xx+yy*2)%9)<2,-.2,0),gr("180808 48180c 843416 b85c2c dc9458",11),.12,34)
    LI=gr("7a3408 d87818 ffc040 fff0a8",9)
    for x,y,w,h,li in((546,206,12,24,1),(572,194,13,28,0),(600,180,15,32,1)):
        k=P_([(x,y+4),(x+w,y-3),(x+w,y+h+1),(x,y+h)]);kk=P_([(x-3,y+2),(x+w+3,y-7),(x+w+3,y+h+4),(x-3,y+h+3)]);p.fill(kk,.60-.12*(xx>x+w),WARM,.1,x);p.fill(k,.55+.3*(yy-y)/h if li else .08,LI if li else DIM,.08);
        if li:p.o[k&((xx-x)%6==0),:3]=(90,40,16);p.o[k&(yy==y+h//2),:3]=(90,40,16)
    for x,y,w,h in((536,246,24,56),(584,248,28,66)):
        for g,q,R,v in((5,0,WARM,.62),(0,0,DIM,.07)):k=(abs(xx-x-w/2)<w/2+g)&(yy>=y+w/2)&(yy<y+h+(xx-x)*.2)|(np.hypot(xx-x-w/2,yy-y-w/2)<w/2+g)&(yy<y+w/2+1);p.fill(k,v+(.0 if g==0 else .07*np.cos(np.arctan2(yy-y-w/2,xx-x-w/2)*14)*(yy<y+w/2)),R,.1,x)
    # rubble and broken jars on the square
    for i in range(46):
        x=r.uniform(160,610);y=r.uniform(300,350)
        if abs(x-384)<95 and y<344 or 215<x<300 and y>306:continue
        q=r.uniform(1.5,5);a=stone(q,i+1,r.uniform(0,360),int(q*2)+4,.35,6,1.15);c=np.zeros(a.shape+(4,),"u1");c[...,:3]=np.array(DIM)[np.clip(a.astype(int)+3,0,18)];c[...,3]=(a>0)*255;dd=((xx-x-3)/(q*1.5))**2+((yy-y-q*.8)/(q*.5))**2;p.o[dd<1,:3]//=2;over(p.o,c,int(x-q),int(y-q))
    return p
def basin():
    "fountain bowl on its foot; the water comes later"
    p=Pic();cx,cy=384,276;R=WARM
    k=((xx-cx-14)/96.)**2+((yy-344)/15.)**2<1;p.fill(k,.03+0*xx,DIM,.02);sh=k&((xx+yy)%2==0)&(((xx-cx-14)/82.)**2+((yy-344)/12.)**2>1);p.o[sh,3]=0
    prof=lambda y:np.interp(y,[286,290,300,312,326,332,338,344],[30,22,13,12,20,30,38,42])
    u=(xx-cx)/prof(yy);k=(abs(u)<1)&(yy>=286)&(yy<344+6*np.sqrt(np.clip(1-u*u,0,1)));p.fill(k,.62-.34*(u+.35)**2-np.where(np.isin(yy,(326,332,338)),.18,0)+np.where(np.isin(yy,(327,333,339)),.12,0),R,.12,2)
    for a,b,c,v in((88,17,cy,0),):
        u=(xx-cx)/88.;yb=cy+34*np.sqrt(np.clip(1-u*u,0,1));k=(abs(u)<1)&(yy>=cy)&(yy<yb);n=(yy-cy)/np.maximum(yb-cy,1);p.fill(k,.66-.30*(u+.3)**2-.46*n**1.6+.08*np.cos(u*3.1416*9)*(n>.25),R,.12,3)
        e=(u**2+((yy-cy)/17.)**2);k=e<1;p.fill(k,.80-.22*(u+.2)+np.where(e<.86,-.30,0),R,.10,4);WT=gr("06203c 0c4470 1878a8 40b0d8 98e4f4 ffffff",15);e2=((xx-cx)/80.)**2+((yy-cy-2)/13.)**2;k=e2<1;p.fill(k,.34+.16*np.sin(e2*9)+.1*nz(6,4),WT,.05)
    k=np.zeros((H,W),bool);c=column(p,cx,cy-20,cy+3,5,R,.5,.4,3,seed=9);return p
def frame():
    p=Pic();r=np.random.default_rng(8)
    # rock of the hill left and right
    k=(xx<96)|(xx>672);k=rough(k,41,5);p.fill(k,.10,DIM,.1,41)
    RR=gr("06060c 14121c 28222c 443a3c 66584c 8c7c64",13);S=[]
    for i in range(230):
        x=r.uniform(-10,84) if i%2 else r.uniform(684,778);S.append((r.uniform(-10,440),x,r.uniform(8,24)))
    for y,x,q in S:
        a=stone(q,int(x*7+y)%997+1,r.uniform(0,360),int(q*2)+4,.35,6,1.15);c=np.zeros(a.shape+(4,),"u1");c[...,:3]=np.array(RR)[np.clip(a.astype(int)-1,0,12)];c[...,3]=(a>0)*255;over(p.o,c,int(x-q),int(y-q))
    p.o[(p.o[...,3]>0),3]=255
    for i,(x,lx) in enumerate(((112,.45),(656,-.45))):
        column(p,x,48,372,36,WARM,.42,.48,8,lx=lx,seed=i+50,taper=.94)
        # cracks
        cx_=x+(-14 if i==0 else 10);y=120+i*60
        for j in range(150):
            cx_+=r.choice([-1,0,1],p=[.3,.4,.3])+(.12 if i==0 else -.1);yq=y+j;a=int(cx_);w=2 if 30<j<110 else 1;p.o[yq,a:a+w,:3]=(20,12,14);p.o[yq,a+w,:3]=(255,232,170) if p.o[yq,a+w,3] and j%3 else p.o[yq,a+w,:3]
    for i,(x0,x1) in enumerate(((60,166),(602,708))):
        for y0,y1,g in((24,38,6),(38,50,0)):k=rough((xx>=x0+(6-g))&(xx<x1-(6-g))&(yy>=y0)&(yy<y1),60+i,1.4);p.fill(k,.62+np.where(yy<y0+2,.16,0)-np.where(yy>y1-3,.26,0)-.0012*(xx-x0),WARM,.14,60+i)
    k=rough((yy<26),70,2.4);bricks(k,p,.44+.006*yy,WARM,26,74,71,30,0);k&=yy>21;p.fill(k,.76,WARM,.1,72)
    # sill
    k=rough(yy>362,73,2.0);bricks(k,p,.62-.0034*(yy-362)+.0*xx,WARM,34,86,74,10,360);k=k&(yy<368);p.fill(k,.84,WARM,.12,75)
    for i in range(60):
        side=i%3;x=r.uniform(20,230) if side else r.uniform(560,750);q=r.uniform(3,13)*(1 if side else .8);y=366-r.uniform(0,1)*0+r.uniform(-2,22)-(0 if q<6 else 3);a=stone(q,i+300,r.uniform(0,360),int(q*2)+4,.35,6,1.15);c=np.zeros(a.shape+(4,),"u1");c[...,:3]=np.array(WARM)[np.clip(a.astype(int)+3,0,18)];c[...,3]=(a>0)*255;over(p.o,c,int(x-q),int(y-q))
    # ivy on the frame
    G=gr("081408 143014 24541c 468428 84b83c c8e478",11)
    for i in range(34):
        x=r.choice([r.uniform(64,164),r.uniform(604,706),r.uniform(170,600)],p=[.42,.42,.16]);l=r.uniform(20,150) if not 170<x<600 else r.uniform(8,34);y=r.uniform(18,28);j=0
        while j<l:
            x+=r.normal(0,.5);X,Y=int(x),int(y+j);p.o[Y:Y+2,X]=(30,50,18,255)
            if r.random()<.62*(1-j/l*.4):
                sx=r.choice([-1,1]);t=r.uniform(.3,.95)
                for a in range(4):
                    for b in range(-1,2):
                        if abs(b)+a<4 and 0<=X+sx*(a+1)<W:p.o[Y+b+a//2,X+sx*(a+1)]=(*G[int(np.clip(t*10-b*1.5-a*.6,0,10))],255)
            j+=1.6
    return p
def jars():
    s=Thing(110,80,2,2);
    r_("clay","240a04 5a200c 943c18 c86428 ec9850 ffd8a0",13)
    s.b(26,40,17,15,"clay",0);s.l((38,30),(46,24),6,5,"clay",1);s.l((45,20),(50,29),2.2,2.2,"clay",2);s.tube([(20,27),(24,20),(34,20),(38,27)],[1.8]*4,"clay",3);s.poly([(70,52),(88,44),(98,50),(94,60),(78,64)],"clay",0,(.1,-.2));s.b(80,55,7,5,"ember",2);s.b(88,62,2.5,2.5,"ember",3);s.b(68,64,2.5,2.2,"ember",3);s.b(60,62,2.2,2,"ember",3);return s.finish(line="160805")
def figs():
    D_={};k=1.62;K=dict(k=k,at=(0,-14))
    D_["end_stand"]=pose((8,12.6),(8,21),(8,25.5),[((6.6,26),(6.4,28),(6.4,29.6),(9.4,29.8),-3),((9.4,26),(9.4,28),(9.6,29.6),(12.6,29.8),3)],[((6,22),(4.6,24.4),(5.2,26.6),5),((10.6,22),(11.4,24.4),(10.8,26.2),-4)],**K)
    D_["end_jump"]=pose((8,12.6),(8,21),(8,25),[((6.6,25.6),(5.0,27.4),(3.2,29.0),(5.6,30.2),-3),((9.4,25.6),(11.4,26.6),(10.2,28.8),(13,29.6),3)],[((6,21.6),(2.6,19.4),(0.8,15.6),5),((10.6,21.6),(14,19.2),(15.8,15.4),-4)],face="ooh",roll=-6,**K)
    D_["end_sit"]=pose((7,14.6),(6.6,23),(6.4,27),[((6.8,27.4),(11.4,25.4),(14.0,28.6),(16.8,28.4),-3),((7.4,27.8),(12.4,26.6),(15.6,29.2),(18.2,28.0),3)],[((5.2,24),(2.4,26.0),(1.2,28.8),5),((8.6,24),(11,25.4),(12.4,26.2),-4)],pitch=-8,roll=-8,**K)
    return D_
def allof():
    p=city();b=basin();f=frame();return p.o,b.o,f.o,jars(),figs()
if __name__=="__main__":
    os.chdir(D);p,b,f,j,F=allof();o=p.copy();over(o,j,468,284);over(o,b);
    g=F["end_stand"];over(o,g,200,216);over(o,f);Image.fromarray(o[...,:3]).resize((1536,864),0).save("out/city.png")
    S=Image.new("RGB",(3*190,140),(60,70,60));[S.paste(Image.fromarray(q),(i*190,4),Image.fromarray(q[...,3])) for i,q in enumerate(F.values())];S.resize((S.width*2,S.height*2),0).save("out/endfigs.png")
