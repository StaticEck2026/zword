"""Toys: what stands, hangs and flies about in the toy land."""
from draw import *
def topp(w=26,h=30,a=RED,b=YEL):
    c=Cv(w,h);x=w/2;c.puff(c.rect(x-1.5,0,x+1.5,h*.3,1),STEELR,2);c.puff(c.disc(x,2.2,2.4),b,3);m=c.poly((x-w*.12,h*.24),(x+w*.12,h*.24),(w-1,h*.46),(w-1,h*.54),(x+1,h-1),(x-1,h-1),(1,h*.54),(1,h*.46));c.puff(m,a,9,out=a[0])
    Y=np.mgrid[:h,:w][0];c.puff(m,b,9,part=(Y>h*.42)&(Y<h*.50),out=None);c.puff(m,BLUE,9,part=(Y>h*.62)&(Y<h*.68));return c.a
def balloon(w=17,h=26,cols=RED,basket=False):
    c=Cv(w,h);r=w/2;c.puff(c.ell(.5,.5,w-.5,w*1.12),cols,r*.95,out=cols[0]);y=int(w*1.12);c.flat(c.poly((r-2,y+1.5),(r+2,y+1.5),(r,y-1.5)),cols[1])
    for j in range(y+2,h):c.a[j,int(r+np.sin(j*.7)*1.1)]=[*H("5555AA"),255]
    return c.a
def airballoon(w=34,h=50,A=RED,B=YEL):
    c=Cv(w,h);r=w/2;m=c.ell(.5,.5,w-.5,w*1.05)|c.poly((w*.10,w*.7),(w*.90,w*.7),(r+4,h*.80),(r-4,h*.80));Y,X=np.mgrid[:h,:w];u=np.arcsin(np.clip((X-r+.5)/np.maximum(.6,r*np.sqrt(np.clip(1-((Y-r)/(r*1.08))**2,.06,1))),-1,1))/np.pi+.5
    c.puff(m,A,r*.9);c.puff(m,B,r*.9,part=(u*6).astype(int)%2==1);e=m&~binary_erosion(m);c.flat(e,A[0])
    b=c.rect(r-4,h*.88,r+4,h-.5,1.5);c.puff(b,BRN,3,out="550000")
    for s in(-1,1):c.flat(c.line([(r+s*3.5,h*.80),(r+s*3.5,h*.89)],1),"AA5500")
    return c.a
def plane(f=0,A=RED,B=YEL):
    c=Cv(30,17);c.puff(c.poly((22,3),(28,0),(29,9),(20,9)),B,3,out=B[0]);c.puff(c.ell(3,5,28,14),A,5,out=A[0]);c.puff(c.ell(11,3,19,8.5),TEAL,3,out="000055");c.puff(c.rect(8,9.5,20,13,1.5),B,2,out=B[0]);c.puff(c.disc(3.5,9.5,2.3),STEELR,2,out="000055")
    h=[8,3,6][f%3];c.flat(c.rect(1,9.5-h,2.4,9.5+h),"FFFFFF" if f%3 else "AAAAFF");c.puff(c.disc(13,15,1.9),STEELR,2,out="000055");return c.a
def engine(f=0,far=False):
    "an engine with two carriages, seen from the side, moving to the left"
    c=Cv(74,21);R_,B_,Y_=(("AA5555","AA5555","FF5555","FFAAAA","FFFFFF"),("5555AA","5555FF","55AAFF","AAFFFF","FFFFFF"),YEL) if far else (RED,BLUE,YEL)
    c.puff(c.rect(3,8,20,16,2),B_,5,out=B_[0]);c.puff(c.rect(15,3,26,16,1),R_,4,out=R_[0]);c.puff(c.rect(13.5,1,27.5,4,1),Y_,2,out=Y_[0]);c.flat(c.rect(18,6,23,10),"AAFFFF");c.puff(c.rect(6,3,10,9,.5),Y_,2,out=Y_[0]);c.puff(c.rect(5,1,11,4,1),R_,2,out=R_[0]);c.puff(c.disc(12.5,7.5,2),Y_,2);c.flat(c.poly((3,16),(0,19),(6,19)),Y_[1])
    for x,q in((30,LEAFG),(53,PURP)):
        c.puff(c.rect(x,7,x+19,16,1),q,4,out=q[0]);c.flat(c.rect(x-4,13,x,14.5),"555555")
        for i,p in enumerate((RED,YEL,BLUE)):c.puff(c.disc(x+4+i*5.5,6,2.7),p,3)
        c.puff(c.rect(x,9,x+19,16,1),q,4,out=q[0])
    for x in(8,17,24,34,45,57,68):
        c.puff(c.disc(x,17,3.4),Y_,3,out="550000");a=f*np.pi/4+x
        for k in(-1,1):c.a[int(np.clip(17+k*1.4*np.sin(a),0,20)),int(x+k*1.4*np.cos(a))]=[*H("550000"),255]
    return c.a
