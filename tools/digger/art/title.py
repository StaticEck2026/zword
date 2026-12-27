"""The title: letters of rock, Digger with his shovel on top. Plans in dots of the original screen (corner 36,36), drawn Z times as fine."""
from things import *;from scipy import ndimage as nd;import letters as LT
from stone import scatter,stones,shine
Z=2.9
LET=dict(
D=([(34,73),(40,71.6),(47,72),(50.4,75),(52.4,84),(52.6,95),(49,104),(43,111.6),(34,115),(24,116.4),(20,113),(21.4,102),(26,90),(30.6,80)],[(39,81),(40.6,84.4),(39.6,91),(35.4,99.4),(28.4,106.6),(25,108),(29.6,98),(35.4,87)]),
I=([(56,77),(62,74.6),(65.4,78),(65.6,90),(63.6,101),(61,107.4),(53,107.4),(49.8,105),(53,95),(55.4,86)],),
G=([(71,75.6),(82,75),(88,79),(88.6,85),(84,86.4),(80.6,84.6),(77.8,88),(76,96),(77.6,100.4),(80.6,98.6),(81,95.6),(78.4,94),(79,90),(88.4,88.4),(90.4,98),(88,105.6),(80,108.4),(70.4,107.4),(66,103),(65.8,92),(67.6,82)],),
G2=([(97,76),(108,75),(113.6,80),(113,86.6),(107.4,87),(104,84.6),(101,89),(101.8,97.6),(105,100),(107.6,97.6),(104.6,95.4),(105,91),(114.4,89),(116,98),(114.4,105.8),(106,108.4),(97,106.6),(92,101),(91.8,88),(93.6,80)],),
E=([(119.4,77),(131,75.6),(135.6,81),(134,87.6),(127,85.8),(121.8,87),(122.4,90.4),(131.6,89.6),(133.6,94.6),(127,97.4),(127.6,100.2),(139,97.8),(142.6,103),(140.6,107.4),(125,108.6),(118,105.4),(115.8,95),(116,83)],),
R=([(131,73),(140,71.6),(153,72),(159,78),(162.6,87.4),(160.4,91),(155,92.6),(163,94.4),(170.4,102),(178.6,117.6),(170,115),(160,107),(153.6,99.4),(150.4,99),(157.4,109.6),(158.6,116.6),(150,115),(143,104.6),(138,92),(133.2,81)],[(143,78),(149.4,79.4),(152.4,86.6),(147.6,86)]))
r_("rockt","2a1204 5c2c0a 96541a cc8a30 f0bc58 ffe49a fffbe0",13);r_("rockd","120804 2a1408 4c2810 744420 9c6834",9)
def poly(p,w,h,ox=0,oy=0,hole=None):
    im=Image.new("L",(w*3,h*3));d=ImageDraw.Draw(im);f=lambda P:[((x*Z+ox)*3,(y*Z+oy)*3) for x,y in P];d.polygon(f(p),fill=255)
    if hole:d.polygon(f(hole),fill=0)
    return nd.gaussian_filter(np.array(im.resize((w,h),Image.BOX)).astype(float),1.5)
