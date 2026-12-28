"""python shot.py NAME WIDTH HEIGHT SAMPLES view...   pictures of the arena"""
import bpy,sys,time
from mathutils import Vector
V=dict(tv=((0,-33,15.5),(0,1.5,.5),26),wide=((-37,-24.5,14.6),(6,3,2.5),19),ice=((-23.5,-8.5,1.5),(3,4.0,3.6),21),bench=((-9,2.5,3.2),(4,16,1.6),24),goal=((-22,-4.4,1.7),(-28,.3,.7),30),top=((0,-24,20.6),(0,3,4),15),seat=((21,24,8.4),(-6,-4,1),18))
n,w,h,s=sys.argv[1],*map(int,sys.argv[2:5]);bpy.ops.wm.open_mainfile(filepath="out/arena.blend");sc=bpy.context.scene;r=sc.render;r.engine="CYCLES";c=sc.cycles;c.device="CPU";c.samples=s;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.max_bounces=5;c.transparent_max_bounces=16;c.diffuse_bounces=3;c.glossy_bounces=3;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4
r.use_persistent_data=True;r.resolution_x,r.resolution_y=w,h;sc.view_settings.view_transform="Khronos PBR Neutral";sc.view_settings.exposure=0.
cd=bpy.data.cameras.new("c");o=bpy.data.objects.new("c",cd);sc.collection.objects.link(o);sc.camera=o;cd.clip_end=300
for v in sys.argv[5:]:
    a,b,f=V[v];o.location=a;o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat("-Z","Y").to_euler();cd.lens=f;r.filepath="//../v/%s_%s.png"%(n,v);t=time.time();bpy.ops.render.render(write_still=True);print(v,round(time.time()-t),"s",flush=True)
