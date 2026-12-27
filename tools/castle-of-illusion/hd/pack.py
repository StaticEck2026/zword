"""Builds the rooms and puts everything into worlds.dat: pack.py [LEVEL[.ROOM] ...] (without: only pack)"""
import sys,importlib,glob
from base import *
OUT=HERE+"/rust/game/data/worlds.dat"
os.makedirs(HERE+"/parts",exist_ok=True)
import pack2_ as Q
from pack2_ import dots,sheet,lst,backpart,KIND
BACKN=["wood","den","nursery","playroom","candy","library","tea","tower","castle","night2","water","parlour","pillars","sweethall","books","night","mizday","title"]
def stylepart(st):
    looks=np.zeros(128,"u1");at=bytearray()
    for b in range(128):
        if b in st.live:looks[b]=2+L.IDX["#"+st.live[b]]//4
        elif b in st.sky or b in st.wall or b in st.water or b in st.void:looks[b]=0
        else:looks[b]=1
        o=enh(st.pix[b],st.pal,st.key,G(b)) if looks[b]==1 else np.zeros((16,16,4),"u1");at+=ix(o).tobytes()
    return looks.tobytes()+bytes(at)
def roompart(W,A,c,backs):
    # solid ground belongs to the view next to it: what falls or flies outside does not cross it
    from scipy.ndimage import distance_transform_edt as D_
    if len(backs)>1:
        k=(c.level[...,3]>0)&c.S;i=D_(k,return_distances=False,return_indices=True);c.zone=c.zone[i[0],i[1]]
    o=struct.pack("<BBHHB",getattr(c.st,"number",0),0,c.w,c.pad,len(backs))+bytes(BACKN.index(b) for b in backs)
    o+=ix(c.level).tobytes()+ix(c.back).tobytes()+c.zone.astype("u1").tobytes()
    o+=b"\1"+sheet(1.,c.hang,amt=c.amt) if hasattr(c,"hang") and c.hang[...,3].any() else b"\0"
    o+=b"\0"
    W_={"torch":1,"beam":2,"drip":3,"surface":4,"smoke":5,"eyes":6,"fall":7,"flag":8,"flower":9,"water":10,"jet":11,"quick":12,"near":13};I=[i for i in c.items if i[0] in W_]
    if c.water and W in(3,5):I.append(("water",-999,0,0,0,0))
    o+=lst(I,lambda i:struct.pack("<Bhhhhh",W_[i[0]],*i[1:6]))+lst(c.movers,pm)+lst(getattr(c,"swarms",[]),ps)
    o+=struct.pack("<H",1)+struct.pack("<HH",0,c.w)
    o+=struct.pack("<H",len(c.fr))+b"".join(struct.pack("<HBB",x,y,KIND[k]) for x,y,k in c.fr)
    
    if (W,A) in halls().ROOMS:R=halls().ROOMS[W,A];m=np.pad(R[0],((0,2),(0,0))).T.astype('u1').tobytes();e=[] if R[4] is None else halls().bestof(R[4]).ravel()
    elif A==ARENA:m=np.pad(world(W).ARENA,((0,2),(0,0))).T.astype("u1").tobytes();e=arena(W)
    else:m=(full(W,A)&127).tobytes();e=[]
    return o+struct.pack("<H",len(m))+m+struct.pack("<H",len(e))+b"".join(struct.pack("<H",int(q)) for q in e)
ARENA=40
def arena(W):
    "what the console shows in the arena of this world when it is empty"
    v=np.frombuffer(open(HERE+"/arena/v%d.bin"%W,"rb").read(),"u1");e=v[0x3800:0x3800+20*64].astype(int);e=(e[::2]|e[1::2]<<8).reshape(20,32).copy()
    n=16 if W==0 else 18
    if W==1:e[1:n,2:28]=e[1,2:28]
    else:e[:n,2:30]=e[0,2]
    return e.ravel()
def halls():return importlib.import_module("halls")
def world(W):return importlib.import_module("c%d"%W)
def one(a):
    W,A=a;w=world(W)
    if (W,A) in halls().ROOMS:
        M,st,b,f,_=halls().ROOMS[W,A];blk._m[W,A]=np.pad(M,((0,2),(0,0))).T.astype('u1').ravel();c=build(st,A,post=f,map=M);c.void=st.void;c.water=st.water;d=zlib.compress(roompart(W,A,c,b),9);open(HERE+"/parts/r%d_%d"%a,"wb").write(d);return W,A,len(d)
    if A==ARENA:blk._m[W,A]=np.pad(w.ARENA,((0,2),(0,0))).T.astype('u1').ravel()
    st=w.astyle() if A==ARENA else w.style(A);c=build(st,A,post=getattr(w,'adress',w.dress) if A==ARENA else w.dress,**({"map":w.ARENA} if A==ARENA else getattr(w,"OPT",{}).get(A,{})));c.void=st.void;b=w.abacks if A==ARENA else w.backs(A);c.water=st.water;d=zlib.compress(roompart(W,A,c,b),9);open(HERE+"/parts/r%d_%d"%(W,A),"wb").write(d);return W,A,len(d)
def backs(W):
    w=world(W)
    for n,f in getattr(w,"B",{}).items():open(HERE+"/parts/b%d"%BACKN.index(n),"wb").write(zlib.compress(backpart(f()),9))
    for st in getattr(w,"STYLES",[getattr(w,"st",None)]):open(HERE+"/parts/s%d_%d"%(W,getattr(st,"number",0)),"wb").write(zlib.compress(stylepart(st),9))
if __name__=="__main__":
    from multiprocessing import Pool
    J=[];wb=set();[world(int(os.path.basename(f)[1:-3])) for f in sorted(glob.glob(HERE+"/c[0-9].py"))];halls();L.number()
    for a in sys.argv[1:]:
        W,_,A=a.partition(".");W=int(W)
        if A:J.append((W,int(A)))
        else:wb.add(W);J+=[(W,A) for A in list(range(blk.NR[W]))+[ARENA]*hasattr(world(W),"ARENA")+[z[1] for z in halls().ROOMS if z[0]==W]]
    with Pool(4) as p:
        r=p.map_async(backs,sorted(wb),1);R_=p.map(one,J,1);r.get()
    if R_:print("rooms",len(R_),"bytes",sum(q[2] for q in R_),"largest",max(R_,key=lambda q:q[2]))
    b=struct.pack("<H",len(L.ALL))+b"".join(struct.pack("<BB",q.shape[1],q.shape[0])+ix(q).tobytes() for q in L.ALL);P=[(0,0,0,zlib.compress(b,9))]
    for f in sorted(glob.glob(HERE+"/parts/*")):
        n=os.path.basename(f);k=n[0];a=list(map(int,n[1:].split("_")));P.append(({"b":2,"s":1,"r":3}[k],*((0,a[0]) if k=="b" else a),open(f,"rb").read()))
    h=b"AHW1"+struct.pack("<I",len(P));p=8+12*len(P)
    for k,w,i,d in P:h+=struct.pack("<BBBBII",k,w,i,0,p,len(d));p+=len(d)
    open(OUT,"wb").write(h+b"".join(q[3] for q in P));print("worlds.dat",p,"parts",len(P))
