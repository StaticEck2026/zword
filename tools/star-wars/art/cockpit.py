"""the three cockpits: 0 gun turret of the freighter, 1 its front window, 2 the small fighter.  Chapters 89, 90, 91"""
import sys
from metal import *
from pack import Out
W,H=384,216
def space(seed,a="0c1438",b="2c1040",neb=1.0):
    "deep space: black, faint coloured clouds, dust of stars"
    r=G(seed);n=noise(H,W,120,r,4)+noise(H,W,50,r,3)*.4;n2=noise(H,W,140,r,4);k=np.clip(n*.55+.05,0,1)*neb;k2=np.clip(n2*.55-.02,0,1)*neb
    c=np.zeros((H,W,3));c+=np.array([3,4,10]);c+=k[...,None]*(hx(a)-3)+k2[...,None]*(hx(b)-3);q=(by(H,W)-.5)[...,None]*7;c=np.floor((np.clip(c+q,0,255))/7)*7
    p=Pic(W,H);p.set(np.ones((H,W),bool),c.astype("u1"))
    for i in range(330):
        x,y=r.integers(0,W),r.integers(0,H);v=r.random();col=[(70,80,110),(110,120,150),(150,160,190),(120,100,90)][r.integers(0,4)];p.c[y,x]=np.array(col)*(.45+.55*v)
        if v>.985:
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                if 0<=x+dx<W and 0<=y+dy<H:p.c[y+dy,x+dx]=(50,60,90)
            p.c[y,x]=(220,230,255)
    return p
Y,X=np.mgrid[:H,:W].astype(float)
def ring(M,cx,cy,r0,r1,m,l=.42,seg=12,a0=-10.,a1=370.,off=0.):
    "a heavy round frame made of pieces"
    d=np.hypot(X-cx,Y-cy);a=np.degrees(np.arctan2(Y-cy,X-cx))%360;t=(d-r0)/(r1-r0);ok=(t>=0)&(t<=1)&(((a>=a0)&(a<=a1))|((a+360>=a0)&(a+360<=a1)))
    ux,uy=(X-cx)/np.maximum(d,1),(Y-cy)/np.maximum(d,1);out=-(ux*.45+uy*.75)             # light from above left on the outer side
    z=l+np.where(t>.72,out*.30,np.where(t<.22,-out*.34,out*.06))
    z=np.where((abs(t-.22)<.6/(r1-r0)*1.2)|(abs(t-.72)<.6/(r1-r0)*1.2),.12,z);z=np.where((d-r0<1)|(r1-d<1),.05,z);w=360/seg;s=(a+off)%w;e=np.minimum(s,w-s)*np.pi/180*d;mid=(t>.2)&(t<.74)
    z=np.where(mid&(e<.8),.08,z);z=np.where(mid&(e>=.8)&(e<1.9),z+.16,z)
    M.l[ok]=z[ok];M.m[ok]=m
    for i in range(seg):
        for da in(4.5,-4.5):
            b=np.radians(i*w-off+da);rr=r0+(r1-r0)*.47;bx,by_=int(cx+rr*np.cos(b)),int(cy+rr*np.sin(b))
            if 1<=bx<W-1 and 1<=by_<H-1 and ok[by_,bx]:M.l[by_,bx]=.92;M.l[by_+1,bx]=.10;M.l[by_,bx+1]=.2
def beam(M,x0,y0,x1,y1,r,m,l=.45,lad=0,m2=None):
    "a strut: two rails and a sunken web between them"
    L=np.hypot(x1-x0,y1-y0);t=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L;v=((X-x0)*(y1-y0)-(Y-y0)*(x1-x0))/L;v=v*np.sign((y1-y0) or 1);ok=(abs(v)<=r)&(t>=0)&(t<=L);q=v/r
    z=np.where(abs(q)>.55,l+.30*np.cos((abs(q)-.72)*9)*np.where(q<0,1,.45),.16+.10*(q+.5));z=np.where(r-abs(v)<.9,.05,z)
    if lad:s=np.mod(t+(v if lad>6 else 0),lad);z=np.where((abs(q)<=.55)&(s<1.6),l+.05,z);z=np.where((abs(q)<=.55)&(s>=1.6)&(s<2.6),.05,z)
    M.l[ok]=z[ok];M.m[ok]=m
