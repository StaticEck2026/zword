"""Backdrops of world 4: the Greek coast, caves of gold, sewers, Rome, ruins at dusk."""
from land import *;from back1 import FW;from back2 import forest,mist,arcade,deadtree
import cave
WARM=[(0,"FFAA55"),(12,"FFFF55"),(36,"FFFFAA"),(100,"FFFFFF")]
def city(f,base,amp,hh,ww,seed,walls,roofs,gc,gap,rows=3,big=.14,trees=.3,marble=("AAAAAA","FFFFAA","FFFFFF"),win="000055",aq=None):
    "houses, temples and trees on the slope of a hill"
    a=blank(FW(f));w=a.shape[1];r=G(seed);t=wave(w,base,amp,seed)
    if aq:arches(a,*aq)
    for k in range(rows):
        x=r.uniform(-20,0);up_=(rows-1-k)*hh[0]*.62;ground(a,t-up_+3,gc,seed+k,22)
        while x<w:
            q=r.uniform(*ww);h=r.uniform(*hh);y=t[int(np.clip(x+q/2,0,w-1))]-up_+4;z=r.random();i=int(r.integers(len(walls)))
            if z<big:temple(a,int(x),int(y),int(q*1.5)//2*2+6,int(h*1.05),marble);x+=q*1.5+8
            elif z<big+trees*.6:g.paste(a,cypress(max(5,int(h*.30)),int(h*1.15),r),x+4,y+2);x+=7
            elif z<big+trees:qq=int(h*1.1);g.paste(a,umbrella(qq,int(h*1.05),r),x+qq/2,y+2);x+=qq*.7
            else:house(a,int(x),int(y),int(q),int(h),walls[i],roofs[i%len(roofs)],r,win);x+=q*.92
            x+=r.uniform(*gap)*(r.random()<.5)
    return a,t
def greek():
    s=sky(WARM,sun=(232,58,17,("FFFFFF","FFFFFF","FFFFAA","FFFF55")));L=[]
    a=blank(FW(.05));sea(a,112,("00AAAA","55AAFF","55FFFF","FFFFAA"),3,glare=(232,22));L.append((.03,a))
    a=blank(FW(.10));peaks(a,115,(12,42),(26,56),60,("AA5555","AAAAFF","FFAAAA","FFFFAA"),4,foot=114);r=G(3)
    L.append((.08,a))
    a=blank(FW(.22));w=a.shape[1];r=G(5);t=wave(w,134,8,5);ground(a,t,("555500","AAAA55","FFFF55","FFFFAA"),4,30);forest(a,t+3,r,(12,24),(14,50),lambda h,r:umbrella(int(h*1.2),h,r,("005500","555500","55AA00","AAAA55","FFFF55")));b=blank(w);sea(b,144,("0055AA","00AAAA","55FFFF","AAFFFF"),6);k=(b[...,3]>0)&(np.arange(PH)[:,None]>(t+12+5*np.sin(np.arange(w)*.05))[None]);a[k]=b[k]
    for x in range(30,w-60,230):temple(a,x,int(t[x+20])+6,44,30,("AAAA55","FFFFAA","FFFFFF"))
    L.append((.20,a))
    a=blank(FW(.44));w=a.shape[1];r=G(8);t=wave(w,164,7,7);ground(a,t,("555500","AAAA00","AAAA55","FFFF55"),8,24)
    for i in range(int(w/75)):                             # broken columns, stones
        x=r.uniform(10,w-20);y=t[int(x)]+3;h=int(r.integers(12,44));cx=int(x)
        for j in range(h):
            for q_ in range(-3,4):
                if 0<=cx+q_<w:a[int(y)-j,cx+q_]=[*H("555500" if q_==3 or q_==-3 and j%7==0 else ("FFFFFF","FFFFAA","FFFFAA","AAAA55")[min(3,(q_+3)//2)] if j%9 else "AAAA55"),255]
        if r.random()<.6:box(a,cx-5,int(y)-h+1,11,3,("AAAA55","FFFFAA","FFFFFF"));box(a,cx-4,int(y),9,2,("AAAA55","FFFFAA","FFFFFF"))
    forest(a,t+4,r,(34,70),(70,170),lambda h,r:umbrella(int(h*1.25),h,r) if r.random()<.6 else cypress(int(h*.24),h,r));L.append((.42,a));return dict(sky=s,layers=L)
def goldhall():
    "a wide cave in warm rock, light falls in from above"
    s=blank(320);s[...,3]=255;L=[];w=FW(.12);r=G(3);a=blank(w);a[...,3]=255;Y,X=np.mgrid[:PH,:w];l=.30-abs(Y-92)/190.+noise((PH,w),r,(10,16))*.06
    for x in range(70,w,150):l+=.75*np.exp(-(((X-x-(Y-90)*.25)/26.)**2+((Y-80)/70.)**2))
    q=l+(by(PH,w)-.5)*.3;fill(a,q>.16,"000055");fill(a,q>.40,"005555");fill(a,q>.66,"55AAAA");fill(a,q>.98,"AAAA55");L.append((.12,a))
    for f,sd,cols,ho in((.24,5,("000000","000055","005555","555555","55AAAA"),(36,62)),(.42,6,("000000","550000","555500","AA5500","FFAA55"),(44,74))):
        a=blank(FW(f));w=a.shape[1];Y,X=np.mgrid[:PH,:w];S_=np.ones((PH,w),bool);x=G(sd).uniform(0,30);r=G(sd)
        while x<w+60:q=r.uniform(*ho);cy=r.uniform(76,100);S_&=~((((X-x-q)/q)**2+((Y-cy)/r.uniform(52,72))**2)<1);x+=q*2+r.uniform(8,34)
        S_=N.soften(S_,r,None,2.4,.2,False);b=rock(S_,r,cols,13,10,40.,.25)
        for x in range(3,w-3):                             # stalactites
            ys=np.flatnonzero(~S_[:,x])
            if len(ys) and ys[0]>0 and r.random()<.09:
                n=int(r.integers(4,20))
                for k in range(n):
                    e=max(0,int((1-k/n)*2.2))
                    for d in range(-e,e+1):
                        if 0<=x+d<w and ys[0]+k<PH:b[ys[0]+k,x+d]=[*H(cols[3] if d<0 else cols[2] if d==0 else cols[1]),255]
        L.append((f,b))
    return dict(sky=s,layers=L)
def sewer():
    "vaults with a stream of water far below"
    s=blank(320);s[...,3]=255;L=[];w=FW(.12);r=G(3);a=blank(w);a[...,3]=255;Y,X=np.mgrid[:PH,:w];l=.22-abs(Y-80)/200.+noise((PH,w),r,(9,16))*.05
    for x in range(50,w,110):l+=.6*np.exp(-(((X-x)/30.)**2+((Y-86)/34.)**2))
    q=l+(by(PH,w)-.5)*.3;fill(a,q>.2,"000055");fill(a,q>.5,"5555AA");fill(a,q>.80,"AAAAFF");sea(a,136,("000000","000055","005555","55AAAA"),3);L.append((.12,a))
    a,_=arcade(FW(.24),5,None,("000000","000000","000055","5555AA","5555AA"),40,148,(46,70),(9,15),9,5);b=blank(a.shape[1]);sea(b,150,("000000","000055","005555","55AAAA"),5);k=b[...,3]>0;a[k]=b[k];L.append((.24,a));return dict(sky=s,layers=L)
RW=[("AA5500","FFAA55","FFFFAA"),("AA5555","FFAAAA","FFFFFF"),("AAAA55","FFFFAA","FFFFFF"),("AA5555","FFAA55","FFAAAA")];RR=[("550000","AA0000","FF5555"),("AA0000","FF5500","FFAA55")]
def rome():
    s=sky([(0,"5555FF"),(24,"55AAFF"),(66,"AAAAFF"),(100,"AAFFFF"),(126,"FFFFFF")],sun=(74,34,12,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[]
    a=blank(FW(.08));peaks(a,132,(14,36),(44,90),66,("5555AA","AAAAFF","AAAAFF","AAFFFF"),9,sharp=.8);L.append((.05,a))
    PW=[("5555AA","AAAAFF","FFAAAA"),("5555AA","AAAAFF","FFFFFF")];a,_=city(.14,136,9,(14,26),(12,20),5,PW,[("5555AA","AA5555","FFAAAA")],("5555AA","55AAAA","55AAAA","AAFFAA"),(0,14),3,.16,.24,("5555AA","AAAAFF","FFFFFF"),"5555AA")
    for x in(30,250):                                     # the round theatre on its hill
        for j in range(3):arches(a,x+j*2,114-j*13,86-j*4,13,("5555AA","AAAAFF","FFFFFF"),9)
    L.append((.12,a))
    a,_=city(.28,156,8,(20,38),(16,28),6,RW,RR,("005500","55AA00","55AA55","AAFF55"),(0,20),2,.16,.34,("AAAAAA","FFFFAA","FFFFFF"));L.append((.26,a))
    a,_=city(.5,184,6,(30,54),(24,40),8,RW,RR,("005500","55AA00","55AA00","AAFF00"),(20,110),1,.14,.5);L.append((.48,a));return dict(sky=s,layers=L)
def dusk():
    "the evening behind the windows of the ruins"
    s=sky([(0,"550055"),(24,"AA5555"),(60,"FF5555"),(92,"FFAA55"),(124,"FFFFAA")],sun=(190,108,16,("FFFFFF","FFFFAA","FFFF55","FFAA55")));L=[]
    a=blank(FW(.08));peaks(a,140,(16,46),(36,80),70,("550055","AA5555","AA5555","FFAAAA"),4);L.append((.05,a))
    a=blank(FW(.18));w=a.shape[1];r=G(6);t=wave(w,144,7,6);x=10
    while x<w-60:
        z=r.random()
        if z<.4:temple(a,int(x),int(t[int(x)])+5,int(r.integers(30,50)),int(r.integers(22,34)),("550055","AA5555","FFAA55"));x+=60
        elif z<.7:arches(a,int(x),int(t[int(x)])+5,44,18,("550055","AA5555","FFAA55"),4,2);x+=54
        else:
            for k in range(3):h=int(r.integers(8,30));box(a,int(x)+k*7,int(t[int(x)])+5,4,h,("550000","AA5555","FFAA55"))
            x+=30
        x+=r.uniform(4,40)
    ground(a,t,("000055","550055","555500","AA5500"),4,30);L.append((.16,a))
    a=blank(FW(.36));w=a.shape[1];r=G(9);t=wave(w,160,8,9);forest(a,t+4,r,(30,70),(30,100),lambda h,r:cypress(max(6,int(h*.24)),h,r,("000000","000055","005500","555500","AA5500"),"000000") if r.random()<.5 else deadtree(h,r,("000000","550000","AA5500")));ground(a,t,("000000","000055","555500","AA5500"),9,24);L.append((.34,a));return dict(sky=s,layers=L)
B=dict(greek=greek,goldhall=goldhall,sewer=sewer,rome=rome,dusk=dusk)
