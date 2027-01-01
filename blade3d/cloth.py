"""Cloth for the figure: a pattern (a form of clay.py with openings) is laid round the padded man and hung on him, so that its folds
come from hanging and not from a formula. Gives the pattern as it was cut (for stripes) and as it hangs."""
import bpy,bmesh,time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from clay import *
def mesh(name,v,f):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(v).tolist(),[],[list(map(int,q)) for q in f]);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def trace(b,g):
    "cuts the faces along the curve where g is nought"
    b.verts.ensure_lookup_table();b.verts.index_update();P=np.array([v.co[:] for v in b.verts]);d=g(P);on=set(np.where(abs(d)<.0004)[0].tolist());ev=[e for e in b.edges if d[e.verts[0].index]*d[e.verts[1].index]<0 and e.verts[0].index not in on and e.verts[1].index not in on]
    mark={b.verts[i] for i in on}
    if ev:
        A=np.array([e.verts[0].co[:] for e in ev]);B_=np.array([e.verts[1].co[:] for e in ev]);lo=np.zeros(len(ev));hi=np.ones(len(ev));s0=np.sign([d[e.verts[0].index] for e in ev])
        for _ in range(14):m=(lo+hi)/2;q=np.sign(g(A+(B_-A)*m[:,None]))==s0;lo=np.where(q,m,lo);hi=np.where(q,hi,m)
        for e,v,t in zip(ev,[e.verts[0] for e in ev],lo):mark.add(bmesh.utils.edge_split(e,v,float(t))[1])
    for f in list({f for v in mark for f in v.link_faces}):
        m=[v for v in f.verts if v in mark]
        if len(m)==2 and not any(m[1] in e.verts for e in m[0].link_edges):bmesh.utils.face_split(f,m[0],m[1])
def even(f,lo,hi,h,cuts,grid=.008):
    "the skin of a form in even squares of size h, opened along planes: (place, normal, where); what lies on the side of the normal goes"
    v,t=skin(f,lo,hi,grid);o=mesh("t",v,t);m=o.modifiers.new("r","REMESH");m.mode="VOXEL";m.voxel_size=h;m.adaptivity=0.
    b=bmesh.new();b.from_object(o,bpy.context.evaluated_depsgraph_get());bpy.data.objects.remove(o)
    P=np.array([q.co[:] for q in b.verts])
    for _ in range(2):                                      # back onto the form after the squaring
        P=P-slope(f,P)*f(P)[:,None]
    for q,p in zip(b.verts,P):q.co=p
    for co,no,reg in cuts:
        if co is None:              # a hole along a curve: what lies inside goes
            trace(b,no);g=b.faces[:];C=np.array([q.calc_center_median()[:] for q in g]);k=no(C)<0;bmesh.ops.delete(b,geom=[q for q,s in zip(g,k) if s],context="FACES");continue
        g=b.faces[:];C=np.array([q.calc_center_median()[:] for q in g]);k=reg(C) if reg else np.ones(len(C),bool);g=[q for q,s in zip(g,k) if s];es={e for q in g for e in q.edges};vs={x for q in g for x in q.verts}
        bmesh.ops.bisect_plane(b,geom=list(vs)+list(es)+g,dist=.0015,plane_co=Vector(co),plane_no=Vector(no));g=b.faces[:];C=np.array([q.calc_center_median()[:] for q in g]);k=(reg(C) if reg else np.ones(len(C),bool))&((C-np.asarray(co))@np.asarray(no)>0)
        bmesh.ops.delete(b,geom=[q for q,s in zip(g,k) if s],context="FACES")
    # one piece only, no crumbs
    b.verts.ensure_lookup_table();seen=set();best=[]
    for q in b.verts:
        if q in seen:continue
        s=[q];seen.add(q);i=0
        while i<len(s):
            for e in s[i].link_edges:
                w=e.other_vert(s[i])
                if w not in seen:seen.add(w);s.append(w)
            i+=1
        if len(s)>len(best):best=s
    best=set(best);bmesh.ops.delete(b,geom=[q for q in b.verts if q not in best],context="VERTS");b.verts.index_update();v=np.array([q.co[:] for q in b.verts]);f_=[[q.index for q in g.verts] for g in b.faces];b.free();return v,f_
