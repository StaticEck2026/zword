"""python resurfacer.py [see]   -> app/ice_machine.bin and its two pictures   The ice machine Tripo made, taken apart: body, one wheel used four times, and an own steering wheel where the driver's hands are."""
import sys,os,json,subprocess,ctypes,struct,time
import numpy as np
from math import *
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SC=np.array([4.4,4.4*1.2,4.4]);N_=2048;D="v/tripo/ice/";SEAT=(-1.13,.50,1.265);HUB=np.array([SEAT[0]+.43,SEAT[1],SEAT[2]+.95]);TILT=radians(40)
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
step=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ring(f,n):
    e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;d=np.asarray(A.sum(1)).ravel();A.data/=np.repeat(np.maximum(d,1),np.diff(A.indptr));return A
def soften(x,A,k):
    for _ in range(k):x=x*.5+(A@x)*.5
    return x
def normals(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=np.zeros_like(v)
    for k in range(3):np.add.at(o,f[:,k],n)
    return unit(o)
def pieces(f,n):
    l=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)))[1];return l[f[:,0]]
def load():
    d=np.load(D+"ice.npz");v,t,uv=d["v"].astype(float),d["t"],d["uv"].astype(float);T=np.asarray(Image.open(D+"tex.png").convert("RGB"));H=len(T);c=uv.mean(1);col=T[np.clip(((1-c[:,1])*H).astype(int),0,H-1),np.clip((c[:,0]*H).astype(int),0,H-1)]/255.;m=v[t].mean(1)
    dark=(col.max(1)-col.min(1)<.12)&(col.mean(1)<.35);blue=col[:,2]>col[:,0]+.15
    gone=np.zeros(len(t),bool);wheel=None
    for x,z,R in((-.0322,-.1758,.0935),(.3503,-.1668,.0945)):
        for s in(1,-1):
            r=np.hypot(m[:,0]-x,m[:,2]-z);g=(m[:,1]*s>.098)&(m[:,1]*s<.172)&((r<.084)|(r<R+.0075)&dark)&~((r<.045)&(m[:,1]*s<.104));l=pieces(t[g],len(v));k=np.flatnonzero(g)[l==np.bincount(l).argmax()];gone[g]=1;print("  wheel",x,s,len(k),"triangles",np.round(np.percentile(r[k],99.8),4))
            if x<0 and s==1:wheel=(k,np.array([x,0,z]))
    # his own steering wheel goes, a clean one comes
    g=(m[:,0]>-.196)&(m[:,0]<-.1085)&(m[:,1]>0)&(m[:,1]<.105)&(m[:,2]>.120)&~blue;g|=(m[:,0]>-.196)&(m[:,0]<-.112)&(m[:,1]>0)&(m[:,1]<.105)&(m[:,2]>.155);gone|=g;print("  steering wheel out:",g.sum())
    low=v[t[gone&(m[:,2]<-.25)]].reshape(-1,3)[:,2].min() if (gone&(m[:,2]<-.25)).any() else v[:,2].min();return v,t,uv,T,gone,wheel
class Part:
    def __init__(s,v,t,uv,f):u,i=np.unique(t[f],return_inverse=True);s.v=v[u]*SC;s.f=i.reshape(-1,3);s.uv=uv[f];s.p=v[u]
