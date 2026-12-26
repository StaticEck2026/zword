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
    a=np.zeros((PH,w,4),"u1");st=np.zeros_like(a);r=G(33);top=wave(w,158,3,9);b=np.zeros_like(a);x=-6;Q=[]
    while x<w+8:
        m=r.random()
        if m<.16:Q.append(("s",x+8,int(r.uniform(22,40))));x+=16
        elif m<.36:Q.append(("f",x+10,int(r.uniform(12,20))));x+=20
        else:Q.append(("b",x+14,int(r.uniform(17,31))));x+=r.uniform(20,34)
        x+=r.choice([0,3,24,46])
    for i,(k,x,h) in enumerate(Q):
        y=top[int(min(max(x,0),w-1))]+r.uniform(-1,4)
        if k=="s":g.paste(st,g.stone(int(h*.5),h,G(i)),x,y)
        elif k=="f":fern(b,x,y,h,r)
        else:ww=int(h*1.75);g.paste(b,g.leaves(ww,h,g.crownballs(ww,int(h*1.35),G(700+i),15),[g.NEAR,g.DARK,g.NEAR][i%3],G(800+i),3.8,2.9,outline="000000",amb=-.06),x,y)
    grassy(a,top,"005500","55AA00","000000",8,18);return st,b,a,top
def front(w):
    a=np.zeros((PH,w,4),"u1");r=G(77);x=40
    while x<w:
        if r.random()<.55:fern(a,x,PH+2,int(r.uniform(12,19)),r,("000000","000000","005500","55AA00"))
        else:h=int(r.uniform(12,20));ww=int(h*2.3);g.paste(a,g.leaves(ww,h,g.crownballs(ww,int(h*1.5),G(int(x)),11),("000000","000000","005500","005500","55AA00"),r,4.2,3.2,outline="000000"),x,PH+4)
        x+=r.uniform(70,210)
    return a
