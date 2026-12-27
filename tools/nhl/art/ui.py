# everything one can touch, in the dots of the game: pucks, a rink-side cross, scoreboard switches and the board with the settings
import numpy as np,struct,sys
from PIL import Image
sys.path.insert(0,"art")
from font import *
C=lambda *v:np.array(v+(255,),np.uint8)
K,D1,D2,D3,M1,M2,L1,L2,WH=C(10,12,22),C(24,28,46),C(38,44,68),C(58,66,96),C(92,102,136),C(130,142,176),C(176,188,214),C(214,224,240),C(250,252,255)
RED,RED2,RED3=C(206,38,54),C(140,20,36),C(244,96,100);BLU,BLU2,BLU3=C(40,84,184),C(24,48,116),C(104,160,240);YEL,YEL2,YEL3=C(238,184,44),C(170,112,22),C(255,226,120);GRN,GRN2=C(70,210,110),C(18,80,48);ICE,ICE2=C(206,240,250),C(150,204,230)
def new(w,h):return np.zeros((h,w,4),np.uint8)
def disc(o,cx,cy,r,c,ry=None):
    y,x=np.mgrid[:o.shape[0],:o.shape[1]];ry=ry or r;o[((x-cx)/r)**2+((y-cy)/ry)**2<=1]=c
def text(o,s,x,y,c,big=True,sh=None,k=1):
    m=np.kron(words(s,big),np.ones((k,k),bool));h,w=m.shape
    if sh is not None:q=o[y+k:y+k+h,x+k:x+k+w];q[m[:q.shape[0],:q.shape[1]]]=sh
    o[y:y+h,x:x+w][m]=c
    return w
def mid(o,s,cx,y,c,big=True,sh=None,k=1):w=words(s,big).shape[1]*k;text(o,s,int(round(cx-w/2)),y,c,big,sh,k)
def slab(o,x,y,w,h,f=(D3,D2,D1),r=2):
    a,b,c=f;q=o[y:y+h,x:x+w];q[:]=b;q[1]=q[1:2];q[:2]=a;q[-2:]=c;q[:,0]=a;q[:,-1]=c;q[0]=q[-1]=K;q[:,0]=q[:,-1]=K
    for i in range(r):
        for (yy,xx) in ((0,i),(i,0)):
            for sy in (yy,h-1-yy):
                for sx in (xx,w-1-xx):q[sy,sx]=0
def puck(letter,cols,down):
    a,b,c=cols;o=new(36,36);d=2 if down else 0
    disc(o,17.5,19.5,17,K);disc(o,17.5,18.5,16.2,D1);y,x=np.mgrid[:36,:36]
    # ribbed edge of the rubber
    e=((x-17.5)/16.2)**2+((y-18.5)/16.2)**2<=1;top=((x-17.5)/16.2)**2+((y-14-d)/14.2)**2<=1;o[e&~top&(x%3==0)]=D3
    disc(o,17.5,14.5+d,16.2,D3,14);disc(o,17.5,15+d,15.4,D2,13.4);disc(o,17.5,15+d,12.6,b,10.8);disc(o,17.5,14.4+d,12,a if not down else c,10);disc(o,17.5,15.4+d,11.4,a if not down else c,9.4)
    g=(((x-17.5)/14.2)**2+((y-14.6-d)/12.2)**2<=1)&(((x-17.5)/13.4)**2+((y-15.2-d)/11.6)**2>1)&(y<13+d);o[g]=M1
    mid(o,letter,17.5,int(8+d),WH if letter!='A' else K,True,b if letter!='A' else a,2);return o
def cross():
    o=new(64,64);y,x=np.mgrid[:64,:64];r=np.hypot(x-31.5,y-31.5)
    o[r<=31.5]=K;o[r<=30.5]=L1;o[r<=29]=WH;o[r<=27.6]=BLU;o[r<=26]=ICE2;o[r<=25]=ICE
    o[(r<=25)&((x*3+y*5)%23<1)&(x>18)]=WH;o[(r<=25)&(r>23.5)&(y<32)]=ICE2
    for vx,vy in((0,-1),(0,1),(-1,0),(1,0)):
        a=(x-31.5)*vx+(y-31.5)*vy;b=np.abs((x-31.5)*vy)+np.abs((y-31.5)*vx);t=(a>12)&(a<=23)&(b<=(23.5-a)*.95)
        o[(a>12)&(a<=23.6)&(b<=(24.6-a)*1.0)]=RED2;o[t]=RED;o[t&(a+.9*b<16)]=RED3
    o[(r<=9.5)]=BLU2;o[(r<=8.5)]=ICE;return o
