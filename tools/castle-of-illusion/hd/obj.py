"""New pictures for the things of the Castle -> objects.dat (which list of tiles of the game gets which picture)."""
import sys,struct,zlib
from base import *
from draw import *
from toys import *;from sweets import *
import stuff
sys.path.insert(0,HERE+"/..");_h=os.getcwd();os.chdir(HERE+"/..");from spr import smap;os.chdir(_h)
OUT="000000"
def out(a,c="000000"):
    "a fine dark line around it"
    a=np.pad(a,((0,0),(0,0),(0,0)));m=a[...,3]>0;e=binary_dilation(m)&~m;a[e]=[*H(c),255];return a
def pad(a,l=0,t=0,r=0,b=0):return np.pad(a,((t,b),(l,r),(0,0)))
def apple():
    c=Cv(16,16);c.puff(c.disc(5.4,9.4,5.3)|c.disc(10.2,9.4,5.3),RED,6,out="550000");c.flat(c.line([(7.8,5),(8.6,1.5)],1.3),"550000");c.puff(c.poly((8.5,4),(11,0.5),(15,1),(13,4)),LEAFG,2,out="005500");c.flat(c.ell(3,6,5.5,9),"FFFFFF");c.flat(c.ell(4,6,6,7.6),"FFAAAA");return c.a
def key():
    c=Cv(16,16);c.puff(c.ell(2,8,14,16)&~c.ell(5,10.5,11,14),GOLD,3,out="550000");c.puff(c.rect(6.4,0,9.6,9,.6),GOLD,2,out="550000");c.puff(c.rect(2,1,7,3.6)|c.rect(3,4.6,7,7),GOLD,1.6,out="550000");c.puff(c.disc(8,12.2,2),RED,2,out="550000");return c.a
def chocpiece():
    c=Cv(16,16);c.puff(c.rect(0,0,16,16,1.4),("550000","AA5500","AA5500","FFAA00","FFAA55"),3,out="000000",hard=1.3);c.puff(c.rect(4,4,12,12,.6),("550000","AA5500","AA5500","FFAA00","FFAA55"),2,out="550000",tone=-.02);return c.a
def book_():
    c=Cv(16,16);c.puff(c.rect(1,2,16,14,1),CREAM,4,out="550000")
    for y in(5,7,9,11):c.flat(c.rect(3,y,15,y+1),"AAAA55")
    c.puff(c.rect(0,0,16,3.6,1),RED,2,out="550000");c.puff(c.rect(0,12.4,16,16,1),RED,2,out="550000");c.puff(c.rect(0,0,4,16,1.6),RED,2.4,out="550000");c.flat(c.rect(1,5,3,6)|c.rect(1,10,3,11),"FFFF55");return c.a
def barrel():
    c=Cv(16,16);m=c.rect(2,0,14,16,1)|c.ell(0,-3,16,19)&c.rect(0,0,16,16);c.puff(m,("550000","AA5500","FFAA00","FFAA55","FFFFAA"),6,out="000000",grain=.08);Y,X=np.mgrid[:16,:16];
    for x in(4,8,11):c.flat(m&(X==x),"AA5500")
    for y in(2,12):c.puff(m&(Y>=y)&(Y<y+2),STEELR,3,out=None)
    e=m&~binary_erosion(m);c.flat(e,"000000");M=["1000001","1100011","1110111","1011101","1001001","1000001"]
    for j,r in enumerate(M):
        for i,k in enumerate(r):
            if k=="1":c.a[5+j,5+i]=[*H("55FFFF" if j<3 else "00AAFF"),255]
    return c.a
def puffy(ring=False):
    c=Cv(16,16);r=G(5);W_=("5555AA","AAAAFF","FFFFFF","FFFFFF","FFFFFF")
    if ring:
        for k in range(9):a=k*2*np.pi/9;c.puff(c.disc(8+np.cos(a)*5.6,8+np.sin(a)*5.6,2.1+.4*(k%2)),W_,2,out="5555AA")
    else:
        for x,y,q in((5,9,3.6),(11,9,3.6),(8,6,3.8),(8,11,3.4),(8,8.6,3.6)):c.puff(c.disc(x,y,q),W_,3,out=None)
        c.a[:]=out(c.a,"5555AA")
    return c.a
