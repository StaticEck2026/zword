"""python lineup.py build            the three skaters in two stances -> out/skaters.blend, one file each -> out/skater_KIND.blend
python lineup.py W H SAMPLES view...   pictures of them side by side on the ice of the arena: front back face ride"""
import bpy,sys,time,os,warnings;warnings.filterwarnings("ignore")
from math import *
from mathutils import Vector
KINDS=("pro","power","retro")
if sys.argv[1]=="build":
    import rig
    for k in KINDS:
        bpy.ops.wm.read_factory_settings(use_empty=True);ao,S,J=rig.build(k)
        for i,st in enumerate(("ready","stride","shoot","glide")):bpy.context.scene.frame_set(1+i*10);rig.pose(ao,S,J,rig.stance(S,st),1+i*10)
        bpy.context.scene.frame_set(1);bpy.context.scene.frame_end=31;bpy.ops.export_scene.gltf(filepath="out/skater_%s.glb"%k,export_format="GLB",export_yup=True,export_animations=True,export_frame_range=True,export_force_sampling=True,export_image_format="AUTO")
        bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("out/skater_%s.blend"%k),compress=True)
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    for st in("ready","stride"):
        for k in KINDS:
            ao,S,J=rig.build(k,False);rig.pose(ao,S,J,rig.stance(S,st));dg=bpy.context.evaluated_depsgraph_get();root=bpy.data.objects.new("%s_%s"%(k,st),None);sc.collection.objects.link(root)
            for o in list(ao.children):me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);q=bpy.data.objects.new("x",me);sc.collection.objects.link(q);q.parent=root;bpy.data.objects.remove(o)
            bpy.data.objects.remove(ao)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("out/skaters.blend"),compress=True);sys.exit()
w,h,s=map(int,sys.argv[1:4]);bpy.ops.wm.open_mainfile(filepath="out/arena.blend");sc=bpy.context.scene
with bpy.data.libraries.load("out/skaters.blend") as(a,b):b.objects=a.objects
for o in b.objects:sc.collection.objects.link(o)
r=sc.render;r.engine="CYCLES";c=sc.cycles;c.device="CPU";c.samples=s;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.max_bounces=4;c.transparent_max_bounces=12;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False;r.use_persistent_data=True;r.resolution_x,r.resolution_y=w,h;sc.view_settings.view_transform="Khronos PBR Neutral"
l=bpy.data.lights.new("key","AREA");l.energy=170;l.size=2.;o=bpy.data.objects.new("key",l);sc.collection.objects.link(o);o.location=(-3.5,-3.6,4.6);o.rotation_euler=(Vector((0,2,.9))-o.location).to_track_quat("-Z","Y").to_euler()
cd=bpy.data.cameras.new("cc");co=bpy.data.objects.new("cc",cd);sc.collection.objects.link(co);sc.camera=co;cd.clip_end=300
for vw in sys.argv[4:]:
    st="stride" if vw=="ride" else "ready";gap=dict(front=1.75,back=1.75,face=.80,ride=2.1)[vw];tw=dict(front=.35,back=pi+.45,face=.30,ride=-1.05)[vw]
    for i,k in enumerate(KINDS):
        for q in("ready","stride"):
            o=bpy.data.objects["%s_%s"%(k,q)];o.location=((i-1)*gap,2.,0) if q==st else (0,0,-40);o.rotation_euler=(0,0,tw+(0 if vw=='ride' else atan2((i-1)*gap,6.9 if vw!='face' else 3.05)*(-1 if 0 else 1)))
    a,b,f=dict(front=((.0,-4.9,1.55),(0,2,.90),42),back=((.0,-4.9,1.75),(0,2,.86),42),face=((0,-1.05,1.50),(0,2,1.30),50),ride=((.0,-5.6,1.15),(0,2,.95),40))[vw]
    co.location=a;co.rotation_euler=(Vector(b)-Vector(a)).to_track_quat("-Z","Y").to_euler();cd.lens=f;r.filepath=os.path.abspath("v/sk/line_%s.png"%vw);t=time.time();bpy.ops.render.render(write_still=True);print(vw,round(time.time()-t),"s",flush=True)