def tidy(T,P):
    "every dot of the picture: where it lies on the machine; smudges go, the band gets its lettering, and how much it shines goes along"
    from PIL import Image
    UV=np.concatenate([p.uv for p in P]).astype("f4").copy();UV[...,1]=1-UV[...,1];idm=np.zeros(N_*N_,"i4");ba=np.zeros((N_*N_,2),"f4");ctypes.CDLL("tripo/ras.so").ras(UV.ravel().ctypes.data_as(ctypes.c_void_p),len(UV),N_,idm.ctypes.data_as(ctypes.c_void_p),ba.ctypes.data_as(ctypes.c_void_p))
    at=np.flatnonzero(idm>=0);tr=idm[at];bw=np.c_[1-ba[at].sum(1),ba[at]];mix=lambda q:np.einsum("ni,nij->nj",bw,np.concatenate([getattr(p,q)[p.f] for p in P])[tr]);pos=mix("p");Nf=unit(mix("fine"));Ns=unit(mix("n"));body=tr<len(P[0].f);x,y,z=pos.T
    C=np.asarray(Image.fromarray(T).resize((N_,N_),3)).reshape(-1,3)[at]/255.;r,g,b=C.T;mx,mn=C.max(1),C.min(1);isblue=(b>r+.12);B0=np.median(C[body&isblue],0);print("  the blue",np.round(B0*255))
    wall=body&(x>-.128)&(x<-.088)&(z<.118)&(z>-.14)&(abs(y)<.176);red=body&(r>g+.10)&(r>b+.02)&~((x>-.088)&(z>-.03)&(z<.06))&~((x<-.19)&(z>.06));smut=wall&(~isblue|(r>.25))|red;C[smut]=B0;print("  smudges",smut.sum())
    # the control panel: an even light plate with clean dark edges, red and green knobs where there are bumps
    pn=body&(x<-.19)&(x>-.30)&(y<.03)&(y>-.09)&(z>.06)&(z<.20);wh=pn&(mn>.5);Np=np.median(Nf[wh],0);d0=np.median(pos[wh]@Np);e=pos@Np-d0;lo,hi=np.percentile(pos[wh],2,0),np.percentile(pos[wh],98,0);print("  panel",np.round(lo,3),np.round(hi,3),"looks",np.round(Np,2))
    pl=pn&(abs(e)<.012)&(y>lo[1]-.001)&(y<hi[1]+.001)&(z>lo[2]-.001)&(z<hi[2]+.001)&((Nf@Np>.45)|(e>.0015));kn=pl&(e>.0016);C[pl]=(.66,.68,.72);C[kn]=np.where((np.floor((y[kn]-lo[1])/(hi[1]-lo[1])*5)%2==0)[:,None],(.62,.05,.06),(.10,.11,.13))
    seat=body&(x<-.196)&(x>-.30)&(y>.045)&(y<.14)&(z>.115);lab=seat&(mx>.27)&(abs(Nf[:,1])<.8)&(z>.126);C[lab]=np.median(C[seat&(mx<.27)],0);print("  label",lab.sum())
    # paint is even: what light the maker left in the blue goes
    q=body&(C[:,2]>C[:,0]+.12);C[q]=C[q]*.35+B0*.65
    w=body&(abs(Nf[:,1])>.8)&(x>-.088)&(mn>.55);print("  band from",np.round(np.percentile(z[w],(1,50,99)),4))
    im=Image.new("L",(2400,300),0);d=ImageDraw.Draw(im);ft=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-BlackItalic.ttf",190);s="ICE ICE MAYBE";bb=d.textbbox((0,0),s,font=ft);d.text(((2400-bb[2]-bb[0])/2,(300-bb[3]-bb[1])/2),s,fill=255,font=ft);im=np.asarray(im)/255.
    zc,h=LET;L_=h*300/150/1;k=body&(abs(Ns[:,1])>.8)&(x>-.06)&(x<.225);u=(x[k]-.092)*np.sign(-y[k])/(h*SC[2]/SC[0])*190/1.0;vv=(z[k]-zc)/h*190;j=np.clip((1200+u).astype(int),0,2399);i=np.clip((150-vv).astype(int),0,299);a=im[i,j];C[k]=C[k]*(1-a)[:,None]+np.array([.10,.16,.50])*a[:,None]
    mx,mn=C.max(1),C.min(1);isb=C[:,2]>C[:,0]+.12;gl=np.where(isb,.62,np.where(mn>.55,.50,np.where(mx>.35,.45,.10)));tyre=~body&(mx<.35);gl[tyre]=.03;C[tyre]=C[tyre]*.55+np.median(C[tyre],0)*.45
    im=np.zeros((N_*N_,4));im[at,:3]=C;im[at,3]=gl;near=distance_transform_edt(idm.reshape(N_,N_)<0,return_distances=False,return_indices=True);fill=lambda a:a[near[0],near[1]]
    Image.fromarray((np.clip(fill(im.reshape(N_,N_,4)),0,1)*255+.5).astype("u1"),"RGBA").save("app/ice_machine_look.png")
    TR=np.concatenate([p.v[p.f] for p in P]);e1,e2=TR[:,1]-TR[:,0],TR[:,2]-TR[:,0];d1,d2=UV[:,1]-UV[:,0],UV[:,2]-UV[:,0];det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];det=np.where(abs(det)<1e-12,1e-12,det);tu=((e1*d2[:,1:2]-e2*d1[:,1:2])/det[:,None])[tr];tv=((e2*d1[:,:1]-e1*d2[:,:1])/det[:,None])[tr]
    tu=unit(tu-Ns*(tu*Ns).sum(1)[:,None]);tv-=Ns*(tv*Ns).sum(1)[:,None];tv=unit(tv-tu*(tv*tu).sum(1)[:,None]);n=unit(np.c_[(Nf*tu).sum(1),(Nf*tv).sum(1),np.maximum(.3,(Nf*Ns).sum(1))]);im=np.zeros((N_*N_,3));im[:]=(.5,.5,1);im[at]=n*.5+.5
    Image.fromarray((fill(im.reshape(N_,N_,3))*255+.5).astype("u1")).save("app/ice_machine_fold.png");return C,at
