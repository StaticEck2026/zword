"""Painting tools: every surface is worked out dot by dot as height and light, then set in a few tones of a ramp."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from blk import *
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gauss,zoom,label,find_objects,binary_dilation as dil,binary_erosion as ero,binary_opening,maximum_filter1d,minimum_filter1d
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
G=np.random.default_rng
def hx(c):return np.array([int(c[i:i+2],16) for i in(0,2,4)],float)
def ramp(*c,n=7):
    "n tones through these colours, dark to light"
    a=np.array([hx(x) for x in c]);t=np.linspace(0,len(c)-1,n);i=np.minimum(t.astype(int),len(c)-2);f=(t-i)[:,None];return np.rint(a[i]*(1-f)+a[i+1]*f).astype("u1")
def by(h,w,y=0,x=0):return np.tile(BAY,(h//4+2,w//4+2))[y&3:(y&3)+h,x&3:(x&3)+w]
def noise(h,w,s,r,oct=1,sx=None):
    "smooth random hills between about -1 and 1; s: their size in dots"
    sx=sx or s;o=np.zeros((h,w));k=1.
    for _ in range(oct):
        H,W=int(h/s)+4,int(w/sx)+4;q=r.standard_normal((H,W));Y=np.arange(h)/s+1;X=np.arange(w)/sx+1;yi,xi=Y.astype(int),X.astype(int);fy,fx=Y-yi,X-xi;fy=(fy*fy*(3-2*fy))[:,None];fx=fx*fx*(3-2*fx)
        a=q[yi][:,xi]*(1-fx)+q[yi][:,xi+1]*fx;b=q[yi+1][:,xi]*(1-fx)+q[yi+1][:,xi+1]*fx;o+=k*(a*(1-fy)+b*fy);k*=.5;s=max(1.,s/2);sx=max(1.,sx/2)
    return o*.62
def stones(h,w,s,r,sy=None,warp=0.,tile=False):
    "a wall of stones: which stone, how far from its joint, and its middle"
    sy=sy or s;ny,nx=int(h/sy)+3,int(w/s)+3
    if tile:nx=max(1,round(w/s));s=w/nx
    gy,gx=np.mgrid[:ny,:nx];px=(gx+.5*(gy%2)+r.uniform(-.38,.38,gx.shape)-(0 if tile else 1))*s;py=(gy+r.uniform(-.38,.38,gx.shape)-1)*sy
    p=np.stack([px.ravel()/s,py.ravel()/sy],1);n=len(p);idx=np.arange(n)
    if tile:p=np.concatenate([p,p-[nx,0],p+[nx,0]]);idx=np.tile(idx,3)
    Y,X=np.mgrid[:h,:w].astype(float)
    if warp:X=X+noise(h,w,s*.6,r)*warp;Y=Y+noise(h,w,s*.6,r)*warp
    d,i=cKDTree(p).query(np.stack([X.ravel()/s,Y.ravel()/sy],1),k=2,workers=4);i0=i[:,0].reshape(h,w);d=d.reshape(h,w,2)
    return idx[i0],(d[...,1]-d[...,0])*min(s,sy),(X-p[i0,0]*s)/s,(Y-p[i0,1]*sy)/sy
def tone(l,R,x=0,y=0,dith=.55):
    "light 0..1 to the tones of a ramp, their borders dithered"
    n=len(R);v=l*n+(by(*l.shape,y,x)-.5)*dith;return R[np.clip(np.floor(v),0,n-1).astype(int)]
def up8(k):return k.repeat(8,0).repeat(8,1)
def up32(k):return k.repeat(32,0).repeat(32,1)
class Pic:
    "a picture with holes"
    def __init__(s,w,h):s.w,s.h=w,h;s.c=np.zeros((h,w,3),"u1");s.a=np.zeros((h,w),bool)
    def set(s,m,c):s.c[m]=c[m] if isinstance(c,np.ndarray) and c.ndim==3 else c;s.a|=m
    def put(s,o,x,y,flip=False):
        c,a=(o.c,o.a) if isinstance(o,Pic) else (o[...,:3],o[...,3]>0)
        if flip:c,a=c[:,::-1],a[:,::-1]
        x,y=int(round(x)),int(round(y));h,w=a.shape;x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,s.w),min(y+h,s.h)
        if x1<=x0 or y1<=y0:return
        q=a[y0-y:y1-y,x0-x:x1-x];s.c[y0:y1,x0:x1][q]=c[y0-y:y1-y,x0-x:x1-x][q];s.a[y0:y1,x0:x1]|=q
    def im(s,back=None):
        c=s.c.copy()
        if back is not None:c[~s.a]=back[~s.a]
        return Image.fromarray(c)
def rough(k8,r,amp=2.6,s=7,keep=None):
    "cells of 8x8 as a mask with natural edges: corners go round, the outline wanders; keep: where the edge stays as it is"
    m=up8(k8).astype(float);h,w=m.shape;g=gauss(m,3.2,mode="nearest");n=noise(h,w,s,r)*.10*amp/2.6+noise(h,w,2.5,r)*.05*amp/2.6;o=g+n>.5
    if keep is not None:o=np.where(keep,m>.5,o)
    return o