CH_=("550000","AA0000","AA5500","FF5500","FFAA55")
def chest(open_=0,look=False):
    "a small treasure chest with gilded bands"
    h=16+open_;c=Cv(16,h);w=CH_;t=h-9
    if open_:c.flat(c.rect(1,6,15,h-7),"550000");
    c.puff(c.rect(0,t,16,h,1.2),w,4,out="000000",grain=.08);c.puff(c.rect(0,0,16,8,3.2)&(np.mgrid[:h,:16][0]<8),w,4,out="000000",grain=.08)
    for x in(2,11.6):c.puff(c.rect(x,0,x+2.6,8,.6)|c.rect(x,t,x+2.6,h,.6),GOLD,1.5,out="AA5500")
    c.puff(c.rect(0,5.4,16,8),GOLD,1.6,out="550000");c.puff(c.rect(0,h-2.4,16,h),GOLD,1.4,out="550000")
    if not open_:c.puff(c.rect(6,5,10,11,1),GOLD,2,out="550000");c.flat(c.rect(7.4,7,8.6,9.4),"000000")
    else:
        c.puff(c.rect(5,h-7,11,h-3.4,1),RED,2,out="550000")
        for x in(1,5,9,13):c.flat(c.poly((x,8),(x+2.6,8),(x+1.3,11)),"FFFFFF");c.flat(c.poly((x+.4,t),(x+3,t),(x+1.7,t-3)),"FFFFFF")
        for x in(5,11):c.puff(c.disc(x,3.4,2),WHT,2,out="000000");c.flat(c.rect(x-.4,3,x+.8,4.4),"000000")
    return c.a
def star_(cols):
    c=Cv(16,16);c.puff(c.star(8,8.6,8.2,.46),cols,4.5,out="000000");c.flat(c.disc(6,6,1),"FFFFFF");return c.a
def leafp(w):
    "a big leaf that carries Mickey"
    c=Cv(w,15);Y,X=np.mgrid[:15,:w]
    m=c.poly((0,4),(4,1),(w*.45,0),(w-5,2),(w-.5,5),(w-2,8),(w*.72,7.5),(w*.6,10),(w*.42,14.6),(w*.3,11),(w*.1,9.5)) if w>16 else c.poly((1,3),(5,0),(11,0),(15,3),(15.5,7),(12,11),(8,15),(4,11),(.5,7));c.puff(m,("005500","00AA00","55AA00","AAFF00","FFFFAA"),4,out="000000",grain=.05);r=(w*.42,14) if w>16 else (8,14)
    c.flat(c.line([r,(w*.5,7),(w*.55,1)],1.1)&m,"005500")
    for t in(.18,.34,.68,.84):c.flat(c.line([(r[0]*.7+w*.15,9),(w*t,2.6)],1.)&m,"005500")
    c.flat((Y<=2)&m&(np.roll(m,1,0)^m)|(m&(Y==1)&(X%5<3)),"AAFF55");return c.a
def vblock(cols,n):
    c=Cv(16*n,16)
    for i in range(n):
        x=i*16;c.puff(c.rect(x,0,x+16,16,1.4),cols,3,out="000000",hard=1.2);c.puff(c.poly((x+2.5,2.5),(x+13.5,2.5),(x+8,13.6)),("AAAAFF","FFFFFF","FFFFFF","FFFFFF","FFFFFF"),3,out=cols[0]);c.puff(c.poly((x+5,3.6),(x+11,3.6),(x+8,9)),GOLD,2,out=None)
    return c.a
def door(h,lock=False):
    "a door of blue steel in a gilded frame that slides"
    c=Cv(16,h);Y,X=np.mgrid[:h,:16];c.puff(c.rect(0,-4,16,h),STEELR,3,out="000000");c.puff(c.rect(3,-4,13,h-1.4),("000055","0055AA","00AAFF","55FFFF","FFFFFF"),5,out="000055",grain=.05)
    for y in range(h-13,-14,-16):c.puff(c.rect(5,y+1,11,y+11,1),("0000AA","0055AA","00AAFF","55FFFF","AAFFFF"),2,out="000055",tone=-.06)
    for y in range(h-2,-2,-16):
        for x in(1.6,14.4):c.puff(c.disc(x,y-3,1.2),GOLD,1)
    c.puff(c.rect(0,h-3,16,h),GOLD,2,out="550000")
    if lock:c.puff(c.rect(4,h-31,12,h-17,2),GOLD,3,out="550000");c.flat(c.disc(8,h-26,1.9)|c.rect(7.2,h-26,8.8,h-20),"000000")
    return c.a
