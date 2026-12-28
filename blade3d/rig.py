"""The bones of a skater, his stances, and the building of the figure in Blender."""
import bpy,bmesh,json,os
import numpy as np
from math import *
from mathutils import Matrix,Vector
from clay import *
import skater as K
FINER=1.
def aim(d,p):
    "axes with the first along d and the second near p"
    a=unit(d);b=unit(np.asarray(p)-a*(np.asarray(p)@a));return np.stack([a,b,np.cross(a,b)],1)
def limb(a,t,l1,l2,pole):
    d=t-a;n=np.linalg.norm(d);n=min(n,(l1+l2)*.998);u=unit(d);x=(l1*l1-l2*l2+n*n)/(2*n);h=sqrt(max(0,l1*l1-x*x));p=unit(np.asarray(pole)-u*(np.asarray(pole)@u));return a+u*x+p*h,a+u*n,p
def rot(x=0,y=0,z=0):return turn((0,0,1),z)@turn((0,1,0),y)@turn((1,0,0),x)
def solve(S,J,Q):
    """from a stance to every bone: (rotation, place). Q: hips place, hips/spine/chest/head turns, feet (place of the sole, turn), top hand, where the blade points"""
    T={};T["hips"]=(Q["hipsr"],V(*Q["hips"]));go=lambda b,p:T[b][0]@(p-J[b])+T[b][1]
    T["spine"]=(Q["spine"],go("hips",J["spine"]));T["chest"]=(Q["chest"],go("spine",J["chest"]));T["neck"]=((Q["chest"]+Q["head"])/2,go("chest",J["neck"]));u,_,w=np.linalg.svd(T["neck"][0]);T["neck"]=(u@w,T["neck"][1]);T["head"]=(Q["head"],go("neck",J["head"]))
    for k in "LR":
        so,R=Q["foot"+k];so=V(*so);an=so+R@(J["foot."+k]*V(0,1,1)-V(0,0,.004));T["foot."+k]=(R,an);a=go("hips",J["thigh."+k]);p0=J["thigh."+k],J["shin."+k],J["foot."+k]
        l1,l2=np.linalg.norm(p0[1]-p0[0]),np.linalg.norm(p0[2]-p0[1]);kn,e,p=limb(a,an,l1,l2,R@V(0,-1,0)+Q["hipsr"]@V(0,-.6,.2));T["thigh."+k]=(aim(kn-a,p)@aim(p0[1]-p0[0],(0,-1,0)).T,a);T["shin."+k]=(aim(e-kn,p)@aim(p0[2]-p0[1],(0,-1,0)).T,kn)
        if np.linalg.norm(e-an)>.012:print("leg too short",k,round(np.linalg.norm(e-an),3))
        T["foot."+k]=(R,e)
    top=V(*Q["top"]);k=S["stick"];l=1.41
    for _ in range(9):        # the stick comes nearer until the upper hand reaches it
        h=unit(V(sin(Q["aim"]),-cos(Q["aim"]),0));a_=asin(min(.98,(top[2]-.012)/l));sd=h*cos(a_)-V(0,0,sin(a_));c_=T["chest"][0]@(J["arm.R"]-J["chest"])+T["chest"][1];gp=top+sd*.085*S["glove"]**.4;reach=sum(S["arm"])*.985+.040*S["glove"];d_=c_-gp;n_=np.linalg.norm(d_)
        if n_>reach:top=top+d_/n_*(n_-reach)
    if "dir" in Q:s=unit(Q["dir"]);h=unit(Q.get("flat",V(s[0],s[1],0)))
    else:h=unit(V(sin(Q["aim"]),-cos(Q["aim"]),0));a=asin(min(.98,(top[2]-.012)/l));s=h*cos(a)-V(0,0,sin(a))
    y=-unit(h-s*(h@s));z=-s;R=np.stack([np.cross(y,z),y,z],1);
    if "roll" in Q:R=R@turn((0,0,1),Q["roll"])
    T["stick"]=(R,top);G=S["glove"]
    for k,dist,sg in(("R",.085*S["glove"]**.4,-1),("L",Q.get("low",.50),1)):
        a=go("chest",J["arm."+k]);p0=J["arm."+k],J["fore."+k],J["hand."+k];l1,l2=np.linalg.norm(p0[1]-p0[0]),np.linalg.norm(p0[2]-p0[1]);pole=Q["chest"]@V(sg*.9,.8,-.45)
        ur=unit(p0[2]-p0[1]);sr=unit(V(0,-1,0)-ur*(V(0,-1,0)@ur));nr=np.cross(ur,sr)*sg
        while 1:            # the lower hand slides up until the arm is long enough
            gp=wr=top+s*dist
            uu=gp-a;uu=unit(uu-s*(uu@s));sl=0.
            for _ in range(60):   # the hand lies across the shaft, as nearly in line with the forearm as it can; slowly, or it flutters
                n=np.cross(uu,s)*sg;hu=uu*cos(sl)+s*sin(sl);wr=gp-(hu*.078+n*.029)*G;el,e,p=limb(a,wr,l1,l2,pole);w_=unit(e-el);sl=sl*.8+.2*float(np.clip(atan2(w_@s,max(.05,w_@uu)),-.85,.85));w_=w_-s*(w_@s);uu=unit(uu*.8+.2*unit(w_+uu*.03));uu=unit(uu-s*(uu@s))
            n=np.cross(uu,s)*sg;hu=uu*cos(sl)+s*sin(sl);hs=s*cos(sl)-uu*sin(sl)
            if k=="R" or np.linalg.norm(e-wr)<.004 or dist<.085*G**.4+.115*G:break
            dist-=.01
        o_=np.linalg.norm(e-wr)
        if o_>.004 and k=="L" and Q.get("again",0)<8:return solve(S,J,dict(Q,top=top+unit(a-gp)*(o_*.9+.004),again=Q.get("again",0)+1))   # still too far: the whole stick comes nearer
        if o_>.012:print("arm too short",k,round(o_,3))
        T["arm."+k]=(aim(el-a,p)@aim(p0[1]-p0[0],(0,1,0)).T,a);T["fore."+k]=(aim(e-el,p)@aim(p0[2]-p0[1],(0,1,0)).T,el);T["hand."+k]=(np.stack([hu,hs,n],1)@np.stack([ur,sr,nr],1).T,e)
    return T
