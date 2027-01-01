"""python farfans.py [see] -> app/fansf_look.png, app/fansf_kit.png, app/fansf.txt   The supporters as seen from further off: small pictures of
each of the four, in eight poses, from seven sides (the other side is the same turned over) and two heights, made from the fine ones in crowd4.bin.
look: light and dark with the light of the hall in it; a: nothing 0, somebody .5, his skin 1. kit: shirt, trim, trousers, hair."""
import numpy as np,struct,sys,ctypes,os
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import distance_transform_edt
L_=ctypes.CDLL("tripo/zb.so");p_=lambda a:a.ctypes.data_as(ctypes.c_void_p)
W,H,S,PAD=73,128,6,3
AZ=[0,30,60,90,120,150,180];EL=[7,36];P0=np.array([-.14,.62,0.])
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def way(w):
    e=np.stack([np.floor(w/256),np.mod(w,256)],1)/127.5-1;n=np.stack([e[:,0],1-abs(e[:,0])-abs(e[:,1]),e[:,1]],1);g=n[:,1]<0;sx=np.where(n[:,0]>=0,1,-1);sz=np.where(n[:,2]>=0,1,-1)
    x=np.where(g,(1-abs(n[:,2]))*sx,n[:,0]);z=np.where(g,(1-abs(n[:,0]))*sz,n[:,2]);return unit(np.stack([x,n[:,1],z],1))
def load():
    b=open("app/crowd4.bin","rb").read();o=4;r=[]
    for k in range(struct.unpack_from("<I",b)[0]):
        n,q=struct.unpack_from("<II",b,o);o+=8;A=[]
        for c in(3,3,2,2,4,4,4,4):A.append(np.frombuffer(b,"<f4",n*c,o).reshape(n,c).astype(float));o+=n*c*4
        I=np.frombuffer(b,"<i4",q,o).reshape(-1,3);o+=q*4;r.append((A,I))
    return [r[k*3] for k in range(4)]                                            # the finest of each
def poses(A):
    v,n,uv,u2,c0,c1,c2,c3=A;o=[];arm=u2[:,1]*(u2[:,0]<1.5)
    for g in(0,.75,-.75):
        t=g*np.maximum(c3[:,2],0);x=v.copy();m=n.copy();c,s=np.cos(t),np.sin(t);a=x[:,0]-c3[:,3];x[:,0]=c*a+s*x[:,2]+c3[:,3];x[:,2]=-s*a+c*v[:,2];m[:,0]=c*n[:,0]+s*n[:,2];m[:,2]=-s*n[:,0]+c*n[:,2];o.append((x,m))
    o.append((v+c0[:,:3],way(c0[:,3])))
    for b in(1,-1):x=v+c1[:,:3];x[:,2]-=arm*.13*b;x[:,1]-=abs(arm)*.05;o.append((x,way(c1[:,3])))
    for b in(1,-1):x=v+c2[:,:3];x[:,2]-=arm*(.055*b-.035);o.append((x,way(c2[:,3])))
    return o
def axes(a,e):
    a,e=np.radians(a),np.radians(e);d=np.array([-np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]);r=unit(np.cross([0,1,0],d)) if abs(d[1])<.999 else 0;return d,r,np.cross(d,r)
