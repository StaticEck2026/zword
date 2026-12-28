"""python machine.py -> app/machine.glb: the machine that makes the ice new, our own: a big snow bin in front, the driver high up behind it,
the sledge with the warm water at the back. x is ahead, z up; wheels and steering wheel are parts of their own so that the game can turn them."""
import bpy,bmesh
import numpy as np
from math import *
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True);MATS={};OBJ={}
def M(n):
    if n not in MATS:MATS[n]=bpy.data.materials.new(n)
    return MATS[n]
def put(part,b,mat,smooth=False):
    if part not in OBJ:OBJ[part]=(bmesh.new(),[])
    B,ml=OBJ[part];
    if mat not in ml:ml.append(mat)
    me=bpy.data.meshes.new("t");b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();k=len(B.faces);B.from_mesh(me);B.faces.ensure_lookup_table()
    for f in B.faces[k:]:f.material_index=ml.index(mat);f.smooth=smooth
def bev(b,r,n=2):
    if r>0:bmesh.ops.bevel(b,geom=[e for e in b.edges if e.calc_face_angle(0)>.35],offset=r,segments=n,profile=.5,affect="EDGES",clamp_overlap=True)
def slab(part,P,y0,y1,mat,r=.03,n=2,cut=.45):
    "a side view (x,z) made thick from y0 to y1"
    b=bmesh.new();a=[b.verts.new((x,y0,z)) for x,z in P];c=[b.verts.new((x,y1,z)) for x,z in P];b.faces.new(a);b.faces.new(c[::-1]);k=len(P)
    for i in range(k):b.faces.new((a[i],a[(i+1)%k],c[(i+1)%k],c[i]))
    bev(b,r,n);put(part,b,mat)
def box(part,c,s,mat,r=.015,turn=None):
    b=bmesh.new();bmesh.ops.create_cube(b,size=1.);bmesh.ops.transform(b,matrix=Matrix.Diagonal((*s,1)),verts=b.verts);bev(b,r,1)
    m=Matrix.Translation(c)
    if turn:m=m@Matrix.Rotation(turn[0],4,turn[1])
    bmesh.ops.transform(b,matrix=m,verts=b.verts);put(part,b,mat)
def turned(part,c,axis,pts,mat,n=22):
    "rings (radius, along the axis) round an axis"
    b=bmesh.new();q=Vector((0,0,1)).rotation_difference(Vector(axis)).to_matrix();R=[[b.verts.new(Vector(c)+q@Vector((r*cos(2*pi*j/n),r*sin(2*pi*j/n),h))) for j in range(n)] for r,h in pts]
    for u,w in zip(R,R[1:]):
        for j in range(n):b.faces.new((u[j],u[(j+1)%n],w[(j+1)%n],w[j]))
    b.faces.new(R[0][::-1]);b.faces.new(R[-1]);put(part,b,mat,True)
def pipe(part,P,r,mat,n=8):
    P=[Vector(p) for p in P];b=bmesh.new();R=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=d.cross(Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))).normalized();w=d.cross(u);R.append([b.verts.new(p+u*cos(2*pi*j/n)*r+w*sin(2*pi*j/n)*r) for j in range(n)])
    for u,w in zip(R,R[1:]):
        for j in range(n):b.faces.new((u[j],u[(j+1)%n],w[(j+1)%n],w[j]))
    b.faces.new(R[0][::-1]);b.faces.new(R[-1]);put(part,b,mat,True)
B="Machine"
# ---- frame, bin, deck
slab(B,[(-1.72,.36),(1.72,.36),(1.86,.52),(1.86,.80),(-1.72,.80)],-.62,.62,"mdark",.03)
slab(B,[(1.72,.78),(1.98,1.02),(1.94,1.56),(1.50,1.98),(-.36,1.98),(-.36,.78)],-.86,.86,"mblue",.07,3)
for s in(1,-1):
    y=s*.862;slab(B,[(-.34,1.06),(1.86,1.06),(1.84,1.56),(-.34,1.56)],y-.012,y+.012,"mwhite",.006,1);slab(B,[(-.34,1.60),(1.80,1.60),(1.74,1.67),(-.34,1.67)],y-.012,y+.012,"mred",.004,1);slab(B,[(-.34,.95),(1.88,.95),(1.88,1.02),(-.34,1.02)],y-.012,y+.012,"mred",.004,1)
    # two sticks crossed over a puck
    for t in(1,-1):
        c=Vector((.76,s*.880,1.31));box(B,c+Vector((0,0,.02)),(.62,.010,.038),"mdark",.004,(t*.62,"Y"));d=Vector((-.30*cos(.62)*t,0,.0));e=c+Vector((t*-.262,0,-.165));box(B,e+Vector((t*-.055,0,-.012)),(.15,.012,.052),"mdark",.004,(t*.12,"Y"))
    turned(B,(.76,s*.874,1.175),(0,s,0),[(.070,0),(.070,.016),(.055,.020)],"mdark",18)
    pipe(B,[(-1.70,s*.74,.90),(-1.70,s*.74,1.50),(-1.62,s*.74,1.56),(-.52,s*.74,1.62),(-.40,s*.74,1.60)],.024,"msilver");pipe(B,[(-1.05,s*.74,.90),(-1.05,s*.74,1.59)],.020,"msilver")
    turned(B,(1.955,s*.58,1.22),(1,0,.04),[(.115,-.03),(.115,.030),(.095,.045)],"msilver");turned(B,(1.962,s*.58,1.22),(1,0,.04),[(.090,.0),(.090,.045),(.06,.052)],"mlamp")
    box(B,(-1.71,s*.62,.70),(.05,.16,.10),"mback",.01);slab(B,[(-.62,.44),(-.30,.44),(-.30,.50),(-.62,.50)],s*.62,s*.92,"msilver",.008,1)
    pipe(B,[(-1.55,s*.42,.80),(-1.78,s*.42,.60),(-1.86,s*.42,.40)],.035,"msilver")
