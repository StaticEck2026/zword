"""The arena, built in Blender out of measures: 1 unit = 1 metre, x along the rink, y across, z up, the middle spot at 0 0 0.
python arena.py  -> out/arena.blend, out/arena.glb (without seats), out/seats.json (where every seat stands)"""
import bpy,json,sys,os
import numpy as np
from math import *
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE)
L,W,R=30.48,12.95,8.53;A,B=L-R,W-R          # half length, half width, corner; A B: where the corners begin
# the stands: how far out, how high, rows, rise and depth of a row
LOW=dict(d=3.1,z=.45,n=14,rise=.42,deep=.86);UP=dict(d=16.6,z=12.5,n=12,rise=.56,deep=.86)
FOOT=.12                                      # thickness of the boards
# ---------------------------------------------------------------- the way round the rink: t 0..8, eight pieces, against the clock
def base(t):
    t%=8;k=int(t);u=t-k
    if k==0:return (-A+2*A*u,-W),(0,-1)
    if k==2:return (L,-B+2*B*u),(1,0)
    if k==4:return (A-2*A*u,W),(0,1)
    if k==6:return (-L,B-2*B*u),(-1,0)
    c={1:(A,-B),3:(A,B),5:(-A,B),7:(-A,-B)}[k];a=radians({1:-90,3:0,5:90,7:180}[k]+90*u);n=(cos(a),sin(a));return (c[0]+R*n[0],c[1]+R*n[1]),n
def at(t,d,z=0.):(x,y),(a,b)=base(t);return (x+a*d,y+b*d,z)
near=lambda x:(x+A)/(2*A)                     # t of an x on the near side, on the far side, of a y at the two ends
far=lambda x:4+(A-x)/(2*A)
right=lambda y:2+(y+B)/(2*B)
left=lambda y:6+(B-y)/(2*B)
AISLES=[near(x) for x in(-16.5,-5.5,5.5,16.5)]+[1+a for a in(1/6,.5,5/6)]+[3+a for a in(1/6,.5,5/6)]+[far(x) for x in(16.5,5.5,-5.5,-16.5)]+[5+a for a in(1/6,.5,5/6)]+[7+a for a in(1/6,.5,5/6)]
# ways out under the lower stand: from, to, how many rows are cut
WAYS=[(far(1.7),far(-1.7),6),(right(-2.0),right(2.0),8)]
BENCH=[(1.9,10.3),(-10.3,-1.9)];BOX=[(2.7,7.3),(-7.3,-2.7)]
EXTRA=[t for w in WAYS for t in w[:2]]+[far(x) for b in BENCH for x in b]+[near(x) for b in BOX for x in b]
def stations(n=(40,14,8)):
    s=set()
    for k in range(8):
        m=n[0] if k in(0,4) else n[2] if k in(2,6) else n[1];s|={round(k+i/m,5) for i in range(m)}
    s|={round(t%8,5) for t in EXTRA};s=sorted(s);o=[s[0]]
    for t in s[1:]:
        if t-o[-1]>.004 or t in {round(q%8,5) for q in EXTRA}:o.append(t)
    return o
