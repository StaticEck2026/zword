"""Backdrops of worlds 2 and 3: snow, frozen sea, vaults; swamp, camp at night, castle at night."""
from land import *;from back1 import FW,billows,above,deep,hall
SNOWP=("0055AA","5555AA","AAAAFF","FFFFFF","FFFFFF")
def snowpine(w,h,r,dark=("005555","005555","00AAAA","AAFFFF","FFFFFF")):
    o=g.pine(w,h,r,dark);m=o[...,3]>0;Y,X=np.mgrid[:h,:w];n=noise((h,w),r,1.1);up=m&~np.roll(m,1,0);s=(X<w*.62)&(n+1.0*(np.roll(m,2,0)==0)>.75)&m&(Y<h*.9);o[s,:3]=H("FFFFFF");s=(n>1.1)&m&(Y<h*.9);o[s,:3]=H("AAFFFF");return o
def forest(a,top,r,hh,gap,mk,seed=0,sort=True):
    w=a.shape[1];x=-10;Q=[]
    while x<w+10:Q.append((top[int(np.clip(x,0,w-1))]+r.uniform(-2,4),x,r.uniform(*hh)));x+=r.uniform(*gap)
    for y,x,h in sorted(Q):g.paste(a,mk(int(h),r),x,y)
def mist(base,amp,cols,seed,w=512,size=16):
    "a bank of mist that drifts and repeats"
    r=G(seed);a=blank(w);Y,X=np.mgrid[:PH,:w];l=np.zeros((PH,w))
    for i in range(int(w/size*2)):
        x,y,q=r.uniform(0,w),base+r.uniform(-amp,amp),size*r.uniform(.6,1.8)
        l+=.8*np.exp(-((((X-x+w/2)%w-w/2)/(q*2.4))**2+((Y-y)/(q*.42))**2))
    l*=1.15/max(l.max(),.01);b=by(PH,w);k=l*.62>b+.12;a[k]=[*H(cols[0]),255];k=l*.40>b+.2;a[k]=[*H(cols[1]),255];return a
def snow():
    s=sky([(0,"0055AA"),(24,"5555FF"),(60,"AAAAFF"),(104,"FFFFFF")],sun=(84,40,11,("FFFFFF","FFFFAA","FFFFFF","AAFFFF")));L=[]
    a=blank(FW(.07));peaks(a,140,(50,96),(44,84),74,("5555AA","AAAAFF","AAAAFF","FFFFFF"),3,snow=(("55AAFF","AAAAFF","FFFFFF","FFFFFF"),.62));L.append((.05,a))
    a=blank(FW(.16));peaks(a,158,(30,72),(36,70),86,("0055AA","5555AA","AAAAFF","AAAAFF"),8,snow=(("5555AA","AAAAFF","FFFFFF","FFFFFF"),.75));r=G(4);t=wave(a.shape[1],146,6,4);b=blank(a.shape[1]);ground(b,t,("5555AA","AAAAFF","FFFFFF","FFFFFF"),4,30);forest(b,t,r,(12,22),(5,16),lambda h,r:snowpine(max(5,int(h*.44)),h,r,("5555AA","5555AA","55AAAA","AAAAFF","FFFFFF")));k=b[...,3]>0;a[k]=b[k];L.append((.14,a))
    a=blank(FW(.34));t=wave(a.shape[1],158,8,6);r=G(7);ground(a,t,("5555AA","AAAAFF","FFFFFF","FFFFFF"),7,26);b=blank(a.shape[1]);forest(b,t+3,r,(26,52),(12,46),lambda h,r:snowpine(int(h*.44),h,r));k=b[...,3]>0;a[k]=b[k]
    for x in(210,640,900):                                # huts under the snow
        if x<a.shape[1]-40:y=int(t[x+14])+4;box(a,x,y,28,14,("550000","AA5500","FFAA55"));fill(a[y-9:y-5],np.ones((4,a.shape[1]),bool)&(abs(np.arange(a.shape[1])[None]-x-9)<2),"FFFF55");[fill(a[y-14-j:y-13-j],np.ones((1,a.shape[1]),bool)&(abs(np.arange(a.shape[1])[None]-x-14)<18-j*1.5),"FFFFFF" if j>1 else "AAFFFF") for j in range(9)]
    L.append((.34,a));a=blank(FW(.6));t=wave(a.shape[1],172,6,9);ground(a,t,("AAAAFF","AAFFFF","FFFFFF","FFFFFF"),9,20);r=G(10);forest(a,t+3,r,(40,84),(60,170),lambda h,r:snowpine(int(h*.46),h,r,("005500","005555","55AA55","AAFFFF","FFFFFF")));L.append((.6,a));return dict(sky=s,layers=L)
