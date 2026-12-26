"""The forest as a scene of a very late 8-bit game: every layer, shaded and dithered, on the dots of the game."""
from pxart import *;import pxgen as g,inspect
G=np.random.default_rng
def village(w):
    src=inspect.getsource(art.village).replace("r=R.uniform(12,26);L.shape(blob(x,y,r*1.15,r,7,R),R.choice([\"6FA957\",\"5F9A50\",\"7DB65E\"]),ink,3)","BUSH(L,x,y,R)")
    def BUSH(L,x,y,R):h=R.randint(6,10);ww=int(h*1.7);g.paste(L.a,g.leaves(ww,h,g.crownballs(ww,int(h*1.3),G(R.randint(0,9999)),7),R.choice([g.FAR3,g.FAR2,g.SUN]),G(R.randint(0,9999)),2.6,2.2,outline="005500"),x/D,y/D+2)
    ns=dict(vars(art));ns.update(BUSH=BUSH,bigtree=lambda L,x,y,h,w,R,*a,**k:g.paste(L.a,g.tree(int(w/D)+6,int(h/D)+8,4,G(int(x)),g.FAR3,n=14,sx=3,sy=2.4,out="005500",cr=.7),x/D,y/D),menhir=lambda L,x,y,h,R,*a,**k:g.paste(L.a,g.stone(max(6,int(h/D*.5)),int(h/D)+4,G(int(x))),x/D,y/D))
    exec(src,ns);return ns["village"](w)
def coast(w):
    ns=dict(vars(art));exec(inspect.getsource(art.coast).replace("for sx in(int(w*.33),int(w*.8)):","for sx in():"),ns);return ns["coast"](w)
def grassy(a,top,base,light,dark,seed,depth=26):
    "a meadow: lit edge, blades, darker further down"
    R=np.random.RandomState(seed);h,w=a.shape[:2];tx=R.rand(h,w)
    for x in range(w):
        t=int(top[x]);
        for y in range(max(t,0),h):
            k=(y-t)/depth;v=light if y-t<2 or tx[y,x]<.10*(1-k) else dark if k*1.1-.22>BAY[y%4,x%4] or tx[y,x]>.93 else base;a[y,x]=[*H(v),255]
        if R.rand()<.35:
            for k in range(R.randint(1,4)):
                if t-k-1>=0:a[t-k-1,x]=[*H(light if k else base),255]
def wave(w,base,amp,seed):
    R=np.random.RandomState(seed);x=np.arange(w);return base+sum(amp/(i+1)*np.sin(x*(.011*(i+1)*(1+.3*R.rand()))+R.rand()*6.3) for i in range(3))
def woods(w):
    a=np.zeros((PH,w,4),"u1");r=G(21);top=wave(w,143,3,4);T=[]
    x=-8;k=0
    while x<w+10:
        y=top[min(max(int(x),0),w-1)]+3
        if r.random()<.30:T.append((y+r.uniform(-3,1),x,"p",int(r.uniform(56,84))))
        else:T.append((y+r.uniform(-3,2),x,"t",int(r.uniform(54,82))))
        x+=r.uniform(20,36)+(r.uniform(34,74) if k%6==4 else 0);k+=1
    crowns=[];T.sort(key=lambda t:t[0])
    for i,(y,x,q,h) in enumerate(T):
        s=G(100+i)
        if q=="p":g.paste(a,g.pine(int(h*.40),h,s),x,y)
        else:
            ww=int(h*s.uniform(.78,1.0));g.paste(a,g.tree(ww,h,max(5,int(h*.09)),s,[g.FAR1,g.FAR2,g.FAR3][i%3],trunk=("550000","550000","AA5555","AA5555","FFAA55"),out="005555",n=20,cr=.68,sx=3.4,sy=2.6),x,y);crowns.append((x,y-h*.45,ww*.4,y))
    b=np.zeros_like(a);grassy(b,top,"55AA55","AAFF55","005555",6);a[b[...,3]>0]=b[b[...,3]>0]
    for i in range(int(w/15)):
        x=r.uniform(0,w);h=int(r.uniform(8,15));ww=int(h*1.8);g.paste(a,g.leaves(ww,h,g.crownballs(ww,int(h*1.35),G(500+i),8),[g.FAR2,g.FAR3][i%2],G(600+i),3,2.4,outline="005555",amb=-.08),x,top[int(min(x,w-1))]+r.uniform(3,9))
    return a,crowns
def fern(a,x,y,h,rng,cols=("000000","005500","55AA00","AAFF00")):
    for i in range(9):
        an=np.pi*(.10+.80*i/8);n=int(h*1.2)
        for k in range(n):
            t=k/n;px_=x+np.cos(an)*h*t*1.15;py=y-np.sin(an)*h*t+t*t*abs(np.cos(an))*h*.6;wd=int(2.6*(1-t)+.8)
            for j in range(-wd,wd+1):
                yy=int(py+abs(j)*.6);xx=int(px_)+j
                if 0<=yy<a.shape[0] and 0<=xx<a.shape[1] and (k+j)%2==0 or j==0 and 0<=yy<a.shape[0] and 0<=xx<a.shape[1]:a[yy,xx]=[*H(cols[3] if j<0 and t>.4 else cols[2] if j<=0 else cols[1]),255]
