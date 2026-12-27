"""Things to touch and the board with the settings, in the dots of the game: planks, stone, gems.  Chapter 56"""
import numpy as np,os
from hud import plank8,K_
from letters import glyph,PLAN,GOLD,BONE,ICE
def half(a):return a[::2,::2].copy()
def new(w,h):return np.zeros((h,w,4),"u1")
def put(o,a,x,y):h,w=a.shape[:2];k=a[...,3]>0;o[y:y+h,x:x+w][k]=a[k]
def write(o,t,x,y,ramp=GOLD,k=1):
    for c in t:
        if c==" ":x+=3*k;continue
        g=half(glyph(c,k,ramp,"000000"));put(o,g,x,y);x+=g.shape[1]-1
    return x
def wide(t,k=1):return sum(3*k if c==" " else half(glyph(c,k,GOLD,"000000")).shape[1]-1 for c in t)+1
def sign(w,h,seed,lit=False):
    a=half(plank8(w*2,h*2,seed,1 if h<24 else 5,ragged=False))
    if lit:
        for f,t in(("210","320"),("321","331"),("100","210"),("310","331")):a[(a==K_(f)).all(-1)]=K_(t)
    return a
def lamp(o,x,y,on):
    for j,r in enumerate((".000.","01230","02220","02210",".000.")):
        for i,c in enumerate(r):
            if c!=".":o[y+j,x+i]=K_("000" if c=="0" else (("131","333","030") if on else ("211","222","100"))[int(c)-1])
def ball(n,cols,down=False,ring=("111","222","333")):
    "a button: a ring of iron round a cut stone; cols dark, main, light, bright"
    y,x=np.mgrid[:n,:n].astype(float);c=(n-1)/2;d=np.hypot(x-c,y-c);R=n/2;o=new(n,n);l=-((x-c)*.6+(y-c)*.8)/R
    o[d<R]=K_("000");k=d<R-1;o[k]=K_(ring[1]);o[k&(l>.45)]=K_(ring[2]);o[k&(l<-.4)]=K_(ring[0]);q=R-max(3,n*.10);o[d<q+1]=K_("000")
    k=d<q;l=l*(-1 if down else 1);z=d/q;o[k]=K_(cols[1]);o[k&(l<-.28)]=K_(cols[0]);o[k&(l>.30)&(z>.5)]=K_(cols[2])
    if not down:o[k&(l>.52)&(z>.70)&(z<.90)]=K_(cols[3])
    return o
def cross():
    r=np.random.default_rng(4);y,x=np.mgrid[:64,:64];d=np.hypot(x-31.5,y-31.5);o=new(64,64);o[d<32]=K_("000");k=d<31;o[k]=K_("111");o[k&(d>28.5)&(x+y<56)]=K_("222");o[k&(d<27.5)]=K_("001")
    def stone(m):
        p=np.pad(m,1);nb=lambda a,b:p[1+a:65+a,1+b:65+b];o[m]=K_("222");lt=m&(~nb(-1,0)|~nb(0,-1));lt2=m&~lt&(~nb(-2+1,0)|~nb(0,-1));o[m&(~nb(1,0)|~nb(0,1))]=K_("111");o[lt]=K_("333")
        g=m.copy();q=p.copy()
        for a,b in((1,0),(-1,0),(0,1),(0,-1)):q[1:-1,1:-1]|=nb(a,b)
        o[q[1:-1,1:-1]&~m]=K_("000")
    a=(abs(x-31.5)<10.5)&(abs(y-31.5)<25.5)|(abs(y-31.5)<10.5)&(abs(x-31.5)<25.5)
    for v in range(4):
        cut=np.pad(a,1);corner=0
    a&=~((np.maximum(abs(x-31.5),abs(y-31.5))>24.6)&(np.minimum(abs(x-31.5),abs(y-31.5))>9.4));stone(a)
    for _ in range(26):
        X,Y=r.integers(8,55,2);n=int(r.integers(1,4))
        if a[Y,X:X+n+1].all() and a[Y+1,X]:o[Y,X:X+n]=K_("111")
    c=np.hypot(x-31.5,y-31.5);o[c<9]=K_("000");o[c<8]=K_("111")
    for w in(1,0):
        for k in range(4):
            for i in range(6):
                for j in range(-i-1,i+1):X,Y=((32+j,10+i),(32+j,53-i),(10+i,32+j),(53-i,32+j))[k];o[Y+w,X+w]=K_("000" if w else "320" if i>2 else "331")
    return o
