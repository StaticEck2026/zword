"""python look.py NAME KIND W H SAMPLES stance:view ...   pictures of a skater in a plain bright room"""
import bpy,sys,time,warnings;warnings.filterwarnings("ignore")
from math import *
bpy.ops.wm.read_factory_settings(use_empty=True)
import rig
from clay import *
from mathutils import Vector
n,kind,w,h,s=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]);t=time.time();sc=bpy.context.scene;ao,S,J=rig.build(kind);print("built",round(time.time()-t,1))
r=sc.render;r.engine="CYCLES";c=sc.cycles;c.device="CPU";c.samples=s;c.use_denoising=True;c.max_bounces=4;r.resolution_x,r.resolution_y=w,h;sc.view_settings.view_transform="Khronos PBR Neutral";r.use_persistent_data=True
wd=bpy.data.worlds.new("w");sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes["Background"];bg.inputs[0].default_value=(.55,.68,.9,1);bg.inputs[1].default_value=.45
def lamp(p,e,z,col):l=bpy.data.lights.new("l","AREA");l.energy=e;l.size=z;l.color=col;o=bpy.data.objects.new("l",l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,-.2,.9))-Vector(p)).to_track_quat("-Z","Y").to_euler()
lamp((-2.6,-3.4,4.2),230,1.4,(1,.96,.9));lamp((3.4,1.6,3.6),210,1.2,(.8,.9,1));lamp((1.5,-4,1.2),40,2.5,(1,1,1))
me=bpy.data.meshes.new("floor");me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new("floor",me);sc.collection.objects.link(o);m=bpy.data.materials.new("floor");m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED");b.inputs["Base Color"].default_value=(.62,.72,.86,1);b.inputs["Roughness"].default_value=.18;me.materials.append(m)
cd=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",cd);sc.collection.objects.link(co);sc.camera=co
VW=dict(front=(-.45,.10,5.2,.86,62),back=(2.6,.16,5.2,.86,62),side=(1.45,.08,5.2,.86,62),face=(-.45,.02,1.9,None,70),feet=(-.6,.25,1.7,.2,60),hands=(-.3,.2,1.8,-1,60),chest=(-.35,.05,2.2,-2,62),spine=(2.8,.1,2.4,-2,62),game=(0.4,.55,9.,.8,85))
if n=="kp":VW.update(front=(-.45,.10,5.2,.86,58),face=(-.35,.02,2.2,None,70),hands=(-.3,.2,3.2,-1,50))
for a in sys.argv[6:]:
    st,v=a.split(":")
    if st=="rest":
        for p in ao.pose.bones:p.matrix_basis.identity()
        hd=J["head"]
    else:T=rig.solve(S,J,rig.stance(S,st));rig.pose(ao,S,J,T);hd=T["head"][1]+T["head"][0]@V(0,0,.08)
    az,el,d,z,lens=VW[v];tg=V(0,-.15,z) if z not in(None,-1,-2) else hd if z is None else (T["hand.L"][1]*.5+T["hand.R"][1]*.5 if z==-1 else hd-V(0,-.05,.35));k=S["head"]/1.735
    p=tg+V(sin(az)*cos(el),-cos(az)*cos(el),sin(el))*d;co.location=p;co.rotation_euler=Vector(tg-p).to_track_quat("-Z","Y").to_euler();cd.lens=lens;r.filepath="//v/sk/%s_%s_%s.png"%(n,st,v) if 0 else __import__("os").path.abspath("v/sk/%s_%s_%s.png"%(n,st,v));t=time.time();bpy.ops.render.render(write_still=True);print(a,round(time.time()-t,1),"s",flush=True)
