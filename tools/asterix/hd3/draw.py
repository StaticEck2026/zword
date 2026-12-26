"""Small things with light on them: shapes are drawn large, taken down to dots and lit from the upper left."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE+"/../hd2");sys.path[:0]=[HERE,"."]
from living import *;import mat as M
from PIL import Image as PI,ImageDraw as PD
Z=8
class Sh:
    "a shape made of pieces, in dots; .m = which dots belong to it"
    def __init__(s,w,h):s.w,s.h=w,h;s.i=PI.new("L",(w*Z,h*Z));s.d=PD.Draw(s.i)
    def _(s,p):return [(x*Z,y*Z) for x,y in p]
    def oval(s,cx,cy,rx,ry=None,v=255):ry=ry or rx;s.d.ellipse([(cx-rx)*Z,(cy-ry)*Z,(cx+rx)*Z,(cy+ry)*Z],fill=v);return s
    def poly(s,*p,v=255):s.d.polygon(s._(p),fill=v);return s
    def line(s,w,*p,v=255):
        q=s._(p);s.d.line(q,fill=v,width=int(w*Z),joint="curve")
        for x,y in q:s.d.ellipse([x-w*Z/2,y-w*Z/2,x+w*Z/2,y+w*Z/2],fill=v)
        return s
    def box(s,x,y,w,h,r=0,v=255):s.d.rounded_rectangle([x*Z,y*Z,(x+w)*Z-1,(y+h)*Z-1],r*Z,fill=v);return s
    @property
    def m(s):return np.asarray(s.i).reshape(s.h,Z,s.w,Z).mean((1,3))>120
def curve(*p,n=8):
    "a smooth line through the points"
    p=np.array(p,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=i==len(q)-3):o.append(tuple(.5*((2*q[i])+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t**2+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3)))
    return o
def lit(m,cols,r=5.,cuts=(-.02,.34,.66,.92),line=True,rough=0.,seed=1,dith=.10,add=0.,flat=0.):
    """fills m: round towards the edges within r dots; cols from dark to light, the first is the line around it.
    On the side of the light the line is one tone lighter, so nothing looks cut out"""
    m=np.asarray(m,bool);h,w=m.shape;P=np.pad(m,3);d=distance_transform_edt(P);k=np.clip(d/r,0,1);z=np.sqrt(np.clip(1-(1-k)**2,0,1))*r;z=gaussian_filter(z,.7);gy,gx=np.gradient(z)
    n=np.sqrt(gx**2+gy**2+1);l=(gx*.62+gy*.70+.62)/n;l=(l*(1-flat)+.5*flat)[3:-3,3:-3]*.95+.02+add
    if rough:l=l+noise((h,w),G(seed),1.)*rough
    l=l+(by(h,w)-.5)*dith;C=np.stack([H(c) for c in cols]);q=np.clip(np.digitize(l,cuts[:len(cols)-1]),0,len(cols)-1);q=np.maximum(q,1) if line else q
    if line:
        e=m&~binary_erosion(m);up=m&(~np.roll(P,1,0)[3:-3,3:-3]|~np.roll(P,1,1)[3:-3,3:-3]);low=m&(~np.roll(P,-1,0)[3:-3,3:-3]|~np.roll(P,-1,1)[3:-3,3:-3]);q[e]=0;q[up&~low]=1
    return M.rgba(C[q],m)
def new(w,h):return np.zeros((h,w,4),"u1")
def over(*a):
    o=a[0].copy()
    for q in a[1:]:k=q[...,3]>0;o[k]=q[k]
    return o
def dots(a,c,*p):
    for x,y in p:
        if 0<=y<a.shape[0] and 0<=x<a.shape[1]:a[y,x]=[*H(CO.get(c,c)),255]
    return a
def rim(a,c):
    "a line around everything that is there, outside"
    k=a[...,3]>0;e=binary_dilation(k)&~k;o=a.copy();o[e]=[*H(c),255];return o
def flip(a):return a[:,::-1]
def bright(a,m,n=1):
    o=a.copy();k=m&(a[...,3]>0);o[k,:3]=lighter(a[...,:3],n)[k];return o
def show(L,out,z=5,cols=1800,bg=(80,80,110)):
    from PIL import ImageDraw
    C=PI.new("RGB",(cols,5000),bg);D=ImageDraw.Draw(C);x=y=h=0
    for n,a in L:
        i=PI.fromarray(a);w=max(i.width*z+6,len(n)*6+4)
        if x+w>cols:x=0;y+=h;h=0
        D.text((x,y),n,fill="yellow");j=i.resize((i.width*z,i.height*z),0);C.paste(j,(x,y+11),j);x+=w;h=max(h,i.height*z+15)
    C.crop((0,0,cols,y+h)).save(out)
