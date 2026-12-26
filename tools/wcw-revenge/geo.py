import numpy as np,ctypes,json,struct,io
from PIL import Image
L3=ctypes.CDLL(__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/ras.so")
class Geo:
    """triangle soup with textures: V (n,3,3), UV texels (n,3,2), C (n,3,3) 0..1, TI (n,), tex [(rgba,ms,mt,name)]"""
    def __init__(s,V,UV,C,TI,tex,names=None):
        s.V=np.asarray(V,np.float32).reshape(-1,3,3);s.UV=np.asarray(UV,np.float32).reshape(-1,3,2);s.C=np.asarray(C,np.float32).reshape(-1,3,3);s.TI=np.asarray(TI,np.int32);s.tex=tex;s.G=names
        A=b"";T=[]
        for t in tex:T+=[t[0].shape[1],t[0].shape[0],t[1],t[2],len(A)];A+=t[0].tobytes()
        s.A=A or b"\0";s.T=np.array(T or [0]*5,np.int32)
    def draw(s,W,H,sc,cx,cy,vm,persp=0,cen=(0,0,0),out=None,zb=None):
        out=np.zeros((H,W,4),np.uint8) if out is None else out;zb=np.full((H,W),-1e9,np.float32) if zb is None else zb
        v=(s.V-np.array(cen))@vm
        if persp:
            k=persp/np.maximum(persp-v[...,2:],1);keep=(v[...,2]<persp*.95).all(1)
        else:k=1;keep=np.ones(len(v),bool)
        X=np.concatenate([cx+v[...,:1]*sc*k,cy-v[...,1:2]*sc*k,v[...,2:]*np.where(1,1,1),s.UV,s.C],2).astype(np.float32)[keep].reshape(-1,24).copy(order="C");ti=s.TI[keep].copy()
        L3.ras(len(X),X.ctypes.data_as(ctypes.c_void_p),ti.ctypes.data_as(ctypes.c_void_p),s.T.ctypes.data_as(ctypes.c_void_p),s.A,W,H,out.ctypes.data_as(ctypes.c_void_p),zb.ctypes.data_as(ctypes.c_void_p))
        return out
def png(im):b=io.BytesIO();Image.fromarray(im).save(b,"PNG");return b.getvalue()
