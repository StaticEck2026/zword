import numpy as np, ctypes
from wt import *
REST=[(s8(0x800307c0+2*i),s8(0x800307c1+2*i)) for i in range(20)]
ORDER=[s8(0x800307e8+i) for i in range(1,20)] if False else [s8(0x800307e8+i) for i in range(20)][1:]
PAR=[s8(0x800307fc+i) for i in range(20)]
SEAM={2:(3,1),4:(5,3),7:(1,6),14:(1,13),11:(12,9),16:(19,17),1:(14,7)}  # joint:(first group, second group)
def model(i):
    """returns verts Nx3 (rest pose), uv Nx2, col Nx3 bytes, lit flag, tris, seam counts"""
    g=get(i);sc=g[0]+1;n=g[1]&127;lit=g[1]>>7;nf=g[2]
    off=[((g[4+k]^128)-128)*16 for k in range(3)]
    b=np.frombuffer(g[8:8+8*n],np.uint8).reshape(n,8)
    xyz=(b[:,:3].astype(np.int8).astype(int)+off)*sc
    uv=np.stack([b[:,3].astype(int)+(g[7]&0xf0),b[:,4].astype(int)+((g[7]<<4)&0xf0)],1)
    f=np.frombuffer(g[8+8*n:8+8*n+3*nf],np.uint8).reshape(nf,3).astype(int)
    return xyz,uv,b[:,5:8],lit,f,(g[3]>>4,g[3]&15)
def rgba(p):
    p=np.asarray(p,dtype=int);r=p>>11&31;g=p>>6&31;b=p>>1&31
    return np.stack([r<<3|r>>2,g<<3|g>>2,b<<3|b>>2,(p&1)*255],-1).astype(np.uint8)
