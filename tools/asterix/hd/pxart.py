"""Finishes the scenery as pixel art: leaves, earth, dithering, small moving things. Everything sits on the dots of the game."""
from px import *;from px import _C;import level
from scipy.ndimage import label,find_objects,binary_closing,distance_transform_edt
H=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],"u1");BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.
is_=lambda a,h:(a[...,:3]==H(h)).all(2)&(a[...,3]>0)
def put(c,x,y,rows,cols):
    "small picture from letters, x y = left, bottom, in dots"
    for j,r in enumerate(rows):
        for i,k in enumerate(r):
            if k in cols:v=cols[k];c.drawRect(skia.Rect.MakeXYWH((x+i)*D,(y-len(rows)+1+j)*D,D,D),skia.Paint(Color=_C(int(v[:2],16),int(v[2:4],16),int(v[4:],16))))
GR=dict(a="AAFF00",b="55AA00",c="005500");TU=[["..a...","a.b.a.","b.b.ba","cbcbcb"],["a...a","b.a.b","cbbbc"],["...a...",".a.b.a.",".b.b.b.","acbcbca"],["a..","b.a","cbb"]]
FL=[["...",".w.","wyw",".w.",".b.","bb."],[".w.","wyw",".w.",".bb",".b."]]
def tuft(c,x,y,R,k=1,**_):put(c,int(x/D)-3,int(y/D),R.choice(TU),GR)
def flower(c,x,y,R):put(c,int(x/D)-1,int(y/D),R.choice(FL),dict(w=R.choice(["FFFFFF","FFFF55","FF55AA","FFFFFF"]),y=R.choice(["FFAA00","FFFF00"]),b="005500"))
level.tuft=tuft;level.flower=flower
def scallop(h,w,sx=9,sy=5):
    "a field of overlapping leaves, 0 = top of a leaf ... 1 = its shadow"
    y,x=np.mgrid[:h,:w].astype("f4");o=np.zeros((h,w),"f4")+9
    for k in(0,1,2):
        r=np.floor(y/sy)+k;cx=(np.floor((x-(r%2)*sx/2)/sx)+.5)*sx+(r%2)*sx/2+((r*7+np.floor((x-(r%2)*sx/2)/sx)*5)%3-1);cy=r*sy;d=np.hypot((x-cx)/sx*2,(y-cy)/sy/1.35)
        m=(d<1.05)&(o>8);o[m]=d[m]
    return np.clip(np.where(o>8,1,o),0,1)
def foliage(L,base,dark,light,deep=None,big=14):
    a=L.a;m=is_(a,base)|is_(a,light);n,_=label(binary_closing(m,np.ones((3,3))));sc=scallop(*m.shape);by=np.tile(BAY,(m.shape[0]//4+1,m.shape[1]//4+1))[:m.shape[0],:m.shape[1]]
    for i,o in enumerate(find_objects(n),1):
        h=o[0].stop-o[0].start;w=o[1].stop-o[1].start
        if h<big or w<big:continue
        q=(n[o]==i)&m[o];y,x=np.mgrid[:h,:w];y0=o[0].start;Y=(y+y0*(y0==0)*.0)/h;X=x/w;t=.62*Y+.38*np.hypot((X-.36)*1.15,(Y-.25))*1.3+(sc[o]-.5)*.42+(by[o]-.5)*.10
        v=a[o];v[q]=[*H(base),255];v[q&(t<.21)]=[*H(light),255];v[q&(t>.63)]=[*H(dark),255]
        if deep:v[q&(t>.93)]=[*H(deep),255]
def earth(L,top):
    a=L.a;R=np.random.RandomState(5);m=is_(a,"AA5500");m[:,:]&=True;h,w=m.shape;ys=np.arange(h)[:,None]-(np.where(top==999,128,top)+20)[None,:w];g=m&(ys>5)
    dn=np.clip((ys-6)/110.,0,1)
    for col,p,ln in(("555500",.030,(2,5)),("550000",.012,(1,3)),("FF5500",.022,(1,4)),("FFAA55",.005,(1,2)),("AA5500",.01,(1,2))):
        s=R.rand(h,w)<p*(1+(2.6*dn if col in("555500","550000") else -.5*dn))
        for y,x in np.argwhere(s&g):
            for k in range(R.randint(*ln)):
                yy=y+k;xx=min(w-1,x+(k>2 and R.rand()<.5))
                if yy<h and g[yy,xx]:a[yy,xx,:3]=H(col)
def bark(L):
    pass
def dither_bands(L):
    "where two flat colours of the sky meet, a strip of mixed dots"
    a=L.a.copy();h,w=a.shape[:2];key=(a[...,0].astype(int)<<16)|(a[...,1].astype(int)<<8)|a[...,2]
    for x in range(w):
        c=np.flatnonzero(key[1:,x]!=key[:-1,x])
        for y in c:
            y=int(y)+1;u,v=a[y-1,x].copy(),a[y,x].copy()
            if not {tuple(u[:3]),tuple(v[:3])}<={(0,170,255),(85,170,255),(170,255,255),(255,255,255),(255,255,170)} or (y<62 and 215<x<270):continue
            for d in range(-6,6):
                if 0<=y+d<h:L.a[y+d,x]=v if (d+6.5)/12>BAY[(y+d)%4,x%4]*.98+.01 else u
def sea(L):
    a=L.a;m=is_(a,"0055AA");h,w=m.shape
    for y in range(h):
        for x in np.flatnonzero(m[y]):
            if y<112 and (112-y)/9.>BAY[y%4,x%4]+.12:a[y,x,:3]=H("0000AA")
            elif y>113 and (y-113)/14.>BAY[y%4,x%4]+.35:a[y,x,:3]=H("00AAAA")
def slopes(L,base,shade,mix=.55):
    "hills get darker on the way down"
    a=L.a;m=is_(a,base);h,w=m.shape
    for x in range(w):
        y=np.flatnonzero(m[:,x])
        if len(y)<8:continue
        t=(y-y[0])/34.;k=t>BAY[y%4,x%4]*mix+.38;a[y[k],x,:3]=H(shade)
def scenery():
    o=layers();import lev;m=np.frombuffer(lev.mapof(0,1),"u1").reshape(-1,10).T;top,_=level.profile(m)
    dither_bands(o["sky"]);slopes(o["coast"],"AAAAFF","55AAFF",.9);sea(o["coast"])
    foliage(o["level"],"55AA00","005500","AAFF00",None,24);earth(o["level"],top)
    foliage(o["woods"],"55AA55","005555","AAFF55");foliage(o["woods"],"00AA55","005555","55FFAA");foliage(o["thicket"],"005555","000055","55AA55");foliage(o["thicket"],"005500","000000","55AA00");foliage(o["village"],"55AA55","005555","AAFF55",None,9)
    return o,top
if __name__=="__main__":
    o,top=scenery();pickle.dump(({n:L.a for n,L in o.items()},top,art.SMOKE),open("../hd/pxart.pkl","wb"));show(o,(20,230,900,1500),"../hd/px.png",3);show(o,(100,),"../hd/px1.png",6)