ST=stations()
def inside(t,a,b):return a-1e-4<=t<=b+1e-4
# ---------------------------------------------------------------- shapes
class Part:
    def __init__(s,name):s.name=name;s.v=[];s.f=[];s.m=[];s.uv=[];s.mats=[];s.smooth=[]
    def mat(s,m):
        if m not in s.mats:s.mats.append(m)
        return s.mats.index(m)
    def quad(s,p,m,uv=None,smooth=False):
        i=len(s.v);s.v+=[tuple(q) for q in p];s.f.append(tuple(range(i,i+len(p))));s.m.append(s.mat(m));s.uv+=uv or [(q[0]*.25,q[1]*.25) for q in p];s.smooth.append(smooth)
    def facing(s,p,m,to,uv=None):
        "a face that looks towards a point"
        a,b,c=[Vector(q) for q in p[:3]];n=(b-a).cross(c-b)
        s.quad(p if n.dot(Vector(to)-a)>=0 else p[::-1],m,uv if uv is None or n.dot(Vector(to)-a)>=0 else uv[::-1])
    def box(s,c,size,m,rot=0.,skip=""):
        x,y,z=[a/2 for a in size];k,n=cos(rot),sin(rot);P=[(c[0]+a*x*k-b*y*n,c[1]+a*x*n+b*y*k,c[2]+e*z) for e in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for n_,f in(("d",(3,2,1,0)),("u",(4,5,6,7)),("a",(0,1,5,4)),("b",(1,2,6,5)),("c",(2,3,7,6)),("e",(3,0,4,7))):
            if n_ not in skip:s.quad([P[i] for i in f],m)
    def pipe(s,pts,r,m,n=8,caps=False):
        pts=[Vector(p) for p in pts];rings=[];up=None
        for i,p in enumerate(pts):
            d=((pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])).normalized()
            if up is None:up=Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))
            a=d.cross(up).normalized();b=a.cross(d).normalized();up=b
            k=1.
            if 0<i<len(pts)-1:
                c=max(.35,(pts[i]-pts[i-1]).normalized().dot(d));k=1/c
            rings.append([p+(a*cos(2*pi*j/n)+b*sin(2*pi*j/n))*r*(k if 0 else 1) for j in range(n)])
        for q,w in zip(rings,rings[1:]):
            for j in range(n):s.quad([q[j],w[j],w[(j+1)%n],q[(j+1)%n]],m,smooth=True)
        if caps:s.quad(rings[0][::-1],m);s.quad(rings[-1],m)
    def sweep(s,prof,ts=None,skip=None,closed=True,rep=1.,vspan=None):
        """a profile [(outwards, up, material of the piece that follows)] led along the way round; skip(t0,t1,j)"""
        ts=ts or ST;pairs=list(zip(ts,ts[1:]+([ts[0]+8] if closed else [])));run=0.
        zs=[p[1] for p in prof]
        for a,b in pairs:
            m=dist(at(a,prof[0][0]),at(b,prof[0][0]))
            for j,(p,q) in enumerate(zip(prof,prof[1:])):
                if p[2] is None or (skip and skip(a,b,j)):continue
                v0,v1=(0,1) if vspan else (p[1],q[1])
                s.quad([at(a,p[0],p[1]),at(a,q[0],q[1]),at(b,q[0],q[1]),at(b,p[0],p[1])],p[2],[(run/rep,v0),(run/rep,v1),((run+m)/rep,v1),((run+m)/rep,v0)])
            run+=m
    def make(s,coll=None,weld=True):
        me=bpy.data.meshes.new(s.name);me.from_pydata(s.v,[],s.f)
        for m in s.mats:me.materials.append(MAT[m])
        me.polygons.foreach_set("material_index",s.m);me.polygons.foreach_set("use_smooth",s.smooth);uv=me.uv_layers.new(name="UVMap");uv.data.foreach_set("uv",np.array(s.uv,"f4").ravel())
        if weld:
            import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0005)
            # large plates get points in the middle too: the light is kept in the corners only
            for _ in range(5 if s.name=="Benches" else 0):
                e=[e for e in b.edges if e.calc_length()>.62]
                if e:bmesh.ops.subdivide_edges(b,edges=e,cuts=1,use_grid_fill=True)
            # whatever is closed looks outwards
            b.faces.ensure_lookup_table();seen=set()
            for f in b.faces:
                if f.index in seen:continue
                isl=[f];seen.add(f.index);i=0
                while i<len(isl):
                    for e in isl[i].edges:
                        for g in e.link_faces:
                            if g.index not in seen:seen.add(g.index);isl.append(g)
                    i+=1
                if len(isl)>3 and all(len(e.link_faces)==2 for g in isl for e in g.edges):bmesh.ops.recalc_face_normals(b,faces=isl)
            b.to_mesh(me);b.free()
        o=bpy.data.objects.new(s.name,me);(coll or bpy.context.scene.collection).objects.link(o);return o
# ---------------------------------------------------------------- colours
MAT={}
def lin(h):return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/255/12.92 for c in(h>>16,h>>8&255,h&255))
def mat(n,h,rough=.6,metal=0.,emit=0.,alpha=1.,img=None,spec=.5,coat=0.):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(q for q in t.nodes if q.type=="BSDF_PRINCIPLED");b.inputs["Base Color"].default_value=(*lin(h),1);b.inputs["Roughness"].default_value=rough;b.inputs["Metallic"].default_value=metal;b.inputs["Specular IOR Level"].default_value=spec;b.inputs["Coat Weight"].default_value=coat;b.inputs["Coat Roughness"].default_value=.06
    if img:
        i=t.nodes.new("ShaderNodeTexImage");i.image=bpy.data.images.load(os.path.join(HERE,"tex",img));t.links.new(i.outputs["Color"],b.inputs["Emission Color" if emit else "Base Color"])
        if img=="net.png":t.links.new(i.outputs["Alpha"],b.inputs["Alpha"])
    elif emit:b.inputs["Emission Color"].default_value=(*lin(h),1)
    if emit:b.inputs["Emission Strength"].default_value=emit
    if alpha<1:b.inputs["Alpha"].default_value=alpha
    if alpha<1 or img=="net.png":m.surface_render_method="BLENDED"
    m.diffuse_color=(*lin(h),alpha);MAT[n]=m
def colours():
    mat("ice",0xffffff,.13,img="ice.png",spec=.55,coat=.5)
    mat("board",0xf3f6fa,.32);mat("kick",0xf5c21a,.4);mat("cap",0x1c50b4,.35);mat("capred",0xd02238,.35);mat("seam",0x9aa8bc,.5);mat("boardback",0xb8c2d0,.6);mat("latch",0x5a6474,.35,.8)
    mat("glass",0x6f9fb4,.04,alpha=.10,spec=.7);mat("glassedge",0xbfe6ee,.2,alpha=.55);mat("post",0xaeb8c6,.3,.8);mat("safety",0x98a4b8,.9,alpha=.035)
    mat("concrete",0x747c8c,.85);mat("riser",0x4c5464,.85);mat("stair",0x99a2b2,.8);mat("nose",0xf0c83c,.7);mat("rail",0xc4ccd8,.3,.85);mat("rubber",0x343e54,.9)
    mat("wall",0x1e2c54,.8);mat("wall2",0x2c3e72,.7);mat("dark",0x0c1020,.9);mat("roof",0x141a2c,.95);mat("truss",0x59647c,.5,.6);mat("duct",0x8d98aa,.4,.7)
    mat("bench",0xa86e3a,.5);mat("benchleg",0x3a4458,.6);mat("table",0xe8ecf2,.5);mat("pipe",0xd81e34,.25);mat("pad",0xf4f6fa,.6);mat("net",0xffffff,.8,img="net.png")
    mat("suite",0xffc27c,.6,emit=.9);mat("frame",0x10162a,.4,.4);mat("lamp",0xf4f8ff,.4,emit=26.);mat("portal",0xf0bc84,.6,emit=.75);mat("tube",0xffe8c8,.5,emit=9.);mat("exit",0x30e080,.5,emit=3.);mat("screen",0x000000,.4,emit=2.2,img="screen.png");mat("ribbon",0x000000,.4,emit=1.7,img="ribbon.png");mat("shell",0x161c2e,.35,.5)
    mat("seatA",0x1f55c4,.42);mat("seatB",0x1b4bb0,.42);mat("seatC",0xd0273c,.42);mat("seatleg",0x2a3142,.5,.5);mat("flagr",0xc4203a,.9);mat("flagb",0x1e4cae,.9);mat("flagw",0xeef2f8,.9)
