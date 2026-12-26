"""Painters for what lies far away: skies, mountains, towns, seas, woods, halls."""
from kit import *
def blank(w):return np.zeros((PH,w,4),"u1")
def wave(w,base,amp,seed,f=.011):
    R_=np.random.RandomState(seed);x=np.arange(w);return base+sum(amp/(i+1)*np.sin(x*(f*(i+1)*(1+.3*R_.rand()))+R_.rand()*6.3) for i in range(4))
def sky(stops,dith=1.,sun=None,stars=0,seed=1):
    "stops: (height, colour) from top to bottom; sun: (x, y, radius, colours from the middle outwards)"
    a=blank(320);Y,X=np.mgrid[:PH,:320];n=noise((PH,320),G(seed),(2,24))*1.6;y=Y+n;c=np.zeros((PH,320),int)
    for i in range(1,len(stops)):
        a0=stops[i][0];c+=(y-a0+(by(PH,320)-.5)*16*dith>0)
    a[...,:3]=np.stack([H(q) for _,q in stops])[c];a[...,3]=255
    if stars:
        r=G(seed+5)
        for i in range(stars):
            x,y=int(r.integers(2,318)),int(r.uniform(0,1)**1.4*120)+2;k=r.random();a[y,x,:3]=H("FFFFFF" if k<.3 else "AAAAFF" if k<.6 else "5555AA")
            if k<.06:
                for d in((0,1),(1,0),(0,-1),(-1,0)):a[y+d[0],x+d[1],:3]=H("5555FF")
    if sun:
        x,y,r,cs=sun;d=np.hypot(X-x,Y-y)+(by(PH,320)-.5)*2.4
        for i,q in reversed(list(enumerate(cs))):a[d<r*(1+i*.34),:3]=H(q)
        d=np.hypot(X-x+.0,Y-y);a[d<r,:3]=H(cs[0])
    return a
def moon(a,x,y,r,cols=("FFFFFF","FFFFAA","AAAA55")):
    Y,X=np.mgrid[:PH,:a.shape[1]];d=np.hypot(X-x,Y-y);n=noise(d.shape,G(3),1.8);l=.75-.30*((X-x)+(Y-y))/r-.35*(n>.9);o=ramp(l,[cols[2],cols[1],cols[0]],(.38,.72),.3);k=d<r;a[k,:3]=o[k];a[k,3]=255
def peaks(a,base,hh,ww,step,cols,seed,snow=None,cuts=(.25,.5,.78),foot=None,sharp=1.):
    "mountains one behind the other; cols dark -> light; snow: (colours, share of the height)"
    r=G(seed);h,w=a.shape[:2];Y,X=np.mgrid[:h,:w].astype(float);x=-r.uniform(0,step);L_=[]
    while x<w+ww[1]:L_.append((x,r.uniform(*hh),r.uniform(*ww)));x+=step*r.uniform(.6,1.4)
    r.shuffle(L_);L_=sorted(L_,key=lambda q:-q[1]);n=noise((h,w),r,(2.2,2.2));n2=noise((h,w),r,(7,5));n3=noise((h,w),r,(1.2,3.5))
    for x,H_,W_ in L_:
        t=(Y-(base-H_))/H_;k=np.clip(t,0,3);half=W_*(k**sharp)*(1+.10*n2)+n*1.2;m=(abs(X-x-n2*2*k)<half)&(t>0)&(Y<h)
        if foot is not None:m&=Y<foot
        ridge=(X-x-n2*5*k+np.sin(Y*.35+x)*2.4*k)/np.maximum(half,1);l=.58-.52*np.tanh(ridge*2.6)+n3*.10+.16*np.sin(ridge*9+Y*.22+n2*1.5)*(k>.12)-.08*k;o=ramp(l,list(cols),cuts,.3);a[m,:3]=o[m];a[m,3]=255
        if snow:
            s=m&(t<snow[1]*(1+.28*n2+.35*np.sin(ridge*7+x)))
            o=ramp(l+.18,list(snow[0]),cuts,.3);a[s,:3]=o[s]
def ground(a,top,cols,seed,depth_=26,cuts=(.25,.5,.8),grain=(1.,2.6)):
    "land seen from the side, light at its edge"
    h,w=a.shape[:2];Y=np.arange(h)[:,None];top=np.asarray(top);k=(Y-top[None])/depth_;m=k>=0;l=.92-k*.75+noise((h,w),G(seed),grain)*.12;o=ramp(l,list(cols),cuts,.4);a[m,:3]=o[m];a[m,3]=255