def berg(w,h,r):
    S_=np.zeros((h,w),bool);Y,X=np.mgrid[:h,:w];n=int(r.integers(2,4))
    for i in range(n):c=w*(.2+.6*(i+.5)/n);hh=h*r.uniform(.55,1);S_|=(abs(X-c-3*np.sin(Y*.3))<w*r.uniform(.14,.26)*np.clip((Y-(h-hh))/hh,0,2)**.6)&(Y>h-hh)
    S_|=(Y>h-5)&(abs(X-w/2)<w*.48);return ice(S_,r,("0055AA","55AAFF","AAFFFF","FFFFFF","FFFFFF"),9,15,60.,.2)
def icesea():
    s=sky([(0,"5555FF"),(26,"55AAFF"),(62,"AAAAFF"),(96,"AAFFFF"),(118,"FFFFFF")],sun=(210,46,11,("FFFFFF","FFFFAA","FFFFFF","AAFFFF")));L=[]
    a=blank(FW(.05));peaks(a,122,(26,66),(40,80),70,("5555AA","AAAAFF","AAAAFF","FFFFFF"),13,snow=(("5555FF","AAAAFF","FFFFFF","FFFFFF"),.8),foot=122);L.append((.05,a))
    a=blank(FW(.08));sea(a,121,("0055AA","0055FF","5555FF","AAFFFF"),3);L.append((.06,a))
    for f,y,hh,ww,gap,sd in((.14,133,(12,26),(26,54),(50,130),4),(.34,151,(16,44),(40,90),(90,220),5)):
        a=blank(FW(f));r=G(sd);sea(a,y-3,("0000AA","0055AA","0055FF","55AAFF"),sd);x=r.uniform(0,40)
        while x<a.shape[1]:
            w,h=int(r.uniform(*ww)),int(r.uniform(*hh));q=berg(w,h,r);g.paste(a,q,x,y);m=q[::-1].copy();dn(m,m[...,3]>0,1);k=(np.arange(m.shape[0])%2==0)[:,None]&(m[...,3]>0)&(np.arange(m.shape[0])[:,None]<h*.35);m[~k]=0;put(a,m,int(round(x-w/2)),y+1);x+=r.uniform(*gap)
        L.append((f,a))
    return dict(sky=s,layers=L)
def arcade(w,seed,r_,ramp_,y0=34,y1=160,step=(66,96),pw=(15,22),sx=11,sy=7):
    "a row of pillars and round arches"
    r=G(seed);S_=np.ones((PH,w),bool);Y,X=np.mgrid[:PH,:w];x=r.uniform(-40,0)
    while x<w:
        d=r.uniform(*step);p=r.uniform(*pw);c=x+p+(d-p)/2;h=(d-p)/2;S_&=~((abs(X-c)<h)&(Y<y1)&(Y>y0+h-np.sqrt(np.clip(h*h-(X-c)**2,0,None))));x+=d
    S_=N.soften(S_,r,None,1.6,.10,False);return brick(S_,r,ramp_,sx,sy,30.,.35,moss=.5),S_
def dungeon():
    s=blank(320);s[...,3]=255;L=[];w=FW(.12);r=G(3);a=blank(w);a[...,3]=255;Y,X=np.mgrid[:PH,:w];l=.32-abs(Y-84)/170.+noise((PH,w),r,(9,16))*.05
    for x in range(60,w,120):l+=.6*np.exp(-(((X-x)/34.)**2+((Y-78)/30.)**2))
    q=l+(by(PH,w)-.5)*.3;fill(a,q>.24,"000055");fill(a,q>.52,"005555");fill(a,q>.80,"55AA55");L.append((.12,a))
    a,_=arcade(FW(.2),5,None,("000000","000000","005500","005555","005555"),44,150,(44,64),(9,14),8,5);L.append((.2,a));return dict(sky=s,layers=L)
