"""Everything drawn -> rs/look/data/art.dat"""
import zlib,struct,sys;sys.path.insert(0,"..");sys.path.insert(0,".")
import os;os.chdir(os.path.dirname(os.path.abspath(__file__)))
from tex import *;from scipy import ndimage as ndi;import looks,tex8,small,tiny
CH={}
def u16(*v):return struct.pack("<%dH"%len(v),*[int(x)&65535 for x in v])
def ramp(q):return bytes([len(q)])+np.asarray(q,"u1").tobytes()
def ramps(L):return bytes([len(L)])+b"".join(ramp(q) for q in L)
def base():
    os.chdir("..");import quart as Q,dg;os.chdir("art")
    L=Q.L;at={q:i for i,q in enumerate(L)}
    rock={42,43,45,47,51,53,72,19,20};snow={78,79,80,81};soil={73,74,75,55,56,62,66,59,60,63,64,65};sand={48,49,50,52};hewn=set()
    low_r={3,4,25,26,27,28};up_l={44,46};low_l={68,69};up_r={70,71}
    look=np.zeros(len(L),"u1");shape=np.zeros(len(L),"u1");masks=[np.ones((16,16),bool),np.zeros((16,16),bool)]
    C=dg.cave(0)
    for i,q in enumerate(L):
        m=1 if i in rock|low_r|up_l|low_l|up_r|{41} else 2 if i in soil else 3 if i in sand else 5 if i in hewn else 6 if i in snow else 0
        look[i]=m;shape[i]=0 if m else 1
        g=C["tiles"][np.array(q).reshape(2,2)].transpose(0,2,1,3).reshape(16,16)>0;k=None
        if i in low_r|low_l:k=np.maximum.accumulate(g,0);
        if i in up_l|up_r:k=np.maximum.accumulate(g[::-1],0)[::-1]
        if i==41:k=np.arange(16)[:,None]<8;k=np.broadcast_to(k,(16,16))
        if k is not None:shape[i]=len(masks);masks.append(k.copy())
    b=np.zeros((256,4,3),"u1");A=np.frombuffer(dg.pr(0,0xbf72,dg.NB*4),"u1").reshape(-1,4)
    for n in range(256):
        for j in range(4):
            if n<dg.NB:
                q=tuple(int(v) for v in dg.BL[n][j//2*2:j//2*2+2,j%2*2:j%2*2+2].ravel());i=at[q];b[n,j]=(look[i]|shape[i]<<3,i,A[n,j])
            else:b[n,j]=(8,0,3)
    r=np.random.default_rng(77);ns=[np.clip(tnoise(256,s,r,o)*110,-127,127).astype("i1") for s,o in((14,3),(14,3),(5,2),(64,2))]
    return b.tobytes()+bytes([len(masks)])+b"".join(np.packbits(m).tobytes() for m in masks)+b"".join(n.tobytes() for n in ns)
TEX=["round","blunt","soil","sand","ice","crystal","hewn","snow"]
def tex(n):t=tex8.ALL[n]();return b"".join(t[k].tobytes() for k in("v","k","dx","dy"))
def look(k):
    L=tex8.LOOK[k];return bytes([TEX.index(L["rock"]),L["cover"]])+b"".join(ramps(L[n]) for n in("rock_r","soil_r","sand_r","back_r","moss_r","trim_r"))
def sheet(a,pal,ox=0,oy=0):
    "colour numbers (0 = hole) and colours 1.."
    return u16(a.shape[1],a.shape[0],ox,oy)+ramp(pal)+a.astype("u1").tobytes()
def sheets(L):return u16(len(L))+b"".join(L)
def rgba(im,ox=0,oy=0):
    "h x w x 4 picture -> sheet"
    q=im[...,3]>127;c,i=np.unique(im[q][:,:3],axis=0,return_inverse=True)
    if len(c)>255:
        from PIL import Image as I
        z=I.fromarray(im[...,:3]).quantize(255,dither=0);c=np.array(z.getpalette()[:765],"u1").reshape(-1,3);a=np.where(q,np.array(z).astype(int)+1,0);return sheet(a,c,ox,oy)
    a=np.zeros(im.shape[:2],"u1");a[q]=i.ravel()+1;return sheet(a,c,ox,oy)
def far(k):
    import far as F
    G,N_=[hexs(s) for s in F.FAR[k]];a,b=F.halls(11+k*3,(None,N_,G),**F.HOW.get(k,{}));return sheets([sheet(a+1,G),sheet(b,N_)])
def hero():
    import eight as E8,hero as Z;os.chdir("..");from figs import digger;os.chdir("art");L=[];M=[]
    for n in range(87):
        os.chdir("..");im,of=E8.hero_(n);os.chdir("art");L.append(rgba(im.repeat(2,0).repeat(2,1),of[0]*2,of[1]*2));a,o=digger(n,0);b,p=digger(n,1);M.append(o[0]+p[0]+a.shape[1])
    return sheets(L),u16(*M)
def put(n,b):CH[n]=b
def write(f="../rs/look/data/art.dat"):
    n=max(CH)+1;h=2+8*n;o=[];p=h;e=b""
    for i in range(n):
        z=(lambda c:c.compress(CH[i])+c.flush())(zlib.compressobj(9,wbits=-15)) if i in CH else b"";e+=struct.pack("<II",p if z else 0,len(z));p+=len(z);o.append(z)
    open(f,"wb").write(struct.pack("<H",n)+e+b"".join(o));print("art",p//1024,"KB")
def beasts():
    import eight as E8,beasts as Z
    os.chdir("..");from grid2 import G,mirror;os.chdir("art");L=[];I=[];K={}
    for k in sorted(G):
        if k[0] in(2,4):K.setdefault((k[0],k[1]),k)
    at={}
    KK={t:k for (kd,t),k in K.items()}
    for n in Z.F:
        im,of=G[KK[n&0xffff]][:2];Z.draw(n);im=E8.beast(im,E8.LAST[0],Z.OX,Z.OY,of);at[n]=len(L);L.append(rgba(im.repeat(2,0).repeat(2,1),of[0]*2-2,of[1]*2-2))
    for (kind,t),k in K.items():
        for v in(0,0x10000):
            if t|v in at:I.append((kind,t,v>>16,at[t|v],0,0));continue
            for n in Z.F:   # the mirrored ones
                if n>>16!=v>>16:continue
                m=[c for (kd,a),c in K.items() if a==(n&0xffff) and kd==kind]
                if m and mirror(G[m[0]][0],G[k][0]):I.append((kind,t,v>>16,at[n],1,G[m[0]][1][0]+G[k][1][0]+G[k][0].shape[1]));break
                if m and (n&0xffff,t) in((0xd189,0xd279),(0xd1c5,0xd2b5)):I.append((kind,t,v>>16,at[n],1,17));break
    done={(a,b) for a,b,*_ in I};print("not drawn:",["%d:%x"%c for c in K if c not in done and not 0xdb00<=c[1]<0xdc80])
    return sheets(L),u16(len(I))+b"".join(u16(*e) for e in I)
def things():
    import things as T
    os.chdir("..");from grid2 import G;os.chdir("art");A=T.allof();names=list(A);L=[];gr_=[]
    def add(n,a,ox,oy):A[n]=(a,ox,oy);names.append(n) if n not in names else None
    # twinkles and fragments that are made of several small ones
    from scipy import ndimage as nd
    comp=[];CK=[k for k in sorted(G) if k[0]==1 and (0xd946<=k[1]<=0xda76 or 0xd6ae<=k[1]<=0xd6de)]
    for k in CK:
        im,o=G[k][:2];m=(im!=np.array([52,54,78])).any(-1);C=np.zeros((160,160,4),"u1");bits=k[1]<0xd700
        l,c=nd.label(nd.binary_dilation(m,iterations=1) if not bits else m,np.ones((3,3)))
        if bits:
            P=[(x*2,y*2) for y,x in((0,7),(8,1),(8,14),(15,7))] if k[1]==0xd6ae else [((b.start+b.stop),(a.start+a.stop)) for a,b in nd.find_objects(l)]
            for j,(x,y) in enumerate(P):q,ox,oy=A["pebble%d"%(j%4)];h,w=q.shape;Y,X=int(y)+80+o[1]*2-h//2,int(x)+80+o[0]*2-w//2;g=np.zeros((h,w,4),"u1");g[...,0]=q*19;g[...,3]=(q>0)*255;v=C[Y:Y+h,X:X+w];v[q>0]=g[q>0]
        elif k[1]<0xd986:
            f=(k[1]-0xd946)//16
            for j in range(8):
                a=j*np.pi/4;r=(3,6,10,14)[f];q,ox,oy=A["star%d"%((4,5,4,2)[f]-(j&1))];h,w=q.shape[:2];X,Y=int(round(np.cos(a)*r))+80+16-w//2,int(round(np.sin(a)*r))+80+16-h//2;v=C[Y:Y+h,X:X+w];v[q[...,3]>0]=q[q[...,3]>0]
        else:
            for sl in nd.find_objects(l):
                a,b=sl;sz=max(a.stop-a.start,b.stop-b.start)-2;n=int(m[sl].sum());r=2 if n<2 else 3+(sz>3)*2;q,ox,oy=A["star%d"%r];h,w=q.shape[:2];X,Y=(b.start+b.stop)+80+o[0]*2-w//2,(a.start+a.stop)+80+o[1]*2-h//2;v=C[Y:Y+h,X:X+w];v[q[...,3]>0]=q[q[...,3]>0]
        c,x,y=T.crop(C,-80,-80);add("m%x"%k[1],np.where(c[...,3]>0,c[...,0]//19,0).astype("u1") if bits else c,x,y)
    rock=("ball","chunk","pebble","splinter","hang","rocks","m%x"%0xd6ae,"m%x"%0xd6be,"m%x"%0xd6ce,"m%x"%0xd6de)
    for n in names:
        a,ox,oy=A[n];a,ox,oy=small.any_(a,ox,oy,line=2 if n.startswith(('gem','tnt','goblet','bone','dart','roll','bundle','ball','pillar','rocks','slab','gate','chunk')) else 0 if n.startswith(('star','light','boom','m','rung')) else 1,thin=1 if n.startswith(('star','pebble','splinter')) else 2)
        if n in('door',):a=tiny.sign(a)
        if a.ndim==2:L.append(sheet(a,np.array([[i*19]*3 for i in range(1,14)],"u1"),ox,oy));gr_.append(1 if n.startswith(rock) else 2)
        else:L.append(rgba(a,ox,oy));gr_.append(0)
    N_=b"".join(bytes([len(n)])+n.encode()+bytes([g]) for n,g in zip(names,gr_));return sheets(L),u16(len(names))+N_
def decor():
    import decor as Z;A=Z.decor();L=[]
    A=tiny.add(A)
    for n,(a,ox,oy,t) in A.items():
        if n not in tiny.NEW:a,ox,oy=small.any_(a,ox,oy,line=1 if n.startswith(('up_s','up_c','torch','down_stone')) else 0,thin=1 if n.startswith(('web','drop','splash','down_chain','up_ribs')) else 2)
        L.append(sheet(a,np.array([[i*19]*3 for i in range(1,14)],"u1"),ox,oy) if a.ndim==2 else rgba(a,ox,oy))
    return sheets(L),u16(len(A))+b"".join(bytes([len(n)])+n.encode()+bytes([A[n][3]]) for n in A)
def hud():
    import hud as Z;A=Z.hud();return sheets([rgba(a,ox,oy) for a,ox,oy in A.values()]),u16(len(A))+b"".join(bytes([len(n.encode())])+n.encode() for n in A)
def pages():
    import title as T,city as Y
    p,b,f,j,F=Y.allof();A=dict(logo=T.logo(),big=T.big(),city=p,basin=b,frame=f,jar=j,**F);os.chdir("..");import dg;os.chdir("art");m=b""
    for k in range(9):
        C=dg.cave(k);h=C["head"];m+=u16(C["w"],C["h"])+C["map"].astype("u1").tobytes()
    L=[]
    for n,a in A.items():
        if n=="logo" or n in("city","basin","frame","jar"):   # smooth=drawn finely: down to the dots of the game
            a=a.copy();a[...,3]=(a[...,3]>127)*255
            if n!="logo":a[...,:3]=np.dstack([ndi.median_filter(a[...,k],3) for k in range(3)])
            a,x_,y_=small.colour(a,0,0,line=2 if n in("logo","jar") else 0,sat=1.35)
            if x_:a=a[2:-2,2:-2]
        q=a[...,3]>0;ys,xs=np.nonzero(q);y,x=ys.min(),xs.min();ox,oy=(Y.ST and 0,0);L.append(rgba(a[y:ys.max()+1,x:xs.max()+1],x,y))
    return sheets(L),u16(len(A))+b"".join(bytes([len(n)])+n.encode() for n in A),m
def village():
    import village as Z;im,l=Z.village();im[:,:,3]=(im[:,:,3]>0)*255;im[...,:3]=np.dstack([ndi.median_filter(im[...,k],3) for k in range(3)]);im,_,_=small.colour(im);return sheets([rgba(im)]),u16(4,3,8,0,3,18,1,3,28,2,6,15,8,len(l))+b"".join(u16(*(int(v) for v in q)) for q in l)
def job(n):
    if n=="base":return {0:base()}
    if n=="tex":return {1+i:tex(k) for i,k in enumerate(TEX)}
    if n=="hero":a,b=hero();return {40:a,41:b}
    if n=="beasts":a,b=beasts();return {42:a,43:b}
    if n=="things":a,b=things();return {44:a,45:b}
    if n=="decor":a,b=decor();return {48:a,49:b}
    if n=="pages":a,b,c=pages();return {52:a,53:b,54:c}
    if n=="hud":a,b=hud();return {50:a,51:b}
    if n=="pads":
        import pads as Z;return {56:sheets([rgba(a) for a in Z.pads()])}
    if n=="village":a,b=village();return {46:a,47:b}
    if n=="look":return {20+k:look(k) for k in looks.LOOK}
    k=int(n[3:]);return {30+k:far(k)}
def work(n):b=job(n);open("cache_%s.pkl"%n,"wb").write(__import__("pickle").dumps(b));return n
if __name__=="__main__":
    import pickle,multiprocessing as mp,glob
    A=["base","tex","hero","beasts","things","village","decor","hud","pages","pads"]+["look"]+["far%d"%k for k in looks.LOOK];L=[n for n in A if n in sys.argv[1:] or "far" in sys.argv[1:] and n[:3]=="far" or not os.path.exists("cache_%s.pkl"%n)]
    with mp.Pool(4) as p:print(p.map(work,L,1))
    for n in A:CH.update(pickle.load(open("cache_%s.pkl"%n,"rb")))
    write()
