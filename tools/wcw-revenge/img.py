from fs import *
import numpy as np,struct
from w3 import rgba
from PIL import Image
def texdec(g):
    """TEX image -> RGBA. header: 'TEX',0,u16 w,u16 h,u8 bits,u8 kind,u8 ?,u8 n; then palette / pixels"""
    w,h=struct.unpack(">HH",g[4:8]);bits,k,a,b=g[8:12]
    return w,h,bits,k,a,b
def ents(g):
    n=struct.unpack(">I",g[:4])[0];o=[struct.unpack(">i",g[4+4*k:8+4*k])[0] for k in range(n)];e=o[1:]+[len(g)]
    return [g[x:y] for x,y in zip(o,e)]
def teximg(g):
    """list of RGBA images (a file may hold several TEX blocks back to back)"""
    r=[]
    while g[:3]==b"TEX":
        w,h,bits,k,a,b=texdec(g);n=1<<bits;p=np.frombuffer(g[16:16+2*n],">u2");L=w*h*bits//8;d=np.frombuffer(g[16+2*n:16+2*n+L],np.uint8)
        if bits==4:d=np.stack([d>>4,d&15],1).ravel()
        r.append(rgba(p[d].reshape(h,w)));g=g[16+2*n+L:]
    return r
def raw(d,fmt,w):
    d=np.frombuffer(d,np.uint8)
    if fmt=="i4":x=np.stack([d>>4,d&15],1).ravel()*17
    elif fmt=="i8":x=d
    elif fmt=="ia4":y=np.stack([d>>4,d&15],1).ravel();x=(y>>1)*36
    elif fmt=="ia8":x=(d>>4)*17
    elif fmt=="16":
        x=rgba(np.frombuffer(d.tobytes(),">u2"));return x[:len(x)//w*w].reshape(-1,w,4)
    elif fmt=="1":x=np.unpackbits(d)*255
    x=x[:len(x)//w*w].reshape(-1,w);return np.stack([x,x,x,np.full_like(x,255)],-1)
def sheet(L,cols=16,bg=(70,90,140),pad=2,sc=1):
    cw=max(i.shape[1] for i in L)*sc+pad;ch=max(i.shape[0] for i in L)*sc+pad;S=Image.new("RGB",(cols*cw,-(-len(L)//cols)*ch),bg)
    for k,i in enumerate(L):
        m=Image.fromarray(i);m=m.resize((m.width*sc,m.height*sc),0) if sc>1 else m;S.paste(m,(k%cols*cw,k//cols*ch),m)
    return S
def fonts():
    d=get(1);e=get(2);A=[255-raw(d[30*i+2:30*i+30],"1",16)[...,[0,0,0,3]]*[1,1,1,0] for i in range(128)];B=[255-raw(e[72*i+3:72*i+72],"1",24)[...,[0,0,0,3]]*[1,1,1,0] for i in range(120)]
    return [x.astype(np.uint8) for x in A],[x.astype(np.uint8) for x in B]