# ---------------------------------------------------------------- the pieces
def rink():
    p=Part("Ice");pts=[at(t,.0) for t in ST];uv=lambda q:((q[0]+L)/(2*L),(q[1]+W)/(2*W))
    for a,b in zip(pts,pts[1:]+pts[:1]):p.quad([(0,0,0),a,b],"ice",[uv((0,0)),uv(a),uv(b)])
    p.make()
    OPEN=[sorted((f(x0)%8,f(x1)%8)) for f,l in((far,BENCH),(near,BOX)) for x0,x1 in l]
    onbench=lambda a,b:any(inside(a%8,u,v) and inside(b%8,u,v) for u,v in OPEN)
    p=Part("Boards")
    # face: yellow foot, white wall with rounded top, coloured cap
    p.sweep([(0,0,"kick"),(0,.2,"board"),(0,1.0,"cap"),(-.012,1.01,"cap"),(-.012,1.055,"cap"),(.01,1.07,"cap"),(FOOT-.01,1.07,"cap"),(FOOT+.012,1.055,"cap"),(FOOT+.012,1.0,"boardback"),(FOOT,.995,"boardback"),(FOOT,0,None)])
    p.make();p=Part("BoardTrim")
    # joints every eight feet
    per=[];n=0
    for k,l in((0,2*A),(1,pi*R/2),(2,2*B),(3,pi*R/2),(4,2*A),(5,pi*R/2),(6,2*B),(7,pi*R/2)):
        m=round(l/2.44);per+=[k+i/m for i in range(m)]
    for t in per:
        (x,y),(a,b)=base(t);p.box((x-a*.003,y-b*.003,.6),(.02,.014,.8),"seam",atan2(b,a)+pi/2)
    # gates: two for each bench, one for each box, the big one for the ice machine
    def gate(t0,t1,w=.03):
        for t in(t0,t1):(x,y),(a,b)=base(t);p.box((x-a*.006,y-b*.006,.6),(w,.02,.8),"latch",atan2(b,a)+pi/2)
        (x,y),(a,b)=base((t0+t1)/2);p.box((x-a*.006,y-b*.006,.93),(.22,.03,.05),"latch",atan2(b,a)+pi/2)
    for x0,x1 in BENCH:gate(far(x0+.4),far(x0+1.2));gate(far(x1-1.2),far(x1-.4))
    for x0,x1 in BOX:gate(near((x0+x1)/2-.4),near((x0+x1)/2+.4))
    gate(right(-2),right(2),.05);p.make()
    # the glass: higher at the ends and round the corners, none before the benches and the penalty boxes, where they climb over
    g=Part("Glass");hi=lambda t:2.44 if .93<t%8<3.07 or 4.93<t%8<7.07 else 1.8
    posts=[]
    for k,l in((0,2*A),(1,pi*R/2),(2,2*B),(3,pi*R/2),(4,2*A),(5,pi*R/2),(6,2*B),(7,pi*R/2)):
        m=round(l/1.22);posts+=[k+i/m for i in range(m)]
    posts=sorted(set(round(q%8,5) for q in posts+[u for o in OPEN for u in o]))
    for a,b in zip(posts,posts[1:]+[posts[0]+8]):
        if onbench(a,b):continue
        h=min(hi(a+.001),hi(b-.001));e=.004;c,d=a+e*(b-a),b-e*(b-a);sub=[c+(d-c)*i/4 for i in range(5)] if int(a)%2 else [c,d]
        for u,v in zip(sub,sub[1:]):
            g.quad([at(u,.06,1.07),at(u,.06,1.07+h),at(v,.06,1.07+h),at(v,.06,1.07)],"glass",smooth=True)
            g.quad([at(u,.05,1.07+h),at(u,.072,1.07+h),at(v,.072,1.07+h),at(v,.05,1.07+h)],"glassedge");g.quad([at(u,.052,1.05+h),at(u,.052,1.07+h),at(v,.052,1.07+h),at(v,.052,1.05+h)],"glassedge")
    for t in posts:
        if any(u+1e-3<t<v-1e-3 for u,v in OPEN):continue
        (x,y),(a,b)=base(t);h=max(hi(t-.001),hi(t+.001));g.box((x+a*.065,y+b*.065,1.07+h/2),(.03,.035,h),"post",atan2(b,a)+pi/2,"d")
    g.make()
    # the net that keeps pucks out of the crowd behind the goals
    s=Part("SafetyNet")
    for a,b in((1.25,2.75),(5.25,6.75)):
        ts=[a+(b-a)*i/36 for i in range(37)];s.sweep([(.1,3.5,"safety"),(.1,12.4,None)],ts,closed=False);s.pipe([at(t,.1,12.4) for t in ts],.03,"post",6);s.pipe([at(t,.1,3.52) for t in ts],.012,"post",5)
        for t in ts[::12]:s.pipe([at(t,.1,12.4),at(t,.1,23)],.012,"post",4)
    s.make()
    # floor between the boards and the first row
    f=Part("Walk");f.sweep([(FOOT,0,"rubber"),(LOW["d"],0,None)]);f.make()
