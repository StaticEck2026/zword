"""python cup.py -> app/cup.glb: the cup of the winners, our own: a bowl on a puck, two sticks for handles, on a wooden foot. Its origin is where the hands hold it."""
import bpy
from math import *
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);M={}
for n,c in(("silver",(.6,.65,.7,1)),("gold",(.8,.5,.1,1)),("wood",(.05,.03,.02,1))):M[n]=bpy.data.materials.new(n);M[n].diffuse_color=c
V=[];F=[];W=[]
def turned(pts,n=28):
    """a line turned round the middle: radius, height, material of the ring that follows"""
    k=len(V)
    for r,z,_ in pts:V.extend((r*cos(2*pi*j/n),r*sin(2*pi*j/n),z) for j in range(n))
    for i in range(len(pts)-1):
        for j in range(n):
            if pts[i][2]:a,b=k+i*n+j,k+i*n+(j+1)%n;F.append((a,b,b+n,a+n));W.append(pts[i][2])
def pipe(P,r,m,flat=1.,n=8):
    k=len(V);P=[Vector(p) for p in P]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=d.cross(Vector((0,1,0))).normalized();w=Vector((0,1,0))
        for j in range(n):a=2*pi*(j+.5)/n;V.append(tuple(p+u*cos(a)*r+w*sin(a)*r*flat))
    for i in range(len(P)-1):
        for j in range(n):a,b=k+i*n+j,k+i*n+(j+1)%n;F.append((a,a+n,b+n,b));W.append(m)
    F.append(tuple(k+j for j in range(n)));W.append(m);F.append(tuple(k+(len(P)-1)*n+j for j in reversed(range(n))));W.append(m)
w,s,g="wood","silver","gold"
turned([(0,0,w),(.150,0,w),(.150,.02,w),(.142,.05,w),(.128,.05,g),(.128,.075,g),(.120,.082,w),(.108,.125,w),(.108,.13,s),(.075,.142,s),(.040,.160,s),(.030,.20,s),(.034,.225,g),(.092,.226,g),(.096,.232,g),(.096,.262,g),(.092,.268,g),(.040,.270,s),(.048,.290,s),(.100,.330,s),(.150,.395,s),(.178,.475,s),(.186,.560,s),(.196,.590,g),(.206,.600,g),(.206,.616,g),(.190,.618,s),(.176,.560,s),(.150,.420,s),(.090,.360,s),(0,.345,None)])
for q in(1,-1):   # a stick up each side: the blade curls over the rim
    pipe([(q*.060,0,.300),(q*.150,0,.340),(q*.215,0,.430),(q*.262,0,.560),(q*.285,0,.655)],.012,s);pipe([(q*.285,0,.650),(q*.280,0,.690),(q*.245,0,.712),(q*.195,0,.716)],.022,g,.35)
me=bpy.data.meshes.new("Cup");me.from_pydata([(x,y,z-.02) for x,y,z in V],[],F);names=[w,s,g]
for n in names:me.materials.append(M[n])
for p,n in zip(me.polygons,W):p.material_index=names.index(n);p.use_smooth=n!="wood"
me.validate();o=bpy.data.objects.new("Cup",me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.mesh.remove_doubles(threshold=.0005);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode="OBJECT")
# light in the corners, as the arena has it: under the bowl it is darker
c=me.color_attributes.new("Col","BYTE_COLOR","CORNER")
for p in me.polygons:
    for l,v in zip(p.loop_indices,p.vertices):
        k=.52+.26*p.normal.z+.10*cos(6*atan2(p.normal.y,p.normal.x));c.data[l].color=(k,k,k*1.03,1)
bpy.ops.export_scene.gltf(filepath="app/cup.glb",export_vertex_color="ACTIVE",export_all_vertex_colors=True);print(len(me.polygons),"faces")
