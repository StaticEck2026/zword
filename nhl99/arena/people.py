# the people in the seats: forty figures modelled in Blender, each in four poses (sitting, sitting with something in the hands, cheering, standing with
# the arms up), rendered small and brought down to the few colours of the time. -> people.raw, 40 by 88 dots each
import bpy,math,random,os,sys
import numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); L=40; W,T=40,88; S=3; M=40.  # dots to a metre
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats={}
def mat(c,mark=False):
    k=(tuple(c),mark)
    if k not in mats:
        m=bpy.data.materials.new("m"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*[(v/255)**2.2 for v in c],1); b.inputs["Roughness"].default_value=.85; m["mark"]=mark; mats[k]=m
    return mats[k]
class Man:
    def __init__(s,o,k): s.o=np.array(o,float); s.k=k; s.v=[]; s.f=[]; s.m=[]; s.ms=[]
    def tube(s,rows,m,n=12,ends=True,power=1.):
        """rings of corners round a line: (middle, half width, half depth), the skin over them"""
        i=len(s.v); ax=None
        for j,(c,a,b) in enumerate(rows):
            c=np.array(c,float); p=np.array(rows[max(0,j-1)][0],float); q=np.array(rows[min(len(rows)-1,j+1)][0],float); d=(q-p)/max(1e-6,np.linalg.norm(q-p)); x=np.array([1.,0,0]); x=x-d*(x@d)
            if np.linalg.norm(x)<.2: x=np.array([0,-1.,0]); x=x-d*(x@d)
            x/=np.linalg.norm(x); y=np.cross(d,x)
            for t in range(n): w=t*2*math.pi/n; s.v.append(tuple(s.o+s.k*(c+x*math.cos(w)*a+y*math.sin(w)*b)))
        if m not in s.ms: s.ms.append(m)
        q=s.ms.index(m)
        for j in range(len(rows)-1):
            for t in range(n): a=i+j*n+t; b=i+j*n+(t+1)%n; s.f.append((a,b,b+n,a+n)); s.m.append(q)
        if ends: s.f.append(tuple(range(i,i+n))[::-1]); s.m.append(q); e=i+(len(rows)-1)*n; s.f.append(tuple(range(e,e+n))); s.m.append(q)
    def ball(s,c,r,m,n=12):
        c=np.array(c,float); r=np.array([r]*3 if np.isscalar(r) else r,float); s.tube([(c+np.array([0,0,r[2]*math.sin(w)]),max(.002,r[0]*math.cos(w)),max(.002,r[1]*math.cos(w))) for w in np.linspace(-math.pi/2,math.pi/2,8)],m,n)
    def bone(s,a,b,ra,rb,m): a=np.array(a,float);b=np.array(b,float); s.tube([(a+(b-a)*t,ra+(rb-ra)*t,ra+(rb-ra)*t) for t in(0,.25,.5,.75,1)],m,9)
    def done(s):
        me=bpy.data.meshes.new("man"); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in s.ms]; me.polygons.foreach_set("material_index",s.m); me.polygons.foreach_set("use_smooth",[True]*len(s.f)); ob=bpy.data.objects.new("man",me); sc.collection.objects.link(ob)