def benches():
    p=Part("Benches")
    X=lambda t,d,z:at(t,d,z)
    for i,(x0,x1) in enumerate(BENCH):
        l=x1-x0;m=(x0+x1)/2;y=W+FOOT
        p.box((m,y+.95,.1),(l,1.9,.2),"rubber");p.box((m,y+1.22,.62),(l-.3,.36,.06),"bench")
        for k in range(6):p.box((x0+.4+(l-.8)*k/5,y+1.22,.4),(.06,.3,.4),"benchleg")
        p.box((m,y+1.95,.65),(l,.08,1.3),"wall2");p.box((m,y+1.95,1.33),(l,.12,.06),"capred" if i else "cap");p.quad([(x0,y+1.95,1.36),(x1,y+1.95,1.36),(x1,y+1.95,2.7),(x0,y+1.95,2.7)],"glass")
        for x in np.linspace(x0,x1,8):p.box((x,y+1.95,2.0),(.035,.04,1.35),"post")
        for x in(x0,x1):p.box((x,y+1.0,.7),(.08,1.95,1.4),"wall2");p.quad([(x,y,1.4),(x,y+1.95,1.4),(x,y+1.95,2.87),(x,y,2.87)],"glass");p.pipe([(x,y,1.4),(x,y,2.87)],.025,"post",6)
        # bottles and towels on the shelf behind the boards
        p.box((m,y+.16,.86),(l-.4,.2,.03),"table")
        for k in range(9):x=x0+.8+k*(l-1.6)/8;p.pipe([(x,y+.16,.875),(x,y+.16,1.04)],.035,"flagw" if k%3 else "capred",7,True)
        for k in range(4):p.box((x0+1.3+k*(l-2.4)/3,y+.16,.89),(.3,.16,.03),"flagw")
    y=-W-FOOT
    for i,(x0,x1) in enumerate(BOX):
        l=x1-x0;m=(x0+x1)/2;p.box((m,y-.8,.1),(l,1.6,.2),"rubber");p.box((m,y-1.15,.62),(l-1.,.36,.06),"bench");p.box((m,y-1.15,.4),(l-1.4,.2,.4),"benchleg")
        for x in(x0,x1):p.box((x,y-.8,.7),(.08,1.6,1.4),"wall2");p.quad([(x,y,1.4),(x,y-1.6,1.4),(x,y-1.6,2.87),(x,y,2.87)],"glass")
    x0,x1=BOX[1][0],BOX[0][1];l=x1-x0;p.box((0,y-1.65,.65),(l,.08,1.3),"wall2");p.box((0,y-1.65,1.33),(l,.12,.06),"cap");p.quad([(x0,y-1.65,1.36),(x1,y-1.65,1.36),(x1,y-1.65,2.7),(x0,y-1.65,2.7)],"glass")
    # the table of the timekeepers
    p.box((0,y-.8,.1),(5.3,1.6,.2),"rubber");p.box((0,y-.45,.95),(4.6,.6,.06),"table");p.box((0,y-.2,.6),(4.6,.05,.7),"cap")
    for x in(-1.5,-.5,.5,1.5):p.box((x,y-.45,1.12),(.5,.04,.32),"shell");p.box((x,y-1.1,.62),(.45,.42,.07),"seatB");p.box((x,y-1.3,.9),(.45,.06,.5),"seatB");p.box((x,y-1.1,.4),(.08,.08,.4),"benchleg")
    p.make()
