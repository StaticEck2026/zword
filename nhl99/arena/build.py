# the arena, built in Blender: lower bowl, suites, balcony with boards of light, steep upper bowl, roof with beams and lamps, the cube
# measures are the game's: the boards are 168 high, the ice is 4080 by 9600 with corners of 960; y is up, the blender scene stands on z
import bpy,bmesh,sys,math,random,struct
import numpy as np
random.seed(7)
TREAD,RISER,BACK,PAN,STEP,SUITE,UNDER,DOOR,WALL,DECK,BEAM,LAMP,GLASS,CASE,RAIL=range(15); LIGHT,SCREEN,GLOW,BELLY=20,21,22,23
HX,HZ,RC=2040.,4800.,960.
V=[];F=[]  # F: corner numbers, tile, uv per corner, brightness per corner
def quad(p,t,uv,k=1.,two=False):
    i=len(V); V.extend(p); k=k if isinstance(k,(list,tuple)) else [k]*4; F.append(((i,i+1,i+2,i+3),t,uv,k,two))
def rect(u0,v0,u1,v1): return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
# stations round the rink: a place on the ring for distance d is given by (kind, value)
LZ=[-3840,-2320,-800,800,2320,3840]; SX=[-1080,-310,310,1080]; W3=[0,math.pi/6,math.pi/3,math.pi/2]
def at(st,d):
    k,a=st
    if k==0: return (HX+d,a)
    if k==1: c=math.cos(a);s=math.sin(a); return (1080+(RC+d)*c,3840+(RC+d)*s)
    if k==2: return (a,HZ+d)
    if k==3: c=math.cos(a);s=math.sin(a); return (-1080-(RC+d)*s,3840+(RC+d)*c)
    if k==4: return (-HX-d,a)
    if k==5: c=math.cos(a);s=math.sin(a); return (-1080-(RC+d)*c,-3840-(RC+d)*s)
    if k==6: return (a,-HZ-d)
    c=math.cos(a);s=math.sin(a); return (1080+(RC+d)*s,-3840-(RC+d)*c)
S=[]  # sections: stations from one aisle to the next
def split(k,a,b,n): return [(k,a+(b-a)*i/n) for i in range(n+1)]
for a,b in zip(LZ,LZ[1:]): S.append(split(0,a,b,1))
for a,b in zip(W3,W3[1:]): S.append(split(1,a,b,3))
for a,b in zip(SX[::-1],SX[::-1][1:]): S.append(split(2,a,b,1))
for a,b in zip(W3,W3[1:]): S.append(split(3,a,b,3))
for a,b in zip(LZ[::-1],LZ[::-1][1:]): S.append(split(4,a,b,1))
for a,b in zip(W3,W3[1:]): S.append(split(5,a,b,3))
for a,b in zip(SX,SX[1:]): S.append(split(6,a,b,1))
for a,b in zip(W3,W3[1:]): S.append(split(7,a,b,3))
def tun(s): return (s[0][0]==4 and abs(s[0][1])==800 and abs(s[1][1])==800) or (s[0][0]==6 and abs(s[0][1])==310 and abs(s[1][1])==310)
def P(st,d,y): x,z=at(st,d); return (x,y,z)
def L(a,b): return math.dist(a,b)
A=78.  # half an aisle
def move(st,d,q):  # shifts a station along the ring by q (for the aisles)
    x,z=at(st,d); k=st[0]
    if k in(0,2,4,6): return None
# a row's corner points, with room for the aisles left at both ends
def pts(s,d,y,cut):
    p=[np.array(P(st,d,y)) for st in s]; u=p[1]-p[0]; p[0]=p[0]+u/np.linalg.norm(u)*cut; u=p[-2]-p[-1]; p[-1]=p[-1]+u/np.linalg.norm(u)*cut; return p
def strip(a,b,t,w,v0,v1,ka,kb,two=False):
    u=0
    for i in range(len(a)-1):
        n=L(a[i],a[i+1])/w; quad([tuple(a[i]),tuple(a[i+1]),tuple(b[i+1]),tuple(b[i])],t,[(u,v0),(u+n,v0),(u+n,v1),(u,v1)],[ka,ka,kb,kb],two); u+=n
