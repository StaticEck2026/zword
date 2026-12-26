"""Puts every picture outside of the rounds into screens.dat, together with the marks by which the game's own picture is recognised."""
from screens3 import *
import pack2,struct,zlib
def fnv(b):
    h=2166136261
    for x in b:h=((h^x)*16777619)&0xffffffff
    return h
def cells(k):
    v=np.frombuffer(CR[k]["v"],"u1");n=v[0x3800:0x3f00].reshape(-1,2);m=n[:,0]|n[:,1].astype(int)<<8;return m&0x7ff,[v[(q&511)*32:(q&511)*32+32].tobytes() for q in m]
CE={k:cells(k) for k in CR}
def state(k):return CR[k]["m"][0x60]
def fits(sig,k):m,h=CE[k];return all(m[c]==v and fnv(h[c])==f for c,v,f in sig)
def sign(k,rect,want,n=7,rows=0):
    "n places on the screen whose tiles tell this picture from all others; want: captures that show it"
    m,h=CE[k];x0,y0,x1,y1=rect;Q=[r*32+c for r in range(y0,y1) for c in range(x0,x1)];Q=[c for c in Q if len(set(h[c]))>3 and all(CE[w][1][c]==h[c] and CE[w][0][c]==m[c] for w in want)]
    cnt={c:sum(CE[z][1][c]==h[c] and CE[z][0][c]==m[c] for z in CE if z not in want) for c in Q};Q.sort(key=lambda c:(cnt[c],(c*7919)%997));sg=[(c,int(m[c]),fnv(h[c])) for c in Q[:n]]
    bad=[z for z in CE if z not in want and fits(sg,z)];print("%-9s cells %d places %s%s"%(k,len(Q),[(c%32,c//32) for c,_,_ in sg]," ALSO "+str(bad) if bad else ""));assert len(sg)==n;return sg
def maskbytes(m):return np.packbits(m.reshape(-1),bitorder="little").tobytes()
SMALL=[];SM={}
def smalls(m):
    "the numbers of the little pictures count within this file"
    m=list(m);k=(m[0],m[1])
    if k not in SM:SM[k]=len(SMALL);SMALL.extend(L.ALL[m[0]:m[0]+m[1]])
    m[0]=SM[k];return m
def sm(s):
    s=list(s)
    if s[4]:
        k=(s[3],s[4])
        if k not in SM:SM[k]=len(SMALL);SMALL.extend(L.ALL[s[3]:s[3]+s[4]])
        s[3]=SM[k]
    return s
def body(o,over=(),mask=None):
    sh=lambda l:pack2.lst(l,lambda e:pack2.sheet(0.,e[0],e[1] if len(e)>1 else 0.,1 if len(e)>1 and e[1] else 0,e[2] if len(e)>2 else None))
    lf=o.get("left",{});b=pack2.ix(o["sky"][:180,:320]).tobytes()+sh(o["layers"])+pack2.lst([smalls(m) for m in o["movers"]],pm)+pack2.lst([sm(s) for s in o["swarms"]],ps)+bytes(0)
    b+=b"".join(struct.pack("<H",int(lf.get(i,0))) for i in range(len(o["swarms"])))
    b+=sh([[a] for a in over])+sh(o.get("front",[]));b+=b"\1"+maskbytes(mask) if mask is not None else b"\0";return b
def lifted(o,n):
    "the whole scene n dots higher; what is missing below is mirrored"
    f=lambda a:np.concatenate([a[n:180],a[179:179-n:-1]]);o=dict(o);o["sky"]=o["sky"];o["layers"]=[[f(a),d,f(m) if m is not None else None] for a,d,m in o["layers"]];o["front"]=[[f(e[0]),e[1],f(e[2]) if e[2] is not None else None] for e in o.get("front",[])]
    M=[]
    for m in o["movers"]:
        m=list(m);m[9]-=n if m[5] else n//2
        if m[4]==3 and m[15]:m[15]=max(0,m[15]-n)
        M.append(m)
    o["movers"]=M;return o
# states in which a picture can appear; kinds of pieces: 1 ink on parchment, 2 own colours with a shadow, 3 the dots of the mask as they are, 4 own colours with a dark edge
SC=[]
def scene_(name,states,sig,o,sprites=(32,-6),pieces=(),over=(),marks=(),mask=None,base=0,edge=0):SC.append((name,states,sig,o,sprites,pieces,over,marks,mask,base,edge))
def build_all():
    E=lambda a,b:[k for k in CR if k[0]=="e" and a<=int(k[1:])<=b];T=lambda a,b:[k for k in CR if k[0]=="t" and a<=int(k[1:])<=b]
    P=scroll(26,294,127,179);P2=scroll(74,262,107,179,8);CD=[(2519,2759),(2879,3119),(3239,3479),(3539,3839),(3899,4139),(4259,4499),(4619,4859),(4919,5219)]
    for i,f in enumerate(CARDS):
        o=f();o["layers"].append([people(i),0.,None]);h=dict(o);h["front"]=list(o.get("front",[]))+[[P,0.,None]]
        r=[(12,8,20,14),(15,9,19,15),(12,8,21,14),(12,8,20,14),(10,7,16,14),(11,9,19,15),(13,8,20,15),(13,8,22,15)][i]
        s=sign("card%d"%i,r,["card%d"%i]) if 0 else None
        m,hh=CE["card%d"%i];Q=[y*32+x for y in range(r[1],r[3]) for x in range(r[0],r[2]) if len(set(hh[y*32+x]))>4];Q.sort(key=lambda c:(c*7919)%997);sg=[(c,int(m[c]),fnv(hh[c])) for c in Q[:8]];bad=[k for k in CE if k!="card%d"%i and fits(sg,k)];assert not bad and len(sg)==8,(i,bad)
        scene_("card%d"%i,(4,5),sg,h,pieces=[(0,8,256,24,32,-4,4,0,0),(0,136,256,56,32,-11,1,0,0)])
        s2=[(c-64,v,z) for c,v,z in sg];hit=[k for k in CE if fits(s2,k)];w=E(*CD[i]);print("card",i,"in the credits:",len(hit),"of",len(w));assert set(hit)<=set(w) and len(hit)>=len(w)-1,(set(w)-set(hit),set(hit)-set(w))
        l=lifted(o,16);l["front"]=l["front"]+[[P2,0.,None]];scene_("credit%d"%i,(12,13),s2,l,pieces=[(48,118,200,64,32,-6,6,0,0)],edge=64)
    v0,v1,v2=T(2400,2900),T(3500,4000),T(4700,5200)
    scene_("story2",(1,),sign("t4900",(6,7,26,19),v2),story(2),(32,-11));scene_("story1",(1,),sign("t3800",(10,12,28,22),v1),story(1),(32,-11));scene_("story0",(1,),sign("t2500",(3,3,20,15),v0),story(0),(32,-11))
    o,q=title();tt=T(5400,6300)+["menu"]
    M_,H_=CE["t5730"];cel=lambda k,Q:[(c,int(CE[k][0][c]),fnv(CE[k][1][c])) for c in Q]
    bc=[y*32+x for y,x in((8,14),(8,15),(9,14),(10,15))];ph=[next(k for k in tt if int(CE[k][0][16*32])==f) for f in(1,30,58)]
    # when a part is to be seen: by its tiles, or by a colour that is no longer the colour of the ground
    scene_("title",(1,),sign("t5730",(9,1,24,6),tt+T(5300,5399)),o,pieces=[(0,60,256,68,32,-6,5,0,4)],over=[q["plugl"],q["plugr"],q["bust"],q["logo"]]+q["soldiers"],marks=[([],1,15),([],1,15),(cel("t5520",bc),0,6),([],0,10)]+[(cel(k,[16*32,16*32+1,20*32+2]),0,255) for k in ph],edge=4)
    m=map_();maps=[k for k in CR if k[:3]=="map"];ships(m);scene_("map",(8,9),sign("map0_0",(3,9,26,22),maps),m,edge=128)
    A1,A2=arena(1),arena(2);clear_box(A1);lv=heads()
    scene_("arena1",(12,13),sign("e0299",(3,8,28,22),E(59,419)),A1,(32,-4),[(150,18,62,36,32,-4,3,1<<13,0)],mask=lv,base=2)
    scene_("theatre",(12,13),sign("e0659",(4,6,28,20),E(539,779)),theatre(),base=6);scene_("arena2",(12,13),sign("e1079",(3,8,28,22),E(899,1379)),A2,(32,-2),base=4)
    B=theatre(True);B["left"]={0:B["smoke_x"]};scene_("ruin",(12,13),sign("e1559",(20,12,31,23),E(1439,1739)),B,base=2)
    F=banquet();F["left"]=F["swarm_x"];bq=E(1799,2459)+E(5339,8579)
    scene_("feast",(12,13),sign("e1859",(17,9,30,13),bq),F,(32,-4),[(0,0,256,120,32,-4,3,1<<2,0),(0,137,256,55,32,-8,2,1,0)],mask=feastmask(),edge=128)
    scene_("pages",(1,),[],pages(),(32,3),[(0,0,256,192,32,3,1,1,0)]);scene_("score",(16,17),[],score(),(32,-2),[(0,0,256,192,32,-2,2,1,0)]);scene_("over",(10,11),[],over(),(32,-6),[(0,0,256,192,32,-6,2,1,0)])
def heads():
    "the people in the box, without the wall and the dark behind them"
    from scipy.ndimage import label
    o=np.zeros((192,256),bool)
    for k in CR:
        if k[0]=="e" and int(k[1:])<440 and max(CR[k]["c"]):
            t=tiles(CR[k])[0][18:54,150:212];bg=(t==13)|(t==0);l,n=label(np.pad(bg,1,constant_values=True));f=(l!=l[0,0])[1:-1,1:-1];l,n=label(f,np.ones((3,3)))
            f=np.isin(l,[i for i in range(1,n+1) if (l==i).sum()>60]);o[18:54,150:212]|=f
    m=binary_dilation(o);print("people in the box",int(m.sum()),[int(q.min()) for q in np.nonzero(m)],[int(q.max()) for q in np.nonzero(m)]);return m
def ships(o):
    "little ships on the sea of the map"
    S1=spr("""
...k....
..kwk...
.kwwwk..
.kwrwk..
..kkk..k
kkbbbkkk
.kbbbbk.
..kkkk..
""",w="FFFFFF",r="FF0000",b="AA5500");S2=spr("""
...k...
..kwwk.
..kywk.
.kywwk.
...k...
.kbbbk.
..kkk..
""",w="FFFFFF",y="FFFF55",b="AA5500")
    for n,s in(("mapship",S1),("mapboat",S2)):
        if n not in L.SP:L.SP[n]=[s];L.ORDER.append(n) if n not in L.ORDER else 0
    L.number()
    o["movers"]+=[mover("mapship",1,0,0.,20,36,.045,34,1.,.05,0,turned=2),mover("mapboat",1,0,0.,84,83,.05,26,1.,.05,1,turned=3),mover("mapship",1,0,0.,126,118,.05,50,1.,.05,2,turned=2),mover("mapboat",1,0,0.,204,122,.05,34,1.,.05,4,turned=2),mover("mapboat",1,0,0.,40,92,.04,26,1.,.05,3,turned=2),mover("mapship",1,0,0.,204,72,.03,28,1.,.05,3,turned=2)]+flock("speck",5,0,0.,(100,140),.35,3)+flock("speck",4,0,0.,(24,60),-.3,5)
def clear_box(o):
    "nobody is painted into the box: the game shows who sits there"
    a=o["layers"][-1][0]
    for y in range(12,50):a[y,190:236]=a[4+y%6,190:236]
OLIVE=None
if __name__=="__main__":
    t=tiles(CR["t5730"])[0];OLIVE=int(np.bincount(t[100:126].ravel()).argmax());print("ground colour of the title",OLIVE,np.bincount(t[0:128].ravel()))
    build_all();parts=[];hd=struct.pack("<H",len(SC))
    for i,(n,st,sig,o,sp,pc,ov,mk_,ms,base,edge) in enumerate(SC):
        parts.append(body(o,ov,ms));C_=lambda s:struct.pack("<B",len(s))+b"".join(struct.pack("<HHI",*q) for q in s)
        hd+=struct.pack("<IbbBBB",sum(1<<s for s in st),*sp,base,edge,2 if n=="map" else 3)+C_(sig)+struct.pack("<B",len(pc))+b"".join(struct.pack("<BBHBbbBHB",x,y,w,h,dx,dy,md,drop,cond) for x,y,w,h,dx,dy,md,drop,cond in pc)+struct.pack("<B",len(mk_))+b"".join(C_(s)+bytes([ng,ci]) for s,ng,ci in mk_)
    hd+=struct.pack("<H",len(SMALL))+b"".join(struct.pack("<BB",q.shape[1],q.shape[0])+pack2.ix(q).tobytes() for q in SMALL)
    Z=[zlib.compress(p,9) for p in [hd]+parts];h=b"AHS1"+struct.pack("<I",len(Z));p=8+8*len(Z)
    for z in Z:h+=struct.pack("<II",p,len(z));p+=len(z)
    open("../hdgame/rs/game/data/screens.dat","wb").write(h+b"".join(Z));print("screens.dat",p,[(q[0],len(z)) for q,z in zip(SC,Z[1:])]);pickle.dump([q[0] for q in SC],open("scnames.pkl","wb"))
