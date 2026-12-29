"""python wear.py WHO  -> app/WHO.bin (player: skater.bin)   Everything a man wears, put together at three finenesses, with colours by number, the hold of
the bones and how open each corner lies to the light."""
import sys,struct,time
from gear import *
import sticks
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
KINDS=["jersey","jersey2","red","navy","pants","sock","helmet","helmet2","dark","skin","lip","eye","iris","brow","glove","glove2","palm","boot","boot2","lace","holder","steel","shaft","shaft2","tape","tape2","visor","number","crest","pad","pad2","cage","inner","felt","web","name","arm","tape3","trim","guard"]
BONES=list(BN)+["stick"]
class Part:
    def __init__(s,name,v,t,kind,n,w,uv=None):s.name=name;s.v=np.asarray(v,float);s.t=np.asarray(t,int);s.k=np.asarray(kind);s.n=np.asarray(n,float);s.w=w;s.uv=uv
    def other(s):
        w=s.w.copy()
        for i,b in enumerate(BONES):
            if b.endswith(".L"):j=BONES.index(b[:-2]+".R");w[:,[i,j]]=w[:,[j,i]]
        return Part(s.name+".R",s.v*MIR,s.t[:,::-1],s.k,s.n*MIR,w,s.uv)
def hold(n,v):
    W=np.zeros((len(v),18))
    if n=="boot":t=step(.120,.225,v[:,2])*.9;W[:,BONES.index("foot.L")]=1-t;W[:,BONES.index("shin.L")]=t
    elif n=="toe":t=step(.066,.052,v[:,2])*.0+step(-.292,-.180,v[:,1]);W[:,BONES.index("shin.L")]=1-t;W[:,BONES.index("foot.L")]=t                                # laces: from the pad to the skate
    elif isinstance(n,str):W[:,:17]=weigh(v,24,hang=n=="hang")
    elif len(n)==1:W[:,BONES.index(n[0])]=1
    return W
def tris(b):bmesh.ops.triangulate(b,faces=b.faces[:]);b.verts.index_update();b.normal_update();return np.array([q.co[:] for q in b.verts]),np.array([[q.index for q in g.verts] for g in b.faces])
def thin(v,f,most):
    if len(f)<=most:return np.asarray(v),[list(q) for q in f]
    o=cloth.mesh("t",v,f);m=o.modifiers.new("d","DECIMATE");m.ratio=most/sum(len(q)-2 for q in f);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;r=np.array([q.co[:] for q in e.vertices]),[list(p.vertices) for p in e.polygons];bpy.data.objects.remove(o);return r
def carve(v,f,cuts,lines):
    "colour borders become edges"
    me=bpy.data.meshes.new("c");me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);b=bmesh.new();b.from_mesh(me);bpy.data.meshes.remove(me)
    for co,no,reg in cuts:
        geo=b.faces[:]
        if reg is not None:C=np.array([q.calc_center_median()[:] for q in geo]);geo=[q for q,k in zip(geo,reg(C)) if k]
        es={e for q in geo for e in q.edges};vs={x for q in geo for x in q.verts};bmesh.ops.bisect_plane(b,geom=list(vs)+list(es)+geo,dist=.0006,plane_co=Vector(co),plane_no=Vector(no))
    for g in lines:cloth.trace(b,g)
    r=tris(b);b.free();return r
def true(f,v,h):
    "the thinned skin pulled back on to the form"
    v=np.asarray(v,float)
    for _ in range(3):v=v-slope(f,v)*np.clip(f(v),-h*.6,h*.6)[:,None]*.8
    return v
def right(v,t,n):
    "no corner may look away from the faces it belongs to"
    m=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);s=np.zeros_like(n)
    for k in range(3):np.add.at(s,t[:,k],m)
    s/=np.linalg.norm(s,axis=1)[:,None]+1e-12;return np.where(((n*s).sum(1)<.35)[:,None]&(abs(s).sum(1)>.5)[:,None],s,n)