people=[]; SL=418.; MID=[(4,590),(4,-590)]
def rows(n,d0,y0,dep,rise,start,bright,fill,doors=()):
    y=y0;d=d0;R_=[]
    for r in range(n): R_.append((d,y,rise(r))); y+=rise(r); d+=dep
    # behind the benches there are seats as well, between the two stairways that lead down to them
    for si,s,first,last in [(i,s,start(s),n) for i,s in enumerate(S)]+[(-1,MID,0,10)]*(y0<100):
        for r,(d,y,h) in enumerate(R_[:last]):
            if r<first: continue
            k=bright(r/n); dn=d+dep; prev=R_[r-1][1] if r>first else (y0-60 if first==0 else SL)
            door=si in doors and 2<=r<=5
            f0=pts(s,d,y,0 if r==first else A); fd=pts(s,d,prev,0 if r==first else A)
            strip(f0,fd,RISER,256,0,min(1,(y-prev)/90),k*.95,k*.62)
            strip(pts(s,dn,y,A),pts(s,d,y,A),TREAD,256,0,1,k*.5,k*.95)
            # seats: backs at the rear of the row, pans before them
            bk=d+dep*.80; wid=L(pts(s,bk,y,A)[0],pts(s,bk,y,A)[-1]) if len(s)==2 else sum(L(a,b) for a,b in zip(pts(s,bk,y,A),pts(s,bk,y,A)[1:])); ns=max(1,round(wid/84))
            a=pts(s,bk+14,y+118,A+6); b=pts(s,bk,y+22,A+6); m=sum(L(p,q) for p,q in zip(a,a[1:])); tw=m/ns*4
            if not door:
                strip(a,b,BACK,tw,0,1,k*1.05,k*.7,True); strip(pts(s,bk,y+50,A+6),pts(s,bk-44,y+54,A+6),PAN,tw,.1,.9,k*.6,k,True)
            # people
            cum=[0]
            for p,q in zip(b,b[1:]): cum.append(cum[-1]+L(p,q))
            for i in range(ns):
                g=cum[-1]*(i+.5)/ns; j=max(0,min(len(b)-2,int(np.searchsorted(cum,g))-1)); w=(g-cum[j])/(cum[j+1]-cum[j]); q=b[j]*(1-w)+b[j+1]*w
                if door and abs(g-cum[-1]/2)<330: continue
                if random.random()<fill(r/n): people.append((q[0]+random.uniform(-5,5),y,q[2]+random.uniform(-5,5),random.randrange(40),random.randrange(256),k))
            if door and r>=2:
                c=[np.array(P(st,bk,0)) for st in s]
                for a_,b_ in((.0,-330),(1.,330)):
                    pass
            # the stairs at both ends: two steps a row
            if r>first:
                for e in(0,-1):
                    g0=np.array(P(s[e],d,0)); g1=np.array(P(s[e],dn,0)); p0=pts(s,d,0,A)[e]; p1=pts(s,dn,0,A)[e]
                    for q in(0,1):
                        t0=g0+(g1-g0)*q/2; t1=g0+(g1-g0)*(q+1)/2; i0=p0+(p1-p0)*q/2; i1=p0+(p1-p0)*(q+1)/2; yt=prev+(y-prev)*(q+1)/2; yb=prev+(y-prev)*q/2; w=lambda v,yy:(v[0],yy,v[2])
                        o=[w(t0,yt),w(i0,yt),w(i1,yt),w(t1,yt)]; z=[w(t0,yb),w(i0,yb),w(i0,yt),w(t0,yt)]; U=[(0,1),(.6,1),(.6,0),(0,0)]
                        quad(o,STEP,U,[k*1.15]*2+[k*.9]*2,True); quad(z,STEP,[(0,.7),(.6,.7),(.6,.1),(0,.1)],[k*.45]*2+[k*.7]*2,True)
            else:
                # a landing before the first row
                for e in(0,-1):
                    g0,g1,i0,i1=[np.array(v) for v in(P(s[e],d,y),P(s[e],dn,y),pts(s,d,y,A)[e],pts(s,dn,y,A)[e])]; quad([tuple(v) for v in(g0,i0,i1,g1)],STEP,[(0,1),(.6,1),(.6,0),(0,0)],[k*1.05]*2+[k*.9]*2,True)
        # a door half way up with a lit passage
        if si in doors:
            r=2; d,y,_=R_[r]; d2,y2,_=R_[6]; c0=np.array(P(s[0],d,0)); c1=np.array(P(s[-1],d,0)); m=(c0+c1)/2; u=(c1-c0)/np.linalg.norm(c1-c0); e0=np.array(P(s[0],d2,0)); e1=np.array(P(s[-1],d2,0)); m2=(e0+e1)/2; k=bright(.3)
            w=lambda v,yy:(v[0],yy,v[2]); a,b=m-u*190,m+u*190; a2,b2=m2-u*190,m2+u*190; top=y2+6
            quad([w(a,top),w(b,top),w(b,y),w(a,y)],DOOR,rect(0,0,1,1),1.15,True); quad([w(a,top),w(a2,top),w(a2,y2-8),w(a,y)],WALL,rect(0,0,2,1),k,True); quad([w(b,top),w(b2,top),w(b2,y2-8),w(b,y)],WALL,rect(0,0,2,1),k*.8,True)
            quad([w(a2,top),w(b2,top),w(b,top),w(a,top)],TREAD,rect(0,0,2,2),k,True); quad([w(a,top+110),w(b,top+110),w(b,top),w(a,top)],GLASS,rect(0,0,3,1),k*1.1,True)
    return R_
