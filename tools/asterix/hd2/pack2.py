"""Builds the rooms of the worlds and puts everything into worlds.dat: pack2.py [WORLD[.ROOM] ...] (without: only pack)"""
import sys,importlib,glob;from living import *;import living as L
WS=[w for w in range(1,9) if os.path.exists("w%d.py"%w)];os.makedirs("parts",exist_ok=True)
rn={(a[0],a[1]):a[2] for a in blk.rooms}
def dots(a,amt=None):
    v=ix(a)
    if amt is not None:
        k=(v!=255);q=v.copy();s=k&(amt>0);q[s&(v==63)&(amt==3)]=0x3e;v=np.where(s,q|(amt.astype("u1")<<6),q).astype("u1")
    return v
def sheet(f,a,drift=0.,around=0,amt=None,trim=True):
    v=dots(a[:180],amt);y0,y1=0,v.shape[0]
    if trim:
        k=np.flatnonzero((v!=255).any(1));y0,y1=(int(k[0]),int(k[-1])+1) if len(k) else (0,1)
    return struct.pack("<ffBBBH",f,drift,around,y0,y1-y0,v.shape[1])+v[y0:y1].tobytes()
def lst(q,f):return struct.pack("<H",len(q))+b"".join(f(z) for z in q)
def backpart(b):
    sheets=[]
    for f,a,*d in b["layers"]:sheets.append(sheet(f,a,d[0] if d else 0.,1 if d else 0,b.get("amt",{}).get(len(sheets))))
    return ix(b["sky"][:180,:320]).tobytes()+struct.pack("<H",len(sheets))+b"".join(sheets)+lst(b.get("movers",[]),pm)+lst(b.get("swarms",[]),ps)
def stylepart(st):
    looks=np.zeros(128,"u1");at=bytearray()
    for b in range(128):
        if b in st.live:looks[b]=2+L.IDX["#"+st.live[b]]//4
        elif b in st.sky or b in st.wall or b in st.water or b in st.void:looks[b]=0
        else:looks[b]=1
        o=enh(st.pix[b],st.pal,st.key,G(b)) if looks[b]==1 else np.zeros((16,16,4),"u1");at+=ix(o).tobytes()
    if getattr(st,"dark",False):looks[0]=9
    if st.W>6:looks[0]=8                                    # nothing changes there; the game writes a few odd numbers into its map
    return st.cols+blocks(st.W,st.r).astype("<u2").tobytes()+looks.tobytes()+bytes(at)
KIND={k:i+1 for i,k in enumerate(("grass","weed","moss","tuft","snow","sand","straw","swamp","night","rubble","flesh","garden"))}
def roompart(W,A,c,backs):
    import vis
    o=struct.pack("<BBHHB",rn[W,A],int((W,A) in vis.LINKS),c.w,c.pad,len(backs))+bytes(L_BACK.index(b) for b in backs)
    o+=ix(c.level).tobytes()+ix(c.back).tobytes()+c.zone.astype("u1").tobytes()
    o+=b"\1"+sheet(1.,c.hang,amt=c.amt) if hasattr(c,"hang") and c.hang[...,3].any() else b"\0"
    o+=b"\1"+sheet(*c.front) if getattr(c,"front",None) else b"\0"
    W_={"torch":1,"beam":2,"drip":3,"surface":4,"smoke":5,"eyes":6,"fall":7,"flag":8,"flower":9,"water":10,"jet":11,"quick":12};I=[i for i in c.items if i[0] in W_];D=[i for i in c.items if i[0]=="door"]
    # surfaces of water that nobody drew by hand
    z=c.zone;w=c.w;k=np.zeros((180,w),bool);k[1:]=(z[1:]==2)&(z[:-1]!=2)&~c.S[1:]&~c.S[:-1] if "deep" in c.water else False
    for y in np.flatnonzero(k.any(1)):
        x=np.flatnonzero(k[y])
        for r in np.split(x,np.flatnonzero(np.diff(x)>1)+1):
            if len(r)>5:I.append(("surface",int(r[0]),int(y),len(r),0,0))
    if c.water:I.append(("water",-999,0,0,0,0))
    f=lambda i:struct.pack("<Bhhhhh",W_[i[0]],*i[1:6])
    o+=lst(I,f)+lst(c.movers,pm)+lst(getattr(c,"swarms",[]),ps)
    o+=struct.pack("<H",len(D))
    for _,x,y,ww,hh,leaf in D:o+=struct.pack("<hhBB",x,y,ww,hh)+ix(leaf).tobytes()
    v=np.isin(c.m,list(c.void)).all(0);v=binary_erosion(v,np.ones(3)) | v if v.sum()>1 else v&False;L_,n_=label(~v);sp=[(o_[0].start*16,o_[0].stop*16) for o_ in find_objects(L_)];o+=struct.pack("<H",len(sp))+b"".join(struct.pack("<HH",*q) for q in sp)
    o+=struct.pack("<H",len(c.fr))+b"".join(struct.pack("<HBB",x,y,KIND[k]) for x,y,k in c.fr)
    m=mapof(W,A);return o+struct.pack("<H",len(m))+bytes(m)
