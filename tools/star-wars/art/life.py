"""Small things that live in the scenery."""
from cave import *
def pix(t,pal):
    r=[q for q in t.strip("\n").split("\n")];w=max(map(len,r));a=np.zeros((len(r),w,4),"u1")
    for y,q in enumerate(r):
        for x,i in enumerate(q):
            if i in pal:a[y,x]=[*hx(pal[i]),255]
    return a
def bats(c=("1c1430","6c5c88","a898c0")):
    P=dict(k=c[0],d=c[1],l=c[2],e="ffc040")
    return [pix(t,P) for t in ("""
.k.........k.
kdk.......kdk
.kdk.k.k.kdk.
..kddkkkddk..
...kdkekdk...
.....kkk.....
""","""
.............
.............
.kk..k.k..kk.
kddddkkkddddk
kk.kdkekdk.kk
.....kkk.....
""","""
.............
.............
.....k.k.....
..kddkkkddk..
.kdkdkekdkdk.
kdk..kkk..kdk
kk.........kk
""","""
.............
.............
.kk..k.k..kk.
kddddkkkddddk
kk.kdkekdk.kk
.....kkk.....
""")]
def drop(c=("206090","60c0f0","e0ffff")):
    P=dict(a=c[0],b=c[1],c=c[2]);return [pix(t,P) for t in ("b\nc\nb","...c...\n.b...b.\n..bcb..",".b...b.\nb.....b\n..abaa.","\n\na.aba.a")]
def motes(c):
    P=dict(a=c[0],b=c[1]);return [pix(t,P) for t in (".a.\naba\n.a.","...\n.b.\n...","...\n.a.\n...","...\n.b.\n...")]
def glow(r,c,k=1.):
    "a soft disc of light in few steps"
    n=2*r+1;Y,X=np.mgrid[:n,:n]-r;d=np.hypot(X,Y)/r;v=np.clip(1-d,0,1)**1.4;q=np.floor(v*7+(by(n,n)-.5)*.8)/7;a=np.zeros((n,n,4),"u1");m=q>0;a[m,:3]=(hx(c)[None]*np.clip(q[m],0,1)[:,None]).astype("u1");a[m,3]=255;return a
def tops(m,clear=20,edge=0):
    "places to stand on: for each column the dots where rock begins under free space"
    h,w=m.shape;t=m.copy();t[1:]&=~m[:-1];t[0]=False;o=[]
    for y,x in np.argwhere(t):
        if y>=clear and not m[y-clear:y,x].any():o.append((int(x),int(y)))
    return sorted(o)
def undersides(m,clear=30):
    h,w=m.shape;t=m.copy();t[:-1]&=~m[1:];t[-1]=False;return [(int(x),int(y)) for y,x in np.argwhere(t) if y<h-clear and not m[y+1:y+clear,x].any()]
def clean(o,small=500):
    "openings and islands that are only crumbs are filled or removed"
    lab,n=label(o);s=np.bincount(lab.ravel());o=o&(s[lab]>=small*1.4);lab,n=label(~o);s=np.bincount(lab.ravel());return o|((~o)&(s[lab]<small))
def sign(txt="EXIT",arrow=1,c=("402010","a06028","f0b050","fff0b0")):
    F=dict(E=("111","1..","11.","1..","111"),X=("1.1","1.1",".1.","1.1","1.1"),I=("1","1","1","1","1"),T=("111",".1.",".1.",".1.",".1."))
    a=np.zeros((19,24,4),"u1");a[2:12]=[*hx(c[0]),255];a[3:11,1:23]=[*hx(c[1]),255];a[3,1:23]=[*hx(c[2]),255];x=3
    for ch in txt:
        g=F[ch]
        for j,q in enumerate(g):
            for i,v in enumerate(q):
                if v=="1":a[5+j,x+i]=[*hx(c[3]),255]
        x+=len(g[0])+1
    a[12:19,5:7]=[*hx(c[0]),255];a[12:19,17:19]=[*hx(c[0]),255];ax=20 if arrow>0 else 3
    return a if arrow>0 else a
