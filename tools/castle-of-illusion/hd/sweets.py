"""Sweets."""
from draw import *
VAN=("FFAA55","FFFFAA","FFFFFF","FFFFFF","FFFFFF");STRAW=("AA0055","FF55AA","FFAAFF","FFAAFF","FFFFFF");WAF=("AA5500","FFAA00","FFAA55","FFFF55","FFFFAA");SAUCE=("000000","550000","550000","AA5500","FFAA55");PIST=("005555","55AA55","AAFFAA","AAFFAA","FFFFFF");LEMON=("AA5500","FFFF55","FFFFAA","FFFFAA","FFFFFF");BERRY=("5500AA","AA00AA"[:0]+"AA0055","FF55AA","FF55AA","FFAAFF")
def lolly(d=30,stick=40,A=ORG,B=CREAM,turn=2.2):
    c=Cv(d+2,d+stick);r=d/2;cx=r+1;c.puff(c.rect(cx-1.5,d-2,cx+1.5,d+stick,1),WHT,2,out="5555AA");m=c.disc(cx,r,r-.2);Y,X=np.mgrid[:c.h,:c.w];q=np.hypot(X-cx+.5,Y-r+.5);a=np.arctan2(Y-r+.5,X-cx+.5);s=((a/(2*np.pi)*3+q/r*turn)%1)<.5
    c.puff(m,B,r*.8);c.puff(m,A,r*.8,part=s);e=m&~binary_erosion(m);c.flat(e,A[0]);c.flat(c.ell(cx-r*.55,r*.25,cx-r*.15,r*.48),"FFFFFF");return c.a
def cone_(c,x0,y0,x1,y1,w0,w1,cols=WAF):
    "a wafer cone or cup between two heights"
    m=c.poly((x0-w0,y0),(x0+w0,y0),(x1+w1,y1),(x1-w1,y1));c.puff(m,cols,w0*.9,out="AA5500");Y,X=np.mgrid[:c.h,:c.w];g_=((X+Y)%6==0)|((X-Y)%6==0);k=m&g_;c.a[k,:3]=np.where((X>x0+w0*.35)[k][:,None],H("AA5500"),H("FFAA00"));k=m&(np.roll(g_,1,0))&~g_&(X<x0+w0*.2);c.a[k,:3]=H("FFFFAA");return m
def swirl(w=34,h=100,A=VAN,B=STRAW,foot=0,tip=True):
    "soft ice, layer upon layer; foot: height of a wafer cup"
    c=Cv(w,h);b=h-foot;cx=w/2
    if foot:cone_(c,cx,b-2,cx,h,w*.40,w*.30)
    n=max(3,int(round(b/11.)));L_=[]
    for i in range(n):
        t=(i+1)/n;y=b-6-(n-1-i)*(b-12)/max(1,n-1);ww=w*.49*(min(1.,(i+.75)/2.6) if tip else 1);L_.append((y,ww))
    for i,(y,ww) in reversed(list(enumerate(L_))):
        s=1 if i%2 else -1;m=c.mask(lambda d,k:d.polygon([((cx+np.cos(a)*ww)*k,(y+np.sin(a)*8.2+np.cos(a)*3.0*s*0+np.cos(a)*-3.)*k) for a in np.linspace(0,6.28,40)],fill=255));c.puff(m,A if i%2 else B,8,out=None);e=m&~binary_erosion(m,border_value=1);Y=np.mgrid[:h,:w][0];c.flat(e&(Y>y),(A if i%2 else B)[1])
    if tip:c.puff(c.poly((cx-ww*.2,8),(cx+3,0),(cx+4,1),(cx+ww*.5,9)),B if n%2 else A,4)
    return c.a
def scoop(w=34,h=52,cols=VAN,foot=30,extra=None):
    c=Cv(w,h);cx=w/2;b=h-foot
    cone_(c,cx,b+3,cx,h,w*.46,w*.30);c.puff(c.rect(cx-w*.48,b+1,cx+w*.48,b+7,1),WAF,2.5,out="AA5500")
    for x,y,r in((-.26,.86,.24),(.26,.86,.24),(0,.90,.26),(-.18,.55,.24),(.18,.56,.24),(0,.32,.22)):c.puff(c.disc(cx+x*w,y*b+1,r*w),cols,r*w*.9,out=None)
    k=(c.a[...,3]>0);e=k&~binary_erosion(k);c.flat(e&(np.mgrid[:h,:w][0]<b),cols[0]);
    if extra=="sauce":
        for x,n in((-8,9),(-3,14),(3,11),(8,7)):c.puff(c.rect(cx+x-2.6,4,cx+x+2.6,5+n,2.4),SAUCE,3)
        c.puff(c.ell(cx-9,1,cx+9,10),SAUCE,4)
    c.puff(c.disc(cx+1,3,3),RED,3,out="AA0000") if extra else None;return c.a
