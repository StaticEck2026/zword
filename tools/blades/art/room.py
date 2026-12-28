"""The dressing room of the menus: the coach's board on the left, the gangway to the rink in the middle, eight lockers on the right.
Chapter 18: size, colours, dots (0: here one sees through to the rink), then the shirt, 19: helmet, skates, cup."""
import numpy as np,os
from math import *
from scipy import ndimage as nd
RW,RH=900,280
def hx(s):return tuple(int(s[i:i+2],16) for i in(0,2,4))
C={};PALR=[(0,0,0)]
def col(s):
    if s not in C:C[s]=len(PALR);PALR.append(hx(s))
    return C[s]
y,x=np.mgrid[0:RH,0:RW];BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.;TH=BAY[y%4,x%4]
WALL=["1c2438","26304a","30405e","3c4e70","4a5e82"];TILE=["2c4450","3a5a66","4c727c","648e94"];WOOD=["38200f","4e2e14","6b411c","8a5826","a87034","c48c48"];FLOOR=["1c222c","262e3a","323c4a","404c5a"];STEEL=["3c4460","606c8c","8c98b4","b8c4d8","e4ecf6"]
BOARDX,LOCKX,DOOR=230,660,(404,470);TOP,BENCH,GROUND=20,186,206
def room():
    o=np.zeros((RH,RW),int);r=np.random.default_rng(4);oy=20      # 240 dots of the old height begin at row 20
    def put(m,s):o[m]=col(s)
    def ramp(m,v,L):
        q=np.clip(v*(len(L)-1)+TH-.5,0,len(L)-1.001);q=np.round(q).astype(int)
        for i,c in enumerate(L):o[m&(q==i)]=col(c)
    lamp=lambda cx,w,h:np.clip(1-np.hypot((x-cx)/w,(y-60)/h),0,1)
    L=lamp(BOARDX,230,170)+lamp(LOCKX,300,190)
    # wall: painted above, tiles below, a band between
    w=y<GROUND+oy;ramp(w,.1+.8*L,WALL)
    low=w&(y>=140);ramp(low,.1+.85*L,TILE);g=low&(((y-140)%12==11)|((x+((y-140)//12%2)*12)%24==23));put(g,"22343e");k=low&((y-140)%12==0)&~g;ramp(k,.35+.8*L,TILE)
    for j,c in((136,"c72e00"),(137,"e85030"),(138,"8a2008"),(139,"141a28")):put(w&(y==j),c)
    # cracks and stains of the wall
    for a in range(16):
        cx,cy=int(r.integers(10,RW-10)),int(r.integers(34,120))
        for t in range(int(r.integers(4,12))):
            if 0<cx<RW:o[cy,cx]=col("1c2438")
            cx+=int(r.integers(-1,2));cy+=1
    # floor of rubber with bits in it, light from the lamps, wet at the door
    f=y>=GROUND+oy;ramp(f,.12+.5*np.clip(1-np.abs(x-BOARDX)/200,0,1)+.6*np.clip(1-np.abs(x-LOCKX)/230,0,1)-.004*(y-GROUND-oy),FLOOR);put(f&(y==GROUND+oy),"0c1018")
    for a in range(420):
        X,Y=int(r.integers(0,RW)),int(r.integers(GROUND+oy+2,RH));o[Y,X]=col(["566478","141a22","5c4a30"][a%3])
    for j in range(1,5):
        Y=GROUND+oy+[0,7,17,31,49][j];
        if Y<RH:put(f&(y==Y)&(x%2==0),"161c26")
    # pipes under the ceiling
    c=y<30;put(c,"10141f");put(y==30,"060810")
    for yy,h in((22,5),(34,3)):
        for q in range(h):put((y==yy+q),STEEL[[3,2,2,1,0][q]] if h==5 else STEEL[[2,1,0][q]])
        for X in range(37,RW,118):put((y>=yy-1)&(y<=yy+h)&(np.abs(x-X-yy)<3),STEEL[1]);put((y==yy-1)&(np.abs(x-X-yy)<3),STEEL[3])
    door(o,put,ramp);board(o,put,ramp,r);lockers(o,put,ramp,r,L)
    return o
def box(a,b,w,h):return (x>=a)&(x<a+w)&(y>=b)&(y<b+h)
def frame(put,a,b,w,h,t,L):
    m=box(a,b,w,h)&~box(a+t,b+t,w-2*t,h-2*t);put(m,L[1]);put(box(a,b,w,1)|box(a,b,1,h),L[2]);put(box(a,b+h-1,w,1)|box(a+w-1,b,1,h),L[0]);put(box(a+t-1,b+t-1,w-2*t+2,1)|box(a+t-1,b+t-1,1,h-2*t+2),L[0]);put(box(a+t-1,b+h-t,w-2*t+2,1)|box(a+w-t,b+t-1,1,h-2*t+2),L[2])
def door(o,put,ramp):
    a,b=DOOR;t,u=56,GROUND+20;put(box(a-7,t-7,b-a+14,u-t+7),"0c1018");frame(put,a-6,t-6,b-a+12,u-t+12,6,(STEEL[0],STEEL[1],STEEL[3]));put(box(a-7,u,b-a+14,8),FLOOR[1]);o[box(a,t,b-a,u-t)]=0
    # a sill and the mat that leads out
    m=(y>=u)&(np.abs(x-(a+b)/2)<(b-a)/2+(y-u)*.5);ramp(m,.9-.02*(y-u),["28405c","3c608a","6c94b8","a8cce4"]);put(m&(y==u),"d8ecf8");put(m&((y-u)%6==5),"28405c")
    # sign of light above
    put(box(a+8,34,b-a-16,13),"0c1018");put(box(a+9,35,b-a-18,11),"1c4c30");put(box(a+9,35,b-a-18,1),"2c7448")
def board(o,put,ramp,r):
    a,t,w,h=BOARDX-128,44,256,146;put(box(a+3,t+4,w,h)&((x+y)%2==0),"10141f");frame(put,a,t,w,h,4,(STEEL[1],STEEL[3],STEEL[4]))
    i=box(a+4,t+4,w-8,h-8);ramp(i,.62+.5*np.clip(1-np.hypot((x-BOARDX+30)/170,(y-t-30)/110),0,1),["c4d2e0","d6e2ec","e8f0f6","f6fafc"])
    # the rink printed on it, pale
    X=(x-BOARDX)/117.;Y=(y-t-h/2)/64.;n=lambda q:np.clip(np.abs(q),0,None)
    dx,dy=np.maximum(np.abs(x-BOARDX)-(112-26),0),np.maximum(np.abs(y-t-h/2)-(62-26),0);d=np.hypot(dx,dy);e=i&(np.abs(d-26)<.6);put(e,"b0bed0");ins=i&(d<25.5)
    for q,c in((-42,"b4ccf0"),(42,"b4ccf0"),(0,"f0bcc0"),(-94,"f0bcc0"),(94,"f0bcc0")):put(ins&(np.abs(x-BOARDX-q)<(1 if q else 1)),c)
    for cx,cy,R in((0,0,20),(-66,-32,15),(-66,32,15),(66,-32,15),(66,32,15)):
        q=np.hypot(x-BOARDX-cx,y-t-h//2-cy);put(ins&(np.abs(q-R)<.55),"f0bcc0" if cx else "b4ccf0");put(ins&(q<1.6),"f0bcc0")
    # wiped away marks
    for k in range(9):
        cx,cy=BOARDX+r.integers(-100,100),t+r.integers(20,h-16)
        for q in range(26):
            X_,Y_=int(cx+q),int(cy+sin(q*.5+k)*3)
            if i[Y_,X_] and (X_+Y_)%2==0:o[Y_,X_]=col("c4d2e0")
    # tray with pens and a sponge
    q=t+h;put(box(a+20,q,w-40,4),STEEL[2]);put(box(a+20,q,w-40,1),STEEL[4]);put(box(a+20,q+3,w-40,1),STEEL[0])
    for X_,c,l in((a+40,"d02c38","f07078"),(a+58,"2450c8","6c90f0"),(a+78,"1c8c50","50c080")):put(box(X_,q-2,13,2),c);put(box(X_,q-2,13,1),l);put(box(X_+10,q-2,3,2),"f0f4f8")
    put(box(a+w-66,q-5,20,5),"6b411c");put(box(a+w-66,q-5,20,2),"a87034");put(box(a+w-66,q-1,20,1),"383c44")
    # bench under the board, a bag and a bucket of pucks
    z=GROUND+20;B(put,BOARDX-120,z-14,240)
    bag(put,ramp,BOARDX-178,z)
def B(put,a,yy,w):
    put(box(a,yy,w,5),WOOD[3]);put(box(a,yy,w,1),WOOD[5]);put(box(a,yy+4,w,1),WOOD[0]);put(box(a,yy+2,w,1)&(x%23<17),WOOD[2])
    for q in range(a+8,a+w-6,(w-20)//3):put(box(q,yy+5,4,11),STEEL[1]);put(box(q,yy+5,1,11),STEEL[3]);put(box(q+4,yy+6,1,10),"0c1018")
    put(box(a,yy+16,w,2)&((x+y)%2==0),"0c1018")
def bag(put,ramp,cx,z):
    m=((x-cx)/38.)**2+((y-z-2)/20.)**2<1;m&=y<z+5;ed=m&~nd.binary_erosion(m);ramp(m,.2+.03*(z+4-y)+.006*(cx+20-x),["1c2c70","2c44a8","4868d8","7c98f0"]);put(ed,"0c1018");put(m&(np.abs(y-z+8)<1)&~ed,"f0f4f8");put(m&(np.abs(x-cx+14)<2)&~ed,"141c44");put(m&(np.abs(x-cx-14)<2)&~ed,"141c44")
    q=np.hypot((x-cx)/16.,(y-z+18)/9.);put((np.abs(q-1)<.16)&(y<z-16),"141c44")
    # two sticks lean on the wall
    for a_,s in((cx-22,.18),(cx-34,.12)):
        for j in range(60,z+2):
            X_=int(a_-(j-z)*s*-1)
            for q,c in((0,"4e2e14"),(1,"c48c48"),(2,"8a5826"),(3,"4e2e14")):put((y==j)&(x==X_+q),c if j>76 else ("f0f4f8" if q in(1,2) else "8c98b4"))
        X_=int(a_+2*s);put(box(X_-14,z,17,4),"4e2e14");put(box(X_-13,z+1,15,2),"2c323c")
SW=39
def lockers(o,put,ramp,r,L):
    a0=LOCKX-4*SW;t,z=70,GROUND+20
    put(box(a0-6,t-8,8*SW+12,z-t+8),WOOD[0]);
    m=box(a0-5,t-7,8*SW+10,7);put(m,WOOD[3]);put(box(a0-5,t-7,8*SW+10,1),WOOD[5]);put(box(a0-5,t-1,8*SW+10,1),WOOD[0])
    for i in range(8):
        a=a0+i*SW;n=box(a+3,t,SW-6,z-t-12);v=.72-np.abs(x-a-SW/2)/60-.0042*(y-t)-.03*np.abs(i-3.5);ramp(n,v,WOOD[:4]);g=n&(((x-a-3)%8)==7);put(g,WOOD[0])
        # grain, short strokes
        for k in range(16):
            X_,Y_=int(a+4+r.integers(0,SW-9)),int(t+r.integers(4,z-t-24));put(box(X_,Y_,1,int(r.integers(3,8)))&~g,WOOD[1 if k%2 else 2])
        # sides
        put(box(a,t,3,z-t),WOOD[3]);put(box(a,t,1,z-t),WOOD[4]);put(box(a+2,t,1,z-t),WOOD[1]);put(box(a+SW-3,t,3,z-t),WOOD[2]);put(box(a+SW-1,t,1,z-t),WOOD[1])
        put(box(a+3,t,SW-6,2),"100a08");put(box(a+3,t,3,z-t-12)&((x+y)%2==0),"100a08")
        # shelf with its shadow, hook, plate for the name
        put(box(a+3,t+27,SW-6,3),WOOD[4]);put(box(a+3,t+27,SW-6,1),WOOD[5]);put(box(a+3,t+29,SW-6,1),WOOD[1]);put(box(a+3,t+30,SW-6,3)&((x+y)%2==0),"100a08");put(box(a+SW//2-1,t+30,3,4),STEEL[3]);put(box(a+SW//2+1,t+31,1,3),STEEL[1])
        # seat: a lid
        put(box(a+1,z-14,SW-2,5),WOOD[4]);put(box(a+1,z-14,SW-2,1),WOOD[5]);put(box(a+1,z-10,SW-2,1),WOOD[1]);put(box(a+3,z-9,SW-6,9),"140c08");put(box(a+3,z-9,SW-6,1),"060404")
    put(box(a0-6,z,8*SW+12,3)&((x+y)%2==0),"0c1018")
# --------------------------------------------------------------- things in the colours of a team, materials as the players have them
def shirt():
    from men import M
    h,w=48,37;o=np.zeros((h,w),int);Y,X=np.mgrid[0:h,0:w];c=(w-1)/2;u=X-c;A=np.abs(u)
    body=(Y>=4)&(Y<45)&(A<=9.5+.05*(Y-4));sh=(Y>=2)&(Y<9)&(A<=4+(Y-1)*2.2)&(A<=17)
    sl=(A>=7)&(Y>=6)&(Y<34)&(A<=11.5+np.minimum(6.5,(Y-4)*1.0))&(A>=9.6+.10*(Y-10)*1.)
    m=(body|sh|sl)&~((A<=3.4)&(Y<5-A*.5));m=nd.binary_opening(m,np.ones((2,2)))
    o[m]=M["b"];o[m&(Y<13-A*.12)&~((A<3)&(Y>9))]=M["a"]
    st=lambda a,b,q,mm:o.__setitem__(m&mm&(Y>=a)&(Y<b),M[q])
    arm=sl&(A>9.8+.08*(Y-8));bo=m&~arm
    for a,q in((34,"w"),(35,"a"),(36,"a"),(37,"a"),(38,"w")):st(a,a+1,q,bo)
    for a,q in((22,"w"),(23,"a"),(24,"a"),(25,"w")):st(a,a+1,q,arm)
    # crest: a round badge with a blade
    q=np.hypot(u,(Y-22)*1.0);o[bo&(q<5.6)]=M["w"];o[bo&(q<4.6)]=M["a"];
    for a,b in((-2,20),(-1,21),(0,22),(1,23),(2,24),(-2,24),(-1,24),(0,24),(1,24)):o[b,int(c)+a]=M["w"]
    # folds and shade on the right and below, light on the left shoulder
    D={M["a"]:(M["ad"],M["al"]),M["b"]:(M["bd"],M["bl"]),M["w"]:(M["wd"],M["w"])};f=np.zeros((h,w),bool)
    for a,b,l,s in((-4,28,6,-.3),(5,26,8,.25),(-7,38,6,.2),(2,40,5,-.2),(7,14,7,.3),(-6,15,5,-.4)):
        for t in range(l):f[b+t if b+t<h else h-1,int(c+a+s*t)]=1
    ed=m&(~np.roll(m,-1,1)|~np.roll(m,-2,1));lt=m&(~np.roll(m,1,1)|~np.roll(m,1,0))&~ed
    for k,(d,l) in D.items():o[(o==k)&(ed|f)]=d;o[(o==k)&lt]=l
    o[(np.abs(A-9.9-.05*(Y-4))<.55)&m&(Y>12)&(Y<34)&sl]=M["line"]
    # laces, hanger
    for j in(6,8,10):o[j,int(c)-1:int(c)+2]=[M["w"],M["wd"],M["w"]]
    o=np.pad(o,1);e=nd.binary_dilation(o>0,nd.generate_binary_structure(2,1))&(o==0);o[e]=M["line"];return o
def shorts():
    from men import M
    h,w=27,25;o=np.zeros((h,w),int);Y,X=np.mgrid[0:h,0:w];u=X-12;A=np.abs(u);m=(A<=8+Y*.15)&~((A<.8+(Y-15)*.12)&(Y>14));o[m]=M["a"];o[m&(Y<3)]=M["b"];o[m&(Y==3)]=M["ad"]
    o[m&(np.abs(A-7.4-.13*Y)<1.1)&(Y>4)]=M["w"];o[m&(((X+Y//3)%9)==4)&(Y>5)&(Y<22)&(Y%7<5)]=M["ad"];o[m&~np.roll(m,1,1)]=M["al"];o[m&~np.roll(m,-1,1)]=M["ad"];o[m&~np.roll(m,-1,0)]=M["ad"]
    o=np.pad(o,1);e=nd.binary_dilation(o>0,nd.generate_binary_structure(2,1))&(o==0);o[e]=M["line"];return o
def cup():
    """the prize: gold, in the board's ink style but solid"""
    P_=["....kkkkkkkkkkk....","..kkGgggggggddkkk..",".kGkGgLgggggddkgdk.","kGkkGgLgggggddkkgdk","kgk.kGgLggggddk.kdk","kgk.kGgLgggddk..kdk",".kgkkGggggggddkkdk.","..kgkkGggggddkkdk..","...kk.kGgggdk.kk...","......kGgggdk......",".......kGgdk.......","........kgk........","........kgk........",".......kGgdk.......","......kGgggdk......","....kkkkkkkkkkk....","....kSssssssssk....","....kSsswwwsssk....","....kkkkkkkkkkk...."]
    from men import M
    T={".":0,"k":M["line"],"G":M["goldl"],"g":M["gold"],"L":M["goldl"],"d":M["goldd"],"S":M["wood"],"s":M["woodd"],"w":M["w"]};w=max(map(len,P_));return np.array([[T[c] for c in q.ljust(w,".")] for q in P_])
def lid():
    from men import M
    P_=["....kkkkkkk....","..kkallaaaakk..",".kalllaaaaaadk.",".kallaaaaaaadk.","kalaaakkkaaaddk","kaaaaakwkaaaddk","kaaaaakkkaaaddk","kawwwwwwwwwwWdk","kaakkkkkkkkkddk","kddk.......kddk",".kdk.......kdk.","..k.........k.."]
    T={".":0,"k":M["line"],"a":M["a"],"l":M["al"],"d":M["ad"],"w":M["w"],"W":M["wd"]};return np.array([[T[c] for c in q] for q in P_])
def skates():
    from men import M
    P_=["..kkk.......kkk..",".kookk.....kookk.",".koook.....koook.",".kwooOk....kwooOk",".koowooOk..koowoo",".kooooooOk.kooooo",".kkkkkkkkk.kkkkkk","..kt.kt....kt.kt.",".kttttttt.ktttttt"]
    T={".":0,"k":M["line"],"o":M["boot"],"O":M["bootl"],"w":M["w"],"t":M["steel"]};w=max(map(len,P_));return np.array([[T[c] for c in q.ljust(w,".")] for q in P_])
def add(CH,u16,fig):
    o=room();CH[18]=u16(RW,RH)+bytes([len(PALR)])+np.array(PALR,"u1").tobytes()+o.astype("u1").tobytes();CH[19]=b"".join(fig(q,-(q.shape[1]//2),0) for q in(shirt(),lid(),skates(),cup(),shorts()))
if __name__=="__main__":
    from PIL import Image
    from men import palette
    o=room();I=np.array(PALR,"u1")[o]
    T=[(0x16,0x12),(0,0x16),(0x12,0x28),(0x16,0x27),(0x21,0x1c),(0x28,0x1a),(9,0x17),(0x14,0x37)]
    def on(q,X,Y,p):ys,xs=np.nonzero(q);I[ys+Y,xs+X-q.shape[1]//2]=p[q[ys,xs]]
    for i,t in enumerate(T):p=palette(*t);X=LOCKX-4*SW+i*SW+SW//2;on(lid(),X,85,p);on(shorts(),X,103+44,p);on(shirt(),X,103,p);on(skates(),X,216,p)
    on(cup(),BOARDX+80,100,palette(*T[0]))
    Image.fromarray(I[:,:]).resize((1800,560),0).save("../v/room.png");Image.fromarray(I[20:260,470:860]).resize((1560,960),0).save("../v/room2.png");print(len(PALR))
