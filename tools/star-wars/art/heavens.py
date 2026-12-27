"""deep space, planets, the battle station, the great ship, the lettering.  Chapters 79 to 82, 84, 85, 92"""
import sys
from cockpit import *
from scn import all_
import scn
def dust(p,seed,k=1.):
    r=G(seed)
    for i in range(int(260*k)):
        x,y=r.integers(0,p.w),r.integers(0,p.h);v=r.random();p.c[y,x]=np.maximum(p.c[y,x],(np.array([(150,170,230),(230,230,240),(240,210,170)][r.integers(0,3)])*(.25+.6*v*v)).astype("u1"))
def ball(p,cx,cy,R,kind,sun=(.62,-.42,.66),seed=5,over=None):
    "a planet: a round field of heights, clouds and light"
    H_,W_=p.h,p.w;y,x=np.mgrid[:H_,:W_].astype(float);u,v=(x-cx)/R,(y-cy)/R;q=u*u+v*v;ok=q<=1;z=np.sqrt(np.clip(1-q,0,1));r=G(seed)
    lon=np.arctan2(u,z+1e-6);lat=np.arcsin(np.clip(v,-1,1));S_=int(R*3.4)
    tx=lambda s,o,sx=None:noise(S_,S_*2,s,r,o,sx)[np.clip(((lat+1.6)*R*1.05).astype(int),0,S_-1),np.clip(((lon+1.6)*R*1.05).astype(int),0,2*S_-1)]
    s=np.array(sun)/np.linalg.norm(sun);li=u*s[0]+v*s[1]+z*s[2]
    if kind=="sand":
        h=tx(R*.36,4,R*.6)+tx(R*.10,3)*.4;gy,gx=np.gradient(h);l=np.clip(li*1.05,0,1)*(.80+.16*h)-(gx+gy)*.9*(li>0);RR=ramp("120804","3c1808","7c3c10","bc6c20","e8a040","fcd078","fff4c8",n=14);p.set(ok,tone(np.clip(l,0,.99),RR,dith=.9));cl=tx(R*.22,3,R*.9);k=ok&(cl>.62)&(li>.1);p.set(k,tone(np.clip(li*.95+.06,0,.99),ramp("3c1c10","a06838","e8b880","fff0d8",n=8),dith=.9));at=(1.,.72,.42)
    elif kind=="green":
        h=tx(R*.42,5);sea=h<.02;l=np.clip(li*1.1,0,1)*(.78+.25*np.clip(h,0,1));gy,gx=np.gradient(h);l2=l-(gx+gy)*1.4*(li>0)
        p.set(ok&sea,tone(np.clip(l*.86,0,.99),ramp("02040e","081c48","10409c","2878d8","70b8f8","d8f4ff",n=13),dith=.9));p.set(ok&~sea,tone(np.clip(l2,0,.99),ramp("020a06","0c2c14","1c5c24","4c9034","98c050","e0e890",n=12),dith=.9))
        cl=tx(R*.20,4,R*.5);k=ok&(cl>.42)&(li>.02);p.set(k,tone(np.clip(li*1.0+.08+(cl-.42)*.3,0,.99),ramp("10182c","486090","a0b8d8","f0f8ff","ffffff",n=9),dith=.9));at=(.45,.75,1.)
    elif kind=="moon":
        a,b=lat*R*1.05,lon*R*1.05;h=tx(4,2)*.10+tx(R*.3,3)*.08
        cell=7 if R>60 else 5;yy=np.floor(a/cell);n=np.floor(np.cos(yy*cell/R)*9)+3
        w_=cell*(1.6+1.5*((yy*7919)%5)/5);xx=np.floor(b/w_+yy*.37);k=np.abs(np.sin(yy*12.9898+xx*78.233)*43758.5453)%1;fr=np.minimum(np.mod(a,cell),np.mod(b+yy*.37*w_,w_));h=h+(k-.5)*.18-np.where(fr<1,.13,0)
        li2=li.copy();eq=abs(lat*R-1.5)<(2.2 if R>60 else 1.4);h=np.where(eq,-.30,h);h=np.where(abs(lat*R-1.5-(3 if R>60 else 2))<.8,.16,h)
        for f in(-.62,-.35,.30,.58):h=np.where(abs(lat-f)*R<.7,h-.16,h)
        l=np.clip(li2*1.0,0,1)*(.86+h)+.028*(h>.02)
        if over is not None:                               # the great dish
            dx,dy,dr=over;cz=np.sqrt(max(0,1-dx*dx-dy*dy));d=np.degrees(np.arccos(np.clip(u*dx+v*dy+z*cz,-1,1)));t=d/dr;k=t<1.1;nx=(u-dx)/np.maximum(np.sin(np.radians(np.maximum(d,.3))),.02);ny=(v-dy)/np.maximum(np.sin(np.radians(np.maximum(d,.3))),.02)
            slope=-(nx*s[0]+ny*s[1])*.62*np.clip(t,0,1);base=np.clip(li,0,1)*.62+.10
            l=np.where(k&(t<1),np.clip(base+slope*np.clip(li*1.6+.2,.1,1),.03,.98)-(abs(t*4%1-.5)<.10)*.07-(abs((np.degrees(np.arctan2(ny,nx))%30)-15)<2.2/np.maximum(t,.2))*.07,l);l=np.where((t>=1)&(t<1.1),np.clip(li+.25,.05,.98),l);l=np.where(t<.16,np.clip(li,.1,1)*.9,l)
        p.set(ok,tone(np.clip(l,0,.99),ramp("04050a","12151e","2c323e","545c6a","8c949e","c4cad0","f8fafa",n=15),dith=.8))
        r2=G(seed+1);dark=np.argwhere(ok&(li<.06)&(q<.93))
        for i in r2.permutation(len(dark))[:int(R*2.6)]:yy_,xx_=dark[i];p.c[yy_,xx_]=[(255,220,140),(150,190,255),(255,255,220)][r2.integers(0,3)] if r2.random()<.5 else (90,90,80)
        at=None
    if at:                                                 # air: a bright rim on the day side, a glow outside
        d=np.sqrt(q)*R-R;rim=ok&(d>-3.2)&(li>.05);k=((d+3.2)/3.2*.55*np.clip(li*1.5,0,1))[...,None];c=p.c.astype(float);c=np.where(rim[...,None],c*(1-k)+np.array(at)*255*k,c)
        o=(~ok)&(d<9);li0=(u*s[0]+v*s[1])/np.maximum(np.sqrt(q),.01);g=np.exp(-np.maximum(d,0)/2.6)*np.clip(li0*.9+.25,0,1)*.75;g=np.floor(g*7+by(H_,W_))/7;c=np.where(o[...,None],c+np.array(at)*230*g[...,None],c);p.c=np.clip(c,0,255).astype("u1")
