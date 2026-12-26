"""Puts the scenery of the first level into one file for the game: hd.dat"""
import sys;sys.path[:0]=["../hd","."]
import pickle,struct,zlib,random,pxplay as P,pxgen as g
from pxplay import *
import lev
def ix(a):
    v=(a[...,0]//85)|(a[...,1]//85)<<2|(a[...,2]//85)<<4;v=v.astype("u1");v[a[...,3]==0]=255;return v
TORCH=[spr(t) for t in("""
...y...
..yy...
..ywy..
.ywwy..
.oywwo.
.royor.
..rrr..""","""
....y..
...yy..
..ywy..
..ywwy.
.owwyo.
.royor.
..rrr..""","""
...y...
...yy..
.y.wy..
.ywwyo.
.oywwo.
.royor.
..rrr..""","""
..y....
..yy.y.
..ywyy.
.yywwy.
.owwyo.
.royor.
..rrr..""")]
STAND=spr("""
.kbok.
.kbok.
..kk..
..bk..
.kbk..
.dk...
.k....""")
BAT=[spr(t) for t in("""
k.........k
kuk.k.k.kuk
kuukuuukuuk
.kuuryruuk.
..k.uuu.k..
.....k.....""","""
...........
....k.k....
.kkkuuukkk.
kuuuryruuuk
kuk.uuu.kuk
k....k....k""","""
...........
....k.k....
...kuuuk...
.kuuryruuk.
kuukuuukuuk
kuk..k..kuk""")]
import natural as N;from natural import BAY
def stone(v):
    "a hewn block that has stood in the wood for a long time: worn corners, chips, moss; four of them so that a wall does not look stamped"
    r=np.random.default_rng(40+v);Y,X=np.mgrid[:16,:16];a=np.zeros((16,16,4),"u1");n=N.noise((16,16),r,1.1);n2=N.noise((16,16),r,.6)
    q=(np.maximum(abs(X-7.5)-5.2,0)**2.2+np.maximum(abs(Y-7.5)-5.2,0)**2.2)**(1/2.2);m=q+n*.22<2.75;e=lambda dy,dx:m&~np.roll(np.roll(np.pad(m,1),dy,0),dx,1)[1:-1,1:-1]
    l=.55-(X+Y-15)*.012+n2*.07+(BAY[Y%4,X%4]-.5)*.12;l=l+.42*((Y+n*.5<3.4)|(X+n*.5<3.4))*(X+Y<24)-.40*((Y+n*.5>12.4)|(X+n*.5>12.4));c=(abs(X-7.5+n*.3)<2.9)&(abs(Y-7.5+n*.3)<2.9)
    l=np.where(c,.55-.5*((X<6)|(Y<6))+.4*((X>9)|(Y>9)),l);o=g.colour(l,m,["000000","555555","AAAAAA","FFFFFF"],(-.2,.36,.80));w=e(-1,0)|e(0,-1);o[w]=[*H("000000"),255];w=(e(1,0)|e(0,1))&~w;o[w]=[*H("555555"),255]
    x,y=int(r.integers(4,12)),3
    for k in range(int(r.integers(4,7))):                 # a crack
        if m[min(15,y),x] and v!=1:o[min(15,y),x]=[*H("555555"),255]
        y+=1;x=int(np.clip(x+r.integers(-1,2),2,13))
    for x in range(1,15):                                 # moss
        if n[2,x]>.35 or v==2 and x>8:
            y=int(np.flatnonzero(m[:,x])[0])
            for k in range(1+int(r.random()<.5)):o[y+k,x]=[*H("55AA00" if k==0 else "005500"),255]
    return o
def cobble():
    "a well of round field stones, 32 x 32 to be repeated downwards; the sides follow the stones"
    R=random.Random(3);a=np.zeros((48,32,4),"u1");C_=[("AAAA55","FFFFAA","555500"),("AA5500","FFAA55","550000"),("AAAA00","FFFF55","555500"),("AAAAAA","FFFFFF","555555"),("AAAA55","FFFF55","555500")];Y,X=np.mgrid[:48,:32]
    a[:,3:29]=[*H("550000"),255]
    for r in range(4):
        w_=[R.uniform(6.2,9.5) for _ in range(4)];s=sum(w_);x=.3+R.uniform(0,1.2);w_=[q*(31.2-R.uniform(0,1.2)-x)/s for q in w_]
        for w in w_:
            m,l,d=R.choice(C_);cx,cy=x+w/2-.5,r*8+3.6+R.uniform(-.4,.4);x+=w
            for yy in(cy,cy+32):
                u,v=(X-cx)/(w/2-.15),(Y-yy)/3.9;k=abs(u)**2.6+abs(v)**2.6;q=-u*.5-v*.8+(BAY[Y%4,X%4]-.5)*.35
                for lim,c in((-9,d),(-.42,m),(.55,l)):a[(k<1)&(q>lim)]=[*H(c),255]
    t=a[:32].copy();t[:2][a[32:34,...,3]>0]=a[32:34][a[32:34,...,3]>0];return [t[:16,:16],t[:16,16:],t[16:,:16],t[16:,16:]]
NEARBAT=[spr(t) for t in("""
kk.............kk
kukk..k...k..kkuk
.kuukkuk.kukkuuk.
.kuuuukuuukuuuuk.
..kuuukryrkuuuk..
..kuukkuuukkuuk..
...kk.kuuuk.kk...
.......kuk.......
........k........""","""
......k...k......
.....kuk.kuk.....
..kkkkuuuuukkkk..
.kuuuukryrkuuuuk.
kuuuuukuuukuuuuuk
kukkuukuuukuukkuk
kk..kk.kuk.kk..kk
........k........""","""
......k...k......
.....kuk.kuk.....
.....kuuuuuk.....
...kkkkryrkkkk...
..kuuukuuukuuuk..
.kuuukkuuukkuuuk.
.kuuk..kuk..kuuk.
kuuk....k....kuuk
kuk...........kuk
kk.............kk""")]
def floating(seed,dark):
    "a sod of earth (or a slab of rock) that hangs in the air and carries people: 40 x 26, the ground at line 2, 4 dots wider than in the game on both sides"
    r=np.random.default_rng(seed);h,w=26,40;Y,X=np.mgrid[:h,:w];n=N.noise((h,w),r,1.6);n1=np.repeat(N.noise((1,w),r,(0,2.2)),h,0);low=16+4.2*np.cos((X-19.5)/19.5*1.45)+n1*1.7;S=(Y>=2)&(Y<low)&(abs(X-19.5)+n*.9<19.2-np.maximum(Y-8,0)*.42)
    l=.62-(Y-2)/24.-(X-19.5)/60.+n*.10+(BAY[Y%4,X%4]-.5)*.22;ramp=["000000","550000","555500","AA5500","FFAA55"] if dark else ["550000","550000","AA5500","AA5500","FFAA55"];o=g.colour(l,S,ramp,(.04,.24,.42,.74) if dark else (.04,.17,.42,.72))
    if not dark:
        for _ in range(16):
            y,x=int(r.integers(9,20)),int(r.integers(5,35));c=["555500","FF5500","AAAAAA","FFAA55","550000"][int(r.integers(5))]
            for k in range(int(r.integers(1,3))):
                if S[min(h-1,y+k),x]:o[min(h-1,y+k),x,:3]=H(c)
    for x in range(w):                                    # turf that hangs over the ends
        ys=np.flatnonzero(S[:,x])
        if not len(ys):continue
        t=int(ys[0]);e=min(x,w-1-x);j=int(np.clip(2+1.5*np.sin(x*.6+seed)+r.uniform(-.5,1.6),0,5))+(2 if e<5 else 0);t=max(t,2)+(2 if e<2 else 1 if e<4 else 0)
        for k in range(5+j):
            if t+k<h and (S[t+k,x] or e<6 and k<4+j):o[t+k,x]=[*H("AAFF00" if k<2-(r.random()<.25) else "55AA00" if k<4+(r.random()<.5) else "005500"),255]
        o[:t,x]=0
    for _ in range(5):                                    # roots
        x=int(r.integers(8,32));y=int(np.flatnonzero(o[:,x,3])[-1])
        for k in range(int(r.integers(2,6))):
            if y+k<h:o[y+k,x]=[*H("AA5500" if k<2 else "550000"),255]
            x=int(np.clip(x+r.integers(-1,2),1,w-2))
    return o
sk,cl,fc=pickle.load(open("../hd/sky.pkl","rb"));e=np.concatenate([np.where((HEART[...,:3]>0).any(2)[...,None],85,0).repeat(3,2).astype("u1"),HEART[...,3:]],2)
B=[SHIP,BOAT[:,::-1],*[o[:,::-1] for o in OX],*BOAR,*GULL,*[f for c in FLY for f in c],*[l for c in LEAF for l in c],*BIRD,*[b for c in BLOOM for b in c],HEART,CLOCK,*cl,*fc,*TORCH,STAND,*BAT,stone(0),*cobble(),e,*[stone(k) for k in(1,2,3)],*NEARBAT,pickle.load(open('../hd/room1.pkl','rb'))[1]['leaf'],floating(1,0),floating(2,1)]
assert len(B)==85,len(B)
common=bytearray(struct.pack("<H",len(B)))
for b in B:common+=struct.pack("<BB",b.shape[1],b.shape[0])+ix(b).tobytes()
common+=ix(sk[:180,:320]).tobytes();common+=lev.blocks(0,0).astype("<u2").tobytes()
def room(A):
    o,i=pickle.load(open("../hd/room%d.pkl"%A,"rb"));L=["coast","village","woods","stones","plants","thicket","back","level","trees","front"] if A in(1,3) else ["far","mid","wall","roots","level","front"]
    W=o["level"].shape[1];b=bytearray(struct.pack("<BHHB",0 if A in(1,3) else 1,W,i["pad"],len(L)))
    for n in L:a=o[n][:180];b+=struct.pack("<H",a.shape[1])+ix(a).tobytes()
    b+=np.minimum(i["surf"],255).astype("u1").tobytes();t=np.asarray(i.get("ttop",np.zeros(0)));t=np.concatenate([t,np.repeat(t[-1:],max(0,o.get("plants",o["level"]).shape[1]-len(t)))]) if len(t) else t;b+=struct.pack("<H",len(t))+np.clip(t,0,255).astype("u1").tobytes()
    for q in i["blades"]:
        b+=struct.pack("<I",len(q))
        for x,y,k,h,*c in q:b+=struct.pack("<HBBBB",x,y,k,h,(c[0]//85)|(c[1]//85)<<2|(c[2]//85)<<4)
    def lst(n,f,k=lambda q:q):
        nonlocal b;v=i.get(n,[]);b+=struct.pack("<H",len(v))
        for q in v:b+=struct.pack("<"+f,*[int(z) for z in k(q)])
    lst("flowers","hhBBBB");lst("trees","hhhh");lst("woods","hhhh");lst("smoke","hh");lst("torches","hh");lst("drips","hhh");q=lev.mapof(0,A);b+=struct.pack("<H",len(q))+bytes(q);return bytes(b)
R=[common]+[room(A) for A in range(6)];Z=[zlib.compress(bytes(r),9) for r in R];h=b"AHD1";p=4+8*len(R)
for r,z in zip(R,Z):h+=struct.pack("<II",p,len(z));p+=len(z)
open("../hd/hd.dat","wb").write(h+b"".join(Z));print([(len(r),len(z)) for r,z in zip(R,Z)],p)