def goal():
    """red pipes, 1.83 x 1.22 m; behind them two round bows above, their feet on the ice, a bar in the middle"""
    H,V,r=.915,1.22,.03
    for s,name in((-1,"GoalLeft"),(1,"GoalRight")):
        p=Part(name);g=s*(L-3.353);X=lambda b,y,z:(g+s*b,y,z);N=14
        c=.09;arch=[X(0,-H,0),X(0,-H,V-c)]+[X(0,-H+c-c*cos(a),V-c+c*sin(a)) for a in np.linspace(0,pi/2,6)[1:]]+[X(0,H-c+c*sin(a),V-c+c*cos(a)) for a in np.linspace(0,pi/2,6)]+[X(0,H,0)]
        p.pipe(arch,r+.008,"pipe",10)
        def bow(w,deep,z,sg,mid):   # from a post round to the middle
            return [X(deep*sin(a)**.75 if 0 else deep*(1-abs(cos(a))**2.6)**(1/2.2)*(1 if a<pi/2 else 1-(1-mid)*(a-pi/2)/(pi/2))+(mid*deep if 0 else 0),sg*(w-w*(1-cos(a))/2),z) for a in np.linspace(0,pi,N+1)]
        for sg in(-1,1):
            def curve(deep,mid,z):
                o=[]
                for i in range(N+1):
                    a=pi*i/N;y=H*(1+cos(a))/2;b=deep*sin(a)**.55 if 0<i<N else 0.
                    if a>pi/2:b=max(b,deep*mid)
                    o.append(X(b,sg*y,z))
                return o
            top,foot=curve(.56,.72,V),curve(1.1,.80,.03);p.pipe(top,r*.8,"pipe",8);p.pipe(foot,r,"pipe",8)
            # the netting: roof, and down to the foot, a little slack
            for i in range(N):
                a,b=top[i],top[i+1];fa,fb=X(0,abs(a[1])*sg,V),X(0,abs(b[1])*sg,V);k=6.
                p.quad([fa,a,b,fb],"net",[(q[0]*k,q[1]*k) for q in(fa,a,b,fb)])
                M=6;run0=sum(dist(top[j][:2],top[j+1][:2]) for j in range(i));run1=run0+dist(a[:2],b[:2])
                P=lambda q,w,u:tuple(q[j]+(w[j]-q[j])*(u**1.35 if j<2 else u) for j in range(3))
                for j in range(M):
                    u,v=j/M,(j+1)/M;p.quad([P(a,foot[i],u),P(a,foot[i],v),P(b,foot[i+1],v),P(b,foot[i+1],u)],"net",[(run0*k,u*V*k),(run0*k,v*V*k),(run1*k,v*V*k),(run1*k,u*V*k)],True)
                q0,q1=foot[i],foot[i+1]
                for o_,to in((-.035,(0,0,.5)),(-.005,(s*40,0,.5))):p.facing([(q0[0]+s*o_,q0[1],.0),(q0[0]+s*o_,q0[1],.2),(q1[0]+s*o_,q1[1],.2),(q1[0]+s*o_,q1[1],.0)],"pad",to)
        p.pipe([X(0,0,V),X(.56*.72,0,V)],r*.7,"pipe",8);p.pipe([X(.56*.72-.04,0,V),X(.66,0,.62),X(1.1*.8-.05,0,.03)],r*.7,"pipe",8)
        p.make()
SEATS=[]
def stand(name,S,ways,step):
    p=Part(name);d,z,n,h,w=S["d"],S["z"],S["n"],S["rise"],S["deep"];prof=[(d,0 if name=="LowerStand" else z-1.3,"riser")]
    for i in range(n):prof+=[(d+i*w,z+i*h,"concrete"),(d+(i+1)*w,z+i*h,"riser")]
    prof+=[(d+n*w,z+(n-1)*h+.02,None)]
    cut=lambda a,b,j:any(inside(a,t0,t1) and inside(b,t0,t1) and j<2*k for t0,t1,k in ways);p.sweep(prof,skip=cut);out=d+n*w
    for t0,t1,k in ways:
        # walls, ceiling and end of a way out
        top=z+(k-1)*h+.9
        for t in(t0,t1):
            q=[at(t,d,0)];
            for i in range(k):q+=[at(t,d+i*w,z+i*h),at(t,d+(i+1)*w,z+i*h)]
            mid=at((t0+t1)/2,d+2,1);[p.facing([at(t,d+i*w,0),at(t,d+(i+1)*w,0),at(t,d+(i+1)*w,z+i*h),at(t,d+i*w,z+i*h)],"wall2",mid) for i in range(k)]
            p.facing([at(t,d+k*w,0),at(t,out+2,0),at(t,out+2,z+k*h),at(t,d+k*w,z+k*h)],"wall2",mid);p.pipe([at(t,d+i*w,z+i*h+.95) for i in range(k+1)],.025,"rail",6)
            for i in range(0,k+1,2):p.pipe([at(t,d+i*w,z+min(i,k-1)*h),at(t,d+i*w,z+i*h+.95)],.02,"rail",5)
        ts=[t0+(t1-t0)*i/4 for i in range(5)];ce=z+(k-1)*h+.05
        p.sweep([(d,.005,"rubber"),(out+2,.005,None)],ts,closed=False);p.sweep([(out+2,0,"portal"),(out+2,ce,"wall2"),(d+k*w,ce,"wall"),(d+k*w,z+k*h,None)],ts,closed=False)
        p.sweep([(d+k*w,z+k*h-.25,"cap"),(d+k*w-.03,z+k*h-.25,"cap"),(d+k*w-.03,z+k*h+.95,"cap"),(d+k*w,z+k*h+.95,None)],ts,closed=False)
        for e in(1.,3.2,5.4):
            q=at((t0+t1)/2,d+k*w+e,ce-.03)
            if d+k*w+e<out+1.5:p.box(q,(1.6,.16,.05) if t0>3.5 else (.16,2.,.05),"tube")
        p.pipe([at(t,d+k*w-.02,z+k*h+.97) for t in ts],.03,"rail",6)
    # the stairs: half steps, a yellow edge, a rail up the middle
    for t in AISLES:
        t%=8
        if any(t0-.02<t<t1+.02 for t0,t1,_ in ways):continue
        (x,y),(a,b)=base(t);an=atan2(b,a)+pi/2
        for i in range(n):
            e=d+i*w
            p.box((x+a*(e-w*.24),y+b*(e-w*.24),z+(i-.5)*h-h*.25),(1.2,w*.48,h*.5),"stair",an,"d") if i else p.box((x+a*(d-.2),y+b*(d-.2),z/4),(1.2,.4,z/2),"stair",an,"d")
            for o,q in((.03,z+i*h+.004),(-w*.45,z+(i-.5)*h+.004)):p.quad([(x+a*(e+o-.03)-b*s_*.6,y+b*(e+o-.03)+a*s_*.6,q) if k<2 else (x+a*(e+o+.03)-b*s_*.6,y+b*(e+o+.03)+a*s_*.6,q) for k,s_ in enumerate((-1,1,1,-1))][::1],"nose") if i else None
        for i in range(1,n-1,3):
            e0,e1=d+(i+.4)*w,d+(i+1.9)*w;q=lambda e,k:(x+a*e,y+b*e,z+i*h+(e-d-i*w)/w*h+k);p.pipe([q(e0,-.25),q(e0,.85),q(e1,.85),q(e1,-.2)],.022,"rail",6)
    p.make()
    # the seats: between the stairs, close together, each looking at the ice
    al=sorted(t%8 for t in AISLES)
    for i in range(n):
        e=d+i*w+.5
        for q,(a,b) in enumerate(zip(al,al[1:]+[al[0]+8])):
            m=60;ts=[a+(b-a)*j/m for j in range(m+1)];P=np.array([at(t,e)[:2] for t in ts]);l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];c=int((l[-1]-1.44)/.56);u0=(l[-1]-c*.56)/2
            for j in range(c):
                u=u0+(j+.5)*.56;t=float(np.interp(u,l,ts))%8
                if any(t0-.3/(2*A if t0>3.9 else 2*B)<t<t1+.3/(2*A if t0>3.9 else 2*B) and i<k for t0,t1,k in ways):continue
                (x,y),(na,nb)=base(t);SEATS.append((round(x+na*e,3),round(y+nb*e,3),round(z+i*h,3),round(atan2(nb,na),4),step,i,q,j,c))
