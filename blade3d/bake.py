"""The light of the pictures, worked out once and kept in the corners of the faces: out/arena.glb, out/seat.glb, out/seats.bin"""
import bpy,json,time,struct,sys,numpy as np
from math import *
bpy.ops.wm.open_mainfile(filepath="out/arena.blend");sc=bpy.context.scene;sc.render.engine="CYCLES";c=sc.cycles;c.device="CPU";c.samples=int(sys.argv[1]) if len(sys.argv)>1 else 128;c.max_bounces=4;c.diffuse_bounces=3;c.sample_clamp_indirect=3
S=json.load(open("out/seats.json"))["seats"]
# one small face where each head will be, to ask how light it is there
v=[];f=[]
for x,y,z,a,*_ in S:
    c_,n=cos(a),sin(a);o=len(v)
    for u,w,h in((-.32,-.15,.80),(-.32,.15,.80),(-.12,.15,.98),(-.12,-.15,.98)):v.append((x+u*c_-w*n,y+u*n+w*c_,z+h))
    f.append((o+3,o+2,o+1,o))
me=bpy.data.meshes.new("Heads");me.from_pydata(v,[],f);P=bpy.data.objects.new("Heads",me);sc.collection.objects.link(P);me.materials.append(bpy.data.materials["concrete"]);P.visible_diffuse=False;P.visible_shadow=False;P.visible_glossy=False
for n in('BoardTrim','SafetyNet'):q=bpy.data.objects[n];q.visible_shadow=False;q.visible_diffuse=False
def bake(o):
    if "light" not in o.data.color_attributes:o.data.color_attributes.new("light","FLOAT_COLOR","CORNER")
    o.data.color_attributes.active_color=o.data.color_attributes["light"];bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type="DIFFUSE",pass_filter={"DIRECT","INDIRECT"},target="VERTEX_COLORS",use_clear=True)
    n=len(o.data.loops);a=np.zeros(n*4,"f4");o.data.color_attributes["light"].data.foreach_get("color",a);return a.reshape(-1,4)
t=time.time();N=[o.name for o in bpy.data.objects if o.type=="MESH" and o.name!="s" and not o.name.startswith("s.") and o.name!="Ice"]
for n in N:
    o=bpy.data.objects[n];a=bake(o);print("bake",n,round(time.time()-t),a[:,:3].mean(0).round(2),a[:,:3].max().round(2),flush=True)
    if n!="Heads":
        # kept in half, so that twice as light as white still fits; the same corner looks the same in all faces that lie flat together
        l=np.zeros(len(o.data.loops),"i4");o.data.loops.foreach_get("vertex_index",l);nr=np.zeros(len(o.data.loops)*3,"f4");o.data.corner_normals.foreach_get("vector",nr);nr=nr.reshape(-1,3).round(1);co=np.zeros(len(o.data.vertices)*3,"f4");o.data.vertices.foreach_get("co",co);co=co.reshape(-1,3)[l].round(2)
        k=np.concatenate([co,nr],1);_,i=np.unique(k,axis=0,return_inverse=True);i=i.ravel();m=np.zeros((i.max()+1,3));np.add.at(m,i,a[:,:3]);cnt=np.bincount(i)[:,None];a[:,:3]=(m/cnt)[i]
        a[:,:3]=(a[:,:3]/2).clip(0,1);a[:,3]=1;o.data.color_attributes["light"].data.foreach_set("color",a.ravel())
    else:H=a.reshape(-1,4,4)[...,:3].mean(1)
with open("out/seats.bin","wb") as q:
    q.write(struct.pack("<i",len(S)))
    for s,h in zip(S,H):q.write(struct.pack("<7f4B",*s[:4],*h,*[int(k)&255 for k in(s[4],s[5],s[6],0)]))
bpy.data.objects.remove(P)
seat=next(o for o in bpy.data.objects if o.name=="s").data
for o in [o for o in bpy.data.objects if o.name=="s" or o.name.startswith("s.")]:bpy.data.objects.remove(o)
for l in [o for o in bpy.data.objects if o.type=="LIGHT"]:bpy.data.objects.remove(l)
kw=dict(export_format="GLB",export_yup=True,export_apply=False,export_cameras=False,export_lights=False,export_vertex_color="ACTIVE",export_image_format="NONE")
bpy.ops.export_scene.gltf(filepath="out/arena.glb",**kw)
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
sc.world.node_tree.nodes["Background"].inputs[0].default_value=(1,1,1,1);sc.world.node_tree.nodes["Background"].inputs[1].default_value=1
for name,data in(("seat",seat),("seatfar",bpy.data.meshes["SeatFar"])):
    o=bpy.data.objects.new(name,data);sc.collection.objects.link(o)
    # with its neighbours, so that it gets dark between them
    B=[]
    for y in(-1.12,-.56,.56,1.12):b=bpy.data.objects.new("n",data.copy());b.location=(0,y,0);sc.collection.objects.link(b);B.append(b)
    a=bake(o);a[:,:3]=a[:,:3].clip(0,1);a[:,3]=1;o.data.color_attributes["light"].data.foreach_set("color",a.ravel());print(name,a[:,:3].mean(0))
    for b in B:bpy.data.objects.remove(b)
    bpy.ops.object.select_all(action="SELECT");bpy.ops.export_scene.gltf(filepath="out/%s.glb"%name,**kw);bpy.data.objects.remove(o)
print("done",round(time.time()-t))