FRONT={0,3,5}                                             # these trees stand between us and the path
def roots(a,surf,x,w,seed):
    "roots seen in the cut through the soil, thick at the trunk and thin at the ends"
    R=random.Random(seed);D_=[]
    def grow(px_,py,an,r,n):
        to=an;x0=len(D_)
        for i in range(n):
            t=i/n;D_.append((px_,py,max(.75,r*(1-t*.75))));to+=R.uniform(-.10,.10);an+=(to-an)*.2+(math.pi/2-an)*.02;px_+=math.cos(an);py+=math.sin(an)
            if i in(n//3,n*3//5) and r>1.7:grow(px_,py,an+(1 if i==n//3 else -1)*(1 if R.random()<.7 else -1)*R.uniform(.45,.75),r*.55,int(n*.5))
    n=3 if w<20 else 5
    for i in range(n):
        q=(i+.5)/n*2-1;sx=x+q*w*.62;grow(sx,surf[int(min(max(sx,0),len(surf)-1))]+4,math.pi/2-q*(1.0 if n==3 else 1.15),(2.7 if w<20 else 3.3)-abs(q)*.5,int(R.uniform(24,31)*(1.25 if w>20 else 1)))
    h,W=a.shape[:2];Y,X=np.mgrid[:h,:W];v=a[...,:3].astype(int);ok=(a[...,3]>0)&(Y>surf[None,:]+6)&~(v[...,1]>v[...,0])
    def lay(dx,dy,g_,c,mn=.45):
        m=np.zeros((h,W),bool)
        for px_,py,r in D_:
            r_=r+g_
            if r_<mn:continue
            cx,cy=px_+dx*r,py+dy*r;y0,x0=int(cy)-6,int(cx)-6
            if y0<0 or x0<0 or x0+13>W:continue
            m[y0:y0+13,x0:x0+13]|=((X[y0:y0+13,x0:x0+13]-cx)**2+(Y[y0:y0+13,x0:x0+13]-cy)**2<=r_*r_+.05)
        a[m&ok]=[*H(c),255]
    lay(0,0,1.0,"550000");lay(0,0,0,"AA5500");lay(-.3,-.2,-.8,"FFAA55",.3)
def surface(a,top):
    s=np.full(a.shape[1],999)
    for x in range(a.shape[1]):
        if top[x]==999:continue
        y0=max(int(top[x])+20-4,0);k=np.flatnonzero(a[y0:y0+9,x,3]>0)
        if len(k) and a[y0+k[0],x,1]>a[y0+k[0],x,0]-0 and a[y0+k[0],x,2]<90 and a[min(y0+k[0]+2,PH-1),x,1]>a[min(y0+k[0]+2,PH-1),x,0]:s[x]=y0+k[0]
    return s
def meadow(surf,tufts,flowers,trunks,seed=3):
    "every dot of every blade: x, height of the dot, height of the blade, colour; behind and in front of the figures"
    R=random.Random(seed);B=[[],[]];C_=[("005500","55AA00","AAFF00"),("55AA00","55AA00","AAFF00"),("55AA00","AAFF00","AAFF55"),("005500","55AA00","55AA00")]
    def blade(x,h,f):
        if 0<=x<len(surf) and surf[x]<200:
            c=R.choice(C_)
            for k in range(h):B[f].append((x,surf[x]-1-k+(1 if f else 0),k+1,h,*H(c[min(2,int(k/h*3))])))
    for x in range(len(surf)):
        if R.random()<.62:blade(x,R.choice([1,2,2,3,3,4]),0)
        if R.random()<.10:blade(x,R.choice([2,3]),1)
    for x in tufts:
        for d in range(-4,5):
            if R.random()<.8:blade(int(x)+d,max(2,int(R.uniform(5,9)-abs(d)*.9)),0)
        if R.random()<.35:
            for d in range(-2,3):blade(int(x)+d,R.choice([3,4,5])-abs(d)//2,1)
    for x,w in trunks:
        for d in range(int(-w),int(w)+1):
            if R.random()<.62:blade(int(x)+d,R.choice([2,3,3,4,5,6]),1)
    F=[]
    for x in flowers:
        x=int(x)
        if 0<=x<len(surf) and surf[x]<200:F.append((x,int(surf[x]),R.randint(6,11),R.randint(0,3),R.random()<.5))
    return [np.array(b) for b in B],F
def build():
    o={"sky":art.sky()};dither_bands(o["sky"]);o={"sky":o["sky"].a}
    w=lambda f:int((2304-320)*f)+PW+8
    c=coast((w(.10))*D);slopes(c,"AAAAFF","55AAFF",.9);slopes(c,"55AAFF","5555FF",.5);sea(c);slopes(c,"55AA55","005555",.5);o["coast"]=c.a
    v=village(w(.22)*D);slopes(v,"AAFF55","55AA55",.75);o["village"]=v.a
    o["woods"],crowns=woods(w(.42));o["stones"],o["plants"],o["thicket"],ttop=thicket(w(.70))
    import lev;m=np.frombuffer(lev.mapof(0,1),"u1").reshape(-1,10).T;top,trees=level.profile(m);keep=level.trunk;level.trunk=lambda *a,**k:None;TF=[];FW=[];level.tuft=lambda c,x,y,R,k=1,**_:TF.append(x/D);level.flower=lambda c,x,y,R:FW.append(x/D);L,_=level.build(m);earth(L,top);o["level"]=L.a
    W=L.a.shape[1];surf=surface(L.a,top);trunks=[];o["back"]=np.zeros((PH,W,4),"u1");o["trees"]=np.zeros((PH,W,4),"u1");TR=[]
    for i,(x0,x1,y,cr) in enumerate(trees):
        n=x1-x0+1;x=(x0+x1+1)*8;tw=n*16-2;h=y+52;cw=118 if n==1 else 146
        ch=86 if y>100 else 74;t=np.zeros((h,cw+8,4),"u1");s=G(40+i);g.paste(t,g.bark(tw,h-ch+22,s,flare=19 if n==1 else 25,knots=1,fd=8.),cw/2+4,h-1)
        g.paste(t,g.leaves(cw,ch,g.crownballs(cw,ch,s,46 if n==1 else 56),[g.SUN,g.SUN2][i%2],s,outline="000000",amb=-.20),cw/2+4,ch-1)
        roots(o["level"],surf,x,tw,60+i);la="trees" if i in FRONT else "back";g.paste(o[la],t,x,y+20+9);TR.append((x,y+20+9-h+ch,cw*.42,i in FRONT))
        if i in FRONT:                                    # the turf closes over the foot of the trunk
            R=random.Random(i);jag=0
            for xx in range(int(x-tw/2-20),int(x+tw/2+21)):
                jag=min(2,max(0,jag+R.choice([-1,0,0,1])));c=o["trees"][:,xx];q=np.arange(PH)>=min(surf[xx],y+20)+jag;q&=c[:,3]>0;c[q]=o["level"][q,xx]
            trunks.append((x,tw/2+12))
    R=random.Random(12);FW+=[R.uniform(20,2280) for _ in range(46)];blades,fl=meadow(surf,TF,FW,trunks)
    cl=[]
    for i,(a,b) in enumerate(((92,38),(64,27),(112,44),(74,30),(54,22),(98,36),(70,28))):cl.append(g.cloud(a,b,G(i+3)))
    fc=[g.cloud(a,b,G(i+20),True) for i,(a,b) in enumerate(((38,14),(28,10),(46,16),(24,9),(34,12)))]
    o["front"]=front(int((2304-320)*1.35)+PW+8);return o,dict(top=top,surf=surf,blades=blades,flowers=fl,ttop=ttop,trees=TR,woods=crowns,clouds=cl,far=fc,smoke=[(x/D,y/D) for x,y in art.SMOKE])
if __name__=="__main__":
    o,i=build();pickle.dump((o,i),open("../hd/scene.pkl","wb"));print({k:v.shape for k,v in o.items()},i["trees"])