def bubble(d):
    c=Cv(16 if d>9 else 8,16);w=c.w/2;y=16-d/2-(0 if d>9 else 2);m=c.disc(w,y,d/2-.2);e=m&~c.disc(w,y,d/2-1.3);c.flat(e,"AAFFFF");Y,X=np.mgrid[:16,:c.w];c.flat(e&(X+Y>w+y+1),"55AAFF");c.flat(c.line([(w-d*.26,y+1),(w-d*.24,y-d*.12),(w-1,y-d*.28)],1.6)&m,"FFFFFF");c.flat(c.disc(w+d*.2,y+d*.22,.9)&m,"AAFFFF");return c.a
def pop():
    c=Cv(16,16)
    for k in range(10):a=k*np.pi/5;x,y=np.cos(a),np.sin(a);c.flat(c.line([(8+x*4,8+y*4),(8+x*(7 if k%2 else 6),8+y*(7 if k%2 else 6))],1),"FFFFFF" if k%2 else "55FFFF")
    return c.a
def ring():
    c=Cv(16,16);c.puff(c.rect(0,0,16,4,1),GOLD,2,out="000000")
    for y in(5.5,8.5):c.puff(c.disc(8,y,2.1)&~c.disc(8,y,.8),GOLD,1.4,out="550000")
    c.puff(c.disc(8,12,3.9)&~c.disc(8,12,1.7),GOLD,1.8,out="550000");return c.a
def coin(d,k=0):
    c=Cv(16,16);y=16-d/2-(16-d)*.5 if d<16 else 8
    if k:c.puff(c.rect(6.4,y-d/2,9.6,y+d/2,1.4),GOLD,1.8,out="550000");return c.a
    c.puff(c.disc(8,y,d/2-.1),GOLD,3.5,out="550000");i=c.disc(8,y,d/2-2.2);e=i&~binary_erosion(i);c.flat(e,"AA5500");s=d/16.
    m=c.disc(8,y+1.2*s,3.*s)|c.disc(8-3*s,y-2.4*s,1.9*s)|c.disc(8+3*s,y-2.4*s,1.9*s)
    c.flat(m,"AA5500");c.flat(np.roll(np.roll(m,1,0),1,1)&~m&i,"FFFFAA");return c.a
def slicecake():
    c=Cv(16,16);m=c.poly((0,8),(9,3),(16,5),(16,16),(0,16));c.puff(m,STRAW,5,out="000000");Y,X=np.mgrid[:16,:16];t=8-(X*.55).clip(0,4)
    c.flat(m&(Y>9)&(Y<=11)&(X>0)&(X<15),"FFFF55");c.flat(m&(Y==12)&(X>0)&(X<15),"FF0055");c.flat(m&(Y>12)&(Y<15)&(X>0)&(X<15),"FFAA55");c.puff(c.poly((0,8),(9,3),(16,5),(16,8.6),(0,10)),VAN,3,out=None);c.puff(c.disc(11,2.8,2.5),RED,2.2,out="550000");c.a[:]=np.where((m&~binary_erosion(m))[...,None]&(Y>8)[...,None],np.array([*H("550000"),255]),c.a);return c.a
def cake_():
    c=Cv(16,16);m=c.rect(0,4,16,16,1.6);c.puff(m,VAN,5,out="000000");Y,X=np.mgrid[:16,:16];c.flat(m&(Y>=8)&(Y<10)&(X>0)&(X<15),"FFAA55");c.flat(m&(Y==10)&(X>0)&(X<15),"FF55AA");c.flat(m&(Y>=12)&(Y<14)&(X>0)&(X<15),"FFAA55");c.flat(m&(Y==14)&(X>0)&(X<15),"FF55AA")
    for i in range(4):c.puff(c.disc(2.2+i*3.9,6.4+(i%2),2.3),STRAW,2,out=None)
    for i in range(4):c.puff(c.disc(2.4+i*3.7,2.5,2.1),RED,2,out="550000")
    return c.a