def seat_mesh(col):
    """an empty seat, its pan folded up; it looks towards -x"""
    p=Part("Seat"+col);m="seat"+col;w=.245
    def shell(P,th,m):   # a curved plate: profile [(x,z)] of its front, with a thickness backwards
        for (a,b),(c,d) in zip(P,P[1:]):p.quad([(a,-w,b),(a,w,b),(c,w,d),(c,-w,d)][::-1],m,smooth=True);p.quad([(a+th,-w,b),(a+th,w,b),(c+th,w,d),(c+th,-w,d)],m,smooth=True)
        for y in(-w,w):
            for (a,b),(c,d) in zip(P,P[1:]):q=[(a,y,b),(a+th,y,b),(c+th,y,d),(c,y,d)];p.quad(q if y<0 else q[::-1],m)
        for (a,b),k in((P[0],1),(P[-1],0)):q=[(a,-w,b),(a+th,-w,b),(a+th,w,b),(a,w,b)];p.quad(q[::-1] if k else q,m)
    shell([(.05,.36),(.07,.55),(.13,.80),(.155,.86)],.04,m);shell([(-.02,.40),(-.075,.56),(-.05,.75),(-.03,.78)],.05,m)
    for y in(-.28,):p.box((.03,y,.52),(.34,.045,.05),"seatleg",skip="");p.box((.09,y,.26),(.07,.04,.52),"seatleg",skip="du")
    p.box((.06,0,.40),(.05,.5,.05),"seatleg",skip="be");return p.make()
def far_seat():
    p=Part("SeatFar");m="seatA";w=.255;q=lambda a,b,c,d,z0,z1,to:p.facing([(a,-w,z0),(a,w,z0),(b,w,z1),(b,-w,z1)],m,to)
    q(-.02,-.06,0,0,.40,.78,(-9,0,.6));q(.05,.15,0,0,.36,.86,(-9,0,.6));q(.09,.19,0,0,.36,.86,(9,0,.6));q(.15,.19,0,0,.86,.861,(0,0,9))
    p.facing([(-.03,-w,.78),(-.03,w,.78),(.13,w,.78),(.13,-w,.78)],m,(0,0,9));return p.make()
