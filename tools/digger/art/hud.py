"""The panel: signs of wood with iron straps, a leather belt with tools, brass counters."""
from things import *;from letters import *;import letters
from scipy import ndimage as nd
def wood(w,h,seed,planks=2,ramp="1a0c05 34190a 552c12 774219 996028 bd8440 dcae66"):
    r=np.random.default_rng(seed);R=gr(ramp,11);y,x=np.mgrid[0:h,0:w];v=np.zeros((h,w));ph=h/planks
    for i in range(planks):
        k=(y//ph).astype(int)==i;o=r.integers(0,255,2);n=FN[(y*3+o[0])&255,((x//3)+o[1])&255]*.30+FN[(y*7+o[1])&255,((x//7)+o[0])&255]*.26
        v[k]=(.56+n)[k]+r.normal(0,.04);yy=y-i*ph;v+=np.where(k&(yy<1.2),.22,0)-np.where(k&(yy>ph-1.6),.34,0)
        for _ in range(max(1,w//70)):  # knots
            a,b=r.uniform(4,w-4),i*ph+r.uniform(ph*.3,ph*.7);d=np.hypot((x-a)/2.4,y-b);v-=np.where(k&(d<3.2),.16*(np.cos(d*2.8)*.5+.5)+.06,0)
    v+=(np.tile(B4,(h//4+1,w//4+1))[:h,:w]-.5)*.07;return R[np.clip(v*10,0,10).astype(int)]
def board(w,h,seed,planks=2,nails=True,tears=True,straps=((6,14),)):
    "a board of wood with worn ends, iron straps with rivets; h x w x 4"
    r=np.random.default_rng(seed+9);o=np.zeros((h,w,4),"u1");o[...,:3]=wood(w,h,seed,planks);o[...,3]=255;ph=h//planks
    if tears:
        for i in range(planks):
            for side in(0,1):
                q=np.clip(np.cumsum(r.normal(0,.9,ph))+r.uniform(0,3),0,5).astype(int)
                for j in range(ph):
                    l=q[j]
                    if i*ph+j<h:
                        if side:o[i*ph+j,w-l:]=0;
                        else:o[i*ph+j,:l]=0
    a=o[...,3]>0;p=np.pad(a,1);e=a&~(p[2:,1:-1]&p[:-2,1:-1]&p[1:-1,2:]&p[1:-1,:-2]);o[e,:3]=(24,11,5)
    I=gr("0a0b0e 23262c 454b55 6e7783 9ca6b2 d0d8e0",9)
    for s,wd in straps:
        for x0 in(s,w-s-wd):
            for y in range(h):
                for x in range(wd):
                    if not a[y,x0+x]:continue
                    v=4.6-abs(x-wd*.35)*.35+FN[(y*3+seed)&255,(x*3+x0)&255]*1.6+(1.4 if x==0 or y==0 else 0)-(2.6 if x==wd-1 or y==h-1 else 0);o[y,x0+x,:3]=I[int(np.clip(v,0,8))]
            for cy in(5,h-7):
                cx=x0+wd//2-1
                for yy in range(-2,4):
                    for xx in range(-2,4):
                        d=np.hypot(xx-.5,yy-.5)
                        if d<2.6:o[cy+yy,cx+xx,:3]=I[int(np.clip(6.6-(xx+yy)*1.1,1,8))] if d<2 else I[0]
    return o
K_=lambda t:np.array([int(q)*85 for q in t]+[255],"u1")
def plank8(w,h,seed,planks=2,iron=(),ragged=True):
    "a wooden sign in the dots of the game"
    r=np.random.default_rng(seed);W,H=w//2,h//2;o=np.zeros((H,W,4),"u1");ph=(H-2)/planks;o[:]=K_("210")
    for p in range(planks):
        a,b=1+int(round(p*ph)),1+int(round((p+1)*ph));o[a]=K_("321");o[b-1]=K_("100")
        for _ in range(int(W*(b-a)/34)+2):
            y=int(r.integers(a+1,max(a+2,b-1)));x=int(r.integers(1,W-6));n=int(r.integers(4,15));o[y,x:min(x+n,W-1)]=K_(r.choice(["100","310","310","321"]))
        if b-a>7 and W>40:
            for _ in range(1+W//70):x=int(r.integers(6,W-8));y=(a+b)//2;o[y-1:y+2,x:x+4]=K_("100");o[y,x+1:x+3]=K_("310")
    k=np.ones((H,W),bool)
    if ragged:
        for y in range(H):
            for e in(0,1):
                n=int(r.integers(0,2)) if (y*3)%5 else 1
                if n:k[y,:n] if e==0 else k[y,W-n:];k[y,(slice(0,n) if e==0 else slice(W-n,W))]=0
    for y,x in((0,0),(0,W-1),(H-1,0),(H-1,W-1)):k[y,x]=0
    for x in iron:
        x//=2;o[:,x:x+5]=K_("111");o[1:H-1,x+1:x+3]=K_("222");o[1,x+1:x+4]=K_("333");o[:,x-1:x]=K_("000");o[:,x+5:x+6]=K_("000")
        for y in(3,H-5):o[y:y+2,x+1:x+3]=K_("333");o[y+1,x+2:x+4]=K_("000")
    q=np.pad(k,1);e=k&~(q[2:,1:-1]&q[:-2,1:-1]&q[1:-1,2:]&q[1:-1,:-2]);o[e]=K_("000");o[~k]=0;return o.repeat(2,0).repeat(2,1)
def pouch8(on):
    W,H=24,27;y,x=np.mgrid[0:H,0:W];c=np.hypot(np.maximum(abs(x-11.5)-8.5,0),np.maximum(abs(y-13)-10,0));o=np.zeros((H,W,4),"u1");A=("331","320","310") if on else ("310","210","100");o[c<3.4]=K_("000");o[c<2.5]=K_(A[1]);k=(c<2.5)&((y<2)|(x<2));o[k]=K_(A[0]);k=(c<2.5)&((y>H-4)|(x>W-3));o[k]=K_(A[2])
    i=c<.6;o[i]=K_("320" if on else "100");k=i&(y+x*.6<13)&on;o[k]=K_("331");k=(c>=.5)&(c<1.3)&((x+y)%4<2);o[k]=K_("333" if on else "321");k=(c>=.5)&(c<1.3)&((x+y)%4>=2);o[k]=K_("210" if on else "100");return o.repeat(2,0).repeat(2,1)
def belt8():
    W,H=113,27;o=np.zeros((H,W,4),"u1");o[5:22]=K_("000");o[6:21]=K_("210");o[6]=K_("310");o[20]=K_("100")
    for x in range(1,W,4):o[8,x:x+2]=o[18,x:x+2]=K_("321");o[9,x:x+2]=o[19,x:x+2]=K_("100")
    for a in(0,W-8):
        o[4:23,a:a+8]=K_("000");o[5:22,a+1:a+7]=K_("320");o[5,a+1:a+7]=K_("333");o[5:22,a+1]=K_("331");o[21,a+1:a+7]=K_("210");o[5:22,a+6]=K_("210");o[8:19,a+3:a+5]=K_("000")
    return o.repeat(2,0).repeat(2,1)
def chain8(n):
    o=np.zeros((n,4,4),"u1")
    for y in range(n):
        o[y]=K_("000");
        if y%4<3:o[y,1:3]=K_("333" if y%4==0 else "222")
        else:o[y,0]=o[y,3]=0
    return o.repeat(2,0).repeat(2,1)
def paste(o,a,x,y):
    h,w=a.shape[:2];k=a[...,3]>0;o[y:y+h,x:x+w][k]=a[k]
def hole(o,x,y,w,h,c="000000",rim=True):
    "a sunk field"
    if rim:o[y-2:y,x-2:x+w+2,:3]=(85,0,0);o[y-2:y+h+2,x-2:x,:3]=(85,0,0);o[y+h:y+h+2,x-2:x+w+2,:3]=(255,170,85);o[y-2:y+h+2,x+w:x+w+2,:3]=(170,85,0)
    o[y:y+h,x:x+w]=(*hexs(c)[0],255)
def helmet(k=1.):
    s=Figure(40,40);s.head(19,22,face="none",R=12.5,inside=.9);im=s.finish(line="2a1206");y=np.mgrid[0:40,0:40][0];return im
def lifehelmet():
    import eight;os.chdir(D+'/..');im=eight.hero_(20)[0][:19];os.chdir('art');im[18][im[18][:,3]>0]=(0,0,0,255);return im.repeat(2,0).repeat(2,1)
LATER=[]
def text(*a,**k):LATER.append((a,k))
def text_(o,t,x,y,ramp=GOLD,line="1a0a04",k=1,gap=0):
    x&=~1;y&=~1
    for c in t:
        g=glyph(c,k,ramp,line) if c!=" " else None
        if g is None:x+=6;continue
        paste(o,g,x,y);x+=g.shape[1]-2+gap
    return x
def width(t,k=1,gap=0):return sum((7 if c==" " else PLAN[c].shape[1]*2**k+k+1+gap) for c in t)
def icons():
    A={}
    s=Thing(44,44,4,4);  # shovel
    s.l((14.6,1.8),(7.4,9.6),.85,.85,"wood",2);s.l((12.6,.8),(16.6,4.0),1.0,1.0,"wood",3);s.poly([(8.9,7.0),(10.6,9.6),(7.6,15.2),(3.0,17.0),(1.0,16.2),(1.8,11.4),(6.0,8.0)],"steel",4,(-.25,-.3));s.l((8.4,9.0),(3.4,14.6),.7,.5,"steel",5);s.l((1.6,12.2),(6.0,8.4),.45,.45,"steel",6);A["shovel"]=s.finish(line="140c08")
    s=Thing(44,44,4,4)
    for x in(3.6,12.6):s.tube([(x,.4),(x+.3,6),(x-.3,11),(x,17)],[.95]*4,"rope",0);yy=s.y;s.add-=np.where(((s.y+s.x)%4<1.2)&(s.m>=0),.14,0)
    for y in(2.8,7.2,11.6,15.6):s.l((2.0,y),(14.2,y-.3),1.15,1.15,"wood",4);[s.b(x,y,1.45,1.35,"rope",6) for x in(3.6,12.6)]
    A["ladder"]=s.finish(line="140c08")
    s=Thing(44,44,4,4)
    for i,x in enumerate((4.0,8.0,12.0)):s.l((x,5.6),(x,15.8),1.95,1.95,"tnt",(3,6,3)[i]);s.b(x,5.0,1.85,1.0,"tnt",(3,6,3)[i]+2);s.dab(x,4.8,1.1,.5,"ffd8b8")
    for y in(8.0,13.4):s.l((2.6,y),(13.4,y),.95,.95,"strap",9)
    s.tube([(8,4.6),(8.6,2.0),(11.4,.6),(14.4,2.4),(15.4,5)],[.6]*5,"fuse",12);s.b(15.4,5.2,1.1,1.1,"ember",14);A["dynamite"]=s.finish(line="140c08")
    s=Thing(44,44,4,4)
    r_("grock","15110c 4a3f30 86765a bfae8a eee2c4",11)
    for x,y,r in((4.6,12.8,4.0),(11.9,13.0,3.7),(8.4,6.8,4.1)):s.b(x,y,r,r*.92,"grock",y)
    grain(s,.2);A["rocks"]=s.finish(line="140c08")
    return A
def hud():
    D={}
    # left: lives and energy
    o=np.zeros((56,240,4),"u1");paste(o,plank8(236,44,3,2,(6,220)),2,8)
    hole(o,94,28,112,18);text(o,"ENERGY",92,8,k=1,ramp=GOLD);D["left"]=(o,0,0)
    # one cell of energy: empty, lit, and lit twice (the second row)
    for n,c in(("cell0","20140c 2c1c10 38261a"),("cell1","a84008 f08018 ffc83c fff0a0"),("cell2","0c7090 24b4d8 84ecff f0ffff")):
        q=np.zeros((14,6,4),"u1");q[...,3]=255;R=np.round(hexs(c)/85.)*85;R=R.astype("u1")
        for y in range(0,14,2):q[y:y+2,:4,:3]=R[-1] if y==2 else R[-2] if y<8 else R[-3] if y<12 and len(R)>3 else R[0];q[y:y+2,4:,:3]=0
        D[n]=(q,0,0)
    im=lifehelmet();D["life"]=crop_(im)
    # middle: belt with four pouches
    for n_,w_ in(("sign_pause",176),("sign_over",280),("sign_go",300)):
        a=plank8(w_,60,len(n_),2,(6,w_-18));o_=np.zeros((60+28,w_,4),"u1")
        for q in(24,w_-32):paste(o_,chain8(32),q,0)
        paste(o_,a,0,28);D[n_]=(o_,-(w_//2),0)
    D["belt"]=(belt8(),0,0);D["pouch0"]=(pouch8(0),0,0);D["pouch1"]=(pouch8(1),0,0)
    for n,im in icons().items():D["i_"+n]=crop_(im,center=True)
    import things as T;g=T.allof()["gem4_0"][0];D["i_rocks"]=(g,-(g.shape[1]//2),-(g.shape[0]//2))   # the fourth tool is a gem
    del D["i_rocks"];D["i_gem"]=(g,-(g.shape[1]//2),-(g.shape[0]//2))
    # right: score; a small sign with the depth hangs below
    o=np.zeros((92,236,4),"u1");paste(o,plank8(232,44,7,2,(218,)),2,8);hole(o,86,16,134,28);text(o,"SCORE",16,20)
    for x in(116,208):paste(o,chain8(6),x-4,50)
    paste(o,plank8(126,26,12,1),102,60);text(o,"DEPTH",108,64,ramp=BONE,line="140e08");D["right"]=(o,0,0)
    # digits of the counter: dark drum, light number
    for n in range(10):
        q=np.zeros((24,20,4),"u1");q[...,3]=255;C=("000 000 111 111 111 111 111 111 001 001 000 000").split()
        for y in range(12):q[y*2:y*2+2,:,:3]=[int(v)*85 for v in C[y]]
        q[:,18:]=(0,0,0,255);g=glyph(str(n),1,"aa5500 ffff55 ffffaa ffffff","000000");paste(q,g[2:-2],2,4) if 0 else paste(q,g,2,2);D["num%d"%n]=(q,0,0)
    # the sign with the time the way out stays open
    o=np.zeros((66,92,4),"u1");
    for x in(16,72):paste(o,chain8(12),x,0)
    paste(o,plank8(88,40,11,2),2,22);hole(o,42,28,44,28);D["sign"]=(o,0,0)
    s=Thing(44,40,2,2);s.poly([(1,17),(1,4),(3,1),(14,1),(16,4),(16,17)],"grock",0,(-.1,-.1));s.poly([(4,17),(4,5),(6,3.6),(11,3.6),(13,5),(13,17)],"ember",2,(0,0));k=s.p==s.count;s.add[k]+=(.30-abs(s.x-19)*.018)[k];D["exit"]=crop_(s.finish())
    o=plank8(200,68,21,3);D["plank"]=(o,0,0)
    for i in(0,1):o=plank8(24,34,31+i*7,1,ragged=False);o[4:6,10:14]=K_("333");o[6:8,10:14]=K_("000");D["tile%d"%i]=(o,0,0)
    # all letters in four colours
    for i,(r,l) in enumerate(((GOLD,"1a0a04"),(BONE,"140e08"),(ICE,"04121e"),(RED,"1a0404"))):
        for c in PLAN:
            if c!=" ":D["f%d%s"%(i,c)]=(glyph(c,1,r,l),0,0)
    for c in PLAN:
        if c!=" ":D["g%s"%c]=(glyph(c,2,GOLD,"1a0a04"),0,0)
    import small
    for n in list(D):
        a,ox,oy=D[n]
        if n[0] in "fg" and len(n)<4 or n[:3]=="num" or n[:4] in("cell","life"):continue
        q,x,y=(a.copy(),ox,oy) if n[:2]!="i_" and n!="exit" else small.colour(a,ox,oy,line=2,sat=1.3)
        for (o,*r),k in LATER:
            if o is a:text_(q,*r,**k)
        D[n]=(q,x,y)
    return D
r_("iron_","0e0f12 2a2d34 555b66 8b93a0 ccd4de")
def crop_(im,center=False):
    k=im[...,3]>0;ys,xs=np.nonzero(k);a=im[ys.min():ys.max()+1,xs.min():xs.max()+1];return (a,-(a.shape[1]//2),-(a.shape[0]//2)) if center else (a,0,0)
if __name__=="__main__":
    os.chdir(D);H=hud();S=np.zeros((250,768,4),"u1");S[...,3]=255;S[...,:3]=(34,52,40)
    P=lambda n,x,y:paste(S,H[n][0],x+H[n][1],y+H[n][2])
    P("left",4,0);P("life",20,12);text(S,"x3",60,22)
    for i in range(18):P("cell1" if i<13 else "cell0",99+i*7,30)
    P("belt",271,0)
    for i,n in enumerate(("shovel","ladder","dynamite","rocks")):P("pouch%d"%(i==0),287+i*50,0);P("i_"+n,287+i*50+24,24);text(S,"3",287+i*50+34,33)
    P("right",528,0);text(S,"460",528+176,65)
    for i,c in enumerate("042750"):P("num"+c,528+87+i*22,17)
    P("sign",338,58);P("exit",346,84);P("num2",381,87);P("num7",401,87)
    text(S,"CAVERN 1",40,80,k=2);text(S,"THE LEGEND OF THE LOST CITY",40,130,ramp=ICE,line="04121e");text(S,"0123456789 ABCDEFGHIJKLM",40,155);text(S,"NOPQRSTUVWXYZ .,'-!:?/%()+<>@",40,180,ramp=BONE);text(S,"PRESS START x3",40,205,ramp=RED)
    Image.fromarray(S[...,:3]).resize((1536,500),0).save("out/hud.png")