SKIN=[(232,186,156),(214,162,126),(184,132,98),(146,98,70),(104,70,50),(240,202,174),(224,172,138)]; HAIR=[(34,26,22),(74,50,32),(122,88,50),(190,158,100),(22,22,24),(140,138,136),(110,54,32),(54,38,28)]
WEAR=[(36,40,54),(96,34,38),(54,78,126),(196,190,178),(84,86,92),(58,84,62),(132,100,62),(28,28,32),(138,98,62),(112,130,154),(78,54,84),(216,216,222),(120,118,112),(50,60,88),(150,60,56),(70,64,58)]; LEGS=[(46,56,84),(34,34,40),(92,84,70),(62,68,80),(50,62,96)]
for k in range(L):
    r=random.Random(k*31+11); fan=k%20 in(0,2,5,7,9,12,15,18); white=k%20 in(4,14); kid=r.random()<.12; lady=r.random()<.45; stout=r.choice((0,0,0,.02,.04,.07)); skin=mat(r.choice(SKIN)); hair=mat(r.choice(HAIR)); w=r.choice(WEAR); legs=mat(r.choice(LEGS)); hat=r.random(); scarf=r.random()<.22; size=r.uniform(.93,1.05)*(.94 if lady else 1)*(.76 if kid else 1); lean=r.uniform(-.05,.05); turn=r.uniform(-.05,.05)
    jer=mat((205,205,205),True); coat=jer if fan else mat((226,228,232)) if white else mat(w); band=mat((236,236,238)) if fan else jer if white else mat([c*.75 for c in w]); sl=mat((206,210,216),True) if fan and r.random()<.3 else coat; shoe=mat((38,34,34)); things=r.choice(["cup","corn","none","phone","none","clap"])
    for q in range(4):
        m=Man(((k+.5)*W/M,0,(3-q)*T/M+.015),size); up=q>=2; stand=q==3; hp=.90 if stand else .47; b=hp-.47; y=0. if stand else .10
        cx=lambda z:lean*(z-b-.5)*(1 if not stand else .6)
        # legs
        for e in(-1,1):
            hx=e*.095
            if stand: m.tube([((hx,y,.90),.10,.11),((hx*1.05,y-.01,.5),.075,.08),((hx*1.1,y,.08),.055,.06)],legs); m.ball((hx*1.1,y-.07,.05),(.05,.12,.05),shoe)
            else:
                kx=e*(.13+stout+(0 if lady else .03)); m.tube([((hx,.08,.49),.10+stout*.5,.10),((kx*.9,-.20,.51),.085,.085),((kx,-.40,.50),.072,.075)],legs); m.ball((kx,-.41,.49),.076,legs); m.tube([((kx,-.41,.48),.066,.066),((kx*1.02,-.38,.08),.05,.055)],legs); m.ball((kx*1.02,-.45,.045),(.05,.12,.045),shoe)
        # body: shirt with a stripe at the hem and one over the chest
        sh=.205-.025*lady; rows=[(.42,.165+stout,.13+stout),(.52,.17+stout,.135+stout*1.2),(.64,.16+stout*.9,.125+stout),(.76,.175+stout*.5,.12+stout*.4),(.90,sh-.005,.115),(1.0,sh-.02,.10),(1.05,.12,.085),(1.085,.065,.062)]
        R=lambda a,b_:[((cx(b+z),y,b+z),rx,ry) for z,rx,ry in rows[a:b_]]
        m.tube(R(0,8),coat,14)
        if fan or white:
            m.tube([((cx(b+z),y,b+z),rx,ry) for z,rx,ry in((.475,.178+stout,.143+stout*1.1),(.535,.178+stout,.143+stout*1.15))],band,14,False)
            m.ball((cx(b+.8),y-.115-stout*.4,b+.80),(.065,.02,.07),band)
        elif r.random()<.5 and q==0 or (k%3==0 and not fan): m.tube([((cx(b+z),y-.13-stout*.8*(z<.7),b+z),.014,.01) for z in(.5,.65,.8,.95)],band,6)
        nz=b+1.10; hx=cx(nz)+turn*.5; hy=y-.03; hz=b+1.245+(.02 if up else 0); m.tube([((cx(nz),y,b+1.03),.055,.055),((hx,hy,b+1.15),.05,.052)],skin,10)
        if scarf: m.tube([((cx(nz),y-.01,b+1.03+.03*i),.10-.008*i,.095-.008*i) for i in range(3)],jer if not fan else band,12); m.tube([((cx(nz)+.05,y-.135,b+1.02),.032,.014),((cx(nz)+.055,y-.15-stout*.5,b+.80),.032,.014)],jer if not fan else band,8)
        m.ball((hx,hy,hz),(.078,.092,.112),skin,14); m.ball((hx+turn*.3,hy-.095,hz-.015),(.013,.02,.02),skin,8); m.ball((hx,hy-.03,hz-.075),(.05,.055,.04),skin,10)
        for e in(-1,1): m.ball((hx+e*.030+turn*.3,hy-.085,hz+.012),(.011,.01,.008),mat((34,26,26)),6); m.ball((hx+e*.079,hy+.005,hz-.005),(.012,.02,.028),skin,6)
        m.ball((hx+turn*.3,hy-.083,hz-.056),(.026,.012,.016 if up else .005),mat((96,34,34) if up else (150,80,74)),8)
        if hat<.24: c=coat if fan else band if white else mat(w) if r.random()<.5 else jer; m.ball((hx,hy+.005,hz+.045),(.086,.10,.085),c,12); m.tube([((hx+turn*.3,hy-.07,hz+.05),.07,.006),((hx+turn*.3,hy-.17,hz+.035),.055,.006)],c,10)
        elif hat<.42: c=jer if r.random()<.6 else mat(r.choice(WEAR)); m.ball((hx,hy+.01,hz+.04),(.088,.10,.095),c,12); m.tube([((hx,hy+.005,hz+.02+.03*i),.092,.104) for i in(0,1)],band,12,False); m.ball((hx,hy,hz+.145),.03,band,8)
        else:
            m.ball((hx,hy+.025,hz+.03),(.086,.095,.098),hair,12); m.tube([((hx,hy-.055,hz+.075),.07,.03),((hx,hy-.03,hz+.112),.05,.04)],hair,10)
        if lady:
            for e in(-1,1): m.tube([((hx+e*.07,hy+.02,hz+.05),.03,.055),((hx+e*.085,hy+.01,hz-.05),.03,.05),((hx+e*.085,hy,hz-.17),.022,.035)],hair,8)
        # arms
        def arm(e,el,ha,thing=None):
            a=(cx(b+.98)+e*(sh-.01),y,b+.975); m.ball(a,.066+stout*.3,sl,10); m.bone(a,el,.062+stout*.3,.05,sl); m.ball(el,.052,sl,9); m.bone(el,np.array(el)*.15+np.array(ha)*.85,.05,.042,sl); m.ball(ha,(.036,.036,.045),skin,9)
            if fan: mid=np.array(el)*.55+np.array(ha)*.45; m.bone(mid,mid*.75+np.array(ha)*.25,.056,.054,band)
        j=lambda v:r.uniform(-v,v)
        if q==0:
            for e in(-1,1): arm(e,(e*(sh+.055+stout),y-.02,b+.72+j(.01)),(e*(.10+j(.03)),y-.30,.57+j(.02)))
        elif q==1:
            for e in(-1,1): arm(e,(e*(sh+.045+stout),y-.05,b+.73),(e*.05+lean,y-.28-stout,b+.86+j(.03)))
            z=b+.93
            if things=="cup": m.tube([((lean,y-.32-stout,z-.07),.03,.03),((lean,y-.32-stout,z+.07),.042,.042)],mat(r.choice([(238,238,240),(206,44,44),(240,200,70)])),10)
            elif things=="corn": m.tube([((lean,y-.33-stout,z-.1),.05,.05),((lean,y-.33-stout,z+.05),.07,.07)],mat((214,50,48)),8); m.ball((lean,y-.33-stout,z+.06),(.07,.07,.04),mat((246,226,160)),9)
            elif things=="phone": m.tube([((lean,y-.33-stout,z-.03),.035,.006),((lean,y-.33-stout,z+.09),.035,.006)],mat((190,216,240)),4)
        elif q==2:
            o=r.choice((.0,.06)); 
            for e in(-1,1): arm(e,(e*(sh+.10),y-.06,b+.98+j(.05)),(e*(sh+.07+o+j(.03)),y-.12,b+1.26+j(.05)))
        else:
            for e in(-1,1): arm(e,(e*(sh+.075),y-.02,b+1.17),(e*(sh+.05+j(.05)),y-.05,b+1.44+j(.03)))
            t=r.random()
            if t<.22: m.tube([((-.30,y-.08,b+1.50),.045,.02),((.30,y-.08,b+1.50),.045,.02)],jer,8); m.tube([((-.14,y-.085,b+1.50),.048,.023),((.02,y-.085,b+1.50),.048,.023)],mat((240,240,242)),8)
            elif t<.34: m.tube([((sh+.07,y-.1,b+1.42),.075,.03),((sh+.07,y-.1,b+1.54),.07,.03)],jer,8); m.tube([((sh+.045,y-.1,b+1.52),.028,.025),((sh+.045,y-.1,b+1.66),.022,.022)],jer,8)
        m.done()