def blink(O,pts,col=(255,90,70),seed=1):
    r=G(seed);a=np.zeros((1,1,4),"u1");a[...]=(*col,255);O.sprite("lm%d%d%d"%col,[a])
    for x,y in pts:O.add("lm%d%d%d"%col,7,8,x,y,r.integers(20,70),r.integers(30,110))
def fin(p,n,f=None):
    O=Out(p,room=(0,W,0,H))
    if f:f(O)
    O.save(n);Image.fromarray(np.where(p.a[...,None],p.c,(255,0,255)).astype("u1")).resize((p.w*2,p.h*2),0).save("../v/k%d.png"%n)
def deep(seed,a,b):p=space(seed,a,b,1.15);dust(p,seed+1);return p
def edge():p=deep(41,"0c1c40","201038");ball(p,60,112,86,"moon",over=(.30,-.38,26),seed=8);fin(p,79,lambda O:blink(O,[(30,150),(75,170),(52,185),(100,160),(20,96)],(255,90,70)))
def sand():p=deep(43,"301808","102040");ball(p,60,116,86,"sand",seed=11);fin(p,80)
def green():p=deep(45,"0c2838","301048");ball(p,60,116,86,"green",seed=14);fin(p,81)
def whole():p=deep(47,"101c40","2c1038");ball(p,188,118,51,"moon",over=(-.34,-.36,23),seed=9);fin(p,82,lambda O:blink(O,[(165,140),(178,152),(150,128),(170,160)],(255,90,70)))
def empty():p=deep(49,"0c2044","301040");fin(p,92)
def logo():
    "the game's own lettering: the outline becomes bright metal, the inside stays open to the stars"
    q=[x for x in all_()[1] if x[0].startswith("s5")][0][1];m=q>0;p=Pic(W,240);M=np.zeros((240,W),bool);M[:,64:320]=m
    lab,n=label(~M);inside=np.zeros_like(M)
    for i in range(1,n+1):
        if not (lab[0]==i).any() and (lab==i).sum()>60:inside|=lab==i
    # islands inside of letters (A, R) are not part of the metal: those that do not touch the outer contour ring
    y=np.mgrid[:240,:W][0];l=.78-.55*((y-48)%64)/64.;g=dil(M,np.ones((3,3)))&~M
    p.set(inside,tone(np.clip(.06+.16*(1-((y-48)%64)/64.)+noise(240,W,20,G(2),2)*.03,0,.99),ramp("060402","2c2004","6c5008",n=5),dith=.8))
    p.set(g&~inside,(40,28,4));p.set(g&inside,(92,68,10));p.set(M,tone(np.clip(l+.16*(np.roll(M,1,0)==0),0,.99),ramp("6c4804","b88408","f0c020","ffe868","fffce0",n=9),dith=.7))
    O=Out(p,room=(0,W,0,H));O.save(85);Image.fromarray(p.c).resize((W*2,480),0).save("../v/k85.png")
if __name__=="__main__":
    F=dict(edge=edge,sand=sand,green=green,whole=whole,empty=empty,logo=logo)
    for a in sys.argv[1:] or F:F[a]()