def sea(a,y0,cols,seed,y1=PH,glint="AAFFFF",glare=None):
    "water to the horizon: narrow lines far away, broad ones near"
    h,w=a.shape[:2];Y,X=np.mgrid[:h,:w].astype(float);r=G(seed);k=np.clip((Y-y0)/60.,0,1);n=np.zeros((h,w));nn=noise((h,w),r,(.45,5));nb=noise((h,w),r,(.9,12));n=nn*(1-k)+nb*k;l=.55+n*.17-.12*k;m=(Y>=y0)&(Y<y1);o=ramp(l,list(cols),(.28,.52,.82),.3);a[m,:3]=o[m];a[m,3]=255
    g_=m&(n>2.0);a[g_,:3]=H(glint)
    if glare:x,ww=glare;q=m&(abs(X-x)<ww*(.4+k))&(n>.3+abs(X-x)/ww);a[q,:3]=H("FFFFFF")
    a[(Y.astype(int)==int(y0)),:3]=H(cols[-1])
def shade(a,m,n=1):dn(a,m&(a[...,3]>0),n)
def cypress(w,h,rng,r=("000000","005500","005500","55AA00","AAFF00"),out="005500"):
    Y,X=np.mgrid[:h,:w].astype(float);t=1-Y/(h-1.);half=(w/2-.6)*np.clip(np.sin(np.pi*np.clip(1-t,0,1)**.75*.93+.0)**.8,0,1)*1.02+noise((h,w),rng,1.)*.5;c=w/2-.5;m=(abs(X-c)<half)&(Y<h*.93);l=.55-(X-c)/w*1.1+noise((h,w),rng,(1.6,.8))*.17;o=g.colour(l,m,list(r),(.12,.34,.58,.84));tr=(abs(X-c)<=max(.6,w*.07))&(Y>=h*.88);o[tr&~m]=[*H("550000"),255];return o
