import json,struct,io,numpy as np
from PIL import Image
JN=["root","pelvis","waist","chest","neck","head","r_shin","r_thigh","r_foot","r_hand","r_fingers","r_forearm","r_upper_arm","l_shin","l_thigh","l_foot","l_forearm","l_hand","l_fingers","l_upper_arm"]
HP=[0,0,1,2,3,4,7,1,6,11,9,12,3,14,1,13,19,16,17,3]     # tree parent
WR={0:10497,1:33648,2:33071,3:33071}
def lin(c):
    """0..1 screen colours (n,3) -> linear uint16 RGBA as glTF wants"""
    c=np.clip(np.asarray(c,float),0,1);l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);r=np.full((len(c),4),65535,np.uint16);r[:,:3]=np.round(l*65535);return r
class G:
    def __init__(s,title):
        s.b=bytearray();s.j=dict(asset=dict(version="2.0",generator="ROM asset export"),scene=0,scenes=[dict(name=title,nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],textures=[],images=[],samplers=[]);s._t={}
    def view(s,d):
        while len(s.b)%4:s.b.append(0)
        s.j["bufferViews"].append(dict(buffer=0,byteOffset=len(s.b),byteLength=len(d)));s.b+=d;return len(s.j["bufferViews"])-1
    def acc(s,a,ct,ty,norm=False,mm=False,bv=None,off=0):
        a=np.asarray(a);d=dict(componentType=ct,count=len(a),type=ty)
        if bv is None:d["bufferView"]=s.view(a.tobytes())
        else:
            d["bufferView"]=bv
            if off:d["byteOffset"]=off
        if norm:d["normalized"]=True
        if mm:d["min"]=[float(x) for x in np.atleast_1d(a.min(0))];d["max"]=[float(x) for x in np.atleast_1d(a.max(0))]
        s.j["accessors"].append(d);return len(s.j["accessors"])-1
    def mat(s,t,unlit,name="",blend=None):
        """t = (rgba, ms, mt) or None"""
        q=s.j;pbr=dict(metallicFactor=0,roughnessFactor=1)
        if t is not None:
            b=io.BytesIO();Image.fromarray(t[0]).save(b,"PNG");q["images"].append(dict(bufferView=s.view(b.getvalue()),mimeType="image/png",name=name));sm=dict(magFilter=9729,minFilter=9729,wrapS=WR.get(t[1],10497),wrapT=WR.get(t[2],10497))
            if sm not in q["samplers"]:q["samplers"].append(sm)
            q["textures"].append(dict(source=len(q["images"])-1,sampler=q["samplers"].index(sm)));pbr["baseColorTexture"]=dict(index=len(q["textures"])-1)
        m=dict(name=name,pbrMetallicRoughness=pbr,doubleSided=True)
        if t is not None and (t[0][...,3]<250).any():
            a=t[0][...,3]
            if blend or (blend is None and ((a>8)&(a<248)).mean()>.02):m["alphaMode"]="BLEND"
            else:m.update(alphaMode="MASK",alphaCutoff=.5)
        if unlit:m["extensions"]={"KHR_materials_unlit":{}};q["extensionsUsed"]=["KHR_materials_unlit"]
        q["materials"].append(m);return len(q["materials"])-1
    def save(s,p):
        while len(s.b)%4:s.b.append(0)
        s.j["buffers"]=[dict(byteLength=len(s.b))];j={k:v for k,v in s.j.items() if v!=[]};q=json.dumps(j,separators=(",",":")).encode();q+=b" "*(-len(q)%4)
        open(p,"wb").write(b"glTF"+struct.pack("<II",2,12+8+len(q)+8+len(s.b))+struct.pack("<I",len(q))+b"JSON"+q+struct.pack("<I",len(s.b))+b"BIN\0"+bytes(s.b))
def quat(M):
    """column-convention rotation matrices (n,3,3) -> xyzw"""
    m=M;t=np.stack([1+m[:,0,0]-m[:,1,1]-m[:,2,2],1-m[:,0,0]+m[:,1,1]-m[:,2,2],1-m[:,0,0]-m[:,1,1]+m[:,2,2],1+m[:,0,0]+m[:,1,1]+m[:,2,2]],1);i=t.argmax(1);q=np.zeros((len(m),4))
    A=m[:,2,1]-m[:,1,2];B=m[:,0,2]-m[:,2,0];C=m[:,1,0]-m[:,0,1];X=m[:,0,1]+m[:,1,0];Y=m[:,0,2]+m[:,2,0];Z=m[:,1,2]+m[:,2,1]
    T=t[np.arange(len(m)),i];q=np.where((i==0)[:,None],np.stack([T,X,Y,A],1),np.where((i==1)[:,None],np.stack([X,T,Z,B],1),np.where((i==2)[:,None],np.stack([Y,Z,T,C],1),np.stack([A,B,C,T],1))))
    q/=np.linalg.norm(q,axis=1)[:,None]
    for k in range(1,len(q)):
        if (q[k]*q[k-1]).sum()<0:q[k]*=-1
    return q
def local(MP):
    """MP list of (M,P) -> local rot (n,20,3,3 column form), trans (n,20,3)"""
    M=np.stack([m[0][:20] for m in MP]);P=np.stack([m[1][:20] for m in MP]);L=np.zeros_like(M);T=np.zeros_like(P)
    for j in range(1,20):
        q=HP[j]
        if q==0:L[:,j]=M[:,j];T[:,j]=P[:,j]
        else:Mt=M[:,q].transpose(0,2,1);L[:,j]=M[:,j]@Mt;T[:,j]=np.einsum("ni,nij->nj",P[:,j]-P[:,q],Mt)
    return L.transpose(0,1,3,2),T
FREE=[1,2,3,7,12,14,19]
def char(path,title,mesh,scale,anims,partnames,rest,loader=None):
    """mesh: w3.Mesh or None (skeleton only); anims: list of (name, Anim, build)"""
    g=G(title);j=g.j;j["nodes"].append(dict(name=title,children=[1],scale=[.01*scale]*3));j["scenes"][0]["nodes"]=[0]
    for k in range(1,20):
        q=HP[k];n=dict(name=JN[k],translation=[float(x) for x in rest[k]-(rest[q] if q else 0)]);ch=[c for c in range(1,20) if HP[c]==k and c!=k and k]
        if ch:n["children"]=ch
        j["nodes"].append(n)
    if mesh is not None:
        ib=np.repeat(np.eye(4,dtype=np.float32)[None],19,0)
        for k in range(19):ib[k,3,:3]=-rest[k+1]
        j["skins"]=[dict(joints=list(range(1,20)),inverseBindMatrices=g.acc(ib.reshape(19,16),5126,"MAT4"),skeleton=1)];pr=[]
        for t in range(len(mesh.tex)):
            F=mesh.F[mesh.TI==t]
            if not len(F):continue
            u,inv=np.unique(F.ravel(),return_inverse=True);im=mesh.tex[t];V=mesh.V[u].astype(np.float32);lit=mesh.LIT[u].all()
            jo=np.zeros((len(u),4),np.uint8);jo[:,0]=mesh.J[u]-1;w=np.zeros((len(u),4),np.uint8);w[:,0]=255;uv=((mesh.UV[u]+.25)/[im[0].shape[1],im[0].shape[0]]).astype(np.float32)
            at=dict(POSITION=g.acc(V,5126,"VEC3",mm=True),TEXCOORD_0=g.acc(uv,5126,"VEC2"),JOINTS_0=g.acc(jo,5121,"VEC4"),WEIGHTS_0=g.acc(w,5121,"VEC4",norm=True))
            N=mesh.N[u].astype(np.float32);l=np.linalg.norm(N,axis=1)
            if lit and (l>.1).all():at["NORMAL"]=g.acc((N/l[:,None]).astype(np.float32),5126,"VEC3")
            else:c=lin(mesh.C[u]/255);at["COLOR_0"]=g.acc(c,5123,"VEC4",norm=True)
            pr.append(dict(attributes=at,indices=g.acc(inv.astype(np.uint16),5123,"SCALAR"),material=g.mat(im,not lit,partnames[t])))
        j["meshes"].append(dict(name=title,primitives=pr));j["nodes"].append(dict(name="body",mesh=0,skin=0));j["scenes"][0]["nodes"].append(20)
    tm={}
    if anims:j["animations"]=[]
    for nm,a in anims:
        L,T=local([a.pose(2*k) for k in range(a.keys)]);n=a.keys
        if n not in tm:tm[n]=g.acc(np.arange(n,dtype=np.float32)/10,5126,"SCALAR",mm=True)
        Q=np.stack([quat(L[:,k]) for k in range(1,20)]);Q=np.round(Q*32767).astype("<i2");bv=g.view(Q.tobytes());tv=g.view(T[:,FREE].transpose(1,0,2).astype("<f4").tobytes());S=[];C=[]
        for k in range(1,20):S.append(dict(input=tm[n],output=g.acc(Q[k-1],5122,"VEC4",True,bv=bv,off=(k-1)*n*8)));C.append(dict(sampler=len(S)-1,target=dict(node=k,path="rotation")))
        for i,k in enumerate(FREE):S.append(dict(input=tm[n],output=g.acc(np.zeros((n,3),np.float32),5126,"VEC3",bv=tv,off=i*n*12)));C.append(dict(sampler=len(S)-1,target=dict(node=k,path="translation")))
        j["animations"].append(dict(name=nm,samplers=S,channels=C))
    g.save(path)
def geo(path,title,q,scale=.01,rot=None):
    """static triangle soup"""
    g=G(title);j=g.j;j["nodes"].append(dict(name=title,mesh=0,scale=[scale]*3));j["scenes"][0]["nodes"]=[0];pr=[]
    for t in sorted(set(q.TI.tolist())):
        k=q.TI==t;V=q.V[k].reshape(-1,3);C=lin(q.C[k].reshape(-1,3));tx=q.tex[t] if t>=0 and t<len(q.tex) else None
        X=np.concatenate([V.astype(np.float32).view(np.uint8).reshape(len(V),-1),C.view(np.uint8).reshape(len(V),-1)],1)
        if tx is not None:uv=(q.UV[k].reshape(-1,2)/[tx[0].shape[1],tx[0].shape[0]]).astype(np.float32);X=np.concatenate([X,uv.view(np.uint8).reshape(len(V),-1)],1)
        u,ix,inv=np.unique(X,axis=0,return_index=True,return_inverse=True);at=dict(POSITION=g.acc(V[ix].astype(np.float32),5126,"VEC3",mm=True),COLOR_0=g.acc(C[ix],5123,"VEC4",norm=True))
        if tx is not None:at["TEXCOORD_0"]=g.acc(uv[ix],5126,"VEC2")
        pr.append(dict(attributes=at,indices=g.acc(inv.ravel().astype(np.uint32),5125,"SCALAR"),material=g.mat(tx,True,str(tx[3]) if tx is not None and len(tx)>3 else "plain")))
    j["meshes"].append(dict(name=title,primitives=pr));g.save(path)