def button(t,cols,down):
    o=ball(36,cols,down);w=wide(t,2);write(o,t,(36-w)//2+1,10+down,BONE if not down else GOLD,2);return o
CH=[(12,37,46,"STONE"),(61,37,46,"BASIC"),(110,37,46,"OFF"),(12,71,46,"ON"),(61,71,46,"OFF"),(12,105,46,"ON"),(61,105,46,"OFF"),(112,139,42,"DONE"),(12,139,46,"ON"),(61,139,46,"OFF")]
def pads():
    L=[]
    for on in(0,1):q=sign(36,17,3,on);write(q,"CRT",11,4,GOLD if on else BONE);lamp(q,4,6,on);L.append(q)
    q=ball(21,("100","210","320","331"));q[6:15,7:9]=q[6:15,12:14]=K_("333");q[6:15,9]=q[6:15,14]=K_("000");q[15,7:10]=q[15,12:15]=K_("000");L.append(q)
    q=sign(19,17,6)
    for j,r in enumerate("....xxx....|.xx.xxx.xx.|.xxxxxxxxx.|..xxxxxxx..|xxxx...xxxx|xxx.....xxx|xxxx...xxxx|..xxxxxxx..|.xxxxxxxxx.|.xx.xxx.xx.|....xxx....".split("|")):
        for i,b in enumerate(r):
            if b=="x":q[4+j,5+i]=K_("000")
    for j,r in enumerate("....xxx....|.xx.xxx.xx.|.xxxxxxxxx.|..xxxxxxx..|xxxx...xxxx|xxx.....xxx|xxxx...xxxx|..xxxxxxx..|.xxxxxxxxx.|.xx.xxx.xx.|....xxx....".split("|")):
        for i,b in enumerate(r):
            if b=="x":q[3+j,4+i]=K_("333" if j<4 else "222" if j<8 else "111")
    L.append(q);L.append(cross());L.append(ball(18,("210","320","331","333")))
    for t,cs in(("B",("100","200","310","333")),("A",("001","012","123","333"))):
        for on in(0,1):L.append(button(t,cs if not on else tuple(cs[1:])+("333",),on))
    for on in(0,1):q=sign(40,17,12,on);write(q,"TOOL",(40-wide("TOOL"))//2,4,GOLD if on else BONE);L.append(q)
    b=half(plank8(168*2,172*2,21,5,(4,320)));write(b,"SETTINGS",(168-wide("SETTINGS",2))//2,6,GOLD,2)
    for y,t in((27,"TOUCH CONTROLS"),(61,"CRT"),(95,"DOF"),(129,"FLIP CONTROLLER A B")):write(b,t,13,y,BONE)
    L.append(b)
    for n,(x,y,w,t) in enumerate(CH):
        for on in(0,1):
            q=sign(w,17,30+n,on or n==7);m=wide(t)
            if n==7:write(q,t,(w-m)//2,4,BONE)
            else:
                if not on:
                    for f,c in(("210","100"),("321","210"),("310","210")):q[(q==K_(f)).all(-1)]=K_(c)
                write(q,t,9+(w-10-m)//2,4,GOLD if on else BONE);lamp(q,3,6,on)
            L.append(q)
    return L
if __name__=="__main__":
    from PIL import Image
    o=pads();im=Image.new("RGB",(400,200),(60,80,110));x,y,hh=2,2,0
    for q in o[:12]:
        h,w=q.shape[:2]
        if x+w>228:x=2;y+=hh+2;hh=0
        i=Image.fromarray(q);im.paste(i,(x,y),i);x+=w+2;hh=max(hh,h)
    bd=o[12].copy()
    for n,(x,y,w,t) in enumerate(CH):put(bd,o[13+2*n+(n in(0,4,6,9))],x,y)
    i=Image.fromarray(bd);im.paste(i,(230,4),i);im.resize((1600,800),0).save("../v/a.png")