def stance(S,name):
    "stances for a tall skater, fitted to the measures of S"
    f=S["hip"]/1.0;w=S["ax"]/.13
    def q(hz,hy,lean,yaw,fl,fr,top,ai,head=.12,**k):
        d=dict(hips=(k.pop("hx",0.),hy,hz*f),hipsr=rot(lean*.45,k.pop("roll_",0.),yaw*.4),spine=rot(lean*.8,0,yaw*.7),chest=rot(lean,0,yaw),head=rot(head,0,k.pop("look",yaw*.3)),footL=((fl[0]*w,fl[1]*f,fl[2]),rot(*fl[3:])),footR=((fr[0]*(w if fr[1]<.5 else min(w,1.05)),fr[1]*f*(f if fr[1]>.5 else 1),fr[2]),rot(*fr[3:])),top=V(*top)*V(S["sx"]/.205,1.,f*.5+.5),aim=ai);d.update(k);return d
    return dict(
      ready=q(.78,.17,.72,.10,(.22,.0,0,0,0,.18),(-.22,.04,0,0,0,-.18),(-.22,-.36,1.00),1.05,roll_=.07),
      stride=q(.76,.05,.80,.14,(.07,-.10,0,0,0,.02),(-.40,.66,.10,.75,-.30,-.75),(-.15,-.46,.90),.80,head=.05),
      shoot=q(.79,.02,.66,.55,(.26,-.26,0,0,0,.20),(-.22,.34,0,.0,0,-.55),(-.06,-.44,.96),1.15,look=.05),
      glide=q(.83,.10,.50,-.12,(.15,-.22,0,0,0,.06),(-.15,.20,0,0,0,-.08),(-.24,-.34,.95),.95,head=.05))[name]
