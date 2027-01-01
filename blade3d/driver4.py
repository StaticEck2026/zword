"""python driver4.py   -> app/ice_driver.bin and its picture   The man who drives the ice machine: one of the four supporters, hung on the players' bones so that he can steer, look about and wave."""
import sys,os,json,subprocess,struct;sys.path.insert(0,"tripo")
import trip,fans
from trip import *
from PIL import Image
m=fans.Man("h");TO=np.array([[0,-1,0],[1,0,0],[0,0,1.]]);tt=lambda p:np.asarray(p)@TO.T
def joints_h(k):
    T=joints0("a");o={}
    for s,sd in(("L",-1),("R",1)):
        J=m.J[sd];o["arm."+s]=tt(J["sh"]);o["fore."+s]=tt(J["el"]);o["hand."+s]=tt(J["wr"]);o["thigh."+s]=tt(J["hip"]);o["shin."+s]=tt(J["kn"]);o["foot."+s]=tt(J["an"])
    nk=S_(0,.020,1.515);o["neck"]=nk-Z*.0;o["head"]=nk+Z*.085-Y*.015;o["hips"]=tt(m.pel)+Z*.03;o["spine"]=o["hips"]+Z*.065+Y*.01;o["chest"]=o["hips"]*.45+nk*.55;T.update(o);return T
joints0=trip.joints;trip.joints=joints_h
v=tt(m.v);f=m.f[:,::1];n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);vol=(v[f].mean(1)*n).sum()
if vol<0:f=f[:,::-1];m.uv=m.uv[:,::-1]
c=v[f].mean(1);L=np.where(c[:,2]<fans.SHOE["h"]*.9,3,0);M,t=trip.bones("h",v,f,L)
Wb=BW[np.unique(BF)];Mb=np.einsum("ij,jkl->ikl",Wb,M);tb=Wb@t;BT=np.linalg.solve(Mb,(BV[np.unique(BF)]-tb)[...,None])[...,0]
# the hands half closed, as they lie on a wheel
q=v.copy();X_=abs(v[:,0]);sg=np.sign(v[:,0]);wr_=tt(m.J[1]["wr"]);wx=abs(wr_[0]);zc=wr_[2];tip=X_.max();L_=tip-wx;print("hand",L_.round(3))
x,z=X_.copy(),v[:,2].copy();lab=(X_>wx+.03);thumb=lab&(v[:,1]<wr_[1]-.045)&(X_<wx+.72*L_)
for k,a in((.84,38),(.68,50),(.50,44)):
    a=np.radians(a);xk=wx+k*L_;w=np.where(thumb,.35,1)*step(xk-.012,xk+.012,X_)*lab;s_=a*w;dx,dz=x-xk,z-(zc-.006);g=w>0;nx=xk+dx*np.cos(s_)+dz*np.sin(s_);nz=(zc-.006)-dx*np.sin(s_)+dz*np.cos(s_);x=np.where(g,nx,x);z=np.where(g,nz,z)
# each joint further in carries what hangs on it, so the turns add up from the tip inwards
q=np.c_[x*sg,v[:,1],z]
W=near_bones(v,BT,Wb);ix=BN.index
a=step(wx-.03,wx+.025,X_)*(v[:,2]>1.1)
for s,g in(("L",v[:,0]>0),("R",v[:,0]<0)):
    i,j=ix("hand."+s),ix("fore."+s);u=W[:,i]+W[:,j];W[:,i]=np.where(g,u*a,0);W[:,j]=np.where(g,u*(1-a),0)
for b in(0,1,2):pass
up=step(.13,.07,v[:,2])
for s in"LR":i,j=ix("foot."+s),ix("shin."+s);u=W[:,i]+W[:,j];W[:,i],W[:,j]=u*up,u*(1-up)
A=ring_of(f,len(v));W=soften(W,A,45);h=m.hd;W*=(1-h)[:,None];W[:,ix("head")]+=h*.999;W/=W.sum(1)[:,None]
o=np.einsum("nij,nj->ni",np.einsum("ij,jkl->ikl",W,M),q)+W@t;N=cloth.normals(soften(o,A,2),f)
uv=np.asarray(m.uv,float);co=np.c_[f.ravel(),np.round(uv.reshape(-1,2)*16384)].astype(int);u,i=np.unique(co,axis=0,return_inverse=True);i=i.ravel().reshape(-1,3);vi=u[:,0];uu=u[:,1:]/16384;d="/dev/shm/lod_drv";os.makedirs(d,exist_ok=True)
o[vi].astype("f4").tofile(d+"/m.pos");np.c_[N[vi],uu].astype("f4").tofile(d+"/m.att");np.zeros(len(vi),"u1").tofile(d+"/m.lock");i.astype("u4").tofile(d+"/m.idx");json.dump([dict(name="m",want=[11000,2200],wn=.02,wu=.4)],open(d+"/jobs.json","w"));print(subprocess.run(["node","tripo/lod.mjs",d],capture_output=True,text=True).stdout)
import wear
pt=type("P",(),{})();rows=[]
for l in range(2):
    I=np.fromfile(f"{d}/m.{l}","u4").astype(int).reshape(-1,3);k,j=np.unique(I,return_inverse=True);j=j.ravel().reshape(-1,3);a=vi[k]
    if l==0:
        from mathutils.bvhtree import BVHTree
        p=wear.Part("m",o[a],j,np.full(len(j),"jersey",object),N[a],np.c_[W[a],np.zeros(len(a))]);_,li=wear.light([p])["m"];kd=cKDTree(o[a])
    ao=li if l==0 else li[kd.query(o[a])[1]];w=W[a];b=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,b,1);ww/=ww.sum(1)[:,None];ax=lambda q:q[:,[0,2,1]]*(1,1,-1)
    rows.append(struct.pack("<II",len(a),j.size)+b"".join(np.ascontiguousarray(y.astype(t_)).tobytes() for y,t_ in((ax(o[a]),"f4"),(ax(N[a]),"f4"),(uu[k],"f4"),(ao,"f4"),(b,"i4"),(ww,"f4"),(j[:,::-1],"i4"))));print(len(a),"corners",len(j),"triangles")
open("app/ice_driver.bin","wb").write(b"".join(rows))
T=m.T.astype(float)/255;r,g,b=np.moveaxis(T,2,0);skin=(r>g*1.15)&(g>b*.9);im=np.dstack([T,np.where(skin,.12,.03)]);Image.merge("RGBA",[Image.fromarray((im[...,c]*255+.5).astype("u1")).resize((1024,1024),1) for c in range(4)]).save("app/ice_driver_look.png")
if "see" in sys.argv:
    from look import look,sheet
    C=(m.T,uv);sheet([look(o[f],C,az,5,(0,0,.9),1.9,(700,900),None,True) for az in(0,40,90,180)]+[look(o[f],C,20,5,(.3,-.3,1.0),.5,(700,900),None,True)],5,"v/m/drv.png")
