"""Shows a recorded run in the pixel scene: pxplay.py RUN OUT FIRST LAST | -still N"""
import sys;sys.path[:0]=["../hd","."]
import pickle,zlib,subprocess,math,random,numpy as np
from figs import *
from PIL import Image,ImageDraw
H=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],"u1");PW,PH=320,180;Hd="../hd/"
FAC=dict(coast=.10,village=.22,woods=.42,thicket=.7)
CO=dict(k="000000",w="FFFFFF",s="AAAAAA",d="555555",r="FF0000",m="550000",b="AA5500",o="FFAA55",y="FFFF55",n="0055AA",l="55AAFF",g="55AA00",G="AAFF00",D="005500",p="FF55AA",c="AAFFFF",e="AA0000",u="5555AA")
def spr(t):
    r=t.strip("\n").split("\n");w=max(map(len,r));a=np.zeros((len(r),w,4),"u1")
    for y,q in enumerate(r):
        for x,k in enumerate(q):
            if k in CO:a[y,x]=[*H(CO[k]),255]
    return a
SHIP=spr("""
..............kk..............
..............kr..............
......kkkkkkkkkkkkkkkkk.......
.....kwwrrwwwrrrwwwrrwwk......
.....kwwrrwwwrrrwwwrrswk......
....kwwwrrwwwrrrwwwrrsswk.....
....kwwwrrwwwrrrwwwreessk.....
....kwwwrrwwwrrrwwseessk......
....kwwwrrwwwrrrwsseessk......
....kcwwrrwwwrresseessk.......
.....kcwrrwwseeesseesk........
.....kkkkkkkkkkkkkkkkk........
k..........kbk..............kk
kk.........kbk............kkbk
kbkk.......kbk..........kkobk.
kobbkkkkkkkkbkkkkkkkkkkkoobk..
.kooooooooooooooooooooooobk...
.kbyybbyybbyybbyybbyybbbbk....
..kbbbbbbbbbbbbbbbbbbbbmk.....
..kmmbbbbbbbbbbbbbbmmmmk......
...kkkmmmmmmmmmmmmmkkk........
""");BOAT=spr("""
......k....
.....kwk...
....kwwk...
...kwwsk...
..kwwssk...
..kkkkkk...
.....k.....
kkkkkkkkkkk
.kobbbbbbk.
..kmmmmmk..
""")[:,::-1]
OX=[spr("""
.kk.............................
kwwk.kkkkkkkk........kkkkkkkkkk.
kwwwkwwwbbwwwkkkkkkkkooooooooobk
.kwwwwwbbbbwwk......kbbbbbbbbbk.
..kkwwwwbbwwsk....kkkkmmmmkkkmk.
....kwwwwwwssk...kbkbk..kbkbk...
....kwkkkkkwsk...kkbkk..kkbkk...
....%s....%s....kbkbk..kbkbk...
....%s....%s.....kkk....kkk....
"""%q) for q in(("ksk.","ksk","kk..","kk."),(".ksk","ksk",".kk.",".kk"))]
BOAR=[spr("""
.........kkkkkk....
......kkkmmbbbbkkk.
..k.kkbbbbbbbbbbbbk
.kbkbbbbbbbbbbbbbbk
kobbbkbbbbbbbbbbbmk
kobbbbbbbbbbbbbbmk.
.kwbbbbbbbbbbbmmmk.
..kkkkbmmmmmmmkkmk.
%s
%s
"""%q) for q in(("...kbk.......kbk...","..kk...........kk.."),(".....kbk.kbk.......",".....kk...kk......."))]
GULL=[spr(t) for t in("""
k.......k
wk.....kw
.wwk.kww.
...wkw...
""","""
.........
kkk...kkk
wwwkkkwww
...www...
""","""
....k....
..kwkwk..
.kww.wwk.
kw.....wk
""")]
FLY=[[spr("k.k\n%s\n%s\nk.k"%(c+"k"+c,c+"k"+c)),spr(".k.\n.%s.\n.%s.\n.k."%(c,"k"))] for c in "ypwl"]
LEAF=[[spr(t.replace("X",a).replace("Y",b).replace("Z",c)) for t in(".XXY.\nXXYYZ\n.ZZ..","..XX\n.XXY\nXXYZ\nZYZ.",".XX\nXXY\nXYZ\nYYZ\n.Z.","XX..\nXXY.\nZXYY\n.ZYY")] for a,b,c in("GgD","gDk","obm","yob","Ggk")]
BIRD=[spr(t) for t in("""
....kk......
....kuuk....
kk..kuuuk...
.kkkkuuukkk.
..kuuuuuuwko
...kkwwwwk..
.....kkkk...
""","""
............
............
kk...kkk....
.kkkkuuukkk.
..kuuuuuuwko
...kkwwwwk..
.....kkkk...
""","""
............
............
kk..........
.kkkkkkkkkk.
..kuuuuuuwko
...kuuuwwk..
...kuuukk...
...kuuk.....
....kk......
""")]
BLOOM=[[spr(t.replace("w",w)) for t in("""
.w.
wyw
.w.""","""
.w.w.
wwwww
.wyw.
wwwww
.w.w.""")] for w in("w","y","p","r")]
for z in BLOOM[1]:z[(z[...,:3]==H("FFFF55")).all(2)&(np.indices(z.shape[:2]).sum(0)!=(2 if z.shape[0]==3 else 4))]=[*H("FFFF55"),255]
for z in BLOOM[1]:z[z.shape[0]//2,z.shape[1]//2]=[*H("AA5500"),255]
def wind(x,t):return (np.sin(t*.075-x*.050)*.62+np.sin(t*.041-x*.019+1)*.5)*(.72+.28*np.sin(t*.012))+.18
HEART=spr(""".kk.kk.
krrkrrk
krwrrrk
krrrrek
.krrek.
..kek..
...k...""");CLOCK=spr("""..kkk..
.kwwwk.
kwwkwwk
kwwkkwk
kwwwwwk
.kwwwk.
..kkk..""")
class Show:
    def __init__(s,run):
        s.r=pickle.load(open(Hd+"rec_%s.pkl"%run,"rb"));s.o,s.i=pickle.load(open(Hd+"scene.pkl","rb"));s.top=np.where(s.i["top"]==999,190,s.i["top"]+20);s.glyphs()
        R=random.Random(8);s.g=[(R.uniform(0,420),R.uniform(24,74),R.uniform(.25,.6),R.randint(0,40)) for _ in range(9)];s.bf=[(R.uniform(40,2250),R.uniform(100,128),R.random()*9,R.randint(0,3)) for _ in range(26)]
    def bar(s,r):
        v=np.frombuffer(zlib.decompress(r[1]),"u1");T=tiles(v);nt=v[0x3800:][:1792].view("<u2").reshape(28,32);o=np.zeros((32,256),"u1")
        for y in range(4):
            for x in range(32):e=int(nt[y,x]);q=T[e&511];q=q[:,::-1] if e&512 else q;q=q[::-1] if e&1024 else q;o[y*8:y*8+8,x*8:x*8+8]=q+(16 if e&0x800 else 0)
        return o
    def glyphs(s):
        s.dig={}
        for i in range(8,len(s.r)-2,12):
            r=s.r[i];A=np.frombuffer(r[0],"u1");b=s.bar(r);P=pal(r[2])
            q=b[24:32,232:256];t="%x%02x"%(A[0xa3]&15,A[0xa2])
            for k in range(3):s.dig.setdefault(t[k],[]).append(P[q[:,k*8:k*8+8]].sum(2)>300)
        from collections import Counter
        for k,v in s.dig.items():c=Counter(x.tobytes() for x in v);s.dig[k]=np.frombuffer(c.most_common(1)[0][0],bool).reshape(8,8)
        r=s.r[20];b=s.bar(r);P=pal(r[2])
        def ic(q):
            a=np.zeros(q.shape+(4,),"u1");a[...,:3]=P[q];from scipy.ndimage import label;n,_=label(P[q].sum(2)==0);e=set(n[0])|set(n[-1])|set(n[:,0])|set(n[:,-1]);a[...,3]=255*(~np.isin(n,[z for z in e if z]));return a
        s.face=ic(b[0:16,8:24]);s.bone=ic(b[16:32,8:24])
    def put(s,a,x,y,mask=None):
        h,w=a.shape[:2];x=int(math.floor(x));y=int(math.floor(y));x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,PW),min(y+h,PH)
        if x1<=x0 or y1<=y0:return
        q=a[y0-y:y1-y,x0-x:x1-x];k=q[...,3]>0
        if mask is not None:k=k&mask[y0:y1,x0:x1]
        s.f[y0:y1,x0:x1][k]=q[...,:3][k]
    def text(s,t,x,y,c="FFFFFF"):
        for k in t:
            g=s.dig.get(k)
            if g is not None:
                p=np.pad(g,1);e=np.zeros((10,10),bool)
                for dy in(-1,0,1):
                    for dx in(-1,0,1):e|=np.roll(np.roll(p,dy,0),dx,1)
                a=np.zeros((10,10,4),"u1");a[e]=[0,0,0,255];a[p]=[*H(c),255];s.put(a,x-1,y-1)
            x+=8
    def panel(s,x,w,y=4,h=16):
        s.f[y:y+h,x+1:x+w-1]=H("000055");s.f[y+1:y+h-1,x:x+w]=H("000055");s.f[y,x+2:x+w-2]=H("FFAA55");s.f[y+h-1,x+2:x+w-2]=H("AA5500");s.f[y+2:y+h-2,x]=H("FFAA55");s.f[y+2:y+h-2,x+w-1]=H("AA5500")
        for a,b in((1,1),(1,w-2),(h-2,1),(h-2,w-2)):s.f[y+a,x+b]=H("FFAA55")
    def grass(s,t,cam,front):
        b=s.i["blades"][front];x=b[:,0]-cam;k=(x>-8)&(x<PW+8);b=b[k];x=x[k];q=b[:,2]/b[:,3];xs=x+np.rint(wind(b[:,0],t)*q**1.4*(b[:,3]*.42+.5)).astype(int);ys=b[:,1];k=(xs>=0)&(xs<PW)&(ys>=0)&(ys<PH);s.f[ys[k],xs[k]]=b[k,4:7]
    def flowers(s,t,cam):
        for x,y,h,c,big in s.i["flowers"]:
            if not -10<x-cam<PW+10:continue
            w=float(wind(x,t));dx=0
            for k in range(h):
                dx=int(round(w*(k/h)**1.4*h*.34));X,Y=x-cam+dx,y-1-k
                if 0<=X<PW and 0<=Y<PH:s.f[Y,X]=H("005500" if k%3 else "55AA00")
                if k==h//3 and 0<=X-2 and X+2<PW:s.f[Y,X-1]=s.f[Y-1,X-2]=H("55AA00");s.f[Y,X+1]=s.f[Y-1,X+2]=H("005500")
            a=BLOOM[c][big];s.put(a,x-cam+dx-a.shape[1]//2,y-1-h-a.shape[0]//2)
    def sway(s,a,x0,base,amp,t,reach):
        "plants bend with the wind, more at the top than at the root"
        X=np.arange(PW)+x0;y=np.arange(PH)[:,None];b=np.broadcast_to(base,(a.shape[1],))[np.clip(X,0,a.shape[1]-1)];d=np.rint(wind(X*1.0,t)[None]*np.clip((b[None]-y)/reach,0,1.2)*amp).astype(int);s.put(a[y,np.clip(X[None]-d,0,a.shape[1]-1)],0,0)
    def leaves(s,t,cam,front):
        for j,(tx,ty,tw,fr) in enumerate(s.i["trees"]):
            if fr!=front or not -120<tx-cam<PW+120:continue
            for k in range(11):
                R0=random.Random(j*31+k);per=R0.randint(230,520);u=t+R0.randint(0,per)+300;c,u=divmod(u,per);R=random.Random(c*977+j*31+k)
                x0=tx+R.uniform(-1,1)*tw;y0=ty-R.uniform(2,26);v=R.uniform(.34,.62);am=R.uniform(3,9);ph=R.uniform(0,6);dr=R.uniform(-.22,.03);y=y0+u*v;x=x0+math.sin(u*.055+ph)*am+u*dr;gx=int(min(max(x,0),2303));L=LEAF[R.randint(0,4)]
                if y>=s.top[gx]-2:
                    ul=(s.top[gx]-2-y0)/v
                    if u-ul>70 or s.top[gx]>185:continue
                    x=x0+math.sin(ul*.055+ph)*am+ul*dr;y=s.top[int(min(max(x,0),2303))]-2;q=L[0]
                else:q=L[int(u*.11+ph)%4]
                s.put(q,x-cam,y)
    def frame(s,i):
        r=s.r[i];n=s.r[min(i+1,len(s.r)-1)];A=np.frombuffer(r[0],"u1").astype(int);gc=int(A[0x71]+256*A[0x72]);cam=min(max(gc-32,0),2304-PW);t=i;o=s.o;s.f=o["sky"][:PH,:PW,:3].copy()
        for k,c in enumerate(s.i["far"]):s.put(c,(40+k*97+t*.05-cam*.02)%470-60,[70,58,78,64,74][k])
        for k,c in enumerate(s.i["clouds"]):s.put(c,(10+k*104+t*[.16,.11,.2,.13,.09,.18,.12][k]-cam*.05)%720-130,[26,52,12,40,60,22,48][k])
        for a,b,v,ph in s.g:
            z=(a+t*v-cam*.12)%400-30;s.put(GULL[[0,1,2,1][(t+ph)//7%4] if (t+ph)//60%3 else 1],z,b+math.sin(t*.02+ph)*3)
        X=lambda f:int(cam*f);lay=lambda n,x:s.put(o[n][:,x:x+PW],0,0)
        lay("coast",X(.1));cx=cam*.10;bob=int(math.sin(t*.06)>.3)
        z=(158+t*.2-cx)%560-60;s.put(SHIP,z,92+bob)
        for k in range(5):
            if (t//9+k)%3:s.put(spr("ww" if k%2 else "c"),z-3-k*5,112+k%2)
        z=(286-t*.055-cx)%470-30;s.put(BOAT,z,99+int(math.sin(t*.05+2)>0))
        vx=cam*.22
        for a,(sx,sy) in enumerate(s.i["smoke"]):
            for j in range(6):
                q=(t*.0042+j/6+a*.13)%1;R=1+int(q*4);x=sx-vx+math.sin(q*5+a)*2.5+q*8;y=sy-q*27
                for yy in range(-R,R+1):
                    for xx in range(-R,R+1):
                        px_,py=int(x)+xx,int(y)+yy
                        if xx*xx+yy*yy<=R*R+.5 and 0<=px_<PW and 0<=py<PH and (q<.45 or (px_+py)%2==0) and (q<.75 or py%2==0):s.f[py,px_]=H("FFFFFF" if yy<=0 else "AAAAAA")
        lay("village",X(.22));z=(210+t*.16-vx)%620-60;s.put(OX[t//10%2][:,::-1],z,131+0)
        lay("woods",X(.42));wx=cam*.42
        for j,(x,y,w,gy) in enumerate(s.i["woods"]):
            if -20<x-wx<PW+20:
                R0=random.Random(j+900);per=R0.randint(300,700);c,u=divmod(t+R0.randint(0,per),per);R=random.Random(c*51+j);yy=y+4+u*.3
                if yy<gy:s.put(spr("%s"%R.choice("Ggoy")+"g"),x+R.uniform(-1,1)*w+math.sin(u*.07)*4-wx,yy)
        c,u=divmod(t+120,420);z=PW+30-u*1.9
        if z>-30:s.put(BOAR[t//5%2],z,134-abs(math.sin(t*.3))*2)
        lay("stones",X(.7));s.sway(o["plants"],X(.7),s.i["ttop"],1.7,t,24);lay("thicket",X(.7));lay("back",cam);s.leaves(t,cam,False);lay("level",cam);s.flowers(t,cam);s.grass(t,cam,0)
        for bx,by,ph,c in s.bf:
            z=bx+math.sin(t*.014+ph)*15+math.sin(t*.04+ph)*5-cam
            if -5<z<PW+5:s.put(FLY[c][t//4%2],z,by+math.sin(t*.027+ph*2)*8)
        P=pal(r[2])[16:];me=None
        for fx,fy,a,ix in figs((r[0],n[1],*r[2:]))[::-1]:
            q=np.zeros(a.shape+(4,),"u1");k=a!=255;q[k,:3]=P[a[k]];q[k,3]=255;x=fx+gc-cam;y=fy-12;s.put(q,x,y)
            if ix&8191==0x200:me=(x+a.shape[1]/2,y+a.shape[0]/2)
        mk=None
        if me and me[1]<104:Y,X_=np.mgrid[:PH,:PW];mk=(Y>62)|((X_-me[0])**2+(Y-me[1])**2>26**2)|(((X_+Y)%2==0)&((X_-me[0])**2+(Y-me[1])**2>15**2))
        s.put(o["trees"][:,cam:cam+PW],0,0,mk);s.grass(t,cam,1);s.leaves(t,cam,True);s.sway(o["front"],int(cam*1.35),PH,2.4,t,20)
        for k,(per,of,v,y0,d) in enumerate(((620,560,1.9,40,1),(620,549,1.9,47,1),(620,545,1.9,35,1),(620,200,2.2,58,-1),(620,188,2.2,52,-1))):
            u=(t+of)%per;z=-20+u*v if d>0 else PW+10-u*v
            if -20<z<PW+10:g=(t+k*5)//5%4;b=BIRD[[0,1,2,1][g]];s.put(b if d>0 else b[:,::-1],z,y0+math.sin(u*.045+k)*5)
        s.hud(A,t);return s.f
    def hud(s,A,t):
        s.panel(4,44);s.put(s.face,6,4);s.text("%d"%A[0x9d],30,8);s.panel(52,12+10*A[0x9b])
        for k in range(A[0x9b]):
            h=HEART if k<A[0x9a] else np.concatenate([np.where((HEART[...,:3]>0).any(2)[...,None],85,0).astype("u1"),HEART[...,3:]],2);s.put(h,59+10*k,9)
        x=68+10*A[0x9b];s.panel(x,42);s.put(s.bone,x+3,4);s.text("%02d"%A[0x9f],x+21,8);sc="".join(str(v&15) for v in A[0xc0:0xc7][::-1]);s.panel(154,68);s.text(sc,160,8,"FFFF55")
        for k in range(2):s.panel(228+20*k,17)
        s.panel(270,46);s.put(CLOCK,275,9);s.text("%x%02x"%(A[0xa3]&15,A[0xa2]),286,8)
if __name__=="__main__":
    S=Show(sys.argv[1])
    if sys.argv[2]=="-still":
        for n in map(int,sys.argv[3:]):Image.fromarray(S.frame(n)).resize((1920,1080),0).save(Hd+"px_%s_%d.png"%(sys.argv[1],n))
        sys.exit()
    a,b=int(sys.argv[3]),min(int(sys.argv[4]),len(S.r)-1);p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","320x180","-r","49.7","-i","-","-vf","scale=1920:1080:flags=neighbor","-c:v","libx264","-preset","veryfast","-threads","1","-crf","16","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(S.frame(i).tobytes())
    p.stdin.close();p.wait();print("done",a,b)