def form(p,fine):
    far=fine<.15;near=0 if fine>.5 else 1                                                                                      # far off: no traced borders, meshes thinned as well
    if hasattr(p,"make") and far:
        v0,f0,n0=p.make(1);v,f=thin(v0,f0.tolist(),max(12,len(f0)*FAR));v,t=carve(v,f,(),());F=cloth.Follow(v0,f0.tolist()).tie(v);T=F.t[F.k];n=(n0[T]*F.b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        q=Part(p.name,v,t,p.paint(v[t].mean(1),None) if p.paint else np.full(len(t),p.kind,object),n,hold(p.tie,v));return [q,q.other()] if p.mirror else [q]
    if hasattr(p,"make") and p.paint:
        v0,f0,n0=p.make(0 if fine>.5 else 1);v,t=carve(v0,f0,(),p.lines);F=cloth.Follow(v0,f0.tolist()).tie(v);T=F.t[F.k];n=(n0[T]*F.b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;n=right(v,t,n);C=v[t].mean(1);q=Part(p.name,v,t,p.paint(C,None),n,hold(p.tie,v));return [q,q.other()] if p.mirror else [q]
    if hasattr(p,"make"):v,t,n=p.make(0 if fine>.5 else 1);q=Part(p.name,v,t,np.full(len(t),p.kind,object),n,hold(p.tie,v));return [q,q.other()] if p.mirror else [q]
    shoe=far and p.name=="Boot";v,f=skin(p.f,p.lo,p.hi,p.h*(2.1 if shoe else 1));v,f=thin(v,f.tolist(),p.faces*fine);v=true(p.f,v,p.h);v,t=carve(v,f,() if shoe else p.cuts,() if far else p.lines);C=v[t].mean(1);q=Part(p.name,v,t,p.paint(C,slope(p.f,C)),slope(p.f,v),hold(p.tie,v));return [q,q.other()] if p.mirror else [q]
def sharp(v,f,k,n=6):
    "folds drawn a little deeper than they fell"
    e=np.unique(np.sort(np.array([(q[i],q[(i+1)%len(q)]) for q in f for i in range(len(q))]),1),axis=0);from scipy.sparse import coo_matrix;m=len(v);A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(m,m)).tocsr();d=np.asarray(A.sum(1))[:,0];c=np.zeros(m);t={}
    for q in f:
        for i in range(len(q)):x=tuple(sorted((q[i],q[(i+1)%len(q)])));t[x]=t.get(x,0)+1
    rim=np.zeros(m,bool);rim[[i for x,y in t.items() if y==1 for i in x]]=True;s=v.copy()
    for _ in range(n):s=np.where(rim[:,None],v,.35*s+.65*(A@s)/d[:,None])
    return v+(v-s)*k
# ---- cloth: the pattern cut anew at the wanted fineness, striped, and led to where the hung cloth went
def garment(name,f,lo,hi,h,cuts,stripes,lines,paint,tie,uv=None,mirror=False,crisp=.9):
    flat,hung,faces=get(name);v,g=cloth.even(f,lo,hi,h,cuts,grid=min(.010,h*.75));v,t=carve(v,g,stripes,lines);F=cloth.Follow(flat,faces).tie(v);N=cloth.normals(hung,faces)
    hung=sharp(hung,faces,crisp);N=cloth.normals(hung,faces)
    o,_=F.move(hung,N);T=F.t[F.k];n=(N[T]*F.b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;o,n=pressed(v,o,n) if name=="jersey" else (o,n);C=v[t].mean(1);q=Part(name.capitalize(),o,t,paint(C),n,hold(tie,v),uv(v,o) if uv else None);return [q,q.other()] if mirror else [q]
NUM=(.142,1.112,1.362);TAG=(.150,1.370,1.424);SLEEVE=(.108,.206,.056)
def upper(C):
    "on the outside of the upper sleeve: how far down from the shoulder, how far to the back"
    Q=fold(C);R=Q-sh;return R@ud,R[:,1],R@unit(np.cross(Y,ud))>0
def on_sleeve(C):t,y,o=upper(C);return o&armside(fold(C))&(t>SLEEVE[0])&(t<SLEEVE[1])&(abs(y)<SLEEVE[2])
CRE=(.095,1.215,1.405)
def jersey_paint(C):
    Q=fold(C);z=C[:,2];a=armside(Q);b=~a;h1,h2,h3,h4=bands["hem"];f1,f2,f3,f4=bands["arm"];s=(Q-el)@fd;o=np.full(len(C),"jersey",object);o[b&(z>h1)&(z<h4)]="jersey2";o[b&(z>h2)&(z<h3)]="red";o[a&(s>f1)&(s<f4)]="jersey2";o[a&(s>f2)&(s<f3)]="red";o[yoke(C)>0]="navy";o[rib(C)>0]="jersey2"
    o[b&(C[:,1]>.03)&(Q[:,0]<NUM[0])&(z>NUM[1])&(z<NUM[2])]="number";o[b&(C[:,1]>.03)&(Q[:,0]<TAG[0])&(z>TAG[1])&(z<TAG[2])]="name";o[on_sleeve(C)]="arm";o[b&(C[:,1]<-.03)&(Q[:,0]<CRE[0])&(z>CRE[1])&(z<CRE[2])]="crest";return o
rib=lambda P:np.where(P[:,2]>1.46,.0165-HOLE(P),-.05)
yoke=lambda P:(lambda Q:np.minimum(Q[:,2]-(1.435-.20*(Q[:,0]-.1)),.075-(Q-sh)@ud))(fold(P))
def pressed(v,o,n):
    """Letters sewn on make the cloth stiff: under the name it lies nearly flat, whatever creases run into it."""
    x,z=v[:,0],v[:,2];s=np.clip(np.minimum(TAG[0]+.030-abs(x),np.minimum(z-TAG[1]+.030,TAG[2]+.030-z))/.030,0,1);s=s*s*(3-2*s)*((v[:,1]>.03)&~armside(fold(v)));m=s>0
    x,z=x[m],(z[m]-1.40)*4;k=np.linalg.lstsq(np.c_[x*0+1,x,z,x*x,x*z,z*z,x**4],o[m],rcond=None)[0];q=np.c_[x*0+1,x,z,x*x,x*z,z*z,x**4]@k
    a=np.c_[x*0,x*0+1,x*0,2*x,z,x*0,4*x**3]@k;b=np.c_[x*0,x*0,x*0+1,x*0,x,2*z,x*0]@k;f=np.cross(a,b);f/=np.linalg.norm(f,axis=1)[:,None];f*=np.sign((f*n[m]).sum(1).mean());w=.85*s[m][:,None]
    o,n=o.copy(),n.copy();o[m]=o[m]*(1-w)+q*w;f=n[m]*(1-w)+f*w;n[m]=f/np.linalg.norm(f,axis=1)[:,None];return o,n
def ironed(v,o):
    """Where the print sits on the cloth as it hangs: a crease must not swallow a letter."""
    u=v.copy();b=~armside(fold(v))
    for back,half,lo,hi in((1,*NUM),(1,*TAG),(0,*CRE)):
        m=b&((v[:,1]>0)==bool(back))&(abs(v[:,0])<half+.006)&(v[:,2]>lo-.003)&(v[:,2]<hi+.003)
        if m.sum()<9:continue
        A=np.c_[o[m],np.ones(m.sum())][:,[0,2,3]];k=np.linalg.lstsq(A,v[m][:,[0,2]],rcond=None)[0];q=A@k
        edge=np.clip(np.minimum(half-abs(v[m][:,0]),np.minimum(v[m][:,2]-lo,hi-v[m][:,2]))/.012,0,1)[:,None];u[np.ix_(m,[0,2])]=v[m][:,[0,2]]*(1-.85*edge)+q*.85*edge
    return u
def jersey_uv(v,o_):
    v=ironed(v,o_)
    back=np.where((v[:,2]>TAG[1]-.004)[:,None],np.c_[(TAG[0]-v[:,0])/(2*TAG[0]),(v[:,2]-TAG[1])/(TAG[2]-TAG[1])],np.c_[(NUM[0]-v[:,0])/(2*NUM[0]),(v[:,2]-NUM[1])/(NUM[2]-NUM[1])])
    o=np.where((v[:,1]>0)[:,None],back,np.c_[(v[:,0]+CRE[0])/(2*CRE[0]),(v[:,2]-CRE[1])/(CRE[2]-CRE[1])]);t,y,k=upper(v);k=k&(fold(v)[:,0]>sh[0]+.05)&(t>SLEEVE[0]-.004)&(t<SLEEVE[1]+.004)&(abs(y)<SLEEVE[2]+.004)
    return np.where(k[:,None],np.c_[.5+np.sign(v[:,0])*y/(2*SLEEVE[2]),1-(t-SLEEVE[0])/(SLEEVE[1]-SLEEVE[0])],o)
def jersey_cuts():
    body=lambda C:~armside(fold(C));arm=lambda C:armside(C);armr=lambda C:armside(C*MIR);back=lambda C:body(C)&(C[:,1]>.03)&(abs(C[:,0])<NUM[0]+.03)&(C[:,2]>NUM[1]-.03)&(C[:,2]<TAG[2]+.03);front=lambda C:body(C)&(C[:,1]<-.03)&(abs(C[:,0])<CRE[0]+.03)&(C[:,2]>CRE[1]-.03)&(C[:,2]<CRE[2]+.03)
    c=[(V(0,0,z),Z,body) for z in bands["hem"]]+[(el+fd*q,fd,arm) for q in bands["arm"]]+[((el+fd*q)*MIR,fd*MIR,armr) for q in bands["arm"]];c+=[(V(s*NUM[0],0,0),X,back) for s in(-1,1)]+[(V(s*TAG[0],0,0),X,lambda C:back(C)&(C[:,2]>TAG[1]-.02)) for s in(-1,1)]+[(V(0,0,z),Z,back) for z in(*NUM[1:],*TAG[1:])]+[(V(s*CRE[0],0,0),X,front) for s in(-1,1)]+[(V(0,0,z),Z,front) for z in CRE[1:]];ups=lambda m:lambda C:(lambda t,y,o:(C[:,0]*m[0]>sh[0]+.03)&armside(fold(C))&o&(t>SLEEVE[0]-.03)&(t<SLEEVE[1]+.03)&(abs(y)<SLEEVE[2]+.03))(*upper(C))
    for m in(V(1,1,1),MIR):c+=[((sh+ud*q)*m,ud*m,ups(m)) for q in SLEEVE[:2]]+[((sh+Y*q)*m,Y,ups(m)) for q in(-SLEEVE[2],SLEEVE[2])]
    return c
JCUT=[(end,fd,lambda C:armside(C)),(end*MIR,fd*MIR,lambda C:armside(C*MIR)),(V(0,0,HEM),-Z,lambda C:abs(C[:,0])<.30),(None,HOLE,None)]
PCUT=[(low-td*.004,td,lambda C:C[:,0]>0),((low-td*.004)*MIR,td*MIR,lambda C:C[:,0]<0),(V(0,0,1.155),Z,None)]
SCUT=[(an-ld*.088,ld,None),(kn+(th-kn)*.315,-td,None)];SB=(.215,.262,.350,.397);LS=np.linalg.norm(an-kn)
def sock_paint(C):q=(C-kn)@ld/LS;o=np.full(len(C),"sock",object);o[(q>SB[0])&(q<SB[3])]="jersey2";o[(q>SB[1])&(q<SB[2])]="red";return o
PS=unit(Y-td*(Y@td))
def pants_paint(C):Q=fold(C);y=(Q-th)@PS-.004;out=(Q[:,0]>.155);o=np.full(len(C),"pants",object);o[out&(abs(y)<.030)]="jersey2";o[out&(abs(y)<.014)]="red";return o
def head(fine,helmeted=True):
    "the man's own head and neck; what the helmet hides is left away"
    f=BF[(BW[BF].mean(1)[:,3:5].sum(1)>.35)&(BV[BF].mean(1)[:,2]>1.50)];c=BV[f].mean(1);inner=(c[:,1]>-.150)&(abs(c[:,0])<.034)&(c[:,2]>1.60)&(c[:,2]<1.668)&(c[:,1]<-.07)&(bare(c)<-.004);f=f[~inner];c=BV[f].mean(1)
    if helmeted=="cap":f=f[~((E(c)[:,2]>.055)&(E(c)[:,1]>-.09))]
    elif helmeted:f=f[~((shell(c)<-.014)&(helmet(c)>.004)&(E(c)[:,2]>.045)|(shell(c)<-.016)&(E(c)[:,2]>.05))]
    u,i=np.unique(f,return_inverse=True);v=BV[u];f=i.reshape(f.shape);N=cloth.normals(BV,BF)[u];F=cloth.Follow(v,f.tolist());v2,f2=thin(v,f.tolist(),3400*fine);v2,t=carve(v2,f2,(),(brow,lips,beard) if helmeted is True else(brow,lips,beard,hair));F.tie(v2);T=F.t[F.k];n=(N[T]*F.b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    C=v2[t].mean(1);return [Part("Head",v2,t,p_head(C,None),n,hold("skin",v2))]
def loose(name,v,f,kinds,tie,n=None):
    t=[];k=[]
    for q,c in zip(f,kinds):
        for i in range(1,len(q)-1):t.append((q[0],q[i],q[i+1]));k.append(c)
    v=np.asarray(v,float)
    if n is None:t=np.array(t);v=v[t].reshape(-1,3);m=np.cross(v[1::3]-v[::3],v[2::3]-v[::3]);m/=np.linalg.norm(m,axis=1)[:,None]+1e-12;n=np.repeat(m,3,0);t=np.arange(len(v)).reshape(-1,3)
    return [Part(name,v,t,np.array(k,object),n,hold(tie,v))]
FINE=[.80,.27,.070];HJ=[.0190,.0330,.060];HP=[.0205,.0370,.065];HS=[.0150,.0270,.052]
def tuck(p):
    "under the sweater the trousers stay with the hips and keep in; what is never seen is left away"
    z=p.v[:,2];k=step(.880,.985,z);p.v=p.v-p.n*(.016*step(.905,.950,z))[:,None];w=p.w;i=BONES.index("hips")
    for b in("thigh.L","thigh.R"):j=BONES.index(b);w[:,i]+=w[:,j]*k*.55;w[:,j]*=1-k*.55
    for a,b in(("shin.L","thigh.L"),("shin.R","thigh.R")):i,j=BONES.index(a),BONES.index(b);w[:,j]+=w[:,i]*.85;w[:,i]*=.15                       # stiff boards down to the knee: they go with the thigh
    f=p.v[p.t].mean(1)[:,2]<1.035;p.t=p.t[f];p.k=p.k[f]
FAR=.30
TINY=("Lace","Eyes","Strap","Straps","Ties","Toe","Rimlace","Dangler","Visor","Screws","Eyelets","Bolts","Tendon")
ONLY=[x for x in __import__("os").environ.get("ONLY","").split(",") if x]
def player(l):
    q=FINE[l]
    if ONLY:return [y for p in PIECES if p.name in ONLY for y in form(p,q)]
    o=garment("jersey",jersey,(-.62,-.40,.84),(.62,.30,1.62),HJ[l],JCUT,jersey_cuts(),(yoke,rib),jersey_paint,"hang",jersey_uv)
    o+=garment("pants",pants,(-.36,-.30,.55),(.36,.30,1.20),HP[l],PCUT,[((th+PS*(.004+s))*m_,PS*m_,(lambda m_:lambda C:C[:,0]*m_[0]>.145)(m_)) for m_ in(V(1,1,1),MIR) for s in(-.030,-.014,.014,.030)],(),pants_paint,"skin");tuck(o[-1])
    o+=garment("sock",lambda P:np.maximum(sock(P),-P[:,0]),(.02,-.24,.12),(.30,.20,.82),HS[l],SCUT,[(kn+ld*LS*s,ld,None) for s in SB],(),sock_paint,"skin",mirror=True,crisp=.6)
    for p in globals().get("PIECES") or []:
        if l==2 and p.name in TINY or l==1 and p.name in("Eyelets","Bolts") or ONLY and p.name not in ONLY:continue
        o+=form(p,max(q,.6) if p.name=="Eyes" and l<2 else q*(1.3 if l==2 else 1))
    o+=head(q);v,f,c=sticks.player(l<2);o+=loose("Stick",v,f,c,["stick"]);return o
def rays(n):i=np.arange(n)+.5;r=np.sqrt(i/n);a=np.pi*(1+5**.5)*i;return np.c_[r*np.cos(a),r*np.sin(a),np.sqrt(1-i/n)]
def light(parts):
    "how much of the room each corner sees"
    R=rays(48);V_=[];F_=[]
    for p in parts:
        if p.name in("Visor",):continue
        b=len(V_);V_+=(p.v+(V(0,0,-4.) if p.name=="Stick" else 0)).tolist();F_+=(p.t+b).tolist()
    tr=BVHTree.FromPolygons(V_,F_);out={}
    for p in parts:
        A=np.ones(len(p.v));d=V(0,0,-4.) if p.name=="Stick" else 0
        for i,(v,n) in enumerate(zip(p.v+d,p.n)):
            t=unit(np.cross(n,Z if abs(n[2])<.9 else X));D=R@np.stack([t,np.cross(n,t),n]);q=Vector(v+n*.005);h=0.
            for r in D:
                a=tr.ray_cast(q,Vector(r),.40)[3]
                if a is not None:h+=1-a/.40*.8
            A[i]=1-h/len(R)
        out[p.name]=(cKDTree(p.v),A)
    return out
def pack(parts,li,own):
    "corners with one colour, one normal, one picture place each"
    P,N,U,C,B,W,I=[[] for _ in range(7)];n0=0
    for p in parts:
        k=np.array([KINDS.index(x) for x in p.k]);T=p.t.ravel();K=np.repeat(k,3);key,inv=np.unique(np.c_[T,K],axis=0,return_inverse=True);vi=key[:,0];c=key[:,1];w=p.w[vi];q=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,q,1);ww/=ww.sum(1)[:,None]
        kd,A=li[p.name];ao=A[vi] if own else A[kd.query(p.v[vi],3)[1]].mean(1);uv=p.uv[vi] if p.uv is not None else np.zeros((len(vi),2));uv=np.where(((c==27)|(c==28)|(c==35)|(c==36))[:,None],np.c_[uv[:,0],1-uv[:,1]],0)
        P.append(p.v[vi]);N.append(p.n[vi]);U.append(uv);C.append(np.c_[c/48.,ao,np.zeros(len(vi)),np.zeros(len(vi))]);B.append(q);W.append(ww);I.append(inv.reshape(-1,3)+n0);n0+=len(vi)
    P,N,U,C,B,W,I=map(np.concatenate,(P,N,U,C,B,W,I));P=P[:,[0,2,1]]*(1,1,-1);N=N[:,[0,2,1]]*(1,1,-1);I=I[:,::-1];print("  ",len(I),"triangles",len(P),"corners",{p.name:len(p.t) for p in parts},flush=True)
    return struct.pack("<II",len(P),len(I)*3)+b"".join(np.ascontiguousarray(a.astype(k)).tobytes() for a,k in((P,"f4"),(N,"f4"),(U,"f4"),(C,"f4"),(B,"i4"),(W,"f4"),(I,"i4")))
if __name__=="__main__":
    who=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);import gear,crew;make,PIECES=(player,gear.player()) if who=="player" else crew.cast(who,sys.modules["__main__"]);out=[];t=time.time()
    for l in range(3):
        o=make(l);print(l,"made",round(time.time()-t,1),"s",flush=True)
        if l==0:li=light(o);print("light",round(time.time()-t,1),"s",flush=True)
        out.append(pack(o,li,l==0))
        if len(sys.argv)>2:break
    open("app/%s.bin"%("skater" if who=="player" else who) if len(sys.argv)<3 else "tex/try.bin","wb").write(struct.pack("<I",len(out))+b"".join(out))