def biscuit():
    c=Cv(32,9);c.puff(c.rect(0,0,32,9,2.6),("550000","AA5500","FFAA00","FFAA55","FFFFAA"),3,out="550000",grain=.16);c.puff(c.rect(0,3.4,32,5.6,.8),CREAM,2,out=None);c.flat(c.rect(1,5.6,31,6.4),"550000")
    for i in range(3,31,4):c.flat(c.rect(i,1.6,i+1.4,2.8),"AA5500");c.a[0,i+1]=[*H("FFFFFF"),255]
    return c.a
def tart():
    c=Cv(32,14);c.puff(c.poly((1,5),(31,5),(27,14),(5,14)),STRAW,5,out="000000",hard=.9);Y,X=np.mgrid[:14,:32];m=c.poly((1,5),(31,5),(27,14),(5,14))
    for i in range(9):
        x=2.4+i*3.4;c.flat(c.line([(x,6),(16+(x-16)*.8,13)],1.1)&m,"FFFFFF" if i<4 else "FFAAAA")
    c.puff(c.ell(0,0,32,8.4),("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF"),4,out="000000")
    for i,x in enumerate((5,11,17,23,28)):c.puff(c.disc(x,3+(i%2),2.3),[RED,BLUE,RED,LEAFG,RED][i],2,out=None)
    return c.a
def seesaw(k):
    "a spoon over a stone, a lump of sugar on it"
    c=Cv(40,24);q=(lambda x:19-(x-2)*16/36.) if k==0 else (lambda x:5+(x-2)*16/36.);c.puff(c.poly((19.5,14),(26,24),(13,24)),GOLD,3,out="000000")
    m=c.line([(11,q(11)),(39,q(39))],3.6);c.flat(m,"000000");c.flat(c.line([(11,q(11)),(38,q(38))],1.8),"AAAAFF");c.flat(c.line([(11,q(11)-.7),(38,q(38)-.7)],1.),"FFFFFF")
    c.puff(c.ell(0,q(6)-4,15,q(6)+4),("000055","5555AA","AAAAFF","FFFFFF","FFFFFF"),3,out="000000");c.flat(c.ell(3,q(6)-2,12,q(6)+1),"5555AA")
    if k==0:c.puff(c.rect(3,q(6)-7,11,q(6)+.6,1),SUG,3,out="0055AA")
    return c.a
SUG=("55AAFF","AAFFFF","FFFFFF","FFFFFF","FFFFFF")
def sugar():
    c=Cv(16,16);c.puff(c.rect(3,6,13,16,1.4),SUG,3,out="0055AA",grain=.12);return c.a
def dough(k):
    c=Cv(32,32);r=16;o=c.disc(r,r,15.6);i=c.disc(r,r,5.2);c.puff(o&~i,WAF,7.5,out="550000",grain=.05);Y,X=np.mgrid[:32,:32];a=np.arctan2(Y-r,X-r)-k*2*np.pi/9;z=c.disc(r,r,13.2+0)&(np.hypot(X-r,Y-r)<12.4+1.1*np.sin(a*7))&~c.disc(r,r,6.4);c.puff(z,STRAW,5,out=None)
    q=G(9)
    for _ in range(26):
        t=q.uniform(0,2*np.pi)+k*2*np.pi/9;d=q.uniform(7,11.6);y,x=int(r+np.sin(t)*d),int(r+np.cos(t)*d);v=["FFFFFF","FFFF55","55FFFF","FF0000","AA55FF"][int(q.integers(5))]
        if z[y,x]:c.a[y,x]=[*H(v),255];c.a[y,min(31,x+1)]=[*H(v),255]
    return c.a
def prop(f):
    "a flying screw: the blades whirl, the motor hangs under them"
    c=Cv(32,16);c.puff(c.disc(16,10,5.4),("005500","00AA00","55AA00","AAFF55","FFFFFF"),5,out="000000");c.puff(c.disc(16,10.4,2),STEELR,2,out="000000");c.puff(c.rect(14.4,2,17.6,6),STEELR,1.6,out="000000");n=[15.6,11,14][f];Y,X=np.mgrid[:16,:32];m=c.rect(0,0,32,3.4,1.2);c.flat(m,"00AA00");c.flat(m&(Y==0),"AAFF55");c.flat(m&(Y==3),"005500");k=(abs(X-15.5)+f*5)%15;c.flat(m&(k<4)&(Y<3),"FFFFFF");c.flat(m&(k>=4)&(k<6)&(Y<3),"AAFFAA");c.flat(m&~binary_erosion(m,border_value=0)&((X==0)|(X==31)),"005500");return c.a
