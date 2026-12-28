"""python gameman.py [keeper|referee|driver]  -> app/skater.bin, app/keeper.bin, app/referee.bin, app/driver.bin: POWER as one mesh in three finenesses. Corners know their colour by number, so that
the game can dress teams; how open each corner lies to the light is worked out here."""
import bpy,sys,struct,time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import rig,skater
KIND=sys.argv[1] if len(sys.argv)>1 else "power"   # or keeper, referee
if KIND in("referee","driver"):import referee
BONES=["hips","spine","chest","neck","head"]+[b+".L" for b in("arm","fore","hand")]+[b+".R" for b in("arm","fore","hand")]+[b+".L" for b in("thigh","shin","foot")]+[b+".R" for b in("thigh","shin","foot")]+["stick"]
KINDS=["jersey","jersey2","red","navy","pants","sock","helmet","helmet2","dark","skin","lip","eye","iris","brow","glove","glove2","palm","boot","boot2","lace","holder","steel","shaft","shaft2","tape","tape2","visor","number","crest","pad","pad2","cage"]
bpy.ops.wm.read_factory_settings(use_empty=True);ao,S,J=rig.build(KIND,False);parts=[o for o in ao.children]
for o in parts:
    for m in list(o.modifiers):o.modifiers.remove(m)
off={o.name:(0,0,-3. if o.name.startswith("Stick") else 0) for o in parts}  # the stick lies apart, it must not shade the body
def rays(n):
    i=np.arange(n)+.5;r=np.sqrt(i/n);a=np.pi*(1+5**.5)*i;return np.c_[r*np.cos(a),r*np.sin(a),np.sqrt(1-i/n)]
R=rays(56);V_=[];F_=[]
for o in parts:
    if o.name.startswith("Visor"):continue
    b=len(V_);d=off[o.name];V_+=[(v.co[0],v.co[1],v.co[2]+d[2]) for v in o.data.vertices];F_+=[[b+i for i in p.vertices] for p in o.data.polygons]
tree=BVHTree.FromPolygons(V_,F_);t0=time.time();light={}
for o in parts:
    d=off[o.name][2];me=o.data;N=np.zeros((len(me.vertices),3))
    for p in me.polygons:
        for i in p.vertices:N[i]+=np.array(p.normal)*p.area
    A=np.ones(len(N));kd=KDTree(len(N))
    for i,v in enumerate(me.vertices):
        kd.insert(v.co,i);n=N[i]/(np.linalg.norm(N[i])+1e-9);t=np.cross(n,(0,0,1) if abs(n[2])<.9 else (1,0,0));t/=np.linalg.norm(t);D=R@np.stack([t,np.cross(n,t),n]);q=Vector((v.co[0],v.co[1],v.co[2]+d))+Vector(n)*.004;hit=0.
        for r in D:
            h=tree.ray_cast(q,Vector(r),.45)[3]
            if h is not None:hit+=1-h/.45*.8
        A[i]=1-hit/len(R)
    kd.balance();light[o.name.split('_')[0]]=(kd,A)
print("light",round(time.time()-t0),"s",flush=True)
FINE=[1.,.36,.10];out=[];PIECES={o.name.split('_')[0] for o in parts if o.name.split('_')[0].split('.')[0] in('Jersey','Pants','Sock','Glove','Helmet','Head','Boot')}
for lv,ratio in enumerate(FINE):
    if lv:
        for o in list(parts):bpy.data.objects.remove(o)
        bpy.data.objects.remove(ao);rig.FINER=ratio;ao,S,J=rig.build(KIND,False);parts=[o for o in ao.children]
        for o in parts:
            for m in list(o.modifiers):o.modifiers.remove(m)
    P=[];Nn=[];U=[];B=[];W=[];C=[];L=[];I=[];tri=0
    for o in parts:
        base=o.name.split("_")[0].split(".")[0]
        if lv==2 and base in("Brows","Eyes","Lace","Strap","Straps","Bib"):continue
        k={"Visor":[1,.6,.3],"Eyes":[1,.4,0],"Stick":[1,1,.8],"Jersey":[1,1,1],"Pants":[1,1,1],"Sock":[1,1,1],"Glove":[1,1,1],"Helmet":[1,1,1],"Head":[1,1,1],"Boot":[1,1,1],"Pad":[1,1,1],"Catcher":[1,1,1],"Blocker":[1,1,1],"Mask":[1,1,1],"Cage":[1,.6,.3],"Steel":[1,.7,.5],"Holder":[1,.7,.4]}.get(base,FINE)[lv]
        if k<1:m=o.modifiers.new("d","DECIMATE");m.ratio=k;m.delimit={"MATERIAL"} if False else set()
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles();gn=[g.name for g in o.vertex_groups];uv=me.uv_layers[0].data if me.uv_layers else None;kd,A=light[o.name.split('_')[0]];seen={}
        mats=[KINDS.index(m.name.split("_")[1]) for m in me.materials];cn=me.corner_normals;hold=[]
        for v in me.vertices:
            g=sorted(((x.weight,BONES.index(gn[x.group])) for x in v.groups if x.weight>.01),reverse=True)[:4];s=sum(x[0] for x in g) or 1;g=[(x[0]/s,x[1]) for x in g]+[(0,0)]*(4-len(g));hold.append(g)
        # painted pictures (number, crest) need their own corners; elsewhere all corners alike are one
        for t in me.loop_triangles:
            c=mats[t.material_index];st=referee.stripe(S,J,[tuple(me.vertices[me.loops[li].vertex_index].co) for li in t.loops]) if KIND=="referee" and c==27 else None
            for a_,li in enumerate(t.loops):
                vi=me.loops[li].vertex_index;n=tuple(round(x,2) for x in cn[li].vector);q=(round(uv[li].uv[0],4),round(1-uv[li].uv[1],4)) if c in(27,28) else (0,0);q=(round(st[a_],4),0) if st else q;key=(vi,c,n,q)
                if key not in seen:
                    seen[key]=len(P);co=me.vertices[vi].co;P.append(tuple(co));Nn.append(tuple(cn[li].vector));U.append(q);C.append(c);B.append([x[1] for x in hold[vi]]);W.append([x[0] for x in hold[vi]]);L.append(float(np.mean([A[j] for _,j,_ in kd.find_n(co,3)])) if lv else A[vi])
                I.append(seen[key])
            tri+=1
        ev.to_mesh_clear()
        if k<1:o.modifiers.remove(o.modifiers["d"])
    P=np.array(P,"f4");Nn=np.array(Nn,"f4");P=P[:,[0,2,1]]*(1,1,-1);Nn=Nn[:,[0,2,1]]*(1,1,-1);n=len(P);I=np.array(I,"i4").reshape(-1,3)[:,::-1];print("fineness",lv,tri,"triangles",n,"corners",flush=True)
    col=np.zeros((n,4),"f4");col[:,0]=np.array(C)/32.;col[:,1]=L
    out.append(struct.pack("<II",n,len(I)*3)+b"".join(np.ascontiguousarray(a).tobytes() for a in(P.astype("f4"),Nn.astype("f4"),np.array(U,"f4"),col,np.array(B,"i4"),np.array(W,"f4"),I)))
open("app/%s.bin"%("skater" if KIND=="power" else KIND),"wb").write(struct.pack("<I",len(out))+b"".join(out))
