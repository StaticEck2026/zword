import numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,distance_transform_edt
def epx(a):
    p=np.pad(a,1,mode="edge");c=p[1:-1,1:-1];u=p[:-2,1:-1];d=p[2:,1:-1];l=p[1:-1,:-2];r=p[1:-1,2:]
    o=np.repeat(np.repeat(c,2,0),2,1);k=(l!=r)&(u!=d)
    o[0::2,0::2]=np.where(k&(l==u),l,c);o[0::2,1::2]=np.where(k&(u==r),r,c);o[1::2,0::2]=np.where(k&(l==d),l,c);o[1::2,1::2]=np.where(k&(d==r),r,c);return o
def labels(a,out=12,sg=1.15):
    "numbers of colours, sharp and smooth, `out` times as large"
    b=epx(epx(a));q=out//4;b=np.repeat(np.repeat(b,q,0),q,1);best=None;lab=None
    for v in np.unique(a):
        g=gaussian_filter((b==v).astype("f4"),sg*q)
        if best is None:best=g;lab=np.full(b.shape,v,a.dtype)
        else:m=g>best;lab[m]=v;best[m]=g[m]
    return lab
INK=np.array([28,18,30],"f4")
def figure(a,pal,ink=3.2,k=6,pad=2):
    "a: colour numbers, 255 = nothing; gives premultiplied RGBA, k times as large, with `pad` dots around"
    a=np.pad(a,pad,constant_values=255);l=labels(a,2*k);A=l!=255
    rgb=np.zeros(l.shape+(3,),"f4");n=pal[np.where(A,l,0)];d=distance_transform_edt(~A) if ink else None
    rgb[...]=np.where(A[...,None],n,INK);al=(A|(d<=ink*2)).astype("f4") if ink else A.astype("f4")
    o=np.concatenate([rgb*al[...,None],al[...,None]*255],2);h,w=o.shape[:2]
    return o.reshape(h//2,2,w//2,2,4).mean((1,3))
