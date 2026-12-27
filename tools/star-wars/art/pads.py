"""things to touch and the board with the settings: metal, screws, lit letters.  Chapter 97"""
import os
import numpy as np,struct,zlib,sys
from PIL import Image
from metal import *
from pack import rgba,OUT
F={'A':".xxx. x...x x...x xxxxx x...x x...x x...x",'B':"xxxx. x...x x...x xxxx. x...x x...x xxxx.",'C':".xxxx x.... x.... x.... x.... x.... .xxxx",'D':"xxxx. x...x x...x x...x x...x x...x xxxx.",'E':"xxxxx x.... x.... xxxx. x.... x.... xxxxx",'F':"xxxxx x.... x.... xxxx. x.... x.... x....",'G':".xxxx x.... x.... x..xx x...x x...x .xxxx",'H':"x...x x...x x...x xxxxx x...x x...x x...x",'I':"xxxxx ..x.. ..x.. ..x.. ..x.. ..x.. xxxxx",'L':"x.... x.... x.... x.... x.... x.... xxxxx",'M':"x...x xx.xx x.x.x x.x.x x...x x...x x...x",'N':"x...x xx..x xx..x x.x.x x..xx x..xx x...x",'O':".xxx. x...x x...x x...x x...x x...x .xxx.",'P':"xxxx. x...x x...x xxxx. x.... x.... x....",'R':"xxxx. x...x x...x xxxx. x.x.. x..x. x...x",'S':".xxxx x.... x.... .xxx. ....x ....x xxxx.",'T':"xxxxx ..x.. ..x.. ..x.. ..x.. ..x.. ..x..",'U':"x...x x...x x...x x...x x...x x...x .xxx.",' ':"..... ..... ..... ..... ..... ..... ....."}
MA=("06080e","182034","34486c","607ca8","9cb8dc","e0f0ff");MB=("04060a","0e141e","1c2838","344860","586c88");SC=("020306","080a12","10141e")
def new(w,h,seed=1):
    M=Metal(w,h,seed);return M,M.mat(*MA,n=10),M.mat(*MB,n=9),M.mat(*SC,n=4)
def fin(M,mask=None,round_=2,grime=.05):
    M.grime(k=grime);h,w=M.l.shape;p=Pic(w,h);M.paint(p,.5);q=np.zeros((h,w,4),"u1");q[...,:3]=p.c;q[...,3]=255
    if mask is None:
        y,x=np.mgrid[:h,:w];mask=np.minimum(x,w-1-x)+np.minimum(y,h-1-y)>=round_
    e=mask&~ero(np.pad(mask,1))[1:-1,1:-1];q[e,:3]=(6,8,14);q[~mask]=0;return q
def write(q,x,y,t,col,size=1,rim=(4,8,18),low=None):
    low=low or tuple(int(v*.72) for v in col)
    for ps in(0,1):
        for n,c in enumerate(t):
            for j,r in enumerate(F[c].split()):
                for i,b in enumerate(r):
                    if b!="x":continue
                    px,py=x+n*6*size+i*size,y+j*size
                    if ps:q[py:py+size,px:px+size]=(*(col if j<4 else low),255)
                    elif rim:q[max(0,py-1):py+size+1,max(0,px-1):px+size+1]=(*rim,255)
def lamp(q,x,y,on):
    d=np.hypot(*(np.mgrid[:5,:5]-2.));c=np.array((90,255,140) if on else (60,40,40));k=np.clip(1.15-d*.28,0,1.2)
    m=d<2.6;q[y:y+5,x:x+5][m,:3]=np.clip(c*k[...,None],0,255)[m];q[y+1,x+1,:3]=(255,255,255) if on else (150,120,120);e=(d>=2)&m;q[y:y+5,x:x+5][e,:3]=(8,10,16)
CY,OR,WH=(140,232,255),(255,176,72),(228,240,255)
def sign(w,h,seed):M,A,B,K=new(w,h,seed);M.plate(0,0,w,h,A,.46,.24);M.sunk(2,2,w-4,h-4,B,.34);return fin(M)
o=[]
for on in(0,1):q=sign(36,17,3);write(q,12,5,"CRT",CY if on else (150,166,190));lamp(q,4,6,on);o.append(q)
def disc(n,cols,seed,l0=.55,rim=2.2,flat=False):
    M,A,B,K=new(n,n,seed);C=M.mat(*cols,n=11);c=(n-1)/2;y,x=np.mgrid[:n,:n].astype(float);d=np.hypot(x-c,y-c);R=n/2-.1;li=-((x-c)+(y-c)*1.25)/(R*1.6)
    M.m[:]=A;M.l[:]=.5+li*.42;i=d<R-rim-1.2;M.m[(d<R-rim)&~i]=K;M.l[(d<R-rim)&~i]=.2;M.m[i]=C;z=np.clip(d/(R-rim-1.2),0,1);M.l[i]=(l0+li*(-.18 if flat else .26)+(1-z)**2*.12-(z>.86)*.12)[i];return fin(M,d<R,grime=.03),c
q,c=disc(21,("04101c","0c2c48","18587c","3c98b8","9ce4f0"),5,.42)
for x in(7,11):q[6:15,x:x+3]=(*WH,255);q[11:15,x:x+3]=(170,196,226,255);q[14:15,x:x+3]=(20,40,60,255);
o.append(q)
q=sign(19,17,6)
for j,r in enumerate("....xxx....|.xx.xxx.xx.|.xxxxxxxxx.|..xxxxxxx..|xxxx...xxxx|xxx.....xxx|xxxx...xxxx|..xxxxxxx..|.xxxxxxxxx.|.xx.xxx.xx.|....xxx....".split("|")):
    for i,b in enumerate(r):
        if b=="x":q[3+j,4+i]=(*(OR if j<6 else (196,120,40)),255)
