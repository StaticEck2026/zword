"""Stills without the engine: view.py OUT ZOOM name@cam ... for backdrops; or used from build scripts"""
from land import *
def show(back,cam,to=None,zone=None):
    p=np.zeros((PH,320,3),"u1") if to is None else to;q=back["sky"][...,:3].copy()
    for f,a,*d in back["layers"]:
        x=int(cam*f);w=a.shape[1]
        if d:v=np.take(a,np.arange(x,x+320)%w,1)
        else:v=a[:,x:x+320];v=np.pad(v,((0,0),(0,320-v.shape[1]),(0,0)))
        k=v[...,3]>0;q[k]=v[k][:,:3]
    return q
def scene(c,cam,backs):
    p=np.zeros((PH,320,3),"u1");z=c.zone[:,cam:cam+320]
    for i in np.unique(z):
        q=show(backs[i-1],cam);p[z==i]=q[z==i]
    for a in(c.back,c.level):v=a[:,cam:cam+320];k=v[...,3]>0;p[k]=v[k][:,:3]
    return p
def grid(P,cols,zoom,out):
    n=len(P);h,w=P[0].shape[:2];C=np.zeros(((n+cols-1)//cols*(h+2),cols*(w+2),3),"u1")
    for i,p in enumerate(P):C[i//cols*(h+2):i//cols*(h+2)+h,i%cols*(w+2):i%cols*(w+2)+w]=p
    from PIL import Image;Image.fromarray(C).resize((C.shape[1]*zoom,C.shape[0]*zoom),0).save(out)
if __name__=="__main__":
    import importlib;m=importlib.import_module(sys.argv[1]);P=[]
    for n in sys.argv[4:]:
        b=m.B[n]();P+=[show(b,c) for c in(0,900)]
    grid(P,int(sys.argv[3]),2,sys.argv[2])