def cane(w=22,h=60,A=RED,B=WHT):
    c=Cv(w,h);m=c.mask(lambda d,k:(d.arc([1*k,1*k,(w-1)*k,(w-1)*k],180,360,fill=255,width=6*k),d.rectangle([(w-7)*k,w/2*k,(w-1)*k-1,h*k],fill=255),d.rectangle([1*k,w/2*k,7*k-1,(w/2+5)*k],fill=255)));Y,X=np.mgrid[:h,:w];c.puff(m,B,3.2,out="AA5555");c.puff(m,A,3.2,part=((X+Y)%10)<5);return c.a
def gingerhouse(w=62,h=60,roof_=STRAW):
    c=Cv(w,h);G_=("550000","AA5500","AA5500","FFAA55","FFAA55");c.puff(c.rect(6,24,w-6,h+6),G_,8,out="550000");c.puff(c.poly((w/2,8),(w-7,28),(7,28)),G_,8)
    for s in(-1,1):
        m=c.poly((w/2,0),(w/2,8),(w/2+s*(w/2-1),34),(w/2+s*(w/2-1),27));c.puff(m,roof_,4,out=roof_[0])
    for i in range(-5,6):x=w/2+i*w*.092;y=6+abs(i)*w*.079;c.puff(c.disc(x,y-1,2.4),[YEL,TEAL,RED,LEAFG,VIO][i%5],2.4)
    q=c.rect(w/2-6,h-20,w/2+6,h)|c.disc(w/2,h-20,6);c.puff(q,SAUCE,5,out="550000");c.flat(binary_dilation(q,iterations=1)&~q&(np.mgrid[:h,:w][0]<h),"FFFFFF");c.flat(c.disc(w/2+3,h-9,1),"FFFF55")
    for x in(w*.24,w*.76):
        m=c.rect(x-5,32,x+5,42,1);c.flat(binary_dilation(m,iterations=1),"FFFFFF");c.flat(m,"FFFF55");c.flat(c.rect(x-.6,32,x+.6,42)|c.rect(x-5,36.4,x+5,37.6),"FFFFFF")
    for x in range(8,w-7,4):c.flat(c.disc(x,28.5+(x%8)/8,1.8),"FFFFFF")
    c.puff(c.disc(w/2,18,4),RED,4,out="FFFFFF");return c.a
def cotton(w,h,cols=STRAW,r=None):
    "a tree of candy floss on a stick of liquorice or cane"
    r=r or G(w);a=np.zeros((h,w,4),"u1");c=Cv(w,h,a);n=int(w*.11)+2;Y,X=np.mgrid[:h,:w];m=c.rect(w/2-n/2,h*.45,w/2+n/2,h);c.puff(m,WHT,n*.5,out="AA55AA");c.puff(m,("AA0055","FF0055","FF55AA","FFAAAA","FFFFFF"),n*.5,part=((X+Y)%8)<4)
    B_=g.crownballs(w,int(h*.62),r,13,(.20,.30));B_.sort(key=lambda b:b[1])
    for x,y,q in B_:c.puff(c.disc(x,y+1,q),cols,q*.95,grain=.07)
    k=a[...,3]>0;e=k&~binary_erosion(k)&(Y<h*.62);c.flat(e,cols[0]);return a
def gumdrop(w=16,h=14,cols=LEAFG):
    c=Cv(w,h);m=c.ell(1,0,w-1,h*1.6)&(np.mgrid[:h,:w][0]<h);c.puff(m,cols,6,out=cols[0]);r=G(w+h)
    for _ in range(w):
        y,x=int(r.integers(1,h-1)),int(r.integers(2,w-2))
        if m[y,x]:c.a[y,x]=[*H("FFFFFF"),255]
    return c.a