BEACON=np.array([-1.238,-.114,1.112])
LET=(.0245,.030)
def levels(P,want):
    d="/dev/shm/lod_ice";os.makedirs(d,exist_ok=True);J=[];K={}
    for n,p in P.items():
        co=np.c_[p.f.ravel(),np.round(p.uv.reshape(-1,2)*16384)].astype(int);u,i=np.unique(co,axis=0,return_inverse=True);i=i.ravel().reshape(-1,3);v=u[:,0];uv=u[:,1:]/16384;K[n]=(v,uv);p.v[v].astype("f4").tofile(f"{d}/{n}.pos");np.c_[p.n[v],uv].astype("f4").tofile(f"{d}/{n}.att");np.zeros(len(v),"u1").tofile(f"{d}/{n}.lock");i.astype("u4").tofile(f"{d}/{n}.idx");J.append(dict(name=n,want=want[n],wn=.05,wu=.1))
    json.dump(J,open(d+"/jobs.json","w"));print(subprocess.run(["node","tripo/lod.mjs",d],capture_output=True,text=True).stdout);return {n:[np.fromfile(f"{d}/{n}.{q}","u4").astype(int).reshape(-1,3) for q in range(len(want[n]))] for n in P},K
def steering(fine):
    "rim, three spokes, hub, in its own plane (z is the axis); and the column it stands on, in the machine's axes"
    a,b=(28,8) if fine else(12,4);v=[];f=[];R,r=.190,.0135
    def tube(C,rad,closed=False,k=8):
        o=len(v);C=np.array(C,float);n=len(C)
        for i in range(n):
            t=unit(C[(i+1)%n]-C[i-1] if closed else C[min(i+1,n-1)]-C[max(i-1,0)]);s=unit(np.cross(t,[0,0,1.] if abs(t[2])<.9 else [1.,0,0]));w=np.cross(s,t);q=rad[i] if np.ndim(rad) else rad
            for j in range(k):c=2*pi*j/k;v.append(C[i]+(s*cos(c)+w*sin(c))*q)
        for i in range(n if closed else n-1):
            for j in range(k):p,q,x,y=o+i*k+j,o+i*k+(j+1)%k,o+(i+1)%n*k+(j+1)%k,o+(i+1)%n*k+j;f.extend([(p,q,x),(p,x,y)])
        if not closed:
            for e,i,g in((0,0,1),(n-1,n-1,-1)):
                c=len(v);v.append(C[i].copy())
                for j in range(k):p,q=o+e*k+j,o+e*k+(j+1)%k;f.append((c,q,p)[::g])
    tube([(R*cos(2*pi*i/a),R*sin(2*pi*i/a),0) for i in range(a)],r,True,b)
    for g in(90,210,330):g=radians(g+180);tube([(R*cos(g),R*sin(g),0),(.09*cos(g),.09*sin(g),-.022),(.02*cos(g),.02*sin(g),-.028)],[.010,.012,.015],k=6)
    tube([(0,0,-.05),(0,0,-.012),(0,0,-.004)],[.040,.040,.028],k=12 if fine else 6);w=(np.array(v),np.array(f));v,f=[],[]
    ax=np.array([-sin(TILT),0,cos(TILT)]);foot=np.array([-.50,HUB[1],1.56]);top=HUB-ax*.045;tube([top,top-ax*.16,foot+[0,0,.10],foot-[0,0,.20]],[.030,.034,.055,.055],k=10 if fine else 5);n=len(v);y=np.linspace(-.012,.114,4);tube([np.array([-.1155,q,.1592])*SC+[0,0,OFF] for q in y],.0275,k=8 if fine else 4);return w,(np.array(v),np.array(f)),n