slab(B,[(1.80,1.13),(1.99,1.13),(1.965,1.48),(1.80,1.48)],-.40,.40,"mwhite",.02);
for k in range(5):box(B,(1.985-.006*k*.6,0,1.17+k*.065),(.018,.72,.020),"mdark",.004)
slab(B,[(1.78,.44),(2.02,.44),(2.02,.62),(1.78,.62)],-.80,.80,"mdark",.04)
slab(B,[(-.24,1.96),(1.42,1.96),(1.42,2.02),(-.24,2.02)],-.68,.68,"mwhite",.02);pipe(B,[(.10,-.70,2.05),(1.20,-.70,2.05)],.022,"msilver");pipe(B,[(.10,.70,2.05),(1.20,.70,2.05)],.022,"msilver")
slab(B,[(-1.74,.76),(-.34,.76),(-.34,.92),(-1.74,.92)],-.84,.84,"mblue",.025);slab(B,[(-1.60,.915),(-.42,.915),(-.42,.93),(-1.60,.93)],-.66,.66,"mdark",.004,1)
for s in(1,-1):slab(B,[(-1.52,.52),(-1.36,.80),(-.62,.80),(-.46,.52),(-.46,.60),(-.58,.86),(-1.40,.86),(-1.52,.60)],s*.66,s*.95,"mblue",.012,1);slab(B,[(.52,.52),(.68,.76),(1.42,.76),(1.58,.52),(1.58,.60),(1.46,.82),(.64,.82),(.52,.60)],s*.66,s*.95,"mblue",.012,1)
# ---- seat, console
slab(B,[(-1.55,.92),(-1.02,.92),(-1.02,1.10),(-1.55,1.10)],-.26,.26,"mdark",.02);slab(B,[(-1.56,1.10),(-.96,1.10),(-.94,1.20),(-1.56,1.215)],-.30,.30,"mseat",.035,3);slab(B,[(-1.70,1.18),(-1.56,1.18),(-1.62,1.74),(-1.74,1.72)],-.29,.29,"mseat",.045,3)
slab(B,[(-.58,.92),(-.34,.92),(-.34,1.72),(-.44,1.72),(-.60,1.50)],-.50,.50,"mdark",.03);slab(B,[(-.585,1.53),(-.455,1.715),(-.445,1.70),(-.575,1.515)],-.40,.40,"mwhite",.002,1)
for y,c in((-.28,"mred"),(-.16,"mred"),(.18,"msilver"),(.30,"mseat")):turned(B,(-.52,y,1.63),(-.8,0,.57),[(.030,0),(.030,.03),(.018,.045)],c,12)
pipe(B,[(-.50,0,1.56),(-.70,0,1.70)],.030,"msilver")
for y in(-.42,.42):pipe(B,[(-.60,y,1.36),(-.74,y,1.50)],.014,"msilver");turned(B,(-.745,y,1.505),(-.7,0,.7),[(.012,-.02),(.032,0),(.012,.03)],"mred",12)
pipe(B,[(-1.70,.60,1.50),(-1.70,.60,2.28)],.018,"msilver");turned(B,(-1.70,.60,2.28),(0,0,1),[(.075,0),(.075,.02),(.066,.03)],"mdark",16)
turned("Beacon",(-1.70,.60,2.31),(0,0,1),[(.062,0),(.062,.09),(.045,.125),(.02,.135)],"mbeacon",16)
# ---- the sledge: knife, water, cloth
slab(B,[(-1.50,.09),(-1.50,.40),(-1.92,.46),(-2.16,.34),(-2.20,.09)],-1.04,1.04,"mwhite",.03);slab(B,[(-1.56,.20),(-1.56,.30),(-2.10,.30),(-2.16,.20)],-1.052,1.052,"mblue",.006,1);slab(B,[(-1.49,.022),(-1.49,.10),(-2.21,.10),(-2.21,.022)],-1.06,1.06,"msilver",.01,1)
slab(B,[(-2.20,.10),(-2.19,.14),(-2.36,.035),(-2.36,.012),(-2.22,.012)],-1.03,1.03,"mcloth",.006,1)
for s in(1,-1):slab(B,[(-1.44,.03),(-1.44,.38),(-1.92,.50),(-2.24,.36),(-2.26,.03)],s*1.04,s*1.09,"mblue",.015,1)
# ---- wheels, each about its own middle
for k,(x,s) in enumerate(((1.05,1),(1.05,-1),(-.99,1),(-.99,-1))):
    n="Wheel%d"%k;turned(n,(0,-s*.14,0),(0,s,0),[(.22,0),(.33,0),(.365,.04),(.365,.24),(.33,.28),(.23,.28),(.215,.25)],"mtyre",26);turned(n,(0,-s*.14,0),(0,s,0),[(.21,.02),(.215,.255),(.17,.225),(.08,.225),(.07,.27),(.03,.275)],"msilver",20)
    for j in range(5):a=2*pi*j/5;turned(n,(.125*cos(a),s*.085,.125*sin(a)),(0,s,0),[(.022,0),(.022,.022),(.014,.027)],"mdark",8)
    for j in range(13):a=2*pi*j/13;box(n,(.362*cos(a),s*.0,.362*sin(a)),(.022,.20,.05),"mtyre",.004,(-a,"Y"))