# daylight of the hall: from above and a little from the front; seen from a bit above
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; cam.ortho_scale=L*W/M; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); el=0.; co.location=(L*W/M/2,-10,2*T/M); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
for e,rx,ry in((3.1,.62,.28),(1.0,1.15,-.5)):
    l=bpy.data.lights.new("s","SUN"); l.energy=e; l.angle=.25; o=bpy.data.objects.new("s",l); o.rotation_euler=(rx,ry,0); sc.collection.objects.link(o)
sc.world=bpy.data.worlds.new("w"); sc.world.use_nodes=True; sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.60,.65,.78,1); sc.world.node_tree.nodes["Background"].inputs[1].default_value=.55
sc.render.engine="CYCLES"; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.render.film_transparent=True; sc.view_settings.view_transform="Standard"; sc.render.resolution_x=L*W*S; sc.render.resolution_y=4*T*S; sc.render.filepath=H+"/r.png"; sc.render.image_settings.color_mode="RGBA"; bpy.ops.render.render(write_still=True)
# the same once more with the shirts alone white
for m in mats.values():
    n=m.node_tree; n.nodes.clear(); e=n.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(1,1,1,1) if m["mark"] else (0,0,0,1); o=n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0],o.inputs[0])
sc.cycles.samples=1; sc.render.filepath=H+"/r2.png"; bpy.ops.render.render(write_still=True)
a=np.array(Image.open(H+"/r.png").convert("RGBA")).astype(float); b=np.array(Image.open(H+"/r2.png").convert("RGBA")).astype(float)[...,0]
h,w=4*T,L*W; f=lambda x:x.reshape(h,S,w,S,-1).mean((1,3)); al=a[...,3:]/255; c=f(a[...,:3]*al)/np.maximum(f(al),1e-3); al=f(al)[...,0]; mk=f(b[...,None])[...,0]/255/np.maximum(al,1e-3)
g=c.mean(2,keepdims=True); c=(c-g)*1.12+g; c=(c-118)*1.16+118  # a little harder, as pictures of the time were
bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.5; c=np.round((c+np.tile(bay,(h//4,w//4))[...,None]*7)/8)*8
o=np.zeros((h,w,4),'uint8'); o[...,:3]=np.clip(c,0,255); on=al>.5; o[...,3]=np.where(on,np.where(mk>.5,180,255),0)
# a thin dark rim
n=np.zeros_like(on); n[1:]|=on[:-1]; n[:,1:]|=on[:,:-1]; n[:,:-1]|=on[:,1:]; n&=~on; o[n]=(24,22,28,255); o[(o[...,3]==0)]=(40,38,44,0)
for q in range(1,4): o[q*T-1]=(40,38,44,0); o[q*T]=(40,38,44,0)
open(H+"/people.raw","wb").write(o.tobytes()); Image.fromarray(o).save(H+"/people.png"); os.remove(H+"/r.png"); os.remove(H+"/r2.png"); print("people",o.shape)