def srgb(h):
    c=[(h>>s&255)/255 for s in(16,8,0)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
def material(n,kind):
    k="sk_"+n+"_"+kind
    if k in bpy.data.materials:return bpy.data.materials[k]
    m=bpy.data.materials.new(k);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED");I=b.inputs
    if n in("number","crest","pixels"):
        t=m.node_tree.nodes.new("ShaderNodeTexImage");t.image=bpy.data.images.load(os.path.abspath("tex/%s.png"%(n if n!="pixels" else "retro")),check_existing=True);m.node_tree.links.new(t.outputs[0],I["Base Color"]);t.interpolation="Closest" if n=="pixels" else "Linear"
    else:I["Base Color"].default_value=srgb(K.COL[n])
    I["Roughness"].default_value=dict(helmet=.22,helmet2=.22,visor=.05,steel=.22,holder=.35,boot=.38,boot2=.3,skin=.55,eye=.2,iris=.15,shaft=.3,cage=.25).get(n,.78)
    if n=="steel":I["Metallic"].default_value=.9
    if n=="visor":I["Alpha"].default_value=.15 if kind=="pro" else .80;I["Base Color"].default_value=srgb(0xcfe4ee if kind=="pro" else 0xf0941c);I["Specular IOR Level"].default_value=.8;m.surface_render_method="BLENDED";I["Metallic"].default_value=0. if kind=="pro" else .6
    return m
def tied(v,B,names):
    "how much every bone holds each corner"
    W=[]
    for n in names:
        a,b=B[n];ab=b-a;t=np.clip((v-a)@ab/(ab@ab),0,1);d=np.linalg.norm(v-a-t[:,None]*ab,axis=1);r=dict(hips=.13,spine=.16,chest=.17,arm=.075,fore=.075,thigh=.10,shin=.08,neck=.07,head=.09).get(n.split(".")[0],.08)
        w=1/(d/r+.02)**4
        if n[-2:] in(".L",".R") and n.split(".")[0] in("thigh","shin"):w=w*step(-.035,.035,v[:,0]*(1 if n[-1]=="L" else -1))
        W.append(w)
    W=np.array(W).T;W/=W.sum(1)[:,None];W[W<.02]=0
    if W.shape[1]>4:q=np.sort(W,1)[:,-4][:,None];W[W<q]=0
    return W/W.sum(1)[:,None]
def trace(b,g):
    "cuts the faces along the curve where g is nought"
    b.verts.ensure_lookup_table();b.verts.index_update();P=np.array([v.co[:] for v in b.verts]);d=g(P);on=set(np.where(abs(d)<.0004)[0].tolist());ev=[e for e in b.edges if d[e.verts[0].index]*d[e.verts[1].index]<0 and e.verts[0].index not in on and e.verts[1].index not in on]
    mark={b.verts[i] for i in on}
    if ev:
        A=np.array([e.verts[0].co[:] for e in ev]);B_=np.array([e.verts[1].co[:] for e in ev]);lo=np.zeros(len(ev));hi=np.ones(len(ev));s0=np.sign([d[e.verts[0].index] for e in ev])
        for _ in range(14):m=(lo+hi)/2;q=np.sign(g(A+(B_-A)*m[:,None]))==s0;lo=np.where(q,m,lo);hi=np.where(q,hi,m)
        vs=[e.verts[0] for e in ev]
        for e,v,t in zip(ev,vs,lo):n=bmesh.utils.edge_split(e,v,float(t))[1];mark.add(n)
    for f in list({f for v in mark for f in v.link_faces}):
        m=[v for v in f.verts if v in mark]
        if len(m)==2 and not any(m[1] in e.verts for e in m[0].link_edges):bmesh.utils.face_split(f,m[0],m[1])
def build(kind,log=True):
    kp=kind=="keeper"
    if kp:import keeper as KP
    if kind in("referee","driver"):import referee as RF
    S=RF.measures() if kind in("referee","driver") else K.KIND["power" if kp else kind];J,L=(K.joints(S),[]) if kind=="retro" else KP.pieces(S) if kp else RF.pieces(S,kind=="driver") if kind in("referee","driver") else K.pieces(S,kind);B=K.bones(J,S);sc=bpy.context.scene;tm=bpy.data.meshes.new("tmp");tris=0;out=[]
    arm=bpy.data.armatures.new("Bones_"+kind);ao=bpy.data.objects.new("Skater_"+kind,arm);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode="EDIT")
    for n,(a,b) in B.items():e=arm.edit_bones.new(n);e.head=a;e.tail=b
    e=arm.edit_bones.new("stick");e.head=(0,0,0);e.tail=(0,0,-.3)
    par=dict(spine="hips",chest="spine",neck="chest",head="neck",arm="chest",fore="arm",hand="fore",thigh="hips",shin="thigh",foot="shin",stick="hips")
    for n in list(B)+["stick"]:
        b,_,k=n.partition(".")
        if b in par:p=par[b];arm.edit_bones[n].parent=arm.edit_bones[p+("."+k if k and p+"."+k in B else "")]
    bpy.ops.object.mode_set(mode="OBJECT")
    def add(name,v,f,mats,normals,W,names,uv=None,smooth=True,luv=None):
        nonlocal tris
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in v],[],[tuple(int(i) for i in q) for q in f]);u=list(dict.fromkeys(mats))
        for m in u:me.materials.append(material(m,kind))
        me.polygons.foreach_set("material_index",np.array([u.index(m) for m in mats],"i4"));l=me.uv_layers.new(name="uv")
        if uv is not None:
            vi=np.zeros(len(me.loops),"i4");me.loops.foreach_get("vertex_index",vi);nl=np.zeros(len(me.loops),"i4")
            for p in me.polygons:nl[list(p.loop_indices)]=p.material_index
            q=np.array([uv(v[i],u[m]) for i,m in zip(vi,nl)],"f4");l.data.foreach_set("uv",q.ravel())
        if luv is not None:l.data.foreach_set("uv",np.array([c for q in luv for c in q],"f4").ravel())
        me.polygons.foreach_set("use_smooth",np.full(len(f),smooth));me.update()
        if normals is not None:me.normals_split_custom_set_from_vertices([tuple(n) for n in normals])
        o=bpy.data.objects.new(name+"_"+kind,me);sc.collection.objects.link(o);o.parent=ao
        for j,n in enumerate(names):
            g=o.vertex_groups.new(name=n)
            for w in np.unique(W[:,j].round(3)):
                if w>0:g.add(np.where(W[:,j].round(3)==w)[0].tolist(),float(w),"REPLACE")
        md=o.modifiers.new("Bones","ARMATURE");md.object=ao;tris+=sum(len(q)-2 for q in f);out.append(o)
    for p in L:
        v,f=skin(p.f,p.lo,p.hi,p.h);me=bpy.data.meshes.new("t");me.from_pydata(v.tolist(),[],f.tolist());o=bpy.data.objects.new("t",me);sc.collection.objects.link(o)
        most=p.faces*FINER       # thinned before the colours are cut, so that stripes stay clean
        if len(f)>most:
            m=o.modifiers.new("d","DECIMATE");m.ratio=most/len(f)
        dg=bpy.context.evaluated_depsgraph_get();b=bmesh.new();b.from_object(o,dg);bpy.data.objects.remove(o)
        for co,no,reg in p.cuts:
            geo=b.faces[:]
            if reg is not None:C=np.array([q.calc_center_median()[:] for q in geo]);r=reg(C);geo=[q for q,k in zip(geo,r) if k]
            es={e for q in geo for e in q.edges};vs={x for q in geo for x in q.verts};bmesh.ops.bisect_plane(b,geom=list(vs)+list(es)+geo,dist=.0006,plane_co=Vector(co),plane_no=Vector(no))
        for g in p.lines:trace(b,g)
        b.verts.ensure_lookup_table();b.verts.index_update();b.normal_update();v=np.array([q.co[:] for q in b.verts]);f=[[q.index for q in g.verts] for g in b.faces];C=np.array([g.calc_center_median()[:] for g in b.faces]);N=np.array([g.normal[:] for g in b.faces]);b.free()
        N0=slope(p.f,C);mats=list(p.paint(C,N0));nv=slope(p.f,v)
        def ties():
            W=tied(v,B,p.tie)
            if p.name in("Boot","Lace"):t=step(.115*S["skate"],.235*S["skate"],v[:,2])*.95;W=np.stack([1-t,t],1)
            return W
        big=S["body"];cz=S["chest"];nw,n0,n1=.150*big**.8,cz-.165*big**.6,cz+.060*big**.4;cw,c0,c1=.098*big**.9,cz-.125*big**.6,cz+.055
        uv=(lambda q,m:((nw-q[0])/(2*nw),(q[2]-n0)/(n1-n0)) if m=="number" else ((q[0]+cw)/(2*cw),(q[2]-c0)/(c1-c0)) if m=="crest" else (0,0)) if p.name=="Jersey" else None
        add(p.name+(".L" if p.mirror else ""),v,f,mats,nv,ties(),p.tie,uv)
        if p.mirror:m=V(-1,1,1);t=[n.replace(".L",".R") for n in p.tie];add(p.name+".R",v*m,[q[::-1] for q in f],mats,nv*m,ties(),t,uv)
    if kind=="retro":
        import retro
        for name,v,f,luv,t in retro.figure(S,J,"tex/retro.png"):add(name,v,f,["pixels"]*len(f),None,tied(v,B,t),t,smooth=False,luv=luv)
    elif not kp and kind not in("referee","driver"):v,f=K.visor(S,kind);me=v-V(0,.02,S["head"]);add("Visor",v,f,["visor"]*len(f),np.array([unit(q*V(1,1,.3)) for q in me]),np.ones((len(v),1)),["head"])
    if kind not in("referee","driver"):v,f,c=(KP if kp else K).stick(S);add("Stick",v,f,c,None,np.ones((len(v),1)),["stick"],smooth=False)
    ao["kind"]=kind
    if log:print(kind,"triangles",tris,{o.name:sum(len(q.vertices)-2 for q in o.data.polygons) for o in out})
    return ao,S,J
def pose(ao,S,J,Q,frame=None):
    T=solve(S,J,Q) if "hipsr" in Q else Q
    for n in ["hips","spine","chest","neck","head"]+[b+"."+k for b in("arm","fore","hand","thigh","shin","foot") for k in "LR"]+["stick"]:
        R,o=T[n]
        b=ao.pose.bones[n];p=V(0,0,0) if n=="stick" else J[n];M=Matrix.Identity(4)
        for i in range(3):
            for j in range(3):M[i][j]=float(R[i][j])
            M[i][3]=float(o[i]-(R@p)[i])
        b.matrix=M@b.bone.matrix_local;bpy.context.view_layer.update()
        if frame is not None:
            for d in("location","rotation_quaternion"):b.keyframe_insert(d,frame=frame)