low=rows(20,200,58,125,lambda r:34+1.5*r,lambda s:10 if tun(s) else 0,lambda t:1.08-.42*t,lambda t:.95)
dl=200+20*125; yl=low[-1][1]+low[-1][2]
ring=[st for s in S for st in s[:-1]]; ring.append(ring[0])
def around(d0,y0,d1,y1,t,w,v0,v1,k0,k1,two=True):
    if t==LIGHT: m=sum(L(P(a,d0,0),P(b,d0,0)) for a,b in zip(ring,ring[1:])); w=m/max(1,round(m/(abs(y0-y1)*32)))
    strip([np.array(P(st,d0,y0)) for st in ring],[np.array(P(st,d1,y1)) for st in ring],t,w,v0,v1,k0,k1,two)
# over the tunnels: a slab and its front, a floor in them, walls down to it at both sides
for s in S:
    if not tun(s): continue
    d=low[10][0]; bench=s[0][0]==4; near=900 if bench else 160
    for q in ([split(4,-800,-590,1)[::-1],split(4,590,800,1)[::-1]] if bench else [s]):
        a=pts(q,near,SL,0); b=pts(q,d,SL,0); strip(b,a,TREAD,256,0,3,.7,.9,True); strip(pts(q,200,0,0),pts(q,d,0,0),UNDER,256,0,1,.5,.2,True)
        if bench: strip(a,pts(q,near,0,0),WALL,256,0,1,.35,.2,True)
        else: strip(a,pts(q,near,SL-15,0),WALL,256,0,.2,.9,.6,True); strip(pts(q,172,SL+110,0),pts(q,172,SL,0),GLASS,256,0,1,1.1,1.,True)
        for e in(0,-1):
            for r in range(11): d0,y,_=low[r]; top=SL if d0+125>near else y+6; quad([P(q[e],d0,top),P(q[e],d0+125,top),P(q[e],d0+125,-4),P(q[e],d0,-4)],WALL,rect(r,0,r+1,2),[.7,.7,.4,.4],True)
# between the boards and the first row
around(0,0,200,0,TREAD,256,0,1.5,.42,.5)
# a gangway above the last row, the suites with a counter, two rows of chairs inside the balcony
around(dl+190,yl,dl,yl,TREAD,256,0,1,.45,.7); around(dl+190,yl+560,dl+190,yl,SUITE,520,0,1,1.25,1.05)
yb=yl+560; db=dl-330
around(dl+190,yb,db,yb,UNDER,420,0,2,.8,1.)
around(db,yb+250,db,yb,LIGHT,1,0,1,1,1); around(db+10,yb+268,db,yb+250,CASE,512,0,.15,1.3,1.3); around(db,yb,db+14,yb-22,CASE,512,.85,1,.9,.6)
around(db+12,yb+372,db+12,yb+264,GLASS,240,0,1,1.1,1.1)
doors={1,3,10,12,15,17,24,26} ; doors={i for i,s in enumerate(S) if s[0][0] in(0,4) and i%2==(1 if s[0][0]==0 else 1)}|{i for i,s in enumerate(S) if s[0][0] in(1,3,5,7) and abs(s[0][1]-math.pi/6)<.01}
up=rows(13,db+30,yb+256,125,lambda r:92+2.2*r,lambda s:0,lambda t:.66-.24*t,lambda t:.86,doors)
du=db+30+13*125; yu=up[-1][1]+up[-1][2]
around(du+260,yu,du,yu,TREAD,256,0,2,.25,.36); around(du+260,yu+620,du+260,yu,SUITE,620,0,1,.62,.5); around(du+250,yu+760,du+250,yu+620,LIGHT,1,0,1,.9,.9)
around(du+260,7000,du+260,yu+760,WALL,512,0,5,.5,.9)
TOP=len(F)
# roof
top=7000; n=10
for i in range(-9,9):
    for j in range(-12,12): x0,x1,z0,z1=i*800,(i+1)*800,j*800,(j+1)*800; quad([(x0,top,z0),(x1,top,z0),(x1,top,z1),(x0,top,z1)],DECK,rect(0,0,2,2),.75,True)
