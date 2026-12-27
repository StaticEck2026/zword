"""Rounded, lit shapes from plain outlines: toys, sweets, furniture, wheels."""
from land import *
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,binary_dilation,binary_erosion,gaussian_filter
RED=("550000","AA0000","FF0000","FF5555","FFAAAA");BLUE=("000055","0000AA","5555FF","55AAFF","AAFFFF");GREEN=("005500","55AA55","55AA55","AAFFAA","FFFFFF");LEAFG=("005500","00AA00","55AA00","AAFF55","FFFFAA")
YEL=("AA5500","FFAA00","FFFF55","FFFFAA","FFFFFF");PINK=("AA0055","FF55AA","FFAAFF","FFAAFF","FFFFFF");VIO=("5500AA","AA55FF","AAAAFF","FFAAFF","FFFFFF");ORG=("AA5500","FF5500","FFAA00","FFAA55","FFFFAA");WHT=("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF")
BRN=("550000","AA5500","AA5500","FFAA55","FFFFAA");CHOC=("000000","550000","AA5500","AA5555","FFAA55");STEELR=("000000","555555","AAAAAA","AAAAFF","FFFFFF");TEAL=("005555","00AAAA","55FFFF","AAFFFF","FFFFFF");GOLD=("550000","AA5500","FFAA00","FFFF55","FFFFFF");PURP=("000055","5500AA","AA55FF","AA55FF","FFAAFF")
CREAM=("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF");GREY=("000055","555555","AAAAAA","FFFFFF","FFFFFF");MINT=("005555","55AAAA","55FFAA","AAFFAA","FFFFFF")
FAR=lambda c,n=1:tuple(c)
class Cv:
    "a canvas; every shape is a mask, made four times finer and then thinned out"
    def __init__(s,w,h,a=None):s.a=np.zeros((h,w,4),"u1") if a is None else a;s.h,s.w=s.a.shape[:2];s.r=G(w*7+h)
    def mask(s,f):
        k=4;im=Image.new("L",(s.w*k,s.h*k),0);f(ImageDraw.Draw(im),k);return np.asarray(im).reshape(s.h,k,s.w,k).mean((1,3))>127
    def ell(s,x0,y0,x1,y1):return s.mask(lambda d,k:d.ellipse([x0*k,y0*k,x1*k-1,y1*k-1],fill=255))
    def disc(s,x,y,r):return s.ell(x-r,y-r,x+r,y+r)
    def rect(s,x0,y0,x1,y1,r=0):return s.mask(lambda d,k:d.rounded_rectangle([x0*k,y0*k,x1*k-1,y1*k-1],r*k,fill=255))
    def poly(s,*p):return s.mask(lambda d,k:d.polygon([(x*k,y*k) for x,y in p],fill=255))
    def line(s,p,w=1):return s.mask(lambda d,k:d.line([(x*k,y*k) for x,y in p],fill=255,width=int(w*k),joint="curve"))
    def pie(s,x,y,r,a,b):return s.mask(lambda d,k:d.pieslice([(x-r)*k,(y-r)*k,(x+r)*k-1,(y+r)*k-1],a,b,fill=255))
    def flat(s,m,c):s.a[m]=[*H(c),255];return s
    def puff(s,m,cols,deep=6.,tone=0.,out=None,cuts=(.14,.36,.66,.92),grain=.05,hard=1.,dith=.2,part=None):
        "round it off: light from the upper left"
        if not m.any():return s
        ys,xs=np.flatnonzero(m.any(1)),np.flatnonzero(m.any(0));y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1;q=np.pad(m[y0:y1,x0:x1],3);d=np.minimum(distance_transform_edt(q),deep)/deep;z=np.sqrt(np.clip(1-(1-d)**2,0,1))*deep;z=gaussian_filter(z,.7);gy,gx=np.gradient(z);n=np.sqrt(gx*gx+gy*gy+1);l=.52+hard*(gx*-.0+(-gx*-.42)+(gy*.55))/n*.9+(1/n-.7)*.25+tone;l=l[3:-3,3:-3]
        h,w=l.shape;l=l+noise((h,w),s.r,1.3)*grain;b=np.tile(BAY,(s.h//4+1,s.w//4+1))[y0:y1,x0:x1];o=np.stack([H(c) for c in cols])[np.digitize(l+(b-.5)*dith,cuts)];k=m[y0:y1,x0:x1] if part is None else (m&part)[y0:y1,x0:x1];v=s.a[y0:y1,x0:x1];v[k,:3]=o[k];v[k,3]=255
        if out:e=m&~binary_erosion(m,border_value=1);s.flat(e if part is None else e&part,out)
        return s
    def star(s,x,y,r,q=.45,n=5,a0=-90):
        p=[]
        for i in range(2*n):a=np.radians(a0+180/n*i);k=r if i%2==0 else r*q;p.append((x+np.cos(a)*k,y+np.sin(a)*k))
        return s.poly(*p)
    def heart(s,x,y,r):return s.disc(x-r*.48,y-r*.25,r*.55)|s.disc(x+r*.48,y-r*.25,r*.55)|s.poly((x-r*.98,y-.02*r),(x+r*.98,y-.02*r),(x,y+r))
def gear(s,x,y,r,n,tooth,a=0.):
    "a cog wheel"
    p=[]
    for i in range(n):
        for d,k in((-.30,0),(-.20,1),(.20,1),(.30,0)):t=a+2*np.pi*(i+d)/n;q=r+tooth*k;p.append((x+np.cos(t)*q,y+np.sin(t)*q))
    return s.poly(*p)
def framed(c,m,cols,out=None,**k):c.puff(m,cols,out=out,**k);return c.a