def chain_(h):
    c=Cv(8,h)
    for y in range(h-9,-12,-10):
        o=c.ell(1,y,7,y+9);i=c.ell(2.9,y+2.2,5.1,y+6.8);c.flat(binary_dilation(o)&~i,"000000");c.flat(o&~i,"AAAAFF");c.flat(o&~i&(np.mgrid[:h,:8][1]>4),"5555AA");c.flat(o&~i&(np.mgrid[:h,:8][0]<y+2),"FFFFFF")
    for y in range(h-9,-12,-10):c.flat(c.rect(2,y-3,6,y+3),"000000");c.flat(c.rect(3,y-3,5,y+2.6),"AAAAAA");c.flat(c.rect(3,y-3,4,y+2),"FFFFFF")
    return c.a
def bob():
    c=Cv(24,24);c.puff(c.disc(12,12,11.8),GOLD,6,out="550000");c.puff(c.disc(12,12,7.6),("AA5500","FFAA00","FFFF55","FFFFAA","FFFFFF"),5,out="AA5500");c.puff(c.star(12,12,5,.4,8),RED,2,out="550000");c.flat(c.ell(5,4,9,7),"FFFFFF");return c.a
def lantern(on):
    c=Cv(16,16);g_=("FF5500","FFAA00","FFFF55","FFFFAA","FFFFFF") if on else ("550055","5500AA","5555FF","AAAAFF","FFFFFF");c.puff(c.rect(3,4,13,14,1),g_,4,out=None);c.puff(c.poly((8,5),(10,9),(8,12.6),(6,9)),RED if on else ORG,2,out=None)
    for x in(2,12.4):c.puff(c.rect(x,3,x+1.8,14),GOLD,1.2,out="550000")
    c.puff(c.poly((1,5),(5,0),(11,0),(15,5)),GOLD,2.4,out="550000");c.puff(c.rect(1,13,15,16,1),GOLD,2,out="550000");return c.a
def slab(n):
    from c5 import ashlar
    k=np.zeros((40,16*n+24),bool);k[12:28,12:12+16*n]=1;o=ashlar(k,G(5+n));a=o[12:28,12:12+16*n].copy();a[...,3]=255;Y,X=np.mgrid[:16,:16*n];a[0]=[*H("AAFFFF"),255];e=(Y==15)|(X==0)|(X==16*n-1);a[e]=[*H("005555"),255]
    for x in range(0,16*n,16):a[1:15,x]=[*H("005555"),255] if x else a[1:15,x]
    for x,y in((0,0),(16*n-1,0),(0,15),(16*n-1,15)):a[y,x]=0
    return a
GEMS=[RED,ORG,YEL,LEAFG,GREEN,BLUE,PURP]
def gem(cols):
    c=Cv(16,16);m=c.poly((5,.5),(11,.5),(15.6,5),(15.6,11),(11,15.6),(5,15.6),(.5,11),(.5,5));c.flat(m,cols[2]);F=[((5,0),(11,0),(10.5,5),(5.5,5),4),((11,0),(16,5),(11,5.5),(10.5,5),2),((16,5),(16,11),(11,10.5),(11,5.5),1),((16,11),(11,16),(10.5,11),(11,10.5),0),((11,16),(5,16),(5.5,11),(10.5,11),1),((5,16),(0,11),(5,10.5),(5.5,11),1),((0,11),(0,5),(5,5.5),(5,10.5),3),((0,5),(5,0),(5.5,5),(5,5.5),4)]
    for *p,k in F:c.flat(c.poly(*p)&m,cols[k])
    c.puff(c.rect(5,5,11,11),cols,3,out=None,tone=.1);c.flat(m&~binary_erosion(m),"000000");c.flat(c.rect(5,5,8,6)|c.rect(5,5,6,8),"FFFFFF");return c.a