def truss(a,b,h,y):
    a=np.array(a,float);b=np.array(b,float); n=np.linalg.norm(b-a)/h; quad([(a[0],y+h,a[1]),(b[0],y+h,b[1]),(b[0],y,b[1]),(a[0],y,a[1])],BEAM,rect(0,0,round(n),1),.95,True)
for z in range(-6400,6401,1600):
    for o in(-90,90): truss((-6400,z+o),(6400,z+o),520,5900)
for x in(-3200,-1600,1600,3200):
    for o in(-70,70): truss((x+o,-8800),(x+o,8800),420,6000)
# lamps over the ice, tilted in; gangways between them
for x in(-2400,2400):
    for z in range(-5600,5601,800):
        s=-1 if x>0 else 1; quad([(x-170*s,5560,z-250),(x-170*s,5560,z+250),(x+150*s,5400,z+250),(x+150*s,5400,z-250)],LAMP,rect(0,0,2,1),1.3,True); quad([(x-170*s,5640,z-250),(x-170*s,5640,z+250),(x-170*s,5560,z+250),(x-170*s,5560,z-250)],CASE,rect(0,0,1,.3),1.,True)
        quad([(x+150*s,5400,z-250),(x+150*s,5400,z+250),(x-170*s,5640,z+250),(x-170*s,5640,z-250)],CASE,rect(0,0,1,1),.7,True)
# the cube: four big curved screens, a ring of light above and below, pictures underneath, hung on four cables
def ringbox(w,l,c):
    o=[]
    for sx,sz in((1,1),(-1,1),(-1,-1),(1,-1)):
        q=[(w-c,l),(w-c*.3,l-c*.3),(w,l-c)] if sx*sz<0 else [(w,l-c),(w-c*.3,l-c*.3),(w-c,l)]
        o+=[(sx*a,sz*b) for a,b in q]
    return o
def belt(o,y0,y1,t,i0=1.,i1=1.,k=1.,uvw=256):
    u=0
    for a,b in zip(o,o[1:]+o[:1]):
        n=math.dist(a,b)/(abs(y1-y0)*32 if t==LIGHT else uvw); quad([(a[0]*i1,y1,a[1]*i1),(b[0]*i1,y1,b[1]*i1),(b[0]*i0,y0,b[1]*i0),(a[0]*i0,y0,a[1]*i0)],t,[(u,0),(u+n,0),(u+n,1),(u,1)],k,True); u+=n
Y0=2640; B=ringbox(1180,1300,260)
belt(B,Y0+1130,Y0+1230,CASE,1.02,1.02,1.1); belt(B,Y0+1230,Y0+1480,LIGHT,1.03,1.08); belt(B,Y0+1480,Y0+1540,CASE,1.08,1.08,1.2); belt(B,Y0+1540,Y0+1760,CASE,1.08,.6,.7)
belt(B,Y0,Y0+1130,CASE,.93,1.02,.9); belt(B,Y0-180,Y0,LIGHT,.90,.93); belt(B,Y0-230,Y0-180,CASE,.84,.90,.9)
for q in range(4):  # screens a little before the casing
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][q]; d0,d1=((1180 if c else 1300)*.945,(1180 if c else 1300)*1.035); hw=(1300 if c else 1180)-290
    f=lambda a,d,y:(c*d-s*a,y,s*d+c*a)
    quad([f(hw,d1,Y0+1080),f(-hw,d1,Y0+1080),f(-hw,d0,Y0+50),f(hw,d0,Y0+50)],SCREEN,rect(0,0,1,1),1,True)
    g=.84; w2=(1180 if c else 1300)*g; h2=((1300 if c else 1180)-260)*g
    quad([f(h2*.97,w2*.99,Y0-231),f(-h2*.97,w2*.99,Y0-231),f(-200,260,Y0-60),f(200,260,Y0-60)],BELLY,rect(0,0,1,1),1,True)