def thicket(w):
    a=np.zeros((PH,w,4),"u1");r=G(33);top=wave(w,158,3,9);b=np.zeros_like(a);x=-6;Q=[]
    while x<w+8:
        m=r.random()
        if m<.16:Q.append(("s",x+8,int(r.uniform(22,40))));x+=16
        elif m<.36:Q.append(("f",x+10,int(r.uniform(12,20))));x+=20
        else:Q.append(("b",x+14,int(r.uniform(17,31))));x+=r.uniform(20,34)
        x+=r.choice([0,3,24,46])
    for i,(k,x,h) in enumerate(Q):
        y=top[int(min(max(x,0),w-1))]+r.uniform(-1,4)
        if k=="s":g.paste(b,g.stone(int(h*.5),h,G(i)),x,y)
        elif k=="f":fern(b,x,y,h,r)
        else:ww=int(h*1.75);g.paste(b,g.leaves(ww,h,g.crownballs(ww,int(h*1.35),G(700+i),15),[g.NEAR,g.DARK,g.NEAR][i%3],G(800+i),3.8,2.9,outline="000000",amb=-.06),x,y)
    grassy(a,top,"005500","55AA00","000000",8,18);k=b[...,3]>0;a[k]=b[k];return a
def front(w):
    a=np.zeros((PH,w,4),"u1");r=G(77);x=40
    while x<w:
        if r.random()<.55:fern(a,x,PH+2,int(r.uniform(12,19)),r,("000000","000000","005500","55AA00"))
        else:h=int(r.uniform(12,20));ww=int(h*2.3);g.paste(a,g.leaves(ww,h,g.crownballs(ww,int(h*1.5),G(int(x)),11),("000000","000000","005500","005500","55AA00"),r,4.2,3.2,outline="000000"),x,PH+4)
        x+=r.uniform(70,210)
    return a
FRONT={0,3,5}                                             # these trees stand between us and the path
def build():
    o={"sky":art.sky()};dither_bands(o["sky"]);o={"sky":o["sky"].a}
    w=lambda f:int((2304-320)*f)+PW+8
    c=coast((w(.10))*D);slopes(c,"AAAAFF","55AAFF",.9);slopes(c,"55AAFF","5555FF",.5);sea(c);slopes(c,"55AA55","005555",.5);o["coast"]=c.a
    v=village(w(.22)*D);slopes(v,"AAFF55","55AA55",.75);o["village"]=v.a
    o["woods"],crowns=woods(w(.42));o["thicket"]=thicket(w(.70))
    import lev;m=np.frombuffer(lev.mapof(0,1),"u1").reshape(-1,10).T;top,trees=level.profile(m);keep=level.trunk;level.trunk=lambda *a,**k:None;L,_=level.build(m);earth(L,top);o["level"]=L.a
    W=L.a.shape[1];o["back"]=np.zeros((PH,W,4),"u1");o["trees"]=np.zeros((PH,W,4),"u1");TR=[]
    for i,(x0,x1,y,cr) in enumerate(trees):
        n=x1-x0+1;x=(x0+x1+1)*8;tw=n*16-2;h=y+20+26;cw=118 if n==1 else 146
        ch=86 if y>100 else 74;t=np.zeros((h,cw+8,4),"u1");s=G(40+i);g.paste(t,g.bark(tw,h-ch+22,s,flare=6 if n==1 else 9,knots=1),cw/2+4,h-1)
        g.paste(t,g.leaves(cw,ch,g.crownballs(cw,ch,s,46 if n==1 else 56),[g.SUN,g.SUN2][i%2],s,outline="000000",amb=-.20),cw/2+4,ch-1)
        g.paste(o["trees" if i in FRONT else "back"],t,x,y+20+3);TR.append((x,y+20-h+ch,cw*.42,i in FRONT))
    cl=[]
    for i,(a,b) in enumerate(((92,38),(64,27),(112,44),(74,30),(54,22),(98,36),(70,28))):cl.append(g.cloud(a,b,G(i+3)))
    fc=[g.cloud(a,b,G(i+20),True) for i,(a,b) in enumerate(((38,14),(28,10),(46,16),(24,9),(34,12)))]
    o["front"]=front(int((2304-320)*1.35)+PW+8);return o,dict(top=top,trees=TR,woods=crowns,clouds=cl,far=fc,smoke=[(x/D,y/D) for x,y in art.SMOKE])
if __name__=="__main__":
    o,i=build();pickle.dump((o,i),open("../hd/scene.pkl","wb"));print({k:v.shape for k,v in o.items()},i["trees"])