def pal(i):g=get(i);return list(struct.unpack(">%dH"%(len(g)//2),g[:len(g)//2*2]))
def tex(ti,p,flip=False):
    """RGBA image of texture file ti with palette list p; plus wrap modes"""
    g=get(ti);ty=g[2];w,h=1<<g[6],1<<g[7];d=np.frombuffer(g[8:],np.uint8)
    if ty==0:d=np.stack([d>>4,d&15],1).ravel()
    else:pass
    p=(list(p)+[0]*256)[:256]
    if len(d)<w*h:d=np.concatenate([d,np.zeros(w*h-len(d),np.uint8)])
    im=rgba(np.array(p)[d[:w*h]].reshape(h,w))
    return (im[:,::-1].copy() if flip else im),g[4],g[5]
SKF=[s16(0x8003086c+2*i) for i in range(23)]
MASK=[u16(0x80030860+2*i) for i in range(3)];SH=[6+5,6,1]
def recol(pl,slot,skin,c1=15,c2=15):
    """apply the game's colour keys: red ramp=skin tone, green and blue ramps=costume colours"""
    out=list(pl[:16])
    if len(pl)>16:
        ramp=pal(0xa51)
        for v,c in((1,c1),(2,c2)):
            for k in range(16):
                key=pl[16+k] if 16+k<len(pl) else 0
                if key>=2 and key&~MASK[v]&0xffff==0:
                    out[k]=pl[k] if c>=15 else ramp[(c<<4)+(15-((key&MASK[v])>>SH[v]>>1))]
    if SKF[slot]:
        sk=pal(SKF[slot])
        for k in range(16):
            x=pl[k]
            if x>=2 and x&~MASK[0]&0xffff==0:out[k]=sk[(skin<<4)+((x&MASK[0])>>SH[0]>>1)]
    return out
def attire(wid,k):
    p=u32(u32(0x80036710+4*(wid>>8&31))+4*((wid&31)-1))+4*k;b=D[o(p):o(p)+4]
    return max(b[1]-1,0),max(b[0]-1,0),(b[3]-1)&15,(b[2]-1)&15   # costume, head, colour2, extra
def bscale(wid):return struct.unpack(">f",D[o(0x800318c0+4*(u16(u32(0x80031998+4*(wid>>8&31))+2*((wid&31)-1))>>12&7)):][:4])[0]
def wrestler(wid,cst,hd,c1=15,c2=15):
    """list of parts: (joint, model file, texture file, palette list or file)"""
    h=heads(wid);h=h[hd if hd<len(h) else 0];b=body(wid);cst=cst if cst<ncost(b) else 0
    ms,_=cost(b,cst,0);M=modelset(ms);_,tp=cost(b,cst,h[11]);P=[]
    for j in range(1,20):
        s=SLOT[j]
        if s>=0:P.append((j,M[s],tp[s][1],recol(pal(tp[s][0]),j,h[11],c1,c2)))
        elif j==4:P.append((4,h[0],h[4],recol(pal(h[3]),4,h[11],c1,c2)))
        elif j==5:P.append((5,h[1],h[6],pal(h[5])))
    if h[2]:P.append((20,h[2],h[8],pal(h[7])))
    return P
def rotm(r):
    a=np.radians(r);sx,sy,sz=np.sin(a);cx,cy,cz=np.cos(a)
    return np.array([[cz*cy,sz*cx+cz*sy*sx,sz*sx-cz*sy*cx],[-sz*cy,cz*cx-sz*sy*sx,cz*sx+sz*sy*cx],[sy,-cy*sx,cy*cx]])
def sm(v,b):s=1<<(b-1);return -(v&(s-1)) if v&s else v
class Anim:
    def __init__(s,i):
        g=get(i);s.n=u=struct.unpack(">HH",g[:4]);s.keys=(len(g)-4)//98;s.R=np.zeros((s.keys,20,3));s.T=np.zeros((s.keys,20,3))
        for k in range(s.keys):
            p=4+98*k;base=None
            for j in range(1,20):
                w=int.from_bytes(g[p:p+4],"big");p+=4
                s.R[k,j]=[(w&1023)*.3515625,(w>>10&1023)*.3515625,(w>>20&1023)*.3515625]
                if w>>31:
                    if w>>30&1:t=np.array([sm(c,8)*.5 for c in g[p:p+3]])+base;p+=3
                    else:
                        q=int.from_bytes(g[p:p+4],"big");p+=4;t=base=np.array([sm(q&0x7ff,11),sm(q>>11&0x7ff,11),sm(q>>22&0x3ff,10)],float)
                    s.T[k,j]=t
            assert p==4+98*k+98
    def pose(s,f):
        """frame f (60ths/…): keys every 2 frames; returns rot matrices, positions"""
        k=min(int(f//2),s.keys-1);a=(f-2*k)/2;R=s.R[k].copy();T=s.T[k].copy()
        if a>0 and k+1<s.keys:
            R2=s.R[k+1];T=T+(s.T[k+1]-T)*a
            for j in range(1,20):
                d=(R2[j]-R[j]+180)%360-180
                if abs(d[0])>120 and abs(d[2])>120:
                    d2=np.array([(d[0]+180+180)%360-180,d[1],(d[2]+180+180)%360-180]);d=d2
                R[j]=R[j]+d*a
        return build(R,T)
def build(R,T):
    M=np.zeros((21,3,3));P=np.zeros((21,3))
    for j in ORDER:
        M[j]=rotm(R[j]);q=PAR[j]
        P[j]=T[j] if q==0 else np.array([REST[j][0]-REST[q][0],REST[j][1]-REST[q][1],0])@M[q]+P[q]
    M[20]=M[4];P[20]=P[4]
    return M,P
L3=ctypes.CDLL(R+"ras.so")
class Mesh:
    def __init__(s,parts):
        V=[];UV=[];C=[];LIT=[];J=[];F=[];TI=[];s.tex=[];off=0
        for j,mi,ti,p in parts:
            xyz,uv,col,lit,f,(a,b)=model(mi)
            jj=np.full(len(xyz),j if j<20 else 4)
            if j in SEAM:jj[:a]=SEAM[j][0];jj[a:a+b]=SEAM[j][1]
            F.append(f+off);off+=len(xyz);V.append(xyz);UV.append(uv);C.append(col);LIT.append(np.full(len(xyz),lit));J.append(jj);TI.append(np.full(len(f),len(s.tex)))
            s.tex.append(tex(ti,p,13<=j<20 and j!=15 and ti<0x9ed))
        s.V=np.concatenate(V).astype(float);s.UV=np.concatenate(UV);s.C=np.concatenate(C);s.LIT=np.concatenate(LIT);s.J=np.concatenate(J);s.F=np.concatenate(F);s.TI=np.concatenate(TI)
        A=b"";T=[]
        for im,ms,mt in s.tex:T+=[im.shape[1],im.shape[0],ms,mt,len(A)];A+=im.tobytes()
        s.A=A;s.T=np.array(T,np.int32)
        s.rest=np.array([(*REST[j],0) for j in range(20)],float)
        s.N=s.C.astype(np.int8)/127.
    def posed(s,MP):
        M,P=MP;v=s.V-s.rest[s.J];return np.einsum("ni,nij->nj",v,M[s.J])+P[s.J],np.einsum("ni,nij->nj",s.N,M[s.J])
def view(yaw,pitch):
    a,b=np.radians([yaw,pitch]);Y=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);X=np.array([[1,0,0],[0,np.cos(b),np.sin(b)],[0,-np.sin(b),np.cos(b)]]);return Y@X
def draw(meshes,W,H,sc,cx,cy,vm):
    """meshes: list of (Mesh,(M,P)); orthographic"""
    out=np.zeros((H,W,4),np.uint8);zb=np.full((H,W),-1e9,np.float32)
    for m,mp in meshes:
        v,n=m.posed(mp);v=v@vm;n=n@vm
        l=np.clip(.55+.5*(n@np.array([.35,.5,.79])),0,1.15)[:,None].repeat(3,1);c=np.where(m.LIT[:,None]>0,l,m.C/255.)
        X=np.concatenate([(cx+v[:,:1]*sc),(cy-v[:,1:2]*sc),v[:,2:3],m.UV+.25,c],1).astype(np.float32)
        t=X[m.F].reshape(-1,24).copy(order="C");ti=m.TI.astype(np.int32).copy()
        L3.ras(len(t),t.ctypes.data_as(ctypes.c_void_p),ti.ctypes.data_as(ctypes.c_void_p),m.T.ctypes.data_as(ctypes.c_void_p),m.A,W,H,out.ctypes.data_as(ctypes.c_void_p),zb.ctypes.data_as(ctypes.c_void_p))
    return out
RESTPOSE=(np.repeat(np.eye(3)[None],21,0),np.array([(*REST[j],0) for j in range(20)]+[(*REST[4],0)],float))
