"""Backdrops of world 1: sea coast, sea bed, cave hall, harbour town, sky above the clouds."""
from land import *;import cave
FW=lambda f,W=2304:int((W-320)*f)+328
DAY=[(0,"00AAFF"),(26,"55AAFF"),(74,"AAFFFF"),(112,"FFFFFF")]
def coast():
    s=sky(DAY,sun=(248,34,13,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[]
    a=blank(FW(.06));sea(a,104,("0055AA","0055FF","00AAFF","55AAFF"),3,glare=(248,16));L.append((.03,a))
    a=blank(FW(.10));peaks(a,107,(14,40),(24,52),62,("5555AA","55AAFF","AAAAFF","AAFFFF"),4,foot=106);L.append((.07,a))
    a=blank(FW(.20));r=G(5);peaks(a,128,(18,46),(16,32),110,("005555","5555AA","AAAA55","FFFFAA"),6,foot=128,sharp=.62)
    for x in range(20,a.shape[1],9):
        if a[118,x,3] and r.random()<.6:y=int(np.flatnonzero(a[:,x,3])[0]);q=int(r.integers(5,10));g.paste(a,g.leaves(int(q*1.8),q,g.crownballs(int(q*1.8),q+3,r,7),g.FAR3,r,2.6,2.,outline="005555"),x,y+3)
    b=blank(a.shape[1]);sea(b,127,("0000AA","0055AA","0055FF","55AAFF"),7);k=b[...,3]>0;a[k]=b[k]
    for x in np.flatnonzero(a[126,:,3]):                  # surf around the rocks
        if r.random()<.75:a[127+int(r.integers(0,2)),x]=[*H("FFFFFF" if r.random()<.6 else "AAFFFF"),255]
    L.append((.18,a))
    a=blank(FW(.42));b=wave(a.shape[1],158,7,9);ground(a,b,("000055","005555","5555AA","AAAAFF"),10,22);r=G(11);x=0
    S_=np.arange(PH)[:,None]>=b[None];
    while x<a.shape[1]:
        w=r.uniform(26,60);h=r.uniform(16,64);Y,X=np.mgrid[:PH,:a.shape[1]];S_|=(abs(X-x-6*np.sin(Y*.06+x))<w/2*np.clip(1.15-(b[min(int(x),len(b)-1)]-Y)/h*.75,0,2))&(Y>b[min(int(x),len(b)-1)]-h);x+=w+r.uniform(50,150)
    S_=N.soften(S_,r,None,2.,.2,False);o=rock(S_,r,("000055","005555","5555AA","AAAAFF","FFFFFF"),13,10,40.,.4);k=o[...,3]>0;a[k]=o[k]
    for x in range(0,a.shape[1]):
        y=np.flatnonzero(S_[:,x])
        if len(y):
            for q in range(int(r.integers(1,4))):a[min(PH-1,y[0]+q),x]=[*H("AAFF55" if q==0 else "55AA55"),255]
    L.append((.42,a));return dict(sky=s,layers=L)
def deep():
    "under water: beams of light, reefs that fade into the blue"
    a=blank(320);Y,X=np.mgrid[:PH,:320];n=noise((PH,320),G(1),(5,26))*3;c=sum((Y+n-t+(by(PH,320)-.5)*22>0).astype(int) for t in(34,78,122,164));a[...,:3]=np.stack([H(q) for q in("55FFFF","00AAFF","0055FF","0055AA","000055")])[c];a[...,3]=255;L=[]
    b=blank(FW(.12));w=b.shape[1];r=G(2);S_=np.arange(PH)[:,None]>=wave(w,128,12,3)[None];b[...,:3]=ramp(.5+noise((PH,w),r,(5,3))*.2-(np.mgrid[:PH,:w][0]-120)/90.,("0000AA","0055AA","0055FF","00AAFF"),(.2,.5,.8),.5);b[...,3]=255*S_;L.append((.12,b))
    b=blank(FW(.30));w=b.shape[1];t=wave(w,150,10,5);S_=np.arange(PH)[:,None]>=t[None];Y,X=np.mgrid[:PH,:w];x=10
    while x<w:
        q=r.uniform(18,40);h=r.uniform(24,80);y0=t[min(int(x),w-1)];S_|=(abs(X-x-7*np.sin(Y*.05+x))<q/2*np.clip(1.2-(y0-Y)/h*.7,0,2))&(Y>y0-h);x+=q+r.uniform(60,170)
    S_=N.soften(S_,r,None,2.4,.2,False);b=rock(S_,r,("000055","0000AA","0055AA","0055FF","00AAFF"),12,10,30.,.4)
    for x in range(4,w-4,3):                              # coral and weed
        y=np.flatnonzero(S_[:,x])
        if len(y) and r.random()<.55:
            y=int(y[0]);c=("005555","00AAAA") if r.random()<.6 else ("5500AA","AA55FF") if r.random()<.5 else ("AA0055","FF55AA");h=int(r.integers(5,26 if c[0]=="005555" else 9));q=x
            for k in range(h):
                q+=int(round(np.sin(k*.35+x)*.6));
                if 0<=q<w-1 and y-k>0:b[y-k,q]=[*H(c[1]),255];b[y-k,q+1]=[*H(c[0]),255]
    L.append((.30,b));return dict(sky=a,layers=L)
def hall():
    s=blank(320);s[...,3]=255;return dict(sky=s,layers=[(.12,cave.far(FW(.12),311)),(.38,cave.mid(FW(.38),312)[0])])
def town(night=False):
    "a harbour town on hills"
    s=sky(DAY,sun=(70,30,12,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[]
    a=blank(FW(.06));sea(a,112,("0055AA","0055FF","00AAFF","55AAFF"),3);L.append((.03,a));a=blank(FW(.10));peaks(a,116,(22,58),(30,66),60,("5555AA","AAAAFF","AAAAFF","AAFFFF"),14,foot=115);L.append((.08,a))
    def quarter(f,base,amp,hh,ww,seed,walls,roofs,green,gap,edge,big=.12):
        a=blank(FW(f));w=a.shape[1];r=G(seed);t=wave(w,base,amp,seed);Q=[]
        x=0
        while x<w:
            k=r.random();q=r.uniform(*ww)
            if k<big:Q.append(("t",x,q*1.5,r.uniform(*hh)*1.05));x+=q*1.5
            elif k<.30:Q.append(("c",x,0,r.uniform(*hh)*1.2));x+=5
            elif k<.40:Q.append(("u",x,q*1.2,r.uniform(*hh)*1.1));x+=q*.7
            else:Q.append(("h",x,q,r.uniform(*hh)));x+=q*.86
            x+=r.uniform(*gap)*(r.random()<.35)
        r.shuffle(Q)
        for y_ in(-hh[0]*.75,-hh[0]*.3,0):
            for i,(k,x,q,h) in enumerate(Q):
                if i%3!={-hh[0]*.75:0,-hh[0]*.3:1,0:2}[y_]:continue
                y=t[int(np.clip(x+q/2,0,w-1))]+y_+4;W_=walls[i%len(walls)]
                if k=="h":house(a,x,y,int(q),int(h),W_,roofs,r)
                elif k=="t":temple(a,x,y,int(q),int(h),walls[0])
                elif k=="c":g.paste(a,cypress(max(5,int(h*.26)),int(h),r,green),x,y)
                else:g.paste(a,umbrella(int(q)+8,int(h),r,[green[1],green[1],green[2],green[3],green[4]],green[0]),x+q/2,y)
        b=blank(w);ground(b,t+1,edge,seed,26);k=b[...,3]>0;a[k]=b[k];return a,t
    w1=[("AAAAFF","AAFFFF","FFFFFF"),("AAAA55","FFFFAA","FFFFFF"),("AA5555","FFAAAA","FFFFFF")]
    a,_=quarter(.2,132,6,(14,28),(12,24),21,w1,("AA5555","FF5555","FFAAAA"),("005555","005555","55AA55","55AA55","AAFF55"),(4,16),("005555","55AA55","55AA55","AAFF55"));arches(a,90,122,120,30,("AAAA55","FFFFAA","FFFFFF"),9);L.append((.2,a))
    w2=[("AA5500","FFAA55","FFFFAA"),("AAAA55","FFFFAA","FFFFFF"),("AAAAAA","FFFFFF","FFFFFF"),("AA5555","FFAA55","FFFFAA")]
    a,_=quarter(.42,168,6,(26,54),(24,44),22,w2,("550000","AA0000","FF5500"),("000000","005500","005500","55AA00","AAFF00"),(10,40),("005500","55AA00","55AA00","AAFF00"));L.append((.42,a));return dict(sky=s,layers=L)
def billows(w,balls,cols,r,cuts=(-.25,.10,.40,.66)):
    "heaps of cloud, repeated after w dots"
    Y,X=np.mgrid[:PH,:w].astype(float);l=np.full((PH,w),np.nan);balls.sort(key=lambda b:b[1]);n=noise((PH,w),r,2.)*.10
    for x,y,q in balls:
        dx=((X-x+w/2)%w-w/2)/q;dy=(Y-y)/(q*.72);k=(dx+n)**2+(dy+n)**2;i=k<1;v=dx*-.45+dy*-.80+np.sqrt(np.clip(1-k,0,1))*.55-.22*np.clip(dy,0,1);l[i]=v[i]
    m=~np.isnan(l);o=ramp(np.nan_to_num(l)+n*.3,list(cols),cuts,.3);return rgba(o,m)
def above():
    "high up, over a sea of clouds"
    s=sky([(0,"0055FF"),(22,"00AAFF"),(66,"55AAFF"),(112,"AAFFFF"),(146,"FFFFFF")],sun=(230,42,14,("FFFFFF","FFFFAA","FFFF55","FFFFAA")));L=[]
    def bank(base,amp,seed,cols,size):
        r=G(seed);n=int(1024/size*3.2);B_=[]
        for i in range(n):q=size*r.uniform(.35,1);B_.append((r.uniform(0,1024),base+r.uniform(-amp,amp)+(size-q)*.2,q))
        for i in range(n*2):q=size*r.uniform(.4,.9);B_.append((r.uniform(0,1024),base+size*.55+r.uniform(0,PH-base),q))
        return billows(1024,B_,cols,r)
    L.append((.05,bank(128,5,1,("5555FF","55AAFF","AAAAFF","AAFFFF","FFFFFF"),15),.05));L.append((.16,bank(147,6,2,("5555FF","AAAAFF","AAFFFF","FFFFFF","FFFFFF"),22),.14));L.append((.40,bank(168,6,3,("5555FF","AAAAFF","AAFFFF","FFFFFF","FFFFFF"),32),.34));return dict(sky=s,layers=L)
B={"coast":coast,"deep":deep,"hall":hall,"town":town,"above":above}