o.append(q)
# the cross
M,A,B,K=new(64,64,8);y,x=np.mgrid[:64,:64].astype(float);d=np.hypot(x-31.5,y-31.5);li=-((x-31.5)+(y-31.5)*1.25)/52
M.m[:]=B;M.l[:]=.40+li*.3;z=d<28.6;M.m[z]=K;M.l[z]=(.35-li*.2)[z];M.m[(d>28.6)&(d<30)]=K
def arm(x0,y0,w,h):M.plate(x0,y0,w,h,A,.52,.26)
cr=np.zeros((64,64),bool);cr[6:58,21:43]=1;cr[21:43,6:58]=1;arm(21,6,22,52);arm(6,21,52,22);M.l[22:42,22:42]=.52+li[22:42,22:42]*.2;M.disc(31.5,31.5,9.5,B,.35,-.5)
for a,b in((23,10),(40,10),(23,53),(40,53),(10,23),(10,40),(53,23),(53,40)):M.l[b,a]=.95;M.l[b+1,a+1]=.1
q=fin(M,d<31.9)
for k in range(4):
    for i in range(7):
        for j in range(-i,i+1):
            X_,Y_=((31+j,10+i),(31+j,53-i),(10+i,31+j),(53-i,31+j))[k]
            for ww in((0,0),(1,0),(0,1),(1,1)):q[Y_+ww[1],X_+ww[0]]=(*(CY if (k in(0,2) or i<4) else (84,176,220)),255)
o.append(q)
q,_=disc(18,("0c0806","3c2008","98540c","e8982c","ffe08c"),9,.52,1.2);o.append(q)
RD=("140406","4c0c14","9c1c20","dc4838","ff9c70");RE=("3c0c10","a01c20","f04c3c","ff9c70","ffe8c8");BL=("040818","0c2050","1c4c98","3c8cd8","9cdcff");BM=("0c2050","2060b0","48b0f0","a8ecff","ffffff")
for t,cs in(("B",(RD,RE)),("A",(BL,BM))):
    for on in(0,1):q,c=disc(36,cs[on],11,.50,2.6,on);write(q,13,11,t,(255,255,255) if on else (240,246,255),2);o.append(q)
for on in(0,1):q=sign(40,17,12);write(q,13,5,"TEAM"[:4],OR if on else (228,166,96));lamp(q,5,6,on);o.append(q)
# the board
CH=[(12,37,46,"METAL"),(61,37,46,"BASIC"),(110,37,46,"OFF"),(12,71,46,"ON"),(61,71,46,"OFF"),(12,105,46,"ON"),(61,105,46,"OFF"),(112,139,42,"DONE"),(12,139,46,"ON"),(61,139,46,"OFF")]
W_,H_=168,172;M,A,B,K=new(W_,H_,21);M.plate(0,0,W_,H_,A,.44,.26);M.plate(4,4,W_-8,H_-8,B,.40,.2)
for x in range(4,W_-8,40):
    for y in(4,62,120):M.plate(x,y,40,58,B,.36+.04*((x//40+y//58)%2),.12)
M.sunk(22,5,W_-44,18,K,.1)
for y in(26,60,94,128):M.sunk(8,y,W_-16,31,B,.24)
for x,y in((4,4),(W_-5,4),(4,H_-5),(W_-5,H_-5),(12,13),(W_-13,13)):M.disc(x,y,2.4,A,.8,.7);M.l[y,x-1:x+2]=.1
q=fin(M,round_=5);write(q,36,7,"SETTINGS",OR,2)
for y,t in((28,"TOUCH CONTROLS"),(62,"CRT"),(96,"DOF"),(130,"FLIP CONTROLLER A AND B")):write(q,12,y-1,t,WH)
o.append(q)
for n,(x,y,w,t) in enumerate(CH):
    for on in(0,1):
        M,A,B,K=new(w,17,30+n);C=M.mat("061420","0c3448","1c7090","48b8d0","b4f4fc",n=9);O_=M.mat("180804","60280c","b85c18","f0a03c","ffe49c",n=9)
        M.plate(0,0,w,17,O_ if n==7 else C if on else A,.5,.26);M.fill(3,3,w-6,11,O_ if n==7 else C if on else B,.46 if on or n==7 else .30);q=fin(M,grime=.03);L=len(t)*6-1
        if n==7:write(q,(w-L)//2,5,t,(255,255,240))
        else:write(q,10+(w-12-L)//2,5,t,(255,255,255) if on else (160,178,200));lamp(q,3,6,on)
        o.append(q)
b=bytes([len(o)])+b"".join(rgba(q) for q in o);z=zlib.compressobj(9,zlib.DEFLATED,-15);z=z.compress(b)+z.flush();open(OUT+"/l97.z","wb").write(z);print(len(o),"pieces",len(z))
im=Image.new("RGB",(400,200),(90,70,50));x,y,hh=2,2,0
for q in o[:12]:
    h,w=q.shape[:2]
    if x+w>228:x=2;y+=hh+2;hh=0
    im.paste(Image.fromarray(q[...,:3]),(x,y),Image.fromarray(q[...,3]));x+=w+2;hh=max(hh,h)
bd=o[12].copy()
for n,(x,y,w,t) in enumerate(CH):s=o[13+2*n+(n in(0,4,6,9))];m=s[...,3]>0;bd[y:y+17,x:x+w][m]=s[m]
im.paste(Image.fromarray(bd[...,:3]),(230,4),Image.fromarray(bd[...,3]));im.resize((1600,800),0).save("../v/t.png")