def world(W):return importlib.import_module("w%d"%W)
L_BACK=["coast","deep","hall","town","above","snow","icehall","dungeon","swamp","camp","shafts","nightcastle","nightclouds","goldhall","temple","sewer","rome","ruins","reef","icesea","icedeep","thicket","greek","dusk","atsea","aloft","belly","openship","hold","tombs","desert","pyramid","duskclouds","arena","palace","whale","oasis"]
def one(a):
    W,A=a;w=world(W);st=getattr(w,"ROOMSTYLE",{}).get(A) or w.STYLES[rn[W,A]];c=build(st,A,post=w.DRESS.get(rn[W,A]),**getattr(w,"OPT",{}).get(A,{}));c.void=st.void;c.water=[b for b in w.BACKS[A] if b in("deep","reef","icedeep")];d=zlib.compress(roompart(W,A,c,w.BACKS[A]),9);open("parts/r%d_%d"%(W,A),"wb").write(d);return W,A,len(d)
def backs(W):
    w=world(W)
    for n,f in w.B.items():
        b=f();
        if n in getattr(w,"LIFE",{}):w.LIFE[n](b)
        open("parts/b%d"%L_BACK.index(n),"wb").write(zlib.compress(backpart(b),9))
    for r,st in w.STYLES.items():open("parts/s%d_%d"%(W,r),"wb").write(zlib.compress(stylepart(st),9))
if __name__=="__main__":
    from multiprocessing import Pool
    L.number();J=[];wb=set()
    for a in sys.argv[1:]:
        W,_,A=a.partition(".");W=int(W)
        if A:J.append((W,int(A)))
        else:wb.add(W);J+=[(W,A) for A in sorted(world(W).BACKS)]
    with Pool(4) as p:
        r=p.map_async(backs,sorted(wb),1);R_=p.map(one,J,1);r.get()
    if R_:print("rooms",len(R_),"bytes",sum(q[2] for q in R_),"largest",max(R_,key=lambda q:q[2]))
    b=struct.pack("<H",len(L.ALL))+b"".join(struct.pack("<BB",q.shape[1],q.shape[0])+ix(q).tobytes() for q in L.ALL);P=[(0,0,0,zlib.compress(b,9))]
    for f in sorted(glob.glob("parts/*")):
        n=os.path.basename(f);k=n[0];a=list(map(int,n[1:].split("_")));P.append(({"b":2,"s":1,"r":3}[k],*( (0,a[0]) if k=="b" else a),open(f,"rb").read()))
    h=b"AHW1"+struct.pack("<I",len(P));p=8+12*len(P)
    for k,w,i,d in P:h+=struct.pack("<BBBBII",k,w,i,0,p,len(d));p+=len(d)
    open("../hdgame/rs/game/data/worlds.dat","wb").write(h+b"".join(q[3] for q in P));print("worlds.dat",p,"parts",len(P))
