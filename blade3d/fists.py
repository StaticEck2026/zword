"""python fists.py -> app/fists.bin: two bare fists in place of the gloves, on the same bones as the skater (gameman.py), same layout of numbers.
Fingers are rolls with creases between them, joined by a small rounding, then cut down to few corners."""
import struct,numpy as np,bpy
from skimage.measure import marching_cubes
G=1.62   # stylised like the rest of him
sx,sh,a1,a2,spread=.305,1.335,.300,.265,.66
def unit(v):return v/np.linalg.norm(v)
d=np.array([np.cos(spread),0,-np.sin(spread)]);S0=np.array([sx,.012,sh]);EL=S0+d*a1+[0,.012,0];WR=EL+unit(d+[0,-.13,0])*a2
U=unit(WR-EL);S=unit(np.array([0,-1.,0])-U*-U[1]);N=np.cross(U,S)
def cap(p,a,b,r,flat=None):
    a,b=np.array(a,float),np.array(b,float);q=p-a;v=b-a;t=np.clip((q@v)/(v@v),0,1);e=q-t[...,None]*v
    if flat is not None:e=e/np.array(flat)
    return np.linalg.norm(e,axis=-1)-r
def join(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def fist(p):   # axes: u to the knuckles, s to the thumb, n to the palm
    f=cap(p,(.022,-.018,-.004),(.080,-.020,-.006),.022,(1,1,.95));f=join(f,cap(p,(.022,.016,-.004),(.080,.018,-.006),.022,(1,1,.95)),.012)
    f=join(f,cap(p,(-.075,0,0),(.020,0,-.002),.027,(1,1.08,.92)),.016)
    for k,(s,l) in enumerate([(.0325,.0),(.0108,.004),(-.0110,.001),(-.0320,-.007)]):
        a,b,c,e=(.090+l,s,-.010),(.101+l,s*.97,.022),(.070+l*.5,s*.93,.042),(.045,s*.9,.026);q=np.minimum(np.minimum(cap(p,a,b,.0128),cap(p,b,c,.0118)),cap(p,c,e,.0112));f=join(f,q,.0035)
        f=join(f,np.linalg.norm(p-np.array([.090+l,s,-.017]),axis=-1)-.0095,.006)
    t=np.minimum(cap(p,(.018,.036,.006),(.052,.050,.022),.0150),cap(p,(.052,.050,.022),(.084,.024,.047),.0125));return join(f,t,.004)
h=.0032;lo=np.array([-.085,-.075,-.045]);hi=np.array([.135,.085,.080]);ax=[np.arange(l,q,h) for l,q in zip(lo,hi)];P=np.stack(np.meshgrid(*ax,indexing="ij"),-1);D=fist(P)
v,f,_,_=marching_cubes(D,0,spacing=(h,)*3);v+=lo
me=bpy.data.meshes.new("f");me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new("f",me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new("d","DECIMATE");m.ratio=1150/len(f)
q=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();q.calc_loop_triangles();v=np.array([x.co[:] for x in q.vertices]);T=np.array([t.vertices[:] for t in q.loop_triangles])
def grad(p,e=.002):return np.stack([fist(p+np.eye(3)[i]*e)-fist(p-np.eye(3)[i]*e) for i in range(3)],-1)
n=grad(v);n/=np.linalg.norm(n,axis=1)[:,None]
# do the corners run round the right way?
c=np.einsum("ij,ij->i",np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]),n[T].mean(1));T[c<0]=T[c<0][:,::-1]
open_=np.clip(np.mean([np.clip(fist(v+n*r)/r,0,1) for r in(.006,.012,.022)],0),0,1)**.8
out=[[] for _ in range(7)];base=0
for side in(0,1):
    e=1 if side==0 else -1;R=np.stack([U,S,N]);p=WR+(v*G)@R;nn=n@R
    if side:p=p*[-1,1,1];nn=nn*[-1,1,1]
    t=T if side==0 else T[:,::-1];k=len(p);col=np.zeros((k,4));col[:,0]=9/32;col[:,1]=.25+.70*open_;col[:,2]=p[:,2]/2;col[:,3]=.25 if side==0 else .5
    out[0].append(p[:,[0,2,1]]*[1,1,-1]);out[1].append(nn[:,[0,2,1]]*[1,1,-1]);out[2].append(np.zeros((k,2)));out[3].append(col);b=np.zeros((k,4),int);b[:,0]=7+3*side;w=np.zeros((k,4));w[:,0]=1;out[4].append(b);out[5].append(w);out[6].append(t[:,::-1]+base);base+=k
A=[np.concatenate(x) for x in out];kinds=["f4","f4","f4","f4","i4","f4","i4"]
open("app/fists.bin","wb").write(struct.pack("<III",1,base,A[6].size)+b"".join(np.ascontiguousarray(a.astype(k)).tobytes() for a,k in zip(A,kinds)));print(base,"corners",len(A[6]),"triangles, wrist",WR.round(3))