class Kit:
    def __init__(s,seed,steel,dark):
        s.M=M=Metal(W,H,seed);s.S=M.mat(*steel,n=10);s.D=M.mat(*dark,n=9);s.K=M.mat("020306","080a10","12161e",n=4);s.B=M.mat("020814","06285a","1070c8","50c0ff","d8f8ff",n=9);s.G=M.mat("021004","0a4018","18a038","70f070","e0ffd0",n=9);s.R=M.mat("180202","641008","d83018","ff9060","ffe8d0",n=9);s.Y=M.mat("180c02","6c3c04","d89018","ffd860","fff8d0",n=9);s.W_=M.mat("1c2028","586070","a8b0bc","e0e6ec","ffffff",n=8);s.r=G(seed+5);s.blink=[]
    def panel(s,x,y,w,h,m=None,l=.36,cut=0):
        s.M.plate(x,y,w,h,s.S if m is None else m,l,.16,True,cut)
    def lamps(s,x,y,nx,ny,dx=5,dy=5,ms=None,live=.35):
        ms=ms or [s.B,s.R,s.Y,s.G,s.W_]
        for j in range(ny):
            for i in range(nx):
                if s.r.random()<.14:continue
                m=ms[s.r.integers(0,len(ms))];on=s.r.random()<.72;xx,yy=int(x+i*dx),int(y+j*dy)
                if not(1<=xx<W-2 and 1<=yy<H-2):continue
                s.M.fill(xx-1,yy-1,4,4,s.K,.1);s.M.fill(xx,yy,2,2,m,.80 if on else .28);s.M.l[int(yy),int(xx)]+=.12
                if s.r.random()<live:s.blink.append((xx,yy,m,not on))
    def dial(s,x,y,r,m):
        if not(r+3<x<W-r-3 and r+3<y<H-r-3):return
        s.M.disc(x,y,r+2,s.S,.45,.5);s.M.disc(x,y,r,s.K,.3,.1);a=s.r.uniform(0,6.28)
        for k in range(8):b=k*np.pi/4;s.M.l[int(y+(r-1)*np.sin(b)),int(x+(r-1)*np.cos(b))]=.9;s.M.m[int(y+(r-1)*np.sin(b)),int(x+(r-1)*np.cos(b))]=m
        for q in np.arange(0,r-1,.5):yy,xx=int(y+q*np.sin(a)),int(x+q*np.cos(a));s.M.m[yy,xx]=m;s.M.l[yy,xx]=.8
    def screen(s,x,y,w,h,m,step=4):
        M=s.M;M.plate(x-4,y-4,w+8,h+8,s.S,.46,.20,True,3);M.sunk(x-1,y-1,w+2,h+2,s.K,.1);yy,xx=np.mgrid[y:y+h,x:x+w];l=.20+.10*np.cos((xx-x-w/2)/w*3)*np.cos((yy-y-h/2)/h*3);l=np.where(((xx-x)%step==step//2)|((yy-y)%step==step//2),l+.20,l);M.l[y:y+h,x:x+w]=l;M.m[y:y+h,x:x+w]=m
        for i in range(int(w*.35)):                       # a reflection in the glass
            for j in range(2):
                a,b=x+2+i-j*0,y+1+j+0
                if (i+j)%2==0:M.l[b,a]+=.22
        M.glow.append((x+w/2,y+h/2,9,{0:"3090ff",1:"40e060"}.get(0 if m==s.B else 1),w,h))
    def switches(s,x,y,n,dx=6):
        for i in range(n):s.M.sunk(x+i*dx,y,4,8,s.K,.2);up=s.r.random()<.5;s.M.fill(x+i*dx+1,y+(1 if up else 4),2,3,s.W_,.8);s.M.fill(x+i*dx+1,y+(3 if up else 6),2,1,s.W_,.3)
    def wall(s,left,edge,seed=0):
        "the hull beside the window: up to the line edge(y)"
        M=s.M;r=s.r;xs=(X<edge) if left else (X>W-1-edge);keep=(M.l.copy(),M.m.copy());x0=0 if left else 312;y=-6
        M.fill(x0,0,72,H,s.D,.2)
        while y<H:
            h=int(r.choice([22,30,38,26]));w=int(r.choice([24,32,40]));xx=x0-4
            while xx<x0+76:
                w=int(r.choice([18,26,34]));k=r.random();s.panel(xx,y,w,h,s.S if k<.55 else s.D,.30+.10*r.random())
                M.rivets(xx+1,y+1,w-2,h-2,9,.16)
                if k<.16:M.vent(xx+4,y+5,w-8,h-10,s.K,.22,3)
                elif k<.40:M.sunk(xx+4,y+4,w-8,h-8,s.K,.12);s.lamps(xx+7,y+7,max(1,(w-13)//5),max(1,(h-13)//5))
                elif k<.52:s.switches(xx+4,y+6,max(1,(w-8)//6));M.vent(xx+4,y+16,w-8,max(3,h-20),s.K,.2,2)
                elif k<.62 and h>24 and w>24:s.dial(xx+w//2,y+h//2,7,s.B)
                xx+=w
            y+=h
        k=~xs;M.l[k],M.m[k]=keep[0][k],keep[1][k]
        d=(edge-X) if left else (X-(W-1-edge));e=xs&(d<9);z=np.where(d<1,.05,np.where(d<3,.62 if left else .50,np.where(d<7,.40,.10)));z=z+np.where((d>=3)&(d<7)&(Y%14<1),-.3,0)+np.where((d>=3)&(d<7)&(Y%14>=1)&(Y%14<2),.16,0);M.l[e]=z[e];M.m[e]=s.S;q=xs&(d>=9)&(d<20);M.l[q]-=(.26*(1-(d[q]-9)/11))
    def done(s,n,sp,back):
        M=s.M;M.l+=.055*(M.l>.14);M.grime(k=.06);v=np.clip((Y-90)/200,0,.3);M.l-=v*.35*(M.m!=s.B)*(M.m!=s.G);p=Pic(W,H);M.paint(p,.5);O=Out(p,room=(0,W,0,H));O.back(sp.c,0,0);names={}
        for i,(x,y,m,on) in enumerate(s.blink):
            if M.m[y,x]!=m or M.m[y+1,x+1]!=m:continue
            k=(m,on)
            if k not in names:names[k]="b%d%d"%k;R=M.R[m];c=R[-2] if on else R[2];a=np.zeros((2,2,4),"u1");a[...,:3]=c;a[...,3]=255;O.sprite(names[k],[a])
            t=s.r.integers(20,90);O.add(names[k],7,8,x,y,t,s.r.integers(20,160))
        back(O,p,s);O.save(n);p.im(sp.c).resize((W*3,H*3),0).save("../v/k%d.png"%n)
STEEL=("06080e","182030","34445c","607890","98b0c4","d8e8f0");DARK=("04060a","0e141e","1e2a3a","3a4c62","607890")
def radar(O,name,x,y,w,h,col,seed):
    "dots that wander on a screen, and a line that sweeps"
    r=G(seed);a=np.zeros((h,1,4),"u1");a[...,:3]=col;a[...,3]=255
    f=[]
    for k in range(w//2):
        q=np.zeros((h,w,4),"u1")
        for j,v in((0,1.),(1,.6),(2,.35)):
            xx=k*2-j
            if xx>=0:q[::1 if j==0 else 2,xx,:3]=np.array(col)*v;q[::1 if j==0 else 2,xx,3]=255
        f.append(q)
    O.sprite(name,f);O.add(name,0,8,x,y,5,0)
    d=np.zeros((2,2,4),"u1");d[...]=(255,90,60,255);O.sprite(name+"d",[d])
    for i in range(3):O.add(name+"d",7,8,x+r.integers(3,w-4),y+r.integers(3,h-4),r.integers(20,60),r.integers(30,120))
def front():
    k=Kit(3,STEEL,DARK);M=k.M;cx,cy=192,112
    for x0,y0,x1,y1 in((cx-62,cy-58,52,-40),(cx+62,cy-58,332,-40),(cx-80,cy-22,30,60),(cx+80,cy-22,354,60),(cx-80,cy+34,30,150),(cx+80,cy+34,354,150),(cx-56,cy+62,66,230),(cx+56,cy+62,318,230)):beam(M,x0,y0,x1,y1,6 if abs(y1-y0)>60 else 5,k.S,.44,9)
    ring(M,cx,cy,75,89,k.S,.42,16,off=11)
    k.wall(1,66+10*((Y-108)/108)**2+3*np.sin(Y/9*0));k.wall(0,66+10*((Y-108)/108)**2)
    M.plate(cx-27,176,54,44,k.D,.34,.16,True,5);k.screen(cx-19,180,38,17,k.B)
    k.lamps(cx-20,203,8,2,5,5);M.plate(cx-37,184,10,34,k.S,.4);M.plate(cx+27,184,10,34,k.S,.4);k.lamps(cx-35,190,1,5,5,5);k.lamps(cx+30,190,1,5,5,5)
    for x in(cx-46,cx+37):M.plate(x,196,9,24,k.D,.36);M.vent(x+1,199,7,18,k.K,.3)
    k.done(90,space(11),lambda O,p,s:radar(O,"r",cx-19,180,38,17,(120,220,255),1))
def turret():
    k=Kit(8,STEEL,DARK);M=k.M;cx,cy=192,150
    for x0,y0,x1,y1 in((cx-55,cy-60,40,-54),(cx+55,cy-60,344,-54),(cx-76,cy-30,20,84),(cx+76,cy-30,364,84)):beam(M,x0,y0,x1,y1,6,k.S,.44,9)
    for a in(-140,-40):b=np.radians(a);beam(M,cx+75*np.cos(b),cy+75*np.sin(b),cx+44*np.cos(b),cy+44*np.sin(b),4,k.S,.44,6)
    ring(M,cx,cy,72,84,k.S,.42,16,off=11);ring(M,cx,cy,39,46,k.S,.46,12,off=4)
    k.wall(1,66+12*((Y-90)/110)**2);k.wall(0,66+12*((Y-90)/110)**2)
    M.fill(0,176,W,40,k.D,.2)                              # the console across the whole width
    M.plate(-4,170,W+8,9,k.S,.52,.18);M.rivets(0,170,W,9,12,.25);x=-6;r=k.r
    while x<W:
        w=int(r.choice([26,34,42]));q=r.random();k.panel(x,179,w,20,k.S if q<.5 else k.D,.36);k.panel(x,199,w,20,k.D if q<.5 else k.S,.32)
        if q<.34:k.lamps(x+5,184,(w-8)//5,2);k.switches(x+5,205,(w-8)//6)
        elif q<.60:k.dial(x+w//2,189,6,k.Y);k.lamps(x+5,204,(w-8)//5,2)
        elif q<.8:M.vent(x+4,183,w-8,12,k.K,.25);k.lamps(x+5,204,(w-8)//5,2)
        else:k.switches(x+5,184,(w-8)//6);k.dial(x+w//2,209,5,k.G)
        x+=w
    k.screen(cx-19,184,38,26,k.B);k.screen(cx-95,188,28,20,k.B);k.screen(cx+67,188,28,20,k.G)
    def b(O,p,s):radar(O,"r",cx-19,184,38,26,(120,220,255),1);radar(O,"q",cx-95,188,28,20,(120,220,255),2);radar(O,"g",cx+67,188,28,20,(140,255,150),3)
    k.done(89,space(21,"0c2038","301028"),b)
def fighter():
    k=Kit(12,("0a0604","2c1a16","5c3a30","98705c","d0a88c","fff0dc"),("080608","1c1420","382a3c","5c4a5c","90788c"));M=k.M;cx,cy=192,151;E=k.S
    RD=M.mat("120202","480c08","98200c","dc5020","ffa868",n=8)
    for s in(-1,1):beam(M,cx+s*53,cy-9,cx+s*205,cy-161,7,E,.46,10);
    k.wall(1,66+0*Y+14*np.clip((Y-120)/96,0,1)**2);k.wall(0,66+0*Y+14*np.clip((Y-120)/96,0,1)**2)
    # sloping hull left and right of the instruments
    for s in(-1,1):
        u=(X-cx)*s;top=cy+6+(u-50)*.40;z=(u>48)&(Y>top)&(u<140+((Y-150)*.2));t=(Y-top)*.93;l=np.where(t<1,.05,np.where(t<3,.72,np.where(t<6,.46,np.where(t<7,.10,.34-.002*t))));M.l[z]=l[z];M.m[z]=RD
        for i in range(4):
            d=abs((u-62-i*20)+(Y-top)*.35);q=z&(d<.7)&(t>7);M.l[q]=.10;q2=z&(abs(d-1.4)<.6)&(t>7);M.l[q2]+=.12
        for i in range(3):
            x0=int(cx+s*(72+i*20)-(12 if s>0 else 0));y0=int(cy+34+i*8)
            if y0<205:M.sunk(x0,y0,13,min(12,H-y0),k.K,.12);k.lamps(x0+2,y0+2,2,2,5,5)
    M.plate(cx-57,cy-13,114,82,k.D,.40,.18,True,9);M.plate(cx-53,cy-9,106,74,k.D,.28,-.12,True,7)
    k.screen(cx-20,cy+24,40,18,k.B);k.screen(cx-43,cy-2,18,16,k.G,3);k.screen(cx+25,cy-2,18,16,k.G,3)
    M.sunk(cx-17,cy-4,34,18,k.K,.1);k.lamps(cx-15,cy-2,7,3);k.lamps(cx-46,cy+24,4,3);k.lamps(cx+30,cy+24,4,3);k.switches(cx-46,cy+42,3);k.switches(cx+29,cy+42,3);M.vent(cx-20,cy+48,40,10,k.K,.3)
    M.pipe(cx,cy+60,cx,cy+48,5,E,.5);M.disc(cx,cy+58,7,E,.5,.4)
    def b(O,p,s):radar(O,"r",cx-20,cy+24,40,18,(120,220,255),1);radar(O,"q",cx-43,cy-2,18,16,(140,255,150),2);radar(O,"g",cx+25,cy-2,18,16,(140,255,150),3)
    k.done(91,space(31,"101040","300c30"),b)
if __name__=="__main__":
    a=sys.argv[1:] or "012"
    for c in a[0]:[turret,front,fighter][int(c)]()