def horsey(w=30):
    c=Cv(34,34);B=("AA5500","FFAA55","FFFFAA","FFFFFF","FFFFFF");c.puff(c.mask(lambda d,k:d.arc([1*k,8*k,33*k,33*k],25,155,fill=255,width=3*k)),RED,2,out="550000")
    for x in(9,14,22,26):c.puff(c.rect(x-1.6,20,x+1.6,31,1),B,2,out=None)
    c.puff(c.ell(7,12,28,24),B,6,out="AA5500");c.puff(c.poly((8,18),(7,6),(4,10),(1,9),(4,3),(9,1),(14,4),(15,15)),B,4,out="AA5500");c.puff(c.poly((9,1),(14,3),(17,13),(13,12)),ORG,3);c.puff(c.poly((27,14),(33,12),(32,24),(28,20)),ORG,3);c.puff(c.rect(14,11,22,17,2),BLUE,3,out="000055");c.flat(c.rect(5.5,4.5,6.6,5.8),"000000");c.flat(c.line([(3,8),(14,12)],1),"FF0000");return c.a
def bear(k=1.,B=BRN):
    w,h=int(30*k),int(36*k);c=Cv(w,h);q=lambda *a:[v*k for v in a];o=B[0]
    c.puff(c.ell(*q(1,20,12,36)),B,5*k,out=o);c.puff(c.ell(*q(18,20,29,36)),B,5*k,out=o);c.puff(c.ell(*q(5,14,25,33)),B,8*k,out=o);c.puff(c.ell(*q(9,18,21,31)),CREAM,6*k)
    for x in(2,20):c.puff(c.ell(*q(x,14,x+8,26)),B,4*k,out=o)
    for x in(4,18):c.puff(c.ell(*q(x,0,x+8,8)),B,3*k,out=o);c.puff(c.ell(*q(x+2,2,x+6,6)),CREAM,3*k)
    c.puff(c.ell(*q(5,2,25,19)),B,8*k,out=o);c.puff(c.ell(*q(10,9,20,17)),CREAM,5*k)
    for x in(11,18):c.flat(c.disc(x*k,8*k,1.25*k),"000000")
    c.flat(c.ell(*q(13,9.5,17,12.5)),"000000");c.flat(c.ell(*q(3,28,8,33)),CREAM[1]);c.flat(c.ell(*q(22,28,27,33)),CREAM[1]);c.puff(c.poly(*[(x*k,y*k) for x,y in((9,17),(15,20),(21,17),(21,23),(15,20),(9,23))]),RED,3*k,out="550000");return c.a
def cube(n=22,cols=RED,mark="A",mc="FFFFFF"):
    c=Cv(n,n);m=c.rect(0,0,n,n,2.5);c.puff(m,cols,3.4,out=cols[0]);c.puff(c.rect(3.5,3.5,n-3.5,n-3.5,1.5),cols,2,tone=-.12);emblem(c,n/2,n/2,n*.30,mark,mc);return c.a