# ---- steering wheel, about its own middle, turned by the game about z
b=bmesh.new();R=[]
for i in range(24):
    a=2*pi*i/24;R.append([b.verts.new(((.205+.020*cos(2*pi*j/8))*cos(a),(.205+.020*cos(2*pi*j/8))*sin(a),.020*sin(2*pi*j/8))) for j in range(8)])
for i in range(24):
    for j in range(8):b.faces.new((R[i][j],R[(i+1)%24][j],R[(i+1)%24][(j+1)%8],R[i][(j+1)%8]))
put("Steer",b,"mdark",True)
for a in(0,2.1,-2.1):pipe("Steer",[(0,0,-.03),(.19*cos(a),.19*sin(a),0)],.015,"msilver",6)
turned("Steer",(0,0,-.05),(0,0,1),[(.05,0),(.05,.04),(.03,.055)],"mdark",12)
AT={"Steer":(-.72,0,1.735),**{"Wheel%d"%k:(x,s*.80,.368) for k,(x,s) in enumerate(((1.05,1),(1.05,-1),(-.99,1),(-.99,-1)))}};TILT={"Steer":Matrix.Rotation(-.62,4,"Y")}
objs=[]
for n,(b,ml) in OBJ.items():
    for _ in range(3):  # light is kept in the corners: long edges get some more
        e=[e for e in b.edges if e.calc_length()>.34]
        if e and n==B:bmesh.ops.subdivide_edges(b,edges=e,cuts=1,use_grid_fill=False)
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]);me=bpy.data.meshes.new(n);b.to_mesh(me);b.free()
    for m in ml:me.materials.append(M(m))
    o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.matrix_world=Matrix.Translation(AT.get(n,(0,0,0)))@TILT.get(n,Matrix());objs.append(o)
bpy.context.view_layer.update();V=[];F=[]
for o in objs:k=len(V);V+=[tuple(o.matrix_world@v.co) for v in o.data.vertices];F+=[[k+i for i in p.vertices] for p in o.data.polygons]
k=len(V);V+=[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)];F.append([k,k+1,k+2,k+3]);tree=BVHTree.FromPolygons(V,F);i=np.arange(40)+.5;r=np.sqrt(i/40);a=pi*(1+5**.5)*i;rays=np.c_[r*np.cos(a),r*np.sin(a),np.sqrt(1-i/40)];n_=0
for o in objs:
    me=o.data;c=me.color_attributes.new("Col","BYTE_COLOR","CORNER");R=o.matrix_world.to_3x3();me.calc_loop_triangles();cn=[q.vector.copy() for q in me.corner_normals];memo={};n_+=len(me.loop_triangles)
    for p in me.polygons:
        for l in p.loop_indices:
            v=me.loops[l].vertex_index;n=(R@cn[l]).normalized();key=(v,tuple(round(x,1) for x in n))
            if key not in memo:
                t=n.cross(Vector((0,0,1)) if abs(n.z)<.9 else Vector((1,0,0))).normalized();w=n.cross(t);q=o.matrix_world@me.vertices[v].co+n*.012;s=0.
                for x,y,z in rays:
                    h=tree.ray_cast(q,t*x+w*y+n*z,1.1)[3]
                    if h is None:s+=1
                    elif (t*x+w*y+n*z).z<-.3:s+=.55   # the bright ice
                    else:s+=.12+.5*h/1.1
                k=s/len(rays);memo[key]=(.20+.80*k**1.2)*(.40+.13*n.z+.05*n.y)
            k=min(1.,memo[key]);c.data[l].color=(k,k,min(1,k*1.03),1)
    o.select_set(True)
bpy.context.view_layer.objects.active=objs[0];bpy.ops.export_scene.gltf(filepath="app/machine.glb",export_vertex_color="ACTIVE",export_all_vertex_colors=True);print(n_,"triangles")