def umbrella(w,h,rng,r=g.SUN,out="005500"):
    "a stone pine: long bare trunk, flat crown"
    a=np.zeros((h,w,4),"u1");ch=max(8,int(h*.36));t=np.zeros((h,w,4),"u1");tw=max(2,w//14)
    for y in range(h):
        x=w/2+np.sin(y*.05)*w*.05
        for i in range(tw):a[y,int(x-tw/2+i)]=[*H("AA5500" if i<tw*.6 else "550000"),255]
        if y<h*.5:
            for s in(-1,1):
                q=int(x+s*(h*.5-y)*.8)
                if 0<=q<w and y>ch*.4:a[y,q]=[*H("550000"),255]
    g.paste(a,g.leaves(w,ch,[(w*q,ch*(.55+.1*rng.uniform(-1,1)),ch*.46) for q in np.linspace(.2,.8,6)]+[(w*.5,ch*.42,ch*.42)],r,rng,3.2,2.4,outline=out,amb=-.12),w/2,ch-1);return a
def palm(h,rng,r=("005500","005500","55AA00","AAFF00"),trunk=("550000","AA5500","FFAA55"),lean=None,span=None):
    "a palm: ringed trunk, eight fronds that hang down"
    s=span or h*.52;w=int(s*2+12);a=np.zeros((h,w,4),"u1");c=w/2;lean=rng.uniform(-.18,.18) if lean is None else lean;top=int(s*.55);tw=max(2.,h*.045)
    for y in range(h-1,top,-1):
        k=(h-y)/h;x=c+lean*h*(k*k-1)*.6;r_=tw*(1.15-.5*k)
        for i in range(int(x-r_),int(x+r_)+1):
            u=(i-x)/r_;v=trunk[2] if u<-.35 else trunk[1] if u<.35 else trunk[0]
            if (y+abs(u)*2)%4<1:v=trunk[0]
            if 0<=i<w:a[y,i]=[*H(v),255]
    for pas in(0,1):
        for i in range(9):
            an=np.pi*(-.06+1.12*i/8.)+rng.uniform(-.1,.1);n=int(s*1.15);nearr=i%2==pas
            if not nearr:continue
            for k in range(n):
                t=k/n;px_=c+np.cos(an)*s*t;py=top-np.sin(an)*s*.62*t+t*t*s*.75;ln=(1-abs(t-.4)*1.25)*s*.24+1
                for j in range(int(ln)):
                    yy,xx=int(py+j),int(px_+(j*.35 if np.cos(an)>0 else -j*.35))
                    if 0<=yy<h and 0<=xx<w and (j<2 or (k+j)%3):a[yy,xx]=[*H(r[3] if j==0 and np.cos(an)<.6 else r[2] if j<2+(pas and k%3==0) else r[1] if (k%3) else r[0]),255]
    for d in(-2,0,2):a[top+1:top+4,int(c+d)]=[*H("AA5500" if d else "FFAA55"),255]
    return a
def box(a,x,y,w,h,cols,r=None,seed=0,ang=0):
    "a plain building block: x left, y bottom; cols dark, middle, light"
    r=G(abs(int(x*7+y))+seed) if r is None else r;x,y,w,h=map(int,(x,y,w,h));yy0,xx0=max(0,y-h),max(0,x);yy1,xx1=min(PH,y),min(a.shape[1],x+w)
    if yy1<=yy0 or xx1<=xx0:return
    Y,X=np.mgrid[yy0:yy1,xx0:xx1];l=.72-.40*((X-x)/max(w,1.))-.10*((Y-(y-h))/max(h,1.))+noise((yy1-yy0,xx1-xx0),r,1.4)*.05;l[:,-max(1,w//6):]-=.28
    b=np.tile(BAY,(PH//4+1,a.shape[1]//4+1))[yy0:yy1,xx0:xx1];a[yy0:yy1,xx0:xx1,:3]=np.stack([H(c) for c in cols])[np.digitize(l+(b-.5)*.2,(.34,.62))];a[yy0:yy1,xx0:xx1,3]=255
def gable(a,x,y,w,h,cols,rows=3):
    "tiled roof in front view, x left, y bottom"
    for j in range(int(h)):
        t=j/h;x0,x1=x+(w/2)*(1-t)*.0+(1-t)*w*.16-2,x+w-(1-t)*w*.16+2;yy=int(y-h+j)
        for i in range(int(x0),int(x1)):
            if 0<=i<a.shape[1] and 0<=yy<PH:a[yy,i]=[*H(cols[0] if j%rows==rows-1 else cols[2] if (i%3==0 and t<.8) else cols[1]),255]
def pediment(a,x,y,w,h,cols):
    for j in range(int(h)):
        t=(j+1)/h
        for i in range(int(x+w/2-w/2*t),int(x+w/2+w/2*t)+1):
            if 0<=i<a.shape[1] and 0<=y-h+j<PH:e=abs(i-(x+w/2))>w/2*t-1.6;a[int(y-h+j),i]=[*H(cols[2] if e and i<x+w/2 or j>h-2 else cols[0] if e else cols[1]),255]
def temple(a,x,y,w,h,cols,n=None):
    "columns under a gable"
    n=n or max(3,w//8);ph=max(4,int(w*.17));sh=max(2,h//14);ch=h-ph-2*sh-1;box(a,x-2,y,w+4,sh,cols);box(a,x-1,y-sh,w+2,sh,cols);dark=darker(H(cols[0]));a[int(y-2*sh-ch):int(y-2*sh),max(0,int(x+1)):int(x+w-1)]=[*dark,255]
    for i in range(n):
        cx=x+1+i*(w-2-3)/(n-1.)
        for k,c in enumerate((cols[2],cols[1],cols[0])):
            if 0<=int(cx)+k<a.shape[1]:a[int(y-2*sh-ch):int(y-2*sh),int(cx)+k]=[*H(c),255]
        a[int(y-2*sh-ch),max(0,int(cx)-1):int(cx)+4]=[*H(cols[2]),255]
    box(a,x-1,y-2*sh-ch,w+2,2,cols);pediment(a,x-2,y-2*sh-ch-2,w+4,ph,cols)
def house(a,x,y,w,h,wall,roof_,r,win="000055",floors=None):
    box(a,x,y,w,h,wall,r);f=floors or max(1,h//13)
    for j in range(f):
        yy=int(y-h+4+j*(h-3)/f)
        for i in range(max(1,w//9)):
            xx=int(x+3+i*(w-5)/max(1,w//9))
            if r.random()<.86:
                for dy in range(4):
                    for dx in range(3):
                        if 0<=xx+dx<a.shape[1] and yy+dy<PH and yy+dy>=0:a[yy+dy,xx+dx]=[*H(win if not(dx==0) else darker(H(wall[1])).tobytes().hex().upper()),255]
    gable(a,x,y-h+1,w,max(4,int(w*.26)),roof_)
def smoke_top(a,x,y):pass
def arches(a,x,y,w,h,cols,n,rows=1,thick=3):
    "an aqueduct"
    box(a,x,y,w,h,cols);Y,X=np.mgrid[:PH,:a.shape[1]];cw=w/n
    for r_ in range(rows):
        b=y-r_*(h/rows);hh=h/rows-thick
        for i in range(n):
            cx=x+(i+.5)*cw;half=cw/2-thick*.6;k=(abs(X-cx+.5)<half)&(Y<b)&(Y>=b-hh+half-np.sqrt(np.clip(half**2-(X-cx+.5)**2,0,None)));a[k]=0
            q=k&~np.roll(k,1,1);a[np.roll(q,-1,1)&~k]=[*H(cols[0]),255]