def outward(v,f):return f[:,::-1] if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*(v[f].mean(1)-v.mean(0))).sum()<0 else f
def light(W):
    V_=np.concatenate([v for v,n,f in W]);o=np.cumsum([0]+[len(v) for v,_,_ in W]);tr=BVHTree.FromPolygons(V_.tolist(),np.concatenate([f+a for (v,n,f),a in zip(W,o)]).tolist());g=(1+5**.5)/2;i=np.arange(40)+.5;R=np.c_[np.sqrt(i/40)*np.cos(2*pi*i/g),np.sqrt(i/40)*np.sin(2*pi*i/g),np.sqrt(1-i/40)];out=[]
    for v,n,f in W:
        A=np.ones(len(v))
        for k,(p,q) in enumerate(zip(v,n)):
            t=unit(np.cross(q,(0,0,1.) if abs(q[2])<.9 else (1.,0,0)));Q=R@np.stack([t,np.cross(q,t),q]);o_=Vector(p+q*.012);h=0.
            for r in Q:
                a=tr.ray_cast(o_,Vector(r),1.2)[3]
                if a is not None:h+=1-a/1.2*.7
                elif r[2]<-.2:h+=.25
            A[k]=1-h/40
        out.append(A)
    return out
if __name__=="__main__":
    t0=time.time();v,t,uv,T,gone,(wk,wc)=load();l=pieces(t[~gone],len(v));cnt=np.bincount(l);keep=np.flatnonzero(~gone)[cnt[l]>250];body=Part(v,t,uv,keep);wheel=Part(v-wc,t,uv,wk);print("body",len(body.f),"wheel",len(wheel.f),round(time.time()-t0,1))
    for p,it in((body,3),(wheel,2)):A=ring(p.f,len(p.v));s=soften(p.v,A,it);p.n=normals(s,p.f);p.fine=normals(soften(p.v,A,1),p.f)
    wheel.p=wheel.v*0-9.;C,at=tidy(T,[body,wheel]);print("painted",round(time.time()-t0,1));P=dict(body=body,wheel=wheel);L,K=levels(P,dict(body=[32000,6000],wheel=[2600,600]));FL=v[:,2].min()*SC[2];R_=np.percentile(np.hypot(wheel.v[:,0],wheel.v[:,2]),99.7)
    off=-(wc[2]*SC[2]-R_);print("lifted by",round(off,3),"lowest of the rest",round(body.v[:,2].min()+off,3),"wheel radius",round(R_,3));body.v[:,2]+=off;OFF=off;k=np.argmin(np.linalg.norm(body.p[body.f].mean(1)-[.15,.185,.10],axis=1));BLUE=body.uv[k].mean(0)*(1,-1)+(0,1);axes=[(-.0322,R_),(.3503,R_)];rows=[]
    for q in range(2):
        out=[]
        for n,p in P.items():
            i=L[n][q];u,j=np.unique(i,return_inverse=True);j=j.ravel().reshape(-1,3);a,b=K[n];out.append([p.v[a[u]],p.n[a[u]],b[u]*(1,-1)+(0,1),j])
        (sv,sf),(cv,cf),rail=steering(q==0);dark=np.array([2.,2.])
        for a,b in((sv,outward(sv,sf)),(cv,np.r_[outward(cv[:rail],cf[cf[:,0]<rail]),outward(cv[rail:],cf[cf[:,0]>=rail]-rail)+rail])):out.append([a,normals(a,b),np.tile(dark,(len(a),1)),b])
        out[3][2][rail:]=BLUE
        B=np.array([[cos(TILT),0,-sin(TILT)],[0,1,0],[sin(TILT),0,cos(TILT)]]).T;W=[(out[0][0],out[0][1],out[0][3])]+[(out[1][0]*[1,s,1]+[x*SC[0],0,r],out[1][1]*[1,s,1],out[1][3][:,::s]) for x,r in axes for s in(1,-1)]+[(out[2][0]@B.T+HUB,out[2][1]@B.T,out[2][3]),(out[3][0],out[3][1],out[3][3])];li=light(W);li=[li[0],li[1],li[5],li[6]];rows.append([(a,b,c,d,e) for (a,b,c,e),d in zip(out,li)]);print("  level",q,[len(o[3]) for o in out],round(time.time()-t0,1))
    ax=lambda q:np.asarray(q)[...,[0,2,1]]*(1,1,-1);f=open("app/ice_machine.bin","wb");f.write(struct.pack("<15f",*[c for x,r in axes for c in(x*SC[0],r)],R_,*ax(HUB),TILT,*ax(np.array(SEAT)),*ax(BEACON+[0,0,off])))
    for row in rows:
        for a,b,c,d,e in row:I=e[:,::-1];f.write(struct.pack("<II",len(a),I.size)+b"".join(np.ascontiguousarray(x.astype(y)).tobytes() for x,y in((ax(a),"f4"),(ax(b),"f4"),(c,"f4"),(d,"f4"),(I,"i4"))))
    f.close();print("done",round(time.time()-t0,1),os.path.getsize("app/ice_machine.bin"))