def deadtree(h,r,cols=("000000","000055","005555")):
    "a bare, crooked tree of the swamp"
    w=int(h*1.2);a=np.zeros((h,w,4),"u1")
    def limb(x,y,an,n,t):
        for k in range(int(n)):
            q=max(.6,t*(1-k/n*.75))
            for d in np.arange(-q,q+.4,.6):
                i,j=int(x+d),int(y)
                if 0<=i<w and 0<=j<h:a[j,i]=[*H(cols[2] if d<-q*.35 else cols[1] if d<q*.3 else cols[0]),255]
            x+=np.cos(an);y-=np.sin(an);an+=r.uniform(-.16,.16)
            if k>n*.3 and r.random()<.09 and n>10:limb(x,y,an+r.choice([-1,1])*r.uniform(.5,1.1),n*r.uniform(.35,.6),q*.6)
    limb(w/2,h-1,np.pi/2,h*.78,max(1.2,h*.05));limb(w/2,h*.55,np.pi/2+.7,h*.4,max(.8,h*.03));limb(w/2,h*.45,np.pi/2-.8,h*.42,max(.8,h*.03))
    for i in range(-int(h*.10),int(h*.10)+1):
        if 0<=int(w/2+i)<w:a[h-1-max(0,int(3-abs(i)*.6)):,int(w/2+i)]=[*H(cols[1]),255]
    return a