def gingerman(h=34):
    c=Cv(26,34);B=("550000","AA5500","AA5500","FFAA55","FFAA55");m=c.disc(13,7,6.6)|c.rect(8,12,18,25,4)|c.line([(3,16),(23,16)],5)|c.disc(3,16,2.6)|c.disc(23,16,2.6)|c.line([(11,23),(8,31)],5.6)|c.line([(15,23),(18,31)],5.6);c.puff(m,B,4,out="550000");c.flat(c.line([(1.5,14),(1.5,19)],1)|c.line([(24.5,14),(24.5,19)],1)|c.line([(5,30.5),(10.5,31.5)],1)|c.line([(15.5,31.5),(21,30.5)],1),"FFFFFF")
    for x in(10,15):c.flat(c.rect(x,5,x+1.3,7),"FFFFFF")
    c.flat(c.line([(10,9),(12,10.4),(14,10.4),(16,9)],1),"FFFFFF")
    for y in(16,20):c.puff(c.disc(13,y,1.5),RED if y==16 else LEAFG,2)
    return c.a
def donut(d=26,cols=STRAW):
    c=Cv(d,d);r=d/2;o=c.disc(r,r,r-.3);i=c.disc(r,r,r*.32);c.puff(o&~i,WAF,r*.5,out="AA5500");z=c.disc(r,r-.6,r*.86)&~c.disc(r,r-.4,r*.40);c.puff(z,cols,r*.4,out=None);q=G(d)
    for _ in range(d):
        y,x=int(q.integers(2,d-2)),int(q.integers(2,d-3))
        if z[y,x] and z[y,x+1]:c.a[y,x]=c.a[y,x+1]=[*H(["FFFFFF","FFFF55","55FFFF","FF0000"][int(q.integers(4))]),255]
    return c.a
def cake(w=80,h=46,A=STRAW,B=SAUCE,top=VAN,fruit=RED,seed=1):
    "a layered cake with cream and fruit"
    r=G(seed);c=Cv(w,h);Y,X=np.mgrid[:h,:w];body=c.rect(1,14,w-1,h+5,2);c.puff(body,A,9,out=A[0],grain=.10)
    for _ in range(w*h//60):
        x,y=r.uniform(4,w-4),r.uniform(20,h);m=c.ell(x-1.6,y-1.2,x+1.6,y+1.2)&body;c.flat(m,A[1]);c.flat(np.roll(m,1,0)&~m&body,A[4])
    n=max(3,w//10)
    for i in range(n):
        x=(i+.5)*w/n;d=r.uniform(4,12);c.puff(c.rect(x-w/n*.55,10,x+w/n*.55,16+d,w/n*.5),top,5,out=None)
    for i in range(n):c.puff(c.disc((i+.5)*w/n,11,w/n*.62),top,5,out=None)
    k=c.a[...,3]>0;e=k&~binary_erosion(k);c.flat(e&(Y<16),top[0]);
    if fruit:
        for x in((w/2,) if w<60 else (w*.3,w*.7)):c.puff(c.disc(x,5,4.6),fruit,4.6,out=fruit[0]);c.flat(c.line([(x,2),(x+3,-1)],1),"005500")
    return c.a
def fir(w,h):
    "a marzipan tree with sugar on its branches"
    r=G(w);c=Cv(w,h);n=5;c.puff(c.rect(w/2-4,h-10,w/2+4,h),CHOC,4)
    for i in reversed(range(n)):
        y0=i*h*.155;y1=y0+h*.30;q=w*.5*(i+1.35)/(n+.35);m=c.poly((w/2,y0),(w/2+q,y1),(w/2-q,y1))
        for k in np.linspace(-1,1,int(q/3)+2):m|=c.disc(w/2+k*(q-3),y1-1,3.4)
        c.puff(m,("005500","00AA55","55AA55","55FFAA","FFFFFF"),q*.6,out="005500");
        for k in np.linspace(-1,1,int(q/4)+2):c.puff(c.disc(w/2+k*(q-3),y1-2.5,2.3),VAN,2.5)
        for _ in range(int(q/5)):x=w/2+r.uniform(-.6,.6)*q;c.puff(c.disc(x,y1-r.uniform(6,12),1.9),[RED,YEL,TEAL,STRAW][int(r.integers(4))],2)
    c.puff(c.star(w/2,5,6),YEL,4,out="AA5500");return c.a
