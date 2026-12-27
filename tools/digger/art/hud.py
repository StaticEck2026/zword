"""The panel: signs of wood with iron straps, a leather belt with tools, brass counters."""
from things import *;from letters import *;import letters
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
def paste(o,a,x,y):
    h,w=a.shape[:2];k=a[...,3]>0;o[y:y+h,x:x+w][k]=a[k]
def hole(o,x,y,w,h,c="0c0805",rim=True):
    "a sunk field"
    o[y:y+h,x:x+w]=(*hexs(c)[0],255)
    if rim:o[y-1,x-1:x+w+1,:3]=(20,10,5);o[y-1:y+h+1,x-1,:3]=(20,10,5);o[y+h,x-1:x+w+1,:3]=(196,142,76);o[y-1:y+h+1,x+w,:3]=(150,100,48)
def helmet(k=1.):
    s=Figure(40,40);s.head(19,22,face="none",R=12.5,inside=.9);im=s.finish(line="2a1206");y=np.mgrid[0:40,0:40][0];return im
def lifehelmet():
    import eight;os.chdir(D+'/..');im=eight.hero_(20)[0][:19];os.chdir('art');im[18][im[18][:,3]>0]=(0,0,0,255);return im.repeat(2,0).repeat(2,1)
def text(o,t,x,y,ramp=GOLD,line="1a0a04",k=1,gap=0):
    for c in t:
        g=glyph(c,k,ramp,line) if c!=" " else None
        if g is None:x+=7;continue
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
    o=np.zeros((56,240,4),"u1");paste(o,board(236,44,3,2,straps=((3,9),)),2,8)
    hole(o,94,29,18*7+2,16);text(o,"ENERGY",95,11,k=1,ramp=GOLD);D["left"]=(o,0,0)
    # one cell of energy: empty, lit, and lit twice (the second row)
    for n,c in(("cell0","20140c 2c1c10 38261a"),("cell1","a84008 f08018 ffc83c fff0a0"),("cell2","0c7090 24b4d8 84ecff f0ffff")):
        q=np.zeros((14,6,4),"u1");q[...,3]=255;R=hexs(c)
        for y in range(14):
            for x in range(6):v=(len(R)-1)*(1-abs(y-4.5)/11)-(x>4)*.8-(x==0)*.1+(((x+y)%2)-.5)*.3;q[y,x,:3]=R[int(np.clip(v,0,len(R)-1))]
        q[0,0]=q[0,5]=q[13,0]=q[13,5]=(12,8,5,255);D[n]=(q,0,0)
    im=lifehelmet();D["life"]=crop_(im)
    # middle: belt with four pouches
    L=gr("120804 2c1408 4c260f 6e3b18 925527 b87a42 d8a468",11);w,h=226,54;y,x=np.mgrid[0:h,0:w];o=np.zeros((h,w,4),"u1");k=(y>=12)&(y<42);v=.42+FN[(y*3)&255,(x*2)&255]*.16+np.where(y<14,.24,0)-np.where(y>39,.26,0)+(((x+y)%2)-.5)*.05;o[k,:3]=L[np.clip(v*10,0,10).astype(int)][k];o[k,3]=255
    for yy in(16,37):
        for xx in range(0,w):
            if xx%6<3:o[yy,xx,:3]=(226,190,120);o[yy+1,xx,:3]=(60,30,12)
    o[11]=o[42]=(18,8,4,255);B_=gr("3a2004 7a4c0c c08c24 f0c850 fff0a8",9)
    for x0 in(0,w-14):
        for yy in range(8,46):
            for xx in range(14):
                e=min(xx,13-xx,yy-8,45-yy)
                if e<4:o[yy,x0+xx]=(*B_[int(np.clip(4+(2.5 if min(xx,yy-8)<2 else -2 if min(13-xx,45-yy)<2 else 0)+FN[(yy*3)&255,(xx*5)&255]*1.5,0,8))],255)
    D["belt"]=(o,0,0)
    for n,lit_ in(("pouch0",0),("pouch1",1)):
        w,h=48,54;y,x=np.mgrid[0:h,0:w];o=np.zeros((h,w,4),"u1");c=np.hypot(np.maximum(abs(x-23.5)-17,0),np.maximum(abs(y-26.5)-20,0));k=c<6;v=.40+FN[(y*3+30)&255,(x*3+9)&255]*.14+np.where(c>4.6,-.22,0)+np.where((c>3)&(c<4.6)&((x+y)%5<3),.34,0)-np.where(c<=3,.16,0);
        if lit_:v=np.where(c<=3,.62-np.hypot(x-24,y-24)*.012,v)
        LL=gr("2a1204 6a3408 b86c14 f0b030 ffe48a fffbe0",11) if lit_ else L;o[k,:3]=L[np.clip(v*10,0,10).astype(int)][k]
        kk=c<=3;o[kk,:3]=LL[np.clip((v+(np.tile(B4,(h//4+1,w//4))[:h,:w]-.5)*.12)*10,0,10).astype(int)][kk]
        if lit_:kk=(c>=4.8)&(c<6);o[kk,:3]=(255,226,120)
        o[k,3]=255;q=np.pad(k,1);e=~k&(q[2:,1:-1]|q[:-2,1:-1]|q[1:-1,2:]|q[1:-1,:-2]);o[e]=(16,7,3,255);D[n]=(o,0,0)
    for n,im in icons().items():D["i_"+n]=crop_(im,center=True)
    # right: score; a small sign with the depth hangs below
    o=np.zeros((92,236,4),"u1");paste(o,board(232,44,7,2,straps=((3,9),)),2,8);hole(o,86,16,6*22+2,27);text(o,"SCORE",16,21)
    for x in(116,208):
        for j in range(3):s=Thing(12,14,6,6);s.b(0,0,(1.6,.8)[j%2],2.4,"iron_",0);(s.dab(0,0,.7,1.3,"060608") if j%2==0 else None);paste(o,s.finish(line="08080a"),x-6,50+j*5-6)
    paste(o,board(126,26,12,1,straps=()),102,60);text(o,"DEPTH",110,65,ramp=BONE,line="140e08");D["right"]=(o,0,0)
    # digits of the counter: dark drum, light number
    for n in range(10):
        q=np.zeros((25,20,4),"u1");q[...,3]=255;R=gr("0e0d10 26262c 4a4c55 7c808c b8bec8",9)
        for y in range(25):q[y,:,:3]=R[int(np.clip(1.2+5.6*np.sin(np.pi*(y+1)/26)**2*(.62 if y>12 else .78),0,8))]
        q[:,0,:3]=q[:,0,:3]//2;q[:,-1,:3]=q[:,-1,:3]//2;q[:,1,:3]=np.minimum(255,q[:,1,:3].astype(int)+34);g=glyph(str(n),1,"c89848 e8c078 fae4b0 fff6dc ffffff ffffff","08070a");paste(q,g,4,5);D["num%d"%n]=(q,0,0)
    # the sign with the time the way out stays open
    o=np.zeros((66,92,4),"u1");
    for x in(16,72):
        for j in range(5):s=Thing(12,14,6,6);s.b(0,0,(1.6,.8)[j%2],2.4,"iron_",0);(s.dab(0,0,.7,1.3,"060608") if j%2==0 else None);paste(o,s.finish(line="08080a"),x,j*5-4 if j else 0)
    paste(o,board(88,40,11,2,straps=()),2,22);hole(o,42,28,40,27);D["sign"]=(o,0,0)
    s=Thing(44,40,2,2);s.poly([(1,17),(1,4),(3,1),(14,1),(16,4),(16,17)],"grock",0,(-.1,-.1));s.poly([(4,17),(4,5),(6,3.6),(11,3.6),(13,5),(13,17)],"ember",2,(0,0));k=s.p==s.count;s.add[k]+=(.30-abs(s.x-19)*.018)[k];D["exit"]=crop_(s.finish())
    o=board(200,68,21,3,nails=False,tears=False,straps=());D["plank"]=(o,0,0)
    for i in(0,1):o=board(24,34,31+i*7,1,tears=False,straps=());o[:,0,:3]=(24,11,5);o[:,1,:3]=(140,92,48);o[:,23,:3]=(24,11,5);o[2:4,11:13,:3]=(200,206,214);o[4,11:13,:3]=(20,12,10);D["tile%d"%i]=(o,0,0)
    # all letters in four colours
    for i,(r,l) in enumerate(((GOLD,"1a0a04"),(BONE,"140e08"),(ICE,"04121e"),(RED,"1a0404"))):
        for c in PLAN:
            if c!=" ":D["f%d%s"%(i,c)]=(glyph(c,1,r,l),0,0)
    for c in PLAN:
        if c!=" ":D["g%s"%c]=(glyph(c,2,GOLD,"1a0a04"),0,0)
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