def bigball(k):
    c=Cv(32,32);m=c.disc(16,16,15.7);c.puff(m,("550000","AA5500","FFAA00","FFAA55","FFFFAA"),13,out="000000",grain=.10);Y,X=np.mgrid[:32,:32];a=k*np.pi/3;u=(X-15.5)*np.cos(a)+(Y-15.5)*np.sin(a);v=-(X-15.5)*np.sin(a)+(Y-15.5)*np.cos(a);z=np.sqrt(np.clip(1-(u/15.7)**2-(v/15.7)**2,0,1))
    for q,w in((0,2.6),(8.6,1.8),(-8.6,1.8)):
        b=m&(abs(u-q*(.45+.55*z))<w);c.puff(m,("550000","550000","AA0000","AA5500","FF5500"),13,out=None,part=b)
        for s in(-9,-3,3,9):y=np.argwhere(b&(abs(v-s)<1)&(abs(u-q*(.45+.55*z))<1));[c.a.__setitem__((yy,xx),[*H("FFFF55"),255]) for yy,xx in y]
    c.flat(m&~binary_erosion(m),"000000");return c.a
def spintop(f):
    c=Cv(24,30);Y,X=np.mgrid[:30,:24];c.puff(c.rect(10.6,0,13.4,8,1),STEELR,2,out="000000");c.puff(c.disc(12,2.4,2.5),RED,2,out="000000");m=c.poly((8,6),(16,6),(23.6,13),(23.6,16),(13,29.5),(11,29.5),(.4,16),(.4,13));c.puff(m,("005500","00AA00","55AA55","AAFFAA","FFFFFF"),9,out="000000");u=np.arcsin(np.clip((X-11.5)/np.maximum(1,12-abs(Y-14.5)*.72),-1,1))+f*np.pi/6
    b=m&(Y>9)&(Y<20);k=(np.floor(u/(np.pi/6)).astype(int)%2==0);c.puff(m,YEL,9,out=None,part=b&k&(Y<13));c.puff(m,RED,9,out=None,part=b&k&(Y>=15));c.flat(m&(Y==14),"FFFFFF");c.flat(m&~binary_erosion(m),"000000");return c.a
O={}
E_=[];SM=[];KEEP=[]
def on(lists,fr,how="b",W=(0,),kind=0xffff,ticks=6,dx=0,dy=0):
    fr=fr if isinstance(fr,list) else [fr]
    if not any(k is fr for k,_ in KEEP):KEEP.append((fr,len(SM)));SM.extend(fr)
    n=next(i for k,i in KEEP if k is fr);w=max(f.shape[1] for f in fr);h=max(f.shape[0] for f in fr)
    for li in([lists] if isinstance(lists,int) else lists):
        p=smap(li)[1];ys=[q[0] for q in p];xs=[q[1] for q in p];bw,bh=max(xs)-min(xs)+8,max(ys)-min(ys)+16;x=(bw-w)//2;y=dict(b=bh-h,t=0,m=(bh-h)//2)[how]
        for z in W:E_.append(struct.pack("<BHHHBBbbHB",z,kind,li,n,len(fr),ticks,x+dx,y+dy,0xffff,1))
