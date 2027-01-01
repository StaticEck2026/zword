import sys,time,bpy;sys.path[:0]=["tripo","."]
from parts import *;from look import *
from mathutils.bvhtree import BVHTree;from mathutils import Vector
t0=time.time();P,N,U,I,T=man("g");V,J=weld(P,I);C=tint(T,U,I);c=V[J].mean(1);M=np.cross(V[J[:,1]]-V[J[:,0]],V[J[:,2]]-V[J[:,0]]);M/=np.linalg.norm(M,axis=1)[:,None]+1e-15
B=BVHTree.FromPolygons(V.tolist(),J.tolist());th=np.full(len(J),.2);out=np.zeros(len(J))
rng=np.random.default_rng(1)
head=np.flatnonzero((c[:,2]>1.52)&(abs(c[:,0])<.14))
for i in range(len(J)):
    n=Vector(M[i]);p=Vector(c[i])
    h=B.ray_cast(p-n*.0004,-n,.2)
    if h[0] is not None:th[i]=h[3]
# sky: how much of the outside each face sees
D=rng.normal(size=(24,3));D/=np.linalg.norm(D,axis=1)[:,None]
for i in range(len(J)):
    n=M[i];k=0;s=0
    for d in D:
        if d@n<0:d=-d
        if d@n<.15:continue
        k+=1;s+=B.ray_cast(Vector(c[i]+n*.0006),Vector(d),3.)[0] is None
    out[i]=s/max(k,1)
np.savez("v/tripo/gk_field.npz",th=th,out=out);print(time.time()-t0,np.quantile(th,[.1,.3,.5,.7]),(out==0).mean())
