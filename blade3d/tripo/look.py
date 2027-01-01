"quick pictures of triangles: look(V3 (n,3,3), col fn or (n,3) or (tex,UV(n,3,2)), az, el, centre, width in m, px)"
import numpy as np,ctypes
from PIL import Image
L_=ctypes.CDLL("tripo/zb.so");p_=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def look(T,C,az=0,el=0,at=(0,0,.9),wide=2.,px=(700,700),nrm=None,back=True,flat=.0):
    "az 0 = from the front (he looks at -y), 90 = from his left; back: shade what is seen from behind in magenta"
    a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),np.sin(a),0]);u=np.cross(d,r)*-1;u=np.cross(d,r);u=u if u[2]>=0 else -u
    w,h=px;s=w/wide;Q=T-np.array(at);P=np.stack([Q@r*s+w/2,h/2-Q@u*s,Q@d],-1).astype("f4");P=np.ascontiguousarray(P);I=np.zeros(w*h,"i4");B=np.zeros((w*h,2),"f4");Z=np.zeros(w*h,"f4");L_.zb(p_(P),len(P),w,h,p_(I),p_(B),p_(Z))
    g=np.flatnonzero(I>=0);t=I[g];b=np.c_[1-B[g].sum(1),B[g]];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-15;f=N[t];n=f if nrm is None else np.einsum("ni,nij->nj",b,nrm[t]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    if isinstance(C,tuple):uv=np.einsum("ni,nij->nj",b,C[1][t]);S=C[0].shape[0];c=C[0][np.clip((uv[:,1]*S).astype(int),0,S-1),np.clip((uv[:,0]*S).astype(int),0,S-1)].astype(float)
    elif C.ndim==3:c=np.einsum("ni,nij->nj",b,C[t])
    else:c=C[t].astype(float)
    key=d*.55+u*.55-r*.45;key/=np.linalg.norm(key);l=.38+.62*np.maximum(0,n@key)+.15*np.maximum(0,n@r);o=c*l[:,None]
    if back:o[(f@d)<-.02]=(255,0,255)
    im=np.full((w*h,3),70.);im[g]=o;return Image.fromarray(np.clip(im,0,255).astype("u1").reshape(h,w,3))
def sheet(ims,cols,name):
    w,h=ims[0].size;o=Image.new("RGB",(w*cols,h*((len(ims)+cols-1)//cols)))
    for i,m in enumerate(ims):o.paste(m,(i%cols*w,i//cols*h))
    o.save(name)