def ball():
    o=new(18,18);disc(o,8.5,9.5,8.2,K,7.6);disc(o,8.5,8.2,7.8,D3,6.6);disc(o,8.5,8.8,7,D2,5.8);disc(o,8.5,8.4,4,M1,3);disc(o,8.5,8.8,3.4,D3,2.5);return o
def tv(on):
    o=new(36,17);slab(o,0,0,36,17);x=text(o,"TV",4,5,WH if on else M2);slab(o,20,4,13,9,(GRN2,GRN,GRN2) if on else (RED2,D1,D2),1);o[5:12,(27 if on else 21):(32 if on else 26)]=WH if on else M2;return o
def start(on):
    o=new(21,21);disc(o,10,10.5,10.2,K);disc(o,10,10,9.4,YEL2);disc(o,10,9.6,8.8,YEL if not on else YEL2,8.6);o[6:14,7:9]=K;o[6:14,12:14]=K;return o
def gear():
    o=new(19,17);slab(o,0,0,19,17)
    for i,k in enumerate((11,5,9)):o[4+i*4,3:16]=M1;o[3+i*4:6+i*4,k:k+2]=YEL if i!=1 else BLU3
    return o
W_,H_=176,166
ROWS=[("TOUCH CONTROLS",37,[("ICE",12,48),("BASIC",64,48),("OFF",116,48)]),("OLD TV LOOK",71,[("ON",12,48),("OFF",64,48)]),("RINK",105,[("NEW",12,48),("CLASSIC",64,48)]),("CONTROLLER B AND C",139,[("FLIPPED",12,48),("NORMAL",64,48)])]
def key(s,w,on):
    o=new(w,17);slab(o,0,0,w,17,(BLU3,BLU,BLU2) if on else (D3,D2,D1));mid(o,s,w/2+.0,5,WH if on else M2,True,BLU2 if on else D1);return o
def panel():
    o=new(W_,H_);slab(o,0,0,W_,H_,(M2,D1,D2),3);o[2:H_-2,2:W_-2]=D1
    # the frame is a length of the boards: white, with the red and the blue line and the yellow foot
    o[3:21,3:W_-3]=L2;o[3]=np.where(o[3,:,3:]>0,WH,o[3]);o[15,3:W_-3]=BLU;o[16,3:W_-3]=BLU;o[18:20,3:W_-3]=YEL;o[20,3:W_-3]=YEL2
    mid(o,"SETTINGS",W_/2,6,BLU2);
    for x in(8,W_-26):disc(o,x+8.5,9.5,7,K,4.2);disc(o,x+8.5,8.4,6.6,D3,3.6);disc(o,x+8.5,8.8,5.6,D2,2.8)
    y,x=np.mgrid[:H_,:W_];k=(y>21)&(y<H_-3)&(x>2)&(x<W_-3)&((x+y)%2==0)&(y%2==0);o[k]=C(18,21,36)
    for t,yy,_ in ROWS:text(o,t,12,yy-10,YEL)
    return o
S=[tv(0),tv(1),start(0),gear(),cross(),ball()]
for l,c in(("A",(YEL,YEL2,YEL2)),("B",(RED,RED2,RED2)),("C",(BLU,BLU2,BLU2))):S+=[puck(l,c,0),puck(l,c,1)]
S+=[panel()];CH=[]
for t,yy,ks in ROWS:
    for s,x,w in ks:S+=[key(s,w,0),key(s,w,1)];CH.append((x,yy,w))
d=new(48,17);slab(d,0,0,48,17,(YEL3,YEL,YEL2));mid(d,"DONE",24,5,K);S+=[d,d];CH.append((116,139,48))
b=struct.pack(">i",len(S))
for s in S:b+=struct.pack(">ii",s.shape[1],s.shape[0])+np.dstack([s[...,3],s[...,:3]]).tobytes()
open("rs/android/assets/ui.dat","wb").write(b);print(len(S),CH)
w=Image.new("RGBA",(420,200),(120,150,170,255));x=y=0
for s in S[:12]:
    if x+s.shape[1]>200:x=0;y+=66
    w.alpha_composite(Image.fromarray(s),(x,y));x+=s.shape[1]+3
q=S[12].copy();sel=[0,4,5,8]
for i,(x,yy,ww) in enumerate(CH):s=S[13+2*i+(i in sel)];m=s[...,3]>0;q[yy:yy+17,x:x+ww][m]=s[m]
w.alpha_composite(Image.fromarray(q),(220,10));w.resize((1680,800),0).convert("RGB").save("out/a.png")