def cell(job):
    k,p,a,e,box=job;(A,I)=M[k];x,n=PO[k][p];uv,c3=A[2],A[7];I=I[A[3][I[:,0],0]<1.5];d,r,u=axes(AZ[a],EL[e]);hw,y0,y1=box;w,h=W*S,H*S;Q=x-P0
    px=(W-2*PAD)*S/(2*hw);py=(H-2*PAD)*S/(y1-y0);T=np.stack([Q@r*px+w/2,h-PAD*S-(Q@u-y0)*py,Q@d],1)[I].astype("f4");T=np.ascontiguousarray(T);z=np.zeros(w*h,"f4");i=np.zeros(w*h,"i4");b=np.zeros((w*h,2),"f4");L_.zb(p_(T),len(T),w,h,p_(i),p_(b),p_(z))
    g=np.flatnonzero(i>=0);t=I[i[g]];q=np.c_[1-b[g].sum(1),b[g]];mix=lambda a:np.einsum("ni,nij->nj",q,a[t]);U=mix(uv)
    def pick(im):s=im.shape[0];return im[np.clip((U[:,1]*s).astype(int),0,s-1),np.clip((U[:,0]*s).astype(int),0,s-1)].astype(float)/255
    lk=pick(LOOK);kt=pick(KIT);N=unit(mix(n));lk[:,:3]*=np.clip(N[:,1:2]*.34+.76,0,1.12)
    if k!=1:                                                                     # a round crest on the chest
        c=mix(c3);l=np.hypot(c[:,0]-.5,c[:,1]-.5);f=(l<.47)&(-c[:,2]>.35);sh=np.clip(N[f,1:2]*.34+.76,0,1.12);lk[f,:3]=.48*sh;lk[f,3]=0;kt[f]=0;inn=l[f]<.27;kt[f,1]=np.where(inn,.25,1);kt[f,0]=np.where(inn,.55,0)
    F=np.zeros((w*h,9));F[g]=np.c_[np.clip(lk,0,1),kt,np.ones(len(g))];F=F.reshape(H,S,W,S,9).mean((1,3));cov=F[...,8:];o=F[...,:8]/np.maximum(cov,1e-6)
    near=distance_transform_edt(cov[...,0]<.12,return_distances=False,return_indices=True);o=o[near[0],near[1]];o[...,3]=cov[...,0]*(.5+.5*o[...,3]);return o
if __name__=="__main__":
    M=load();LOOK=np.array(Image.open("app/fans0_look.png"));KIT=np.array(Image.open("app/fans0_kit.png"));PO=[poses(A) for A,_ in M]
    box={}                                                                       # as much room as the widest of the four needs
    for p in range(8):
        for e in range(2):
            hw=0;y0=9;y1=-9
            for k in range(4):
                g=M[k][0][3][:,0]<1.5
                for a in AZ:d,r,u=axes(a,EL[e]);Q=PO[k][p][0][g]-P0;hw=max(hw,abs(Q@r).max());y0=min(y0,(Q@u).min());y1=max(y1,(Q@u).max())
            box[p,e]=(hw+.005,y0-.005,y1+.005)
    jobs=[(k,p,a,e,box[p,e]) for e in range(2) for k in range(4) for p in range(8) for a in range(7)]
    with Pool(4) as q:C=q.map(cell,jobs,8)
    A=np.zeros((2048,2048,8))
    for n,c in enumerate(C):x,y=n%28,n//28;A[y*H:(y+1)*H,x*W:(x+1)*W]=c          # four poses in a row
    A=(np.clip(A,0,1)*255+.5).astype("u1");Image.fromarray(A[...,:4],"RGBA").save("app/fansf_look.png");K=A[...,4:].astype(float).reshape(1024,2,1024,2,4).mean((1,3));Image.fromarray((K+.5).astype("u1"),"RGBA").save("app/fansf_kit.png")
    open("app/fansf.txt","w").write("\n".join(" ".join(f"{v:.4f}" for v in box[p,e]) for e in range(2) for p in range(8))+"\n");print(box)
    if "see" in sys.argv:
        a=A.astype(float)/255;dye=np.array([[.11,.31,.72],[.95,.96,.98],[.16,.18,.24],[.29,.18,.11]]);t=a[...,4:].sum(-1,keepdims=True);sk=np.clip(a[...,3:4]*2-1,0,1);c=a[...,:3]*((a[...,4:]@dye+sk*np.array([.85,.65,.52]))*2+np.clip(1-t-sk,0,1));g=a[...,3:4]>.25;Image.fromarray((np.where(g,np.clip(c,0,1),.35)*255).astype("u1")).save("v/m/far.png")