def emblem(c,x,y,r,k,col,dark=None):
    "a mark let into the wood"
    if k=="star":m=c.star(x,y,r*1.15)
    elif k=="heart":m=c.heart(x,y,r)
    elif k=="moon":m=c.disc(x,y,r)&~c.disc(x+r*.5,y-r*.25,r*.85)
    elif k=="ring":m=c.disc(x,y,r)&~c.disc(x,y,r*.5)
    elif k=="cross":m=c.rect(x-r*.33,y-r,x+r*.33,y+r)|c.rect(x-r,y-r*.33,x+r,y+r*.33)
    elif k=="note":m=c.ell(x-r*.8,y+r*.3,x+r*.1,y+r)|c.rect(x-r*.12,y-r,x+r*.16,y+r*.65)|c.poly((x-r*.1,y-r),(x+r*.8,y-r*.5),(x+r*.8,y-r*.05),(x-r*.1,y-r*.5))
    else:
        T={"A":".##.#..######..##..#","B":"###.#..####.#..####.","C":".####...#...#....###","1":".#..##...#...#..###.","2":"###....#.##.#...####","3":"###....#.##....####.","?":".##.#..#..#......#.."}[k]
        z=np.array([q=="#" for q in T]).reshape(5,4);u=max(1,int(round(r*2/5)));m=np.zeros((c.h,c.w),bool);z=z.repeat(u,0).repeat(u,1);y0,x0=int(round(y-z.shape[0]/2)),int(round(x-z.shape[1]/2));m[y0:y0+z.shape[0],x0:x0+z.shape[1]]=z
    if dark:q=np.roll(np.roll(m,1,0),1,1)&~m;c.flat(q,dark)
    c.flat(m,col)
def soldier(h=40):
    c=Cv(17,40);c.puff(c.rect(4,27,8,38,1),BLUE,2,out="000055");c.puff(c.rect(9,27,13,38,1),BLUE,2,out="000055");c.puff(c.rect(3,36,14,40,1.5),("000000","000055","555555","AAAAAA","FFFFFF"),2);c.puff(c.rect(3,16,14,29,2),RED,4,out="550000");c.puff(c.rect(.5,17,4,27,1.5),RED,2,out="550000");c.puff(c.rect(13,17,16.5,27,1.5),RED,2,out="550000");c.flat(c.rect(7,17,10,28),"FFFFFF")
    for y in(19,22,25):c.flat(c.rect(8,y,9,y+1),"FFAA00")
    c.flat(c.rect(3,26,14,27.5),"FFFFFF");c.puff(c.ell(3.5,9,13.5,18),CREAM,5);c.puff(c.rect(3,0,14,11,3),("000000","000055","555555","AAAAAA","FFFFFF"),4,out="000000");c.flat(c.rect(3,9.5,14,10.6),"FFAA00");c.flat(c.disc(8.5,5,1.4),"FFFF55")
    for x in(6,10):c.a[13,x]=[*H("000000"),255]
    c.a[14,5]=c.a[14,11]=[*H("FF5555"),255];return c.a
def castletower(w,h,cols,roof_,r=None,flag="FF5555"):
    "a toy tower: battlement or pointed roof, arched window"
    c=Cv(w,h);rh=int(w*1.05);c.puff(c.rect(2,rh-1,w-2,h+6),cols,w*.42,out=None);Y,X=np.mgrid[:h,:w]
    for y in range(rh+7,h,8):
        for x in range(2,w-2):
            if (x*7+y)%5:c.a[y,x,:3]=darker(c.a[y,x,:3]) if (x+y//8*5)%11>1 else c.a[y,x,:3]
    c.puff(c.rect(0,rh-2,w,rh+4,1),cols,2.5,out=cols[0]);c.puff(c.poly((w/2,1),(w-.5,rh-1),(.5,rh-1)),roof_,w*.45,out=roof_[0])
    for i in range(3,rh,5):
        k=(Y==i)&(abs(X-w/2+.5)<(i-1)*.5*w/rh);c.a[k,:3]=darker(c.a[k][:,:3])
    m=c.rect(w/2-w*.15,rh+h*.16,w/2+w*.15,rh+h*.36)|c.disc(w/2,rh+h*.16,w*.15);c.flat(binary_dilation(m),cols[3]);c.flat(m,"000055");c.flat(m&(X<w/2)&(Y>rh+h*.2),"FFFF55");return c.a
