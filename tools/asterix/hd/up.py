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
# ------------------------------------------------------------ fine pen lines in place of the chunky dark dots
from scipy.ndimage import binary_opening,label,binary_dilation
Q=4                                                  # drawn this many times larger, then reduced
def near(m):return distance_transform_edt(~m) if m.any() else np.full(m.shape,1e9)
def eyes(a,pal):
    "black dots inside a face: pupils, brows and closed eyes"
    o=a==255;c=np.where(o[...,None],-1,pal[np.where(o,0,a)]);bk=(c==0).all(2);fl=(c==[255,170,85]).all(2);wh=(c==255).all(2)
    n4=lambda m:np.pad(m,1)[:-2,1:-1]|np.pad(m,1)[2:,1:-1]|np.pad(m,1)[1:-1,:-2]|np.pad(m,1)[1:-1,2:]
    e8=np.ones((3,3),bool);far=~binary_dilation(o,e8,iterations=1);w=wh&binary_dilation(fl,e8)
    m=bk&far&(n4(fl)|n4(w));n,k=label(m,e8);r=np.zeros_like(m)
    for i in range(1,k+1):
        q=n==i
        if q.sum()<=9:r|=q
    return r
def pen(a,pal,outer=2.6,inner=2.6,k=6,pad=2,ink=INK,thick=2.7):
    """The game's figure with its one or two dots wide dark borders drawn as thin lines.
    outer, inner: width of the line round the figure and inside it, in dots of the finished picture"""
    a=np.pad(a,pad,constant_values=255);z=k*Q;l=labels(a,z,1.0);dark=[v for v in np.unique(a) if v!=255 and pal[v].sum()<=90]
    D=np.isin(l,dark)
    # broad dark areas (clothes, hair, holes) stay as they are; the rest of the dark dots is line
    d=distance_transform_edt(D);core=near(d>z*thick/2)<=z*thick/2-1 if (d>z*thick/2).any() else np.zeros_like(D);core&=D
    core|=D&np.kron(eyes(a,pal),np.ones((z,z),bool));L=D&~core
    # small dark dots standing alone are eyes and the like
    n,c=label(L)
    if c:
        ar=np.bincount(n.ravel());b=[]
        for i in range(1,c+1):
            if ar[i]<z*z*3.2:
                m=n==i;
                if not (binary_dilation(m,iterations=2)&((l==255)|core)).any():b.append(i)
        if b:q=np.isin(n,b);core|=q;L&=~q
    F=~L;out=l==255
    dist,(iy,ix)=distance_transform_edt(L,return_indices=True)
    fill=l[iy,ix]                                     # what lies nearest takes over the room of the old line
    # the middle of the old line: neighbours whose nearest edges lie far apart
    sk=np.zeros_like(L)
    for ax in(0,1):
        s0=[slice(None)]*2;s1=[slice(None)]*2;s0[ax]=slice(0,-1);s1[ax]=slice(1,None);s0=tuple(s0);s1=tuple(s1)
        far=(iy[s0]-iy[s1]).astype("f4")**2+(ix[s0]-ix[s1]).astype("f4")**2;sk[s0]|=(far>(z*.4)**2)&L[s0]&L[s1]
    o=fill==255;edge=np.zeros_like(o);edge[:-1]|=o[:-1]!=o[1:];edge[:,:-1]|=o[:,:-1]!=o[:,1:]
    ins=sk&(near(edge)>z*.45);W=np.zeros_like(L)
    W|=near(edge)<=outer*Q/2
    n,c=label(ins,np.ones((3,3)))                      # specks are no lines
    if c:
        from scipy.ndimage import find_objects
        for i,b in enumerate(find_objects(n),1):
            if max(b[0].stop-b[0].start,b[1].stop-b[1].start)<z*.8 and not (n[b]==i)[near(edge)[b]<z*.6].any():ins[b][n[b]==i]=False
    if ins.any():W|=near(ins)<=inner*Q/2
    A=(fill!=255)|W;rgb=np.where((fill!=255)[...,None],pal[np.where(fill==255,0,fill)],ink)
    rgb=np.where(W[...,None],ink,rgb).astype("f4");al=A.astype("f4");p=np.concatenate([rgb*al[...,None],al[...,None]*255],2);h,w=al.shape
    return p.reshape(h//Q,Q,w//Q,Q,4).mean((1,3))
STYLE=dict(old=None,A=(1.5,1.3),B=(2.6,2.2),C=(3.2,1.3))
def drawn(a,pal,style,k=6):
    if style=="px":
        a=np.pad(a,2,constant_values=255);A=a!=255;o=np.zeros(a.shape+(4,),"f4");o[A,:3]=pal[a[A]];o[A,3]=255;return np.kron(o,np.ones((k,k,1),"f4"))
    if style=="xbr":
        from smooth_up import curves;return curves(a,pal,.45,k)
    return figure(a,pal,1.7,k) if STYLE[style] is None else pen(a,pal,*STYLE[style],k=k)
