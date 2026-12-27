"""Brings a finely drawn thing down to the dots of the game: five steps or the 64 colours, a dark line round it."""
import numpy as np
from scipy import ndimage as nd
W=np.array([.35,.5,.25])
def fold(a,ox,oy):
    "groups of 2 x 2 dots; the corner moves to an even place"
    px,py=ox&1,oy&1;h,w=a.shape[:2];q=((py,(h+py)&1),(px,(w+px)&1))+((0,0),)*(a.ndim-2);a=np.pad(a,q);h,w=a.shape[:2]
    return a.reshape(h//2,2,w//2,2,*a.shape[2:]).swapaxes(1,2).reshape(h//2,w//2,4,*a.shape[2:]),ox-px,oy-py
def big(a):return a.repeat(2,0).repeat(2,1)
def snap(c,sat=1.30,con=1.12):
    g=(c*W).sum(-1,keepdims=True);c=g+(c-g)*sat;c=(c-105)*con+112;return (np.clip(np.round(c/85),0,3)*85).astype("u1")
def calm(key,on):
    "a dot that stands alone takes the colour of its neighbours"
    n=np.stack([np.roll(key,s,a) for s,a in((1,0),(-1,0),(1,1),(-1,1))]);o=np.stack([np.roll(on,s,a) for s,a in((1,0),(-1,0),(1,1),(-1,1))]);same=((n==key)&o).sum(0);best=key.copy();cnt=np.zeros(key.shape,int)
    for k in range(4):c=((n==n[k])&o).sum(0)*o[k];m=c>cnt;best[m]=n[k][m];cnt[m]=c[m]
    return on&(same==0)&(cnt>=2),best
def colour(im,ox=0,oy=0,line=1,thin=2,keep=0,**k):
    """line: 0 none, 1 the outermost dots below and right get dark, 2 a black line around"""
    f,ox,oy=fold(im,ox,oy);a=f[...,3]>127;n=a.sum(-1);on=n>=thin;c=(f[...,:3]*a[...,None]).sum(2)/np.maximum(n,1)[...,None]
    c=snap(c,**k).astype(int);key=c[...,0]//85*16+c[...,1]//85*4+c[...,2]//85
    if not keep:
        m,b=calm(key,on);m&=(c*W).sum(-1)<200;key=np.where(m,b,key)
    if line==1:
        e=on&(~np.roll(on,-1,0)|~np.roll(on,-1,1));r,g,b=key>>4,key>>2&3,key&3;q=np.maximum(r-1,0)*16+np.maximum(g-1,0)*4+np.maximum(b-1,0);key=np.where(e,q,key)
    if line==2:
        on=np.pad(on,1);key=np.pad(key,1);g=nd.binary_dilation(on)&~on;key[g]=0;on|=g;ox-=2;oy-=2
    o=np.zeros(on.shape+(4,),"u1");o[...,0]=(key>>4)*85;o[...,1]=(key>>2&3)*85;o[...,2]=(key&3)*85;o[...,3]=on*255;o[~on]=0;return big(o),ox,oy
def steps(a,ox=0,oy=0,line=1,thin=2,con=1.35):
    "drawn in 13 steps -> five"
    f,ox,oy=fold(a.astype(float),ox,oy);n=(f>0).sum(-1);on=n>=thin;v=f.sum(-1)/np.maximum(n,1);v=(v-7)*con+7.3;L=np.clip(((v-1)/13*5).astype(int),0,4)
    m,b=calm(L,on);m&=L<4;L=np.where(m,b,L)
    if line:e=on&(~np.roll(on,-1,0)|~np.roll(on,-1,1)|~np.roll(on,1,1));L[e]=np.where(on[:, :],0,L)[e] if line==2 else np.maximum(L-1,0)[e]
    return big(np.where(on,np.array([2,4,7,9,12])[L],0).astype("u1")),ox,oy
def any_(a,ox,oy,**k):return steps(a,ox,oy,**{q:v for q,v in k.items() if q in("line","thin")}) if a.ndim==2 else colour(a,ox,oy,**k)
