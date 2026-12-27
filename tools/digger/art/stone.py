"""Textures that join at their edges. Every stone has its own form and light and knows its middle."""
import numpy as np
from scipy import ndimage as nd
N=512
def tnoise(n,s,r,o=3):
    "soft noise -1..1 that joins; s: size of the lumps in dots"
    v=np.zeros((n,n));a=1;t=0
    for k in range(o):
        g=max(2,int(round(n/s*2**k)));q=r.random((g,g));y=np.arange(n)*g/n;i=y.astype(int);f=y-i;f=f*f*(3-2*f);j=(i+1)%g
        c=q[i][:,i]*(1-f)[None,:]+q[i][:,j]*f[None,:];d=q[j][:,i]*(1-f)[None,:]+q[j][:,j]*f[None,:]
        v+=a*((c*(1-f)[:,None]+d*f[:,None])*2-1);t+=a;a*=.5
    return v/t*1.6
def scatter(n,sizes,r,tries=9000,flat=1.0,gap=.80):
    "middles and radii of stones, large ones first, hardly overlapping, joined at the edges"
    P=[];
    for size,share in sizes:
        k=0
        for _ in range(tries):
            R=size*r.uniform(.82,1.2);x,y=r.uniform(0,n,2);ok=1
            if P:
                A=np.array(P);dx=abs(A[:,0]-x);dx=np.minimum(dx,n-dx);dy=abs(A[:,1]-y);dy=np.minimum(dy,n-dy)
                if (np.hypot(dx,dy*flat)<gap*(A[:,2]+R)).any():ok=0
            if ok:P.append((x,y,R));k+=1
            if k*R*R*3>share*n*n:break
    return P
def stones(n,P,r,flat=1.0,corners=(6,10),edgy=.55,high=1.0,turn=True):
    """height, normal x, y, number of the stone, way to its middle"""
    H=np.full((n,n),-1.);NX=np.zeros((n,n));NY=np.zeros((n,n));I=np.full((n,n),-1,int);DX=np.zeros((n,n));DY=np.zeros((n,n));T=np.zeros((n,n))
    for k,(x,y,R) in enumerate(P):
        R2=R*1.28;m=int(R2*1.5)+2;gy,gx=np.mgrid[-m:m+1,-m:m+1].astype(float);x0,y0=int(x),int(y);fx=gx-(x-x0);fy=(gy-(y-y0))*flat
        c=int(r.integers(*corners));a=np.arange(c)*2*np.pi/c+r.uniform(-.30,.30,c)*6/c*1.2+r.uniform(0,6.28);rr=R2*r.uniform(.78,1.0,c)
        d=np.stack([(fx*np.cos(q)+fy*np.sin(q))/w for q,w in zip(a,rr)]);b=d.argmax(0);t=d.max(0);t2=(np.clip(d,0,None)**5).sum(0)**.2;t=t*edgy+t2*(1-edgy)
        ins=t<1;h=np.sqrt(np.clip(1-np.clip(t,0,1)**2.6,0,1))*high*R*.5*r.uniform(.85,1.12)
        # light: rounded, with a flat side for each corner
        s=np.clip(t,0,1)**1.5;nx=np.cos(a)[b]*s*edgy+fx/R2*(1-edgy)*1.1;ny=np.sin(a)[b]*s*edgy+fy/R2*(1-edgy)*1.1
        Y=(y0+gy.astype(int))%n;X=(x0+gx.astype(int))%n;k2=ins&(h>H[Y,X]);yy,xx=Y[k2],X[k2]
        H[yy,xx]=h[k2];NX[yy,xx]=nx[k2];NY[yy,xx]=ny[k2];I[yy,xx]=k;DX[yy,xx]=-fx[k2];DY[yy,xx]=-fy[k2]/flat;T[yy,xx]=t[k2]
    return H,NX,NY,I,DX,DY,T
def shine(H,NX,NY,I,T,r,rough=.10,light=(-.55,-.72,.62),deep=5,bumps=5):
    "how bright every dot is, 0..1; the gaps between the stones are dark"
    n=H.shape[0];b=tnoise(n,bumps,r,3);gx=np.roll(b,-1,1)-np.roll(b,1,1);gy=np.roll(b,-1,0)-np.roll(b,1,0);nx=NX+gx*rough*4;ny=NY+gy*rough*4
    nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1));l=np.array(light)/np.linalg.norm(light);v=np.clip((nx*l[0]+ny*l[1]+nz*l[2]),-.25,1)
    V=.36+.62*v
    h=np.where(I>=0,H,-2);bl=nd.gaussian_filter(h,deep,mode="wrap");V-=np.clip((bl-h)*.045,0,.30)
    # shadow thrown by the higher neighbour up and left
    sh=np.zeros((n,n))
    for k in range(1,6):sh=np.maximum(sh,np.roll(np.roll(h,k,0),k//2+1,1)-h-k*.9)
    V-=np.clip(sh*.05,0,.20)
    V=np.where(I>=0,V,.06+.05*b);V-=np.where(I>=0,np.clip((T-.86)*1.5,0,.22),0)
    return V
def cracks(n,r,count,long=26,wide=1):
    "fine lines, 1 where cracked, and their lit lower lip"
    m=np.zeros((n,n))
    for _ in range(count):
        x,y=r.uniform(0,n,2);a=r.uniform(0,6.28)
        for k in range(int(r.uniform(.4,1)*long)):
            m[int(y)%n,int(x)%n]=1;a+=r.normal(0,.35);x+=np.cos(a);y+=np.sin(a)
            if r.random()<.03:a+=r.choice([-1,1])*.9
    return m
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def tone(v,n,dith=.5):
    h,w=v.shape;b=np.tile(B4,(h//4+1,w//4+1))[:h,:w];return np.clip(np.floor(np.clip(v,0,.9999)*n+(b-.5)*dith),0,n-1).astype(int)
def hexs(s):return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],"u1")