for x in(-500,500):
    for z in(-600,600):
        for a,b in((14,0),(0,14)): quad([(x-a,6000,z-b),(x+a,6000,z+b),(x+a,Y0+1700,z+b),(x-a,Y0+1700,z-b)],CASE,rect(0,0,.1,4),1.2,True)
truss((-700,-600),(700,-600),300,Y0+1900); truss((-700,600),(700,600),300,Y0+1900); truss((-500,-700),(-500,700),300,Y0+1900); truss((500,-700),(500,700),300,Y0+1900)
# speakers round the cube
for sx in(-1,1):
    for sz in(-1,1):
        for k in range(5):
            x,z,y=sx*1000,sz*2600,5000-k*150; w=150; zz=z-sz*k*k*7; quad([(x-w,y+140,zz),(x+w,y+140,zz),(x+w,y,zz-sz*22),(x-w,y,zz-sz*22)],CASE,rect(0,0,1,1),1.,True); quad([(x-w,y+140,zz),(x+w,y+140,zz),(x+w,y+140,zz+sz*160),(x-w,y+140,zz+sz*160)],CASE,rect(0,0,1,1),.8,True)
# into blender: one object, a colour for the light, baked with the lamps of the hall
names="tread riser back pan step suite under door wall deck beam lamp glass case rail x x x x x light screen glow belly".split()
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new("arena"); me.from_pydata([(x,-z,y) for x,y,z in V],[],[f[0] for f in F]); ob=bpy.data.objects.new("arena",me); bpy.context.collection.objects.link(ob)
uv=me.uv_layers.new(name="uv"); col=me.color_attributes.new(name="light",type="BYTE_COLOR",domain="CORNER")
uv.data.foreach_set("uv",np.array([(u,1-v) for f in F for u,v in f[2]],'f').ravel()); lin=np.array([[k,k,k,1] for f in F for k in f[3]],'f'); lin[:,:3]=np.clip(lin[:,:3]/1.5,0,1); col.data.foreach_set("color_srgb",lin.ravel())
import os
here=os.path.dirname(os.path.abspath(__file__)); raw=open(here+"/tiles.raw","rb").read(); used=sorted({f[1] for f in F}); slot={}
for t in used:
    m=bpy.data.materials.new(names[t]); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value=1; slot[t]=len(me.materials); me.materials.append(m)
    if t<15:
        im=bpy.data.images.new(names[t],128,128,alpha=True); px=np.frombuffer(raw[t*65536:(t+1)*65536],'uint8').reshape(128,128,4)[::-1].astype('f')/255; im.pixels.foreach_set(px.ravel()); im.pack(); n=nt.nodes.new("ShaderNodeTexImage"); n.image=im; n.interpolation="Closest"
        v=nt.nodes.new("ShaderNodeVertexColor"); v.layer_name="light"; x=nt.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; nt.links.new(n.outputs[0],x.inputs[6]); nt.links.new(v.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs["Base Color"]); nt.links.new(n.outputs[1],b.inputs["Alpha"])
    else: b.inputs["Base Color"].default_value=(.9,.92,.96,1)
me.polygons.foreach_set("material_index",np.array([slot[f[1]] for f in F])); me.update()
bpy.ops.wm.save_as_mainfile(filepath=here+"/arena.blend",compress=True)
np.save(here+"/top.npy",np.arange(len(F))>=TOP); np.savez(here+"/scene.npz",V=np.array(V,'f'),T=np.array([f[1] for f in F]),UV=np.array([f[2] for f in F],'f'),K=np.array([f[3] for f in F],'f'),people=np.array(people,'f'))
print("quads",len(F),"people",len(people),"lower top",dl,yl,"balcony",db,yb,"upper top",du,yu)