def shell_():
    lo=LOW["d"]+LOW["n"]*LOW["deep"];zl=LOW["z"]+(LOW["n"]-1)*LOW["rise"];u=UP["d"];zu=UP["z"];p=Part("Building")
    # behind the last row: a walk round, a wall with doors, then the boxes with warm light
    p.sweep([(lo,zl,"concrete"),(lo+1.7,zl,"wall"),(lo+1.7,zl+2.5,"wall2"),(lo+.9,zl+2.5,"wall2"),(lo+.9,zl+2.9,None)])
    a=lo+.9;s0,s1=zl+2.9,zu-1.3
    p.sweep([(a,s0,"frame"),(a,s0+.12,"glass"),(a,s1-.06,"frame"),(a,s1,None)]);p.sweep([(a,s0,"concrete"),(a+3,s0,"suite"),(a+3,s1,"wall"),(a-.05,s1,None)])
    for k,l in((0,2*A),(1,18),(2,2*B),(3,18),(4,2*A),(5,18),(6,2*B),(7,18)):
        m=max(2,round(l/3.6))
        for i in range(m):(x,y),(q,b)=base(k+i/m);p.box((x+q*(a+1.4),y+b*(a+1.4),(s0+s1)/2),(.14,2.9,s1-s0),"wall2",atan2(b,q)+pi/2,"ud");(x,y),(q,b)=base(k+(i+.5)/m);p.box((x+q*(a+.35),y+b*(a+.35),s0+.95),(2.6,.35,.06),"bench",atan2(b,q)+pi/2);[p.box((x+q*(a+.9)-b*w_,y+b*(a+.9)+q*w_,s0+.6),(.5,.5,1.1),"seatB",atan2(b,q)+pi/2,"d") for w_ in(-.9,0,.9)];p.box((x+q*(a+2.95),y+b*(a+2.95),s0+1.5),(1.3,.06,.75),"frame",atan2(b,q)+pi/2)
    # the front of the upper stand carries a ring of light
    p.sweep([(u-.02,zu-1.3,"frame"),(u-.32,zu-1.28,"frame"),(u-.32,zu-1.16,"ribbon"),(u-.32,zu-.2,"frame"),(u-.32,zu+.0,"frame"),(u-.02,zu+.02,None)],rep=16.)
    # uv of the ring of light goes from 0 to 1 upwards
    r=p.mat("ribbon");k=0
    for f,m in zip(p.f,p.m):
        if m==r:p.uv[k:k+4]=[(p.uv[k][0],0),(p.uv[k+1][0],1),(p.uv[k+2][0],1),(p.uv[k+3][0],0)]
        k+=len(f)
    p.pipe([at(t,u-.2,zu+.75) for t in ST+[ST[0]]],.025,"rail",6);p.sweep([(u-.2,zu,"glass"),(u-.2,zu+.72,None)])
    top=UP["d"]+UP["n"]*UP["deep"];zt=UP["z"]+(UP["n"]-1)*UP["rise"];p.sweep([(top,zt,"concrete"),(top+2.2,zt,"wall"),(top+2.2,zt+3.2,"wall2"),(top+2.2,zt+3.5,"wall"),(top+2.2,25.2,None)])
    for S,z,d in((LOW,zl,lo+1.7),(UP,zt,top+2.2)):
        for t in AISLES:
            (x,y),(q,b)=base(t);an=atan2(b,q)+pi/2;e=d-.03;p.box((x+q*e,y+b*e,z+1.1),(2.2,.06,2.2),"portal",an,"d");p.box((x+q*(e-.03),y+b*(e-.03),z+2.27),(2.5,.12,.14),"frame",an);p.box((x+q*(e-.09),y+b*(e-.09),z+2.27),(.7,.05,.13),"exit",an)
            for w_ in(-1.17,0,1.17):p.box((x+q*(e-.03)-b*w_,y+b*(e-.03)+q*w_,z+1.1),(.12 if w_ else .06,.12,2.2),"frame",an)
    p.quad([at(t,top+2.2,25.2) for t in ST][::-1],"roof");p.make()
    # under the roof: trusses, lamps, ducts, a walk for the riggers
    t=Part("Roof");tw,tl=W+top+2,L+top+2
    def truss(a,b,h=1.6,w=1.1,n=20):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();s=Vector((-d.y,d.x,0))*w/2;up=Vector((0,0,h))
        L_=[(a+s,b+s),(a-s,b-s),(a+up,b+up)]
        for q in L_:t.pipe(q,.07,"truss",6)
        for i in range(n):
            u,v=a.lerp(b,i/n),a.lerp(b,(i+1)/n);m=(u+v)/2+up;t.pipe([u+s,m],.035,"truss",4);t.pipe([m,v+s],.035,"truss",4);t.pipe([u-s,m],.035,"truss",4);t.pipe([m,v-s],.035,"truss",4);t.pipe([u+s,v-s],.03,"truss",4)
    for x in(-44,-33,-22,-11,0,11,22,33,44):
        k=tw if abs(x)<30 else tw*sqrt(max(.2,1-((abs(x)-30)/29)**2));truss((x,-k,22.6),(x,k,22.6))
    for y in(-15,15):truss((-tl+4,y,22.2),(tl-4,y,22.2),n=44)
    LAMPS=[]
    for x in(-27.5,-22,-16.5,-11,-5.5,5.5,11,16.5,22,27.5):
        for y in(-15,-6.5,6.5,15):
            if abs(x)<8 and abs(y)<8:continue
            LAMPS.append((x,y));t.box((x,y,21.55),(1.5,.7,.35),"shell");t.box((x,y,21.36),(1.35,.56,.04),"lamp");t.pipe([(x,y,21.7),(x,y,22.6)],.03,"truss",4)
    for y in(-10.7,10.7):t.pipe([(-tl+8,y,23.9),(tl-8,y,23.9)],.62,"duct",12);[t.pipe([(x,y,23.9),(x+.12,y,23.9)],.68,"duct",12) for x in range(-44,45,8)]
    # flags, plain ones for now
    for i,x in enumerate((-20,-16.5,-13,13,16.5,20)):
        for y in(-3.4,3.4):
            c=("flagb","flagr","flagw")[(i+(y>0))%3];e=("flagw","flagw","flagb")[(i+(y>0))%3]
            for sg in(0,):t.box((x,y,18.6),(.03,2.2,3.6),c);t.box((x,y,19.9),(.04,2.2,.35),e);t.box((x,y,17.3),(.04,2.2,.35),e)
            t.pipe([(x,y-1.15,20.4),(x,y+1.15,20.4)],.03,"rail",5);[t.pipe([(x,y+q,20.4),(x,y+q,22.6)],.01,"rail",4) for q in(-1,1)]
    t.make();return LAMPS