def swamp():
    s=sky([(0,"000055"),(22,"005555"),(66,"55AAAA"),(100,"AAAA55"),(122,"FFAA55"),(140,"FFFFAA")],sun=(226,118,15,("FFFFAA","FFFF55","FFAA00","FFAA55")));L=[]
    a=blank(FW(.08));peaks(a,142,(12,34),(40,90),80,("005555","5555AA","5555AA","AAAA55"),6,sharp=.8);L.append((.05,a))
    a=blank(FW(.14));w=a.shape[1];r=G(8);t=wave(w,140,4,3);ground(a,t,("000055","005555","005555","55AAAA"),3,30);forest(a,t+2,r,(26,54),(10,40),lambda h,r:deadtree(h,r,("005555","005555","55AAAA")));L.append((.14,a));L.append((.2,mist(140,5,("55AAAA","AAFFAA"),4),.12))
    a=blank(FW(.32));w=a.shape[1];r=G(9);t=wave(w,156,5,5)
    def tr(h,r):
        if r.random()<.45:return deadtree(h,r,("000000","000055","005555"))
        ww=int(h*1.1);return g.tree(ww,h,max(3,int(h*.09)),r,["000055","005555","005500","55AA55","AAAA55"],trunk=("000000","000055","005555","005555","55AAAA"),out="000055",n=16,cr=.55,sx=3.6,sy=3.)
    forest(a,t+4,r,(48,96),(26,90),tr);b=blank(w);sea(b,150,("000055","005555","55AAAA","AAFFAA"),6,166);k=(b[...,3]>0)&(np.arange(PH)[:,None]>t[None]-2);a[k]=b[k];ground(a,t+12,("000000","000055","005500","55AA55"),8,18)
    am=np.zeros((PH,w),"u1")
    for i in range(int(w/2.2)):                          # reeds
        x=int(r.integers(2,w-2));h=int(r.integers(8,24));y=int(t[x]+15);c=("005500","55AA55") if r.random()<.7 else ("555500","AAAA55")
        for k in range(h):
            if 0<=y-k<PH:a[y-k,x]=[*H(c[1] if k>h*.6 else c[0]),255];am[y-k,x]=min(3,int(k/7))
        if r.random()<.35:
            for k in range(5):a[y-h-k+1,x:x+2]=[*H("AA5500" if k<4 else "FFAA55"),255];am[y-h-k+1,x:x+2]=min(3,h//7)
    L.append((.32,a));L.append((.45,mist(162,5,("005555","55AAAA"),7),-.16));return dict(sky=s,layers=L,amt={3:am})
def nightsky(seed=1,mx=236,my=38,r=13,stars=150,stops=[(0,"000000"),(18,"000055"),(92,"0000AA"),(134,"5555AA")]):
    s=sky(stops,stars=stars,seed=seed);Y,X=np.mgrid[:PH,:320];d=np.hypot(X-mx,Y-my);b=by(PH,320);v=s[...,:3];m=(d<r*2.1)&(b>(d/r-1)*.9+.05);v[m]=np.maximum(v[m],H("0000AA"));m=(d<r*1.5)&(b>(d/r-1)*2);v[m]=np.maximum(v[m],H("5555AA"));moon(s,mx,my,r);return s
def camp():
    s=nightsky();L=[]
    a=blank(FW(.08));peaks(a,146,(24,62),(40,84),76,("000055","0000AA","0000AA","5555AA"),4);L.append((.05,a))
    a=blank(FW(.16));w=a.shape[1];r=G(5);t=wave(w,140,6,3);ground(a,t,("000000","000055","005555","5555AA"),3,30);forest(a,t+3,r,(14,30),(6,18),lambda h,r:g.pine(max(5,int(h*.44)),h,r,("000000","000055","000055","005555","5555AA")))
    for i in range(9):                                    # tents with a light inside
        x=int(r.uniform(10,w-20));y=int(t[x])+8;h=int(r.integers(9,14))
        for j in range(h):
            for q in range(-j,j+1):
                if 0<=x+q<w:a[y-h+j,x+q]=[*H("FFAA00" if abs(q)<j*.28 and j>h*.4 else "AAAA55" if q<0 else "555500"),255]
    L.append((.16,a))
    a=blank(FW(.36));w=a.shape[1];r=G(6);t=wave(w,160,7,6)
    forest(a,t+4,r,(44,92),(24,80),lambda h,r:g.tree(int(h*.95),h,max(4,int(h*.10)),r,["000000","000055","0000AA","0055AA","55AAFF"],trunk=("000000","000000","000055","555555","5555AA"),out="000055",n=20,cr=.66,sx=3.8,sy=3.) if r.random()<.7 else g.pine(int(h*.42),h,r,("000000","000055","000055","0055AA","55AAAA")));ground(a,t,("000000","000055","005555","5555AA"),6,24);L.append((.36,a));return dict(sky=s,layers=L)
def castle(a,x,y,w,h,r,cols):
    n=int(r.integers(3,6))
    for i in range(n):
        q=w/n;hh=h*r.uniform(.45,1.);xx=int(x+i*q);box(a,xx,y,int(q)+1,int(hh),cols)
        for k in range(0,int(q)+1,4):box(a,xx+k,y-int(hh)+1,2,3,cols)
        for _ in range(int(hh/9)):
            if r.random()<.6:u,v=int(xx+r.uniform(2,max(3,q-3))),int(y-r.uniform(6,max(7,hh-6)));a[v:v+3,u:u+2]=[*H("FFFF55" if r.random()<.6 else "000000"),255]
def nightcastle():
    s=nightsky(5,70,44,15);L=[];a=blank(FW(.07));peaks(a,150,(30,70),(40,80),80,("000055","0000AA","5555AA","5555AA"),14);r=G(2);[castle(a,x,int(np.argmax(a[:,x+4:x+40,3].min(1)>0))+10,44,44,r,("000000","000055","5555AA")) for x in range(50,a.shape[1]-60,170)];L.append((.05,a))
    a=blank(FW(.2));w=a.shape[1];r=G(9);t=wave(w,144,9,8);forest(a,t+4,r,(18,44),(8,26),lambda h,r:g.pine(max(6,int(h*.42)),h,r,("000000","000055","005500","005555","5555AA")) if r.random()<.6 else g.tree(int(h*.9),h,4,r,["000000","000055","005500","005555","55AA55"],trunk=("000000","000000","000055","000055","5555AA"),out="000055",n=14,cr=.7,sx=3.2,sy=2.6));ground(a,t,("000000","000055","005500","005555"),6,30);L.append((.18,a));L.append((.3,mist(142,6,("000055","5555AA"),5),.10));return dict(sky=s,layers=L)
def thicket():
    "in the middle of a wood at night"
    s=nightsky(8,150,50,14,60,[(0,"000000"),(30,"000055"),(120,"0000AA")]);L=[]
    for f,base,hh,gap,sd,c,tc in((.12,150,(110,170),(16,40),3,["000055","000055","0000AA","5555AA","5555AA"],("000000","000055","000055","0000AA","5555AA")),(.34,170,(130,190),(44,100),4,["000000","000055","0000AA","0055AA","55AAFF"],("000000","000000","000055","5555AA","AAAAFF"))):
        a=blank(FW(f));r=G(sd);t=wave(a.shape[1],base,6,sd);forest(a,t+6,r,hh,gap,lambda h,r:g.tree(int(h*.7),h,max(7,int(h*.085)),r,c,trunk=tc,out=c[0],n=26,cr=.42,sx=4.4,sy=3.4));ground(a,t,("000000","000055","005555","5555AA"),sd,22);L.append((f,a))
    return dict(sky=s,layers=L)
B=dict(snow=snow,icesea=icesea,dungeon=dungeon,swamp=swamp,camp=camp,nightcastle=nightcastle,thicket=thicket)