def carve(m,seed,ramp="rockt",deep=10.,rough=1.,moss=0.):
    "mask 0..255 -> stone in this shape: rounded rim, facets, cracks"
    h,w=m.shape;r=np.random.default_rng(seed);yy,xx=np.mgrid[0:h,0:w];N1=FN[(yy*2+seed*17)&255,(xx*2+seed*5)&255];N2=FN[(yy*5+seed*3)&255,(xx*5+seed*11)&255]
    k=m+N1*52*rough+N2*24*rough>127;l,c=nd.label(k);
    if c>1:s=nd.sum(k,l,range(1,c+1));k=np.isin(l,[i+1 for i in range(c) if s[i]>60])
    d=nd.distance_transform_edt(k);H=deep*np.sqrt(np.clip(1-(1-np.clip(d/deep,0,1))**2,0,1))
    # facets: every place belongs to the nearest of some points, each with its own slope
    n=max(6,int(k.sum()/420));P=np.argwhere(k)[r.integers(0,k.sum(),n)];D2=np.stack([(yy-a)**2+((xx-b)*.9)**2 for a,b in P]);w1=(N1*9).astype(int);o=np.sort(D2,0);idx=D2.argmin(0);A=r.normal(0,.20,(n,2));edge=np.sqrt(o[1])-np.sqrt(o[0]);H+=(A[idx,0]*(yy-P[idx,0])+A[idx,1]*(xx-P[idx,1]))*np.clip(d/6,0,1)
    H=nd.gaussian_filter(H,.8);gy,gx=np.gradient(H);nz=1/np.sqrt(1+gx*gx+gy*gy);v=.34+.62*((-gx*nz)*L0[0]*-1*-1+(-gy*nz)*L0[1]+nz*L0[2])
    v=.30+.66*(-gx*nz*L0[0]-gy*nz*L0[1]+nz*L0[2])+N2*.10+N1*.10;v-=np.where((edge<1.3)&(d>3),.20,0);v+=np.where((edge>=1.3)&(edge<2.6)&(d>3),.06,0);v-=np.clip((yy-h*.62)/h,0,1)*.32
    B=np.tile(B4,(h//4+1,w//4+1))[:h,:w];R=RAMP[ramp];o=np.zeros((h,w,4),"u1");o[k,:3]=R[np.clip(v*len(R)+(B-.5)*.7,0,len(R)-1).astype(int)][k];o[k,3]=255
    if moss:
        G=gr("12240a 2c5012 548a20 8cc23c d0ee84",9);up=np.zeros((h,w));c=np.zeros(w)
        for y in range(h):c=np.where(k[y],c+1,0);up[y]=c
        long=2.5+(N1+.6).clip(0)*9*moss+SN[7,xx[0]&255]*4;q=k&(up<long)&(up>0)&(gy<-.05+.4*(up<4));o[q,:3]=G[np.clip((1-up/long)*6+2+(B-.5)*1.5-((xx%3)==2)*1.4,0,8).astype(int)][q]
    p=np.pad(k,1);e=~k&(p[2:,1:-1]|p[:-2,1:-1]|p[1:-1,2:]|p[1:-1,:-2]);o[e]=(*(R[0]*.55).astype("u1"),255);return o
def over(o,a,x=0,y=0):
    h,w=a.shape[:2];y0,x0=max(0,-y),max(0,-x);y1,x1=min(h,o.shape[0]-y),min(w,o.shape[1]-x)
    if y1<=y0 or x1<=x0:return
    a=a[y0:y1,x0:x1];k=a[...,3]>0;o[y+y0:y+y1,x+x0:x+x1][k]=a[k]
def shade(o,a,x,y,by=.5):
    "a soft shadow of a falls on what is there"
    k=np.pad(a[...,3]>0,8);s=np.clip(nd.gaussian_filter(k.astype(float),2.2),0,1);H,W=o.shape[:2]
    for j in range(k.shape[0]):
        for i in np.nonzero(s[j]>.08)[0]:
            X,Y=x+i-8+5,y+j-8+5
            if 0<=X<W and 0<=Y<H and o[Y,X,3]:o[Y,X,:3]=(o[Y,X,:3]*(1-by*(np.floor(s[j,i]*4+B4[Y&3,X&3])/4).clip(0,1))).astype("u1")
def logo():
    w,h=552,150;O=np.zeros((h,w,4),"u1");oy=-int(70*Z)
    # rubble behind and below
    r=np.random.default_rng(5);S=[]
    for i in range(130):
        t=r.uniform(-1,1);x=w/2+t*w*.47;y=h-8-r.uniform(0,1)**1.6*(30*(1-abs(t)**2.2))+abs(t)**3*3;S.append((y,x,r.uniform(3,10)*(1-.45*abs(t))))
    R=RAMP["rockt"];RD=RAMP["rockd"]
    for y,x,q in sorted(S):
        a=stone(q,int(x*7)%997+1,r.uniform(0,360),int(q*2)+4,.35,6,1.15);t=np.array(R)[(np.arange(13)*.92).astype(int)] if y>h-24 else np.array(RD)[(np.arange(13)*9/13).astype(int)];c=np.zeros(a.shape+(4,),"u1");c[...,:3]=t[np.clip(a.astype(int)-1,0,12)];c[...,3]=(a>0)*255;over(O,c,int(x-q),int(y-q))
    for i,n in enumerate(("I","D","G","E","G2","R")):
        p=LET[n];m=poly(p[0],w,h,-2,oy,p[1] if len(p)>1 else None);a=carve(m,i+3,moss=.45);shade(O,a,0,0,.55);over(O,a)
    # T. ROCK before them, of light stone
    x=172;y=112
    r_("cream","4a2c10 8c6030 c89c5c ecd096 fff0c8 ffffff",12)
    for i,c in enumerate("T.ROCK"):
        g=LT.PLAN[c].repeat(5,0).repeat(5,1);g=np.pad(g,8).astype(float)*255;a=carve(nd.gaussian_filter(g,1.6)*1.75,i+20,"cream",5.,.35);dy=int(3*np.sin(i*1.7));shade(O,a,x-8,y+dy-8,.6);over(O,a,x-8,y+dy-8);x+=LT.PLAN[c].shape[1]*5+(9 if c!="." else 14)
    return O
def big():
    "Digger, large; canvas 230 x 250, his feet on the letters"
    from puppet import Figure;W,H=236,252;ox,oy=-52*Z,-4*Z;P=lambda x,y:(x*Z+ox,y*Z+oy);f=Figure(W,H);q=Z*.86
    # shovel with earth on it
    grip,tip=P(112,39),P(64,82);f.shovel(grip,(P(74,72)),30,size=1.0) if 0 else None
    d=np.array([tip[0]-grip[0],tip[1]-grip[1]]);l=np.hypot(*d);d/=l;n=np.array([-d[1],d[0]]);A=lambda t,s=0:(grip[0]+d[0]*l*t+n[0]*s,grip[1]+d[1]*l*t+n[1]*s)
    f.limb(A(0),A(.72),3.6,3.4,"wood",30);f.limb(A(0,-9),A(0,9),3.6,3.6,"wood",31);f.limb(A(.66),A(.76),5.0,5.6,"steel",31)
    u=(f.x-grip[0])*d[0]+(f.y-grip[1])*d[1]-l*.70;v=(f.x-grip[0])*n[0]+(f.y-grip[1])*n[1];L=l*.34;w=19;t=u/L;k=(t>0)&(t<1)&(abs(v)<w*np.where(t<.55,1-.10*(1-t/.5).clip(0),np.sqrt(np.clip(1-((t-.55)/.45)**2,0,1))));c=v/w
    f.lay(k,np.full_like(u,30.5),n[0]*(c*.65),n[1]*(c*.65),np.sqrt(1-(c*.65).clip(-.9,.9)**2),"steel",None,np.where(abs(c)>.84,.20,0)-np.where(abs(c)<.7,.12,0))
    for i in range(16):
        g=np.random.default_rng(i);a,b=g.uniform(.80,.98),g.uniform(-9,9);p=A(a,b);f.ball(p[0],p[1]-3,32+i*.2,g.uniform(4,8),g.uniform(3.4,6),"rockt")
    # legs
    for hip,kn,an,toe,z in((P(79,58),P(77,64),P(74,70),P(68,73.4),4),(P(89,58),P(97,63.6),P(99.6,70),P(106,75.0),2)):
        f.path([hip,kn,an],[7.2*q/1.9,6.4*q/1.9*1.0,5.6*q/1.9],"skin",z);s=((kn[0]*.35+an[0]*.65),(kn[1]*.35+an[1]*.65));f.limb(s,an,6.6*q/1.9,6.6*q/1.9,"shirt",z+.8);f.limb((s[0],s[1]-1),(s[0]+.5,s[1]+1),7.6*q/1.9,7.4*q/1.9,"shirt",z+1.4)
        m=((hip[0]*.40+kn[0]*.60),(hip[1]*.40+kn[1]*.60));f.path([hip,m],[11,10.6],"shorts",z+2);f.limb((m[0]-1,m[1]),(m[0]+1,m[1]+1),11.4,11.2,"shorts",z+2.4)
        fl=-1 if toe[0]<an[0] else 1;f.boot(an,toe,z+2,r=9.4,flip=fl)
    # body
    f.limb(P(80,45),P(84,57),17,16,"shirt",8);f.limb(P(83,54),P(84.4,58),16.4,16,"shorts",8.6);bx,by=P(83,53.4);f.limb((bx-17,by-1),(bx+17,by+2),3.0,3.0,"belt",24);f.limb((bx-2,by-1),(bx+3,by+.4),4.6,4.6,"metal",25);f.limb((bx-1,by-.6),(bx+2,by),2.2,2.2,"belt",30)
    x,y=P(79,48);f.limb((x,y-12),(x+4,y+14),.9,.9,"belt",25)     # seam with buttons
    for j in(-6,3,11):f.ball(x+3+j*.3,y+j,26,1.5,1.5,"bone")
    x,y=P(85.5,47.5);f.limb((x-5,y),(x+5,y+1),4.6,4.6,"shirt",21.5);f.limb((x-7,y-5),(x+7,y-3.6),1.6,1.6,"shirt",24)
    # collar
    for a,b in((P(74,41),P(79,45)),(P(86,41),P(80,45))):f.limb(a,b,5.4,3.0,"shirt",26)
    # arms; the further one first
    f.path([P(90,42),P(101,37.6),P(102.6,43.4)],[8.4,7.0,6.2],"skin",12);f.path([P(88,42.6),P(97,38.8)],[10.4,9.6],"shirt",13.5);f.limb(P(97,38.4),P(98,38.4),10.4,10.0,"shirt",14)
    f.path([P(73,45),P(71.6,53),tuple(np.add(A(.52),(-4,-2)))],[8.4,7.2,6.4],"skin",24);f.path([P(74,44.6),P(72.2,50.6)],[10.8,10.2],"shirt",25.5);f.limb(P(72.2,50.4),P(72.1,51.6),11.0,10.8,"shirt",26)
    for c in(A(.13),A(.52)):
        for j in range(4):f.ball(c[0]+d[0]*(j-1.5)*4.0,c[1]+d[1]*(j-1.5)*4.0,38,3.6,5.2,"skin",np.degrees(np.arctan2(d[1],d[0])))
        f.ball(c[0]-n[0]*4,c[1]-n[1]*4,33,7,6,"skin")
    f.head(*P(80.5,26.5),20,yaw=-24,pitch=4,roll=-6,face="smile",R=41);import eight;return eight.flat(f)
    im=f.finish(line="2a1206");k=im[...,3]>0
    # fine grain on cloth and helmet
    yy,xx=np.mgrid[0:H,0:W];g=1+FN[(yy*4)&255,(xx*4)&255]*.05;im[k,:3]=np.clip(im[k,:3]*g[k][:,None],0,255).astype("u1");return im
def words():
    pass
if __name__=="__main__":
    os.chdir(D);S=np.zeros((432,768,4),"u1");S[...,3]=255;S[...,:3]=(18,30,30);l=logo();b=big();over(S,l,108,214);over(S,b,108+int(50*Z),24);Image.fromarray(S[...,:3]).resize((1536,864),0).save("out/title.png")