def board():
    """the big screen over the middle"""
    p=Part("BigScreen");z0,z1=12.4,16.4;w,d=3.7,2.5
    def face(c,ux,wid,nx):
        # leaning out at the top so that people look straight at it
        a=.45;q=[(c[0]-ux[0]*wid-nx[0]*a*0,c[1]-ux[1]*wid,z0),(c[0]+ux[0]*wid,c[1]+ux[1]*wid,z0),(c[0]+ux[0]*wid+nx[0]*a,c[1]+ux[1]*wid+nx[1]*a,z1),(c[0]-ux[0]*wid+nx[0]*a,c[1]-ux[1]*wid+nx[1]*a,z1)];return q
    for n,u,o,wid in(((0,-1),(1,0),d,w),((0,1),(-1,0),d,w),((1,0),(0,1),w,d),((-1,0),(0,-1),w,d)):
        c=(n[0]*o,n[1]*o);q=face(c,u,wid,n);p.quad(q,"shell");m=[tuple(sum(k[j] for k in q)/4 for j in range(3))][0];i=[tuple(m[j]+(k[j]-m[j])*.94+(n[j]*.03 if j<2 else 0) for j in range(3)) for k in q];p.quad(i,"screen",[(0,0),(1,0),(1,1),(0,1)])
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):
        q=[(a*w,b*d,z0),(a*(w),b*(d+.45),z1),(a*(w+.45),b*d,z1)];p.quad(q if a*b<0 else q[::-1],"shell");p.quad(q[::-1] if a*b<0 else q,"shell")
    p.box((0,0,z0-.05),(2*w,2*d,.1),"shell");p.box((0,0,z1+.15),(2*w+.9,2*d+.9,.3),"shell")
    # rings of light above and below
    for z,h,k in((z1+.75,.8,1.12),(z0-.55,.6,.86)):
        pt=[(k*(w+.3)*cos(a)*1.12,k*(d+.35)*sin(a)*1.2,z) for a in np.linspace(0,2*pi,33)]
        for i,(a,b) in enumerate(zip(pt,pt[1:])):
            p.quad([(a[0],a[1],z-h/2),(b[0],b[1],z-h/2),(b[0],b[1],z+h/2),(a[0],a[1],z+h/2)],"ribbon",[(i/16,0),((i+1)/16,0),((i+1)/16,1),(i/16,1)])
            for q,s in((h/2,1),(-h/2,-1)):f=[(a[0],a[1],z+q),(b[0],b[1],z+q),(0,0,z+q)];p.quad(f if s>0 else f[::-1],"shell")
    for a in(-1,1):
        for b in(-1,1):p.pipe([(a*3,b*2,z1+.3),(a*4.,b*2.6,22.7)],.035,"truss",5);p.pipe([(a*2.6,b*1.8,z0-.3),(a*2.6,b*1.8,z0)],.05,"truss",5)
    p.make()
def seats(coll):
    me={c:seat_mesh(c) for c in "ABC"}
    me["F"]=far_seat()
    for o in me.values():bpy.context.scene.collection.objects.unlink(o)
    me["F"].data.use_fake_user=True;bpy.data.objects.remove(me.pop("F"))
    for i,(x,y,z,a,step,row,sec,j,c) in enumerate(SEATS):
        k="C" if row in((0,13) if step==0 else (0,11)) else "B" if step==1 else "A"
        o=bpy.data.objects.new("s",me[k].data);o.location=(x,y,z);o.rotation_euler=(0,0,a);coll.objects.link(o)
def lights(lamps):
    sc=bpy.context.scene;w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(*lin(0x2a3a66),1);w.node_tree.nodes["Background"].inputs[1].default_value=.35
    def area(n,loc,size,e,col=(1,1,1),to=None):
        l=bpy.data.lights.new(n,"AREA");l.shape="RECTANGLE";l.size,l.size_y=size;l.energy=e;l.color=col;o=bpy.data.objects.new(n,l);o.location=loc;sc.collection.objects.link(o);o.visible_camera=False
        if to:o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    for x in(-20,-7,7,20):
        for y in(-9,9):area("rink",(x,y,21),(5,3),1900,(1,.985,.96),(x*.92,y*.7,0))
    for s in(-1,1):area("standx",(0,s*8,20.5),(50,2),3000,(.75,.84,1),(0,s*34,6));area("standy",(s*24,0,20.5),(2,24),1900,(.75,.84,1),(s*52,0,6))
if __name__=="__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True);colours();rink();benches();goal();stand("LowerStand",LOW,WAYS,0);stand("UpperStand",UP,[],1);lamps=shell_();board()
    json.dump(dict(seats=[s[:7] for s in SEATS]),open("out/seats.json","w"),separators=(",",":"))
    print("seats",len(SEATS),"faces",sum(len(o.data.polygons) for o in bpy.data.objects if o.type=="MESH"),{o.name:len(o.data.polygons) for o in bpy.data.objects if o.type=="MESH"})
    lights(lamps);c=bpy.data.collections.new("Seats");bpy.context.scene.collection.children.link(c);seats(c);bpy.ops.file.pack_all() if "pack" in sys.argv else None
    bpy.ops.wm.save_as_mainfile(filepath=HERE+"/out/arena.blend",compress=True)