w_=lambda *a:tuple(x+1 for x in a)
on(0x55a9,apple(),W=w_(0,6));on(0x55b5,stuff.boulder(0),W=w_(0,6));on(0x55a9,stuff.ball(0),W=w_(1,7));on(0x55b5,key(),W=w_(1,5,7,9));on(0x55a9,stuff.cupcake(0),W=w_(2,8));on(0x55b5,chocpiece(),W=w_(2,8));on(0x55a9,stuff.draught(0),W=w_(3));on(0x55c1,book_(),W=w_(3));on(0x55a9,stuff.screw(0),W=w_(4));on(0x55a9,stuff.castlestone(0),W=w_(5,9))
on(0x57fa,barrel());on(0x5e8e,puffy());on(0x5e96,puffy(True));C0=chest();on((0x55cd,0x9aac),C0);on(0x9ac2,chest(3)[-16:] if False else chest(2),"b");on(0x9ab4,chest(5))
on((0x5eee,0x5f06),star_(RED));on((0x5ef6,0x5f0e),star_(WHT));on(0x5aab,leafp(24),"t");on(0x5ac1,leafp(16),"t");on(0x5b2b,vblock(BLUE,2));on(0x5b39,vblock(RED,1))
for l,h,k in((0x9676,64,0),(0x9690,48,0),(0x96a4,32,0),(0x96ca,64,1),(0x971e,64,1)):on(l,door(h,k))
on(0x8d3b,bubble(8));on(0x8d40,bubble(16));on(0x8d48,pop());on(0x9809,ring(),"t");on(0x5ec6,coin(12));on(0x5ece,coin(12,1));on(0x5eb6,coin(16));on(0x5ebe,coin(16,1));on(0x5ede,slicecake());on(0x5ed6,cake_())
on(0x61b0,biscuit(),"t");on((0x61c2,0x61d4),tart(),"t");on(0x9858,seesaw(0));on(0x9869,seesaw(1));on(0x987a,sugar())
for k,l in enumerate((0xa206,0xa220,0xa23a)):on(l,dough(k))
on(0x61e6,[prop(f) for f in range(3)],"t",ticks=2)
for l,h in((0x9a43,32),(0x9a4b,48),(0x9a56,64),(0x9a64,80),(0x9a75,96)):on(l,chain_(h))
on(0x98c2,bob(),"t");on(0x580a,lantern(1));on(0x5812,lantern(1));on(0x61f8,slab(2));on(0x5b66,slab(1))
for i,l in enumerate((0xa075,0xa07d,0xa085,0xa08d,0xa095,0xa09d,0xa0a5)):on(l,gem(GEMS[i]))
for i,l in enumerate((0x8542,0x854e,0x855a,0x8566,0x8572)):on(l,gem([GEMS[0],GEMS[1],GEMS[2],GEMS[3],GEMS[6]][i]))
for k,l in enumerate((0x5ad5,0x5aef,0x5b09)):on(l,bigball(k))
on(0x9824,[spintop(f) for f in range(2)],ticks=2)
# for the row of figures at the top: Mickey's head as the game draws it
import pickle
def rgba(o):return np.stack([(o&3)*85,(o>>2&3)*85,(o>>4&3)*85,(o<64)*255],-1).astype("u1")
E_.insert(0,struct.pack("<BHHHBBbbHB",0,0xfffe,1,len(SM),1,1,0,0,0xffff,1));SM.append(rgba(pickle.load(open(HERE+"/head.pkl","rb"))))
def signs():
    "no things but signs: walled up doors, gate, its opening, rainbow; the words of the title"
    import halls,cuts
    T,_=cuts.title();(a,(ax,ay)),(b,(bx,by_))=T[3],T[4];x0,y0=min(ax,bx),min(ay,by_);q=np.zeros((max(ay+a.shape[0],by_+b.shape[0])-y0+2,max(ax+a.shape[1],bx+b.shape[1])-x0+2,4),"u1");put(q,a,ax-x0+1,ay-y0+1);put(q,b,bx-x0+1,by_-y0+1)
    def rim(s,col):
        s=np.pad(s,((1,1),(1,1),(0,0)));k=s[...,3]>0;e=binary_dilation(k,np.ones((3,3)))&~k;s[e]=[*H(col),255];return s
    W_=[halls.walled(k) for k in range(5)]+[halls.gatepic(),halls.holepic(),halls.bow()];V=[rim(T[1][0],"000000"),rim(T[2][0],"000055"),rim(q,"000055"),rim(T[5][0],"000055")]
    for kind,P in((0xfff1,W_),(0xfff2,V)):
        for i,p in enumerate(P):E_.append(struct.pack("<BHHHBBbbHB",0,kind,i+1,len(SM),1,1,0,0,0xffff,1));SM.append(p)
def table():
    x=y=2;h=0;C=np.full((1400,460,3),(85,85,170),"u1");C[700:]=(40,40,60)
    for s in SM:
        if x+s.shape[1]>450:x=2;y+=h+3;h=0
        for o in(0,700):
            v=C[y+o:y+o+s.shape[0],x:x+s.shape[1]];k=s[...,3]>0;v[k]=s[k][:,:3]
        x+=s.shape[1]+3;h=max(h,s.shape[0])
    from PIL import Image;Image.fromarray(C).resize((1380,4200),0).save(HERE+"/v/obj.png")
def write():
    o=struct.pack("<HH",len(E_),len(SM))+b"".join(E_)+b"".join(struct.pack("<BB",q.shape[1],q.shape[0])+ix(q).tobytes() for q in SM);b=zlib.compress(o,9);open(HERE+"/rust/game/data/objects.dat","wb").write(b);print("objects",len(E_),"pictures",len(SM),len(b))
if __name__=="__main__":signs();table();write()
