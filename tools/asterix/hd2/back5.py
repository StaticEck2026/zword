"""Backdrops of worlds 5 to 8: reef, whale, open sea, Egypt, arena, palace."""
from land import *;from back1 import FW,billows;from back2 import forest,mist,arcade,nightsky;from back4 import city,RW,RR
import back1 as B1
def reef():
    "a shallow warm sea: beams of light, ruins and coral"
    a=blank(320);Y,X=np.mgrid[:PH,:320];n=noise((PH,320),G(5),(5,26))*3;b=by(PH,320);c=sum((Y+n-t+(b-.5)*22>0).astype(int) for t in(18,58,108,156));a[...,:3]=np.stack([H(q) for q in("AAFFFF","55FFFF","00AAFF","0055FF","0055AA")])[c];a[...,3]=255
    for i in range(7):                                     # beams
        x0=20+i*48;k=(abs(X-x0+Y*.42)<(5+Y*.06+3*(i%3)))&(Y<128)&(b<.42-Y/330.);v=a[...,:3];v[k]=np.minimum(255,v[k].astype(int)+np.array([85,85,0])).astype("u1")
    L=[];r=G(2)
    b=blank(FW(.12));w=b.shape[1];t=wave(w,134,10,3);ground(b,t,("0055AA","0055FF","00AAFF","55FFFF"),3,40)
    for x in range(30,w-60,120):
        z=r.random()
        if z<.5:temple(b,x,int(t[x])+4,44,30,("0055AA","00AAFF","55FFFF"))
        else:
            for k in range(4):h=int(r.integers(10,40));box(b,x+k*11,int(t[x])+4,5,h,("0055AA","00AAFF","55FFFF"))
    L.append((.10,b))
    b=blank(FW(.28));w=b.shape[1];t=wave(w,154,9,5);S_=np.arange(PH)[:,None]>=t[None];Y,X=np.mgrid[:PH,:w];x=10
    while x<w:q=r.uniform(24,50);h=r.uniform(16,70);y0=t[min(int(x),w-1)];S_|=(abs(X-x-7*np.sin(Y*.05+x))<q/2*np.clip(1.2-(y0-Y)/h*.7,0,2))&(Y>y0-h);x+=q+r.uniform(80,200)
    S_=N.soften(S_,r,None,2.4,.2,False);b=rock(S_,r,("000055","0055AA","0055FF","00AAFF","55FFFF"),12,10,40.,.35);am=np.zeros((PH,w),"u1")
    C_=[("AA0055","FF55AA","FFAAFF"),("AA5500","FFAA00","FFFF55"),("5500AA","AA55FF","FFAAFF"),("AA0000","FF5555","FFAA55")]
    for x in range(8,w-8,4):
        y=np.flatnonzero(S_[:,x])
        if not len(y):continue
        y=int(y[0]);z=r.random()
        if z<.34:                                          # weed
            h=int(r.integers(8,34));q=x;co=("005555","00AA55","55FFAA")
            for k in range(h):
                q+=int(round(np.sin(k*.35+x)*.6))
                if 0<=q<w-1 and y-k>0:b[y-k,q]=[*H(co[1 if k<h*.7 else 2]),255];b[y-k,q+1]=[*H(co[0]),255];am[y-k,q:q+2]=min(3,k//8)
        elif z<.62:                                        # coral, branching
            co=C_[int(r.integers(4))];h=int(r.integers(7,17))
            for s_ in range(int(r.integers(3,6))):
                an=r.uniform(-.8,.8)
                for k in range(h):
                    i,j=int(x+np.sin(an)*k),int(y-np.cos(an)*k)
                    if 0<=i<w-1 and j>0:b[j,i]=[*H(co[2] if k>h-3 else co[1]),255];b[j,i+1]=[*H(co[0]),255]
        elif z<.72:                                        # brain coral
            co=C_[int(r.integers(4))];q=int(r.integers(4,9))
            for j in range(q):
                for i in range(-q,q+1):
                    if (i/q)**2+(j/q)**2<1 and 0<=x+i<w:b[y-j,x+i]=[*H(co[2] if (i+j)%4==0 and i<1 else co[1] if i<q*.4 else co[0]),255]
    f=N.by(PH,w) if hasattr(N,"by") else by(PH,w);d=Y+noise((PH,w),r,(5,26))*4    # further down it gets lost in the dark blue deep, so that it is no ground to stand on
    top=np.where(S_.any(0),S_.argmax(0),PH);k=Y>=top+5;b[k&(f<(d-top-5)/26.)]=[*H("0000AA"),255];b[k&(f<(d-top-26)/22.)]=[*H("000055"),255]
    L.append((.28,b));return dict(sky=a,layers=L,amt={1:am})
def belly():
    "inside the whale: ribs, veins, a glow"
    s=blank(320);s[...,3]=255;L=[];w=FW(.12);r=G(3);a=blank(w);a[...,3]=255;Y,X=np.mgrid[:PH,:w];l=.4-abs(Y-90)/170.+noise((PH,w),r,(8,14))*.07
    for x in range(60,w,130):l+=.45*np.exp(-(((X-x)/36.)**2+((Y-90)/40.)**2))
    q=l+(by(PH,w)-.5)*.3;fill(a,q>-9,"550000");fill(a,q>.18,"550055");fill(a,q>.40,"AA0055");fill(a,q>.74,"FF5555");L.append((.12,a))
    a=blank(FW(.3));w=a.shape[1];Y,X=np.mgrid[:PH,:w]
    for i in range(int(w/54)+2):                           # ribs
        x0=i*54-10;cx=x0+26*np.sin(np.clip((Y-10)/170.,0,1)*np.pi);d=abs(X-cx);t=5.5-abs(Y-90)/40.;k=d<t;l=.8-(X-cx)/(2*t)-abs(Y-90)/300.+(by(PH,w)-.5)*.2
        for th,c in((-9,"AA5555"),(.45,"FFAAAA"),(.95,"FFFFFF")):fill(a,k&(l>th),c)
    L.append((.3,a));return dict(sky=s,layers=L)
def galley(w,h,r,cols):
    "a ship with oars and sail, far off"
    a=np.zeros((h,w,4),"u1");hh=int(h*.22);y=h-hh-2
    for j in range(hh):
        e=int((j/hh)**1.6*w*.16);a[y+j,e:w-e-int(j*.4)]=[*H(cols[1] if j<2 else cols[0]),255]
    a[y-5:y+1,0:3]=[*H(cols[1]),255];a[y-8:y-4,1:5]=[*H(cols[1]),255];a[y-4:y,w-4:w]=[*H(cols[0]),255];m=w//2;a[2:y,m:m+2]=[*H(cols[0]),255];sw=int(w*.52);sh=int((y-6)*.72)
    for j in range(sh):
        b=int(np.sin(j/sh*np.pi)*3)
        for i in range(sw):x=m-sw//2+i+b;a[5+j,min(w-1,x)]=[*H((cols[3] if (i*6//sw)%2==0 else cols[2]) if i<sw*.8 else cols[4]),255]
    a[4,m-sw//2-1:m+sw//2+2]=[*H(cols[0]),255]
    for i in range(4,w-8,4):
        for k in range(4):a[min(h-1,h-4+k),min(w-1,i+4-k)]=[*H(cols[0]),255]
    return a
def atsea(hz=112,high=False):
    s=sky([(0,"0055FF"),(16,"00AAFF"),(hz-66,"55AAFF"),(hz-30,"AAFFFF"),(hz-6,"FFFFFF")],sun=(242,40,13,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[]
    a=blank(FW(.05));sea(a,hz,("0055AA","0055FF","00AAFF","55AAFF"),3,glare=(242,18));L.append((.03,a));a=blank(FW(.08));peaks(a,hz+3,(8,30),(24,60),90,("5555AA","55AAFF","AAAAFF","AAFFFF"),7,foot=hz+2);L.append((.06,a))
    if not high:
        a=blank(FW(.3));w=a.shape[1];sea(a,142,("0000AA","0055AA","0055FF","00AAFF"),6);r=G(4)
        for i in range(int(w*.32)):                        # crests
            x=int(r.integers(0,w-14));y=int(r.integers(144,178));n=int((y-140)*.3+3);a[y,x:x+n]=[*H("AAFFFF" if r.random()<.5 else "FFFFFF"),255];a[y+1,x+1:x+n+2]=[*H("0055AA"),255]
        L.append((.3,a))
    return dict(sky=s,layers=L)
aloft=lambda:atsea(150,True)
EG=[(0,"FFAA00"),(18,"FFAA55"),(54,"FFFF55"),(88,"FFFFAA"),(122,"FFFFFF")]
def pyramids(a,Q,cols):
    w=a.shape[1];b=by(PH,w)
    for x,y,h in Q:
        Y,X=np.mgrid[:PH,:w];k=(abs(X-x)<=(Y-(y-h))*1.08)&(Y<=y)&(Y>=y-h);rt=X>x+(Y-(y-h))*.34;l=np.where(rt,.30,.86)-.16*((Y%5)==0)+noise((PH,w),G(int(x)),1.3)*.07+(b-.5)*.16
        for t,c in zip((-9,.34,.62,.94),cols):fill(a,k&(l>t),c)
def dunes(a,t,cols,seed):
    h=PH;w=a.shape[1];Y,X=np.mgrid[:h,:w];d=Y-t[None];sl=np.gradient(gaussian_filter(t,3));l=.68-sl[None]*1.0-d*.012+np.sin((Y*.9+X*.16+noise((h,w),G(seed),(2,8))*2.2))*.10+(by(h,w)-.5)*.22
    for q,c in zip((-9,.34,.56,.82),cols):fill(a,(d>=0)&(l>q),c)
def desert():
    s=sky(EG,sun=(214,44,18,("FFFFFF","FFFFAA","FFFFAA","FFFF55")));L=[]
    a=blank(FW(.08));w=a.shape[1];pyramids(a,[(60,136,58),(118,136,34),(300,136,48),(350,136,24),(440,136,40)],("AA5500","FFAA55","FFAA55","FFFFAA"));dunes(a,wave(w,134,4,3),("AA5555","FFAA55","FFAA55","FFFFAA"),3);L.append((.05,a))
    a=blank(FW(.2));w=a.shape[1];r=G(5);t=wave(w,144,7,5);pyramids(a,[(230,150,62)],("AA5500","FFAA00","FFAA55","FFFF55"))
    for x in(90,520):                                      # a pair of pillars with a beam, half buried
        for k in range(3):box(a,x+k*14,int(t[x])+6,7,34-k*6,("AA5500","FFAA55","FFFFAA"))
        box(a,x-3,int(t[x])-26,26,5,("AA5500","FFAA55","FFFFAA"))
    dunes(a,t,("AA5500","FFAA55","FFFF55","FFFFAA"),5);L.append((.18,a))
    a=blank(FW(.42));w=a.shape[1];r=G(8);t=wave(w,162,8,8);dunes(a,t,("AA5500","FFAA00","FFAA55","FFFF55"),8);Q=[]
    for i in range(int(w/110)):
        x=r.uniform(20,w-20)
        for k in range(int(r.integers(1,4))):p=palm(int(r.integers(34,70)),r);g.paste(a,p,x+k*15-12,int(t[int(np.clip(x,0,w-1))])+4)
        for k in range(12):q=int(np.clip(x+r.uniform(-24,24),1,w-2));y=int(t[q])+3;n=int(r.integers(3,8));a[y-n:y,q]=[*H("55AA00" if k%2 else "005500"),255]
    L.append((.42,a));return dict(sky=s,layers=L)
def tombs():
    "a hall of pillars, painted, with fires between them"
    s=blank(320);s[...,3]=255;L=[];w=FW(.14);r=G(3);a=blank(w);a[...,3]=255;Y,X=np.mgrid[:PH,:w];l=.28-abs(Y-90)/190.+noise((PH,w),r,(9,16))*.05
    for x in range(50,w,96):l+=.6*np.exp(-(((X-x)/34.)**2+((Y-108)/38.)**2))
    q=l+(by(PH,w)-.5)*.3;fill(a,q>.16,"550000");fill(a,q>.40,"AA5500");fill(a,q>.72,"FFAA55");L.append((.12,a))
    for f,ww,gap,cols in((.24,16,(52,60),("000000","550000","AA5500","AA5500")),(.44,26,(110,140),("550000","AA5500","FFAA55","FFFFAA"))):
        a=blank(FW(f));w=a.shape[1];r=G(int(f*100));x=r.uniform(0,30);b=by(PH,w)
        while x<w:
            x0=int(x)
            for i in range(ww):
                if x0+i>=w:break
                u=(i+.5)/ww;
                for y in range(PH):
                    fl=6 if y<26 else 0;v=.9-u*.75+(b[y,x0+i]-.5)*.22-(.25 if y%30==29 else 0);a[y,x0+i]=[*H(cols[int(np.clip(v*4,0,3))]),255]
            # bands of colour and signs
            for y0,c in((30,"0055AA"),(34,"AA0000"),(118,"0055AA"),(122,"55AA00")):a[y0:y0+3,x0:x0+ww-2]=[*H(c if f>.3 else darker(H(c)).tobytes().hex().upper()),255]
            box(a,x0-4,30,ww+8,8,cols[1:]);box(a,x0-3,PH,ww+6,12,cols[1:])
            for y0 in range(44,112,9):glyph(a,x0+ww//2-4,y0,r,cols[0] if f>.3 else "000000")
            x+=ww+r.uniform(*gap)
        fill(a,np.mgrid[:PH,:w][0]<16,cols[0]);fill(a,np.mgrid[:PH,:w][0]>172,cols[0]);L.append((f,a))
    return dict(sky=s,layers=L)
GL=["..#..|.###.|#.#.#|..#..|.#.#.","####.|...#.|..#..|.#...|.####","#...#|##.##|#.#.#|#...#|.....",".##..|####.|.####|.##..|.#...","..#..|.#.#.|#...#|.#.#.|..#..","#####|#...#|#.#.#|#...#|#####",".###.|#...#|..#..|..#..|.###.","#....|##...|###..|####.|#####","~","..##.|.#..#|.####|.#...|##..."]
def glyph(a,x,y,r,c,k=None):
    q=GL[int(r.integers(len(GL))) if k is None else k%len(GL)].split("|")
    if len(q)<5:q=["#.#.#","#.#.#",".....","#####","....."]
    for j,l in enumerate(q):
        for i,z in enumerate(l):
            if z=="#" and 0<=x+i<a.shape[1] and 0<=y+j<a.shape[0]:a[y+j,x+i]=[*H(c),255]
def arena():
    s=sky([(0,"0055FF"),(20,"00AAFF"),(44,"55AAFF"),(66,"AAFFFF")],sun=(60,24,11,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[];a=blank(FW(.25));w=a.shape[1]
    for j in range(2):arches(a,-4,64-j*20,w+8,20,("AA5555","FFAA55","FFFFAA"),int(w/17))
    L.append((.2,a));return dict(sky=s,layers=L)
def palace():
    "a garden behind the palace"
    s=sky([(0,"0055FF"),(22,"00AAFF"),(60,"55AAFF"),(92,"AAFFFF"),(122,"FFFFFF")],sun=(236,34,12,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[]
    a,_=city(.14,128,6,(14,26),(14,22),11,[("5555AA","AAAAFF","FFFFFF")],[("5555AA","AAAAFF","FFAAAA")],("005555","55AAAA","55AA55","AAFFAA"),(0,14),2,.3,.3,("5555AA","AAAAFF","FFFFFF"));L.append((.10,a))
    a=blank(FW(.3));w=a.shape[1];r=G(6);t=wave(w,150,5,6);forest(a,t+3,r,(24,52),(12,34),lambda h,r:cypress(max(6,int(h*.26)),h,r) if r.random()<.6 else umbrella(int(h*1.1),h,r));ground(a,t,("005500","55AA00","55AA55","AAFF55"),6,30);L.append((.26,a))
    a=blank(FW(.5));w=a.shape[1];r=G(9);t=np.full(w,166.);x=0
    while x<w:ww=int(r.integers(26,50));hh=int(r.integers(16,26));l=g.leaves(ww,hh,g.crownballs(ww,hh,r,14),g.NEAR,r,outline="005500");g.paste(a,l,x+ww/2,170);x+=ww*.8
    for i in range(w//5):x=int(r.integers(2,w-3));y=int(r.integers(152,168));c=["FF55AA","FFFFFF","FFFF55","FF5555"][int(r.integers(4))];k=a[y:y+2,x:x+2,3]>0;a[y:y+2,x:x+2][k]=[*H(c),255]
    ground(a,t,("005500","55AA00","55AA00","AAFF00"),9,16);L.append((.5,a));return dict(sky=s,layers=L)
B=dict(reef=reef,belly=belly,atsea=atsea,aloft=aloft,desert=desert,tombs=tombs,arena=arena,palace=palace)
