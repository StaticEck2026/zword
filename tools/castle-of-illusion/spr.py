from lev import *
B7=lambda a:a if a<0x8000 else a-0x8000+7*0x4000
def smap(a):
    p=B7(a);n=ROM[p];att=ROM[p+1];q=p+2;o=[]
    s=lambda v:v-256 if v>127 else v
    for i in range(n):o.append((s(ROM[q]),s(ROM[q+1]),ROM[q+2]));q+=3
    return att,o
def okmap(a):
    if not 0x400<=a<0xc000:return False
    n,att=ROM[B7(a)],ROM[B7(a)+1]
    return 0<n<=48 and all(ROM[B7(a)+2+3*i]<0x60 or ROM[B7(a)+2+3*i]>0x80 for i in range(n))
def draw(tl,parts,pal,box=None,tall=False,ck=False):
    """indexed RGBA image and its offset. tl: tile pixels (n,8,8)"""
    H=16 if tall else 8
    if box is None:box=(min(x for y,x,t in parts),min(y for y,x,t in parts),max(x for y,x,t in parts)+8,max(y for y,x,t in parts)+H)
    x0,y0,x1,y1=box;im=np.zeros((y1-y0,x1-x0,4),"u1")
    for y,x,t in reversed(parts):
        g=np.vstack([tl[t&~1],tl[t|1]]) if tall else tl[t]
        yy,xx=np.nonzero(g);im[y-y0+yy,x-x0+xx,:3]=pal[g[yy,xx]+16];im[y-y0+yy,x-x0+xx,3]=255
    return im,box
def bbox(L,tall):
    H=16 if tall else 8;P=[q for p in L for q in p]
    return(min(x for y,x,t in P),min(y for y,x,t in P),max(x for y,x,t in P)+8,max(y for y,x,t in P)+H)
def mtiles(fid,src,mirror=False):
    bank=4 if fid&0x80 else 3;p=bank*0x4000+(src&0x3fff);b=np.frombuffer(ROM[p:p+384],"u1").reshape(16,8,3);b=np.unpackbits(b,axis=2).reshape(16,8,3,8);px=b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2
    return px[:,:,::-1] if mirror else px
rows=[]
def mickey():
    out=[]
    for st in range(67):
        p=0x32bd+8*st;ptr=w(p);last,start,sp1,sp2=ROM[p+2:p+6];pl=w(p+6)
        out.append((st,ptr,last,start,sp1,sp2,pl))
    return out
