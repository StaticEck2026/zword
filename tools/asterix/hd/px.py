"""The scenery at the dot size of the game, in the 64 colours of the console."""
import sys;sys.path[:0]=["../hd","."]
import numpy as np,skia,art,math,random,pickle
D=6;PW,PH=320,180
LEV=np.array([[r*85,g*85,b*85] for b in range(4) for g in range(4) for r in range(4)],"f4")
def lab(c):
    c=np.asarray(c,"f4")/255;c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92);m=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]);x=c@m.T/np.array([.9505,1,1.089]);f=np.where(x>.008856,np.cbrt(x),7.787*x+.1379);return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
LL=lab(LEV)
from colours import OV
def near64(h):
    if h in OV:return OV[h]
    v=LEV[((LL-lab([int(h[i:i+2],16) for i in(0,2,4)]))**2*np.array([1,1,1])).sum(1).argmin()].astype(int);return "%02X%02X%02X"%tuple(v)
_C=skia.Color
def C(h,a=255):h=near64(h);return _C(int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),255)
def fill(c,a=255):return skia.Paint(Color=C(c),AntiAlias=False) if a>=100 else skia.Paint(Color=_C(0,0,0,0),AntiAlias=False)
def line(c,w,a=255):return skia.Paint(Color=C(c),AntiAlias=False,Style=skia.Paint.kStroke_Style,StrokeWidth=max(6.0,w if w>7.5 else 6.0),StrokeJoin=skia.Paint.kMiter_Join,StrokeCap=skia.Paint.kButt_Cap if w<7.5 else skia.Paint.kRound_Cap)
class Layer(art.Layer):
    def __init__(s,w,h=art.VH):s.w,s.h=w,h;s.a=np.zeros((h//D,-(-w//D),4),"u1");s.s=skia.Surface(s.a);s.c=s.s.getCanvas();s.c.scale(1/D,1/D)
    def shape(s,p,c,ink=None,w=4):
        s.c.drawPath(p,fill(c))
        if ink:s.c.drawPath(p,line(ink,w))
    def inside(s,p,f):s.c.save();s.c.clipPath(p,doAntiAlias=False);f(s.c);s.c.restore()
for n,v in dict(C=C,fill=fill,line=line,Layer=Layer).items():setattr(art,n,v)
SPAN=(2304-320)*6;FAC=dict(clouds=.05,coast=.10,village=.22,woods=.42,thicket=.7)
def layers():
    o={"sky":art.sky()}
    for n,f in FAC.items():o[n]=getattr(art,n)(int(SPAN*f)+art.VW+(1400 if n=="clouds" else 0))
    import level,lev;m=np.frombuffer(lev.mapof(0,1),"u1").reshape(-1,10).T;o["level"],_=level.build(m);return o
def show(o,cams,out,z=4):
    r=[]
    for cx in cams:
        b=np.zeros((PH,PW,3),"u1")
        for n,L in o.items():
            d=int(cx*(0 if n=="sky" else 1 if n=="level" else FAC[n]));q=L.a[:,d:d+PW];m=q[...,3]>127;b[:,:q.shape[1]][m]=q[...,:3][m]
        r.append(b)
    from PIL import Image;im=np.concatenate([np.concatenate(r[i:i+2],1) for i in range(0,len(r),2)]);Image.fromarray(im).resize((im.shape[1]*z,im.shape[0]*z),0).save(out)
if __name__=="__main__":
    o=layers();show(o,(20,230,900,1500),"../hd/px.png",3)
    used={tuple(c) for L in o.values() for c in L.a[L.a[...,3]>0][:,:3].tolist()};print(len(used),{n:L.a.shape for n,L in o.items()})