def hang(v,f,under,pins,grow=.05,steps=45,stiff=14.,bending=.6,mass=.3,gravity=1.,air=1.,own=False,gap=.004,log=""):
    "under: list of (corners, faces) he wears already; pins: 0..1 for every corner"
    t0=time.time();sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=steps+5;hold=[]
    for i,(a,b) in enumerate(under):
        o=mesh("under%d"%i,a,b);o.modifiers.new("c","COLLISION");o.collision.thickness_outer=gap;o.collision.thickness_inner=.03;o.collision.cloth_friction=12.;o.collision.damping=.6;hold.append(o)
    o=mesh("cloth",v,f);g=o.vertex_groups.new(name="pin")
    for w in np.unique(np.round(pins,2)):
        if w>0:g.add(np.where(np.round(pins,2)==w)[0].tolist(),float(w),"REPLACE")
    m=o.modifiers.new("w","CLOTH");s=m.settings;s.quality=7;s.mass=mass;s.air_damping=air;s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=stiff*.5;s.bending_stiffness=bending;s.bending_damping=.6;s.tension_damping=s.compression_damping=6.;s.shrink_min=-grow;s.effector_weights.gravity=gravity
    s.vertex_group_mass="pin";s.pin_stiffness=1.;c=m.collision_settings;c.collision_quality=3;c.distance_min=gap;c.use_self_collision=own;c.self_distance_min=.004
    m.point_cache.frame_start=1;m.point_cache.frame_end=steps+5
    for i in range(1,steps+1):sc.frame_set(i)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());P=np.array([q.co[:] for q in e.data.vertices])
    for x in [o]+hold:bpy.data.objects.remove(x)
    print("cloth",log,len(v),"corners",round(time.time()-t0,1),"s, moved",np.linalg.norm(P-v,axis=1).max().round(3),flush=True);return P
class Follow:
    "how corners near a mesh go along when that mesh changes its shape"
    def __init__(s,v,f):
        s.v=np.asarray(v);s.t=np.array([[q[0],q[i],q[i+1]] for q in f for i in range(1,len(q)-1)]);s.tree=BVHTree.FromPolygons(s.v.tolist(),s.t.tolist())
    def tie(s,P):
        K=[];B=[];H=[]
        for p in P:
            co,no,i,_=s.tree.find_nearest(Vector(p));a,b,c=s.v[s.t[i]];co=np.array(co);n=np.cross(b-a,c-a);A=n@n;w=np.array([np.cross(c-b,co-b)@n,np.cross(a-c,co-c)@n,np.cross(b-a,co-a)@n])/A;K.append(i);B.append(w);H.append((np.asarray(p)-co)@(n/np.sqrt(A)))
        s.k,s.b,s.h=np.array(K),np.array(B),np.array(H);return s
    def move(s,w,N=None):
        t=s.t[s.k];n=np.cross(w[t[:,1]]-w[t[:,0]],w[t[:,2]]-w[t[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        if N is not None:n=(N[t]*s.b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        return (w[t]*s.b[...,None]).sum(1)+n*s.h[:,None],n
def normals(v,f):
    N=np.zeros_like(v)
    if len(f)>200 and max(map(len,f))==3 and min(map(len,f))==3:
        f=np.asarray(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.stack([np.bincount(f.ravel(),np.repeat(n[:,k],3),len(v)) for k in range(3)],1);return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
    for q in f:
        a=v[q];n=np.cross(a[1]-a[0],a[-1]-a[0]) if len(q)<4 else np.cross(a[2]-a[0],a[3]-a[1])
        for i in q:N[i]+=n
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
