from pnt import *
def rocks(m,R,r,s=22,sy=None,deep=46,lo=.03,light=1.,crustlift=.26):
    "solid rock: big slabs and small stones between them, lit from the upper left, darker the deeper inside, worn and light where one walks on it"
    h,w=m.shape;big=noise(h,w,60,r)>-.05
    A=stones(h,w,s*1.45,r,(sy or s)*1.0,2.6);B=stones(h,w,s*.62,r,(sy or s)*.55,1.6);ia=A[0];q=np.bincount(ia.ravel(),big.ravel().astype(float))/np.maximum(1,np.bincount(ia.ravel()));big=q[ia]>.5
    i=np.where(big,ia,B[0]+ia.max()+1);e,dx,dy=[np.where(big,a,b) for a,b in zip(A[1:],B[1:])];t=r.uniform(-.10,.10,i.max()+1)[i]
    # facets: each stone is broken into two or three planes
    an=r.uniform(0,6.28,i.max()+1)[i];pl=np.cos(an)*dx+np.sin(an)*dy;fac=np.where(pl>.06,np.cos(an-3.9)*.085,-np.cos(an-3.9)*.085)
    b=np.clip(e/4.0,0,1);l=.47+t+fac-(dx*.34+dy*.60)*.50+noise(h,w,3,r)*.05+noise(h,w,46,r)*.09
    l=np.where(e<1.0,.10,l-(1-b)*.12);l=np.where((e>=1)&(e<2.6)&(dx+dy<-.25),l+.13,l)
    c=abs(noise(h,w,11,r,2));l=np.where((c<.026)&(e>2)&big,l-.18,l)
    d=edt(np.pad(m,1,mode="edge"))[1:-1,1:-1];y=np.arange(h)[:,None];above=y-np.maximum.accumulate(np.where(~m,y,-999),0);below=(y-np.maximum.accumulate(np.where(~m[::-1],y,-999),0))[::-1]
    l=l*(.30+.70*np.exp(-np.maximum(d-9,0)/deep))*light
    l+=np.clip(1-(above-1)/(8+3*noise(h,w,12,r)),0,1)*crustlift;l-=np.clip(1-(below-1)/7,0,1)*.20;l=np.where((d<1.5)&(above>2),l-.14,l)
    return np.clip(l,lo,.999),above,below,d
def backwall(h,w,r,holes=.35,s=34,m=None):
    "the wall behind: folds of stone in few dark tones, with openings into the depth; m: the rock in front throws its shadow on it"
    i,e,dx,dy=stones(h,w,s*.7,r,s*1.8,6.);t=r.uniform(-.10,.10,i.max()+1)[i];f=noise(h,w,90,r,2,14)
    j,e2,dx2,dy2=stones(h,w,s*.36,r,s*.55,3.);t2=r.uniform(-.06,.06,j.max()+1)[j]
    l=.42+t+t2-dx*.42-dx2*.16-dy2*.16-dy*.12+f*.15+noise(h,w,3,r)*.05;l=np.where(e<1.1,l-.22,l);l=np.where((e2<.8)&(noise(h,w,30,r)>.0),l-.12,l)
    H=noise(h,w,150,r,3,120)+noise(h,w,7,r)*.05;o=H>holes;d=edt(~o);l=np.where(d<1.6,l+.26,np.where(d<16,l+.10*(1-d/16),l))
    if m is not None:
        q=gauss(np.roll(np.roll(m,7,0),4,1).astype(float),4);l=l-q*.26
    return np.clip(l,.03,.99),o
def far(w,h,R,r,glow=()):
    "the depth of the cave: halls behind halls, each row fainter; repeats sideways"
    X=np.arange(w);Y,_=np.mgrid[:h,:w];c=np.zeros((h,w,3),"u1");wrap=lambda a:np.concatenate([a[:,:w]*(1-np.clip((X-(w-90))/90,0,1))+a[:,w:2*w]*0+np.roll(a[:,:w],0,1)*0],1)
    def lin(k,s,a):                                        # a line that closes on itself
        o=np.zeros(w)
        for j in range(1,14):o+=r.normal()*np.sin(2*np.pi*j*X/w+r.uniform(0,6.3))*np.exp(-((j-k)/k)**2)
        return o/(abs(o).max()+.01)*a
    v=np.clip(1-abs(Y/h-.52)*1.7,0,1)*.38+.42
    for gx,gy,gr in glow:
        q=np.minimum(abs(X-gx*w),w-abs(X-gx*w));v=np.maximum(v,.36+.62*np.exp(-((q/gr)**2+((Y-gy*h)/(gr*.75))**2)))
    c[:]=tone(np.clip(v,0,.995),R)
    N=len(R)
    for k,(tp,bt,am,col) in enumerate(((.20,.74,.12,.56),(.15,.82,.13,.38),(.08,.92,.12,.20))):
        a=lin(3+k,0,1);b=lin(4+k,0,1);top=h*tp+a*h*am;bot=h*bt+b*h*am*.8
        for _ in range(9+5*k):                             # columns, stalactites and what grows towards them
            x=r.integers(0,w);ww=r.uniform(5,16)*(1+.35*k);d=np.minimum(abs(X-x),w-abs(X-x));u=r.random()
            if u<.42:top=np.maximum(top,np.where(d<ww,h*tp+np.clip(1-d/ww,0,1)**1.7*h*r.uniform(.2,.42),0))
            elif u<.75:bot=np.minimum(bot,np.where(d<ww,h*bt-np.clip(1-d/ww,0,1)**1.7*h*r.uniform(.14,.30),h))
            else:
                n=d<ww*.7;top=np.where(n,h*.45+4,top);bot=np.where(n,h*.45,bot);top=np.where(~n&(d<ww*1.7),np.maximum(top,h*tp+h*.2*(1-(d-ww*.7)/ww)),top);bot=np.where(~n&(d<ww*1.7),np.minimum(bot,h*bt-h*.14*(1-(d-ww*.7)/ww)),bot)
        j=r.integers(-1,2,w//3+1).repeat(3)[:w];m=(Y<top+j)|(Y>bot+j);e=edt(np.pad(m,((0,0),(40,40)),mode="wrap"))[:,40:-40]
        gx=np.roll(e,1,1)-np.roll(e,-1,1);l=col-.10*np.clip(e/26,0,1)-gx*.045+(e<1.5)*.09
        fold=np.zeros(w)
        for q in range(5):fold+=np.sin(2*np.pi*X*(17+q*9)/w+r.uniform(0,6.3))
        l+=fold*.012*(e>2);t=tone(np.clip(l,0,.99),R,dith=.7);c[m]=t[m]
    return c
SPIKE="""
......1.......
......2.......
.....12.......
.....23.......
.....23.......
....1234......
....1233......
....2334......
...12344......
...12334......
...22344......
..123345......
..123345......
"""
def lava(p,m,r,R):
    "a bed of glowing rock with crusts floating on it"
    h,w=m.shape;ys=np.flatnonzero(m.any(1))
    i,e,dx,dy=stones(h,w,17,r,9,2.5);t=r.uniform(-.1,.1,i.max()+1)[i];hot=e<3.4+noise(h,w,9,r)*2;l=np.where(hot,.98-e*.10,.30+t-dy*.35-dx*.1);p.set(m,tone(np.clip(l,.03,.99),R))
def crystals(p,at,r,R,n=6,size=1.):
    "a cluster of glassy points growing up from the ground"
    x0,y0=at
    for a,l,b in sorted([(r.uniform(-.75,.75),r.uniform(8,24)*size,r.uniform(2.2,4.2)*size) for _ in range(n)],key=lambda q:-abs(q[0])):
        x1=x0+a*15*size;tx,ty=x1+np.sin(a)*l,y0-np.cos(a)*l;H=int(y0-ty)+8
        yy,xx=np.mgrid[int(ty)-2:y0+3,int(min(x1,tx)-b-3):int(max(x1,tx)+b+4)]
        k=((yy-ty)*(y0-ty)+(xx-tx)*(x1-tx))/((y0-ty)**2+(x1-tx)**2+.01);s=((xx-tx)*(y0-ty)-(yy-ty)*(x1-tx))/np.hypot(y0-ty,x1-tx)
        bb=np.minimum(b,(k*l)*.8);m=(abs(s)<bb)&(k>0)&(yy<y0+2);q=s/np.maximum(bb,.5);t=np.where(q<-.35,.80,np.where(q<.25,.58,.30))-(k*.30)+(abs(q+.35)<.18)*.22
        ok=(yy>=0)&(yy<p.h)&(xx>=0)&(xx<p.w)&m;p.c[yy[ok],xx[ok]]=R[np.clip((t[ok]*len(R)).astype(int),0,len(R)-1)];p.a[yy[ok],xx[ok]]=True
def spikes(p,k4,r,R,B,up=True):
    "sharp stone teeth standing on a dark bed; k4: cells"
    lab,n=label(k4)
    for j,o in enumerate(find_objects(lab),1):
        y0,y1,x0,x1=o[0].start*8,o[0].stop*8,o[1].start*8,o[1].stop*8;h,w=y1-y0,x1-x0;Y,X=np.mgrid[:h,:w]
        L=np.zeros((h,w))-1
        for lay,(d,sh) in enumerate(((7,.62),(9,.95))):
            for x in np.arange(-2 if lay else 2,w+4,d):
                x=x+r.uniform(-1.5,1.5);H=r.uniform(.62,1.02)*min(h,22)*(1 if lay else .8);b=r.uniform(3.2,4.8);tx=x+r.uniform(-2,2);top=h-H-3
                k=np.clip((Y-top)/(H+3),0,1);c=tx+(x-tx)*k;s=(X-c)/np.maximum(b*k,.35);q=(abs(s)<1)&(Y>=top);v=np.where(s<-.2,.92,np.where(s<.35,.62,.34))*sh-(k**2)*.35+.03;L=np.where(q,v,L)
        i=(Y>h-5-noise(h,w,5,r)*2);L=np.where(i&(L<.35),.2-.03*(Y-h+5),L);m=np.zeros((p.h,p.w),bool);m[y0:y1,x0:x1]=L>=0;t=np.zeros((p.h,p.w));t[y0:y1,x0:x1]=np.clip(L,0,.99);p.set(m,tone(t,R,dith=.35))
def moss(p,m,r,R,cover=.0,long=7):
    "a coat of moss on the ledges, hanging over their edges in strands"
    h,w=m.shape;y=np.arange(h)[:,None];above=y-np.maximum.accumulate(np.where(~m,y,-999),0);n=noise(1,w,34,r,2)[0]+cover;L=np.clip(3+n*7+noise(1,w,1.6,r)[0]*3.4,0,long+8);k=m&(above<=L)&(n>-.1)&(above<60);v=.86-above/np.maximum(L,1)*.62+noise(h,w,2,r)*.10;p.set(k,tone(np.clip(v,.02,.99),R,dith=.4));return k
def grass(r,n,R,hh=(4,10)):
    "tufts that move in the draught, as separate small pictures"
    o=[]
    for _ in range(n):
        w=int(r.integers(7,13));H=hh[1]+2;f=[]
        B=[(r.uniform(1,w-2),r.uniform(*hh),r.uniform(-2.5,2.5),r.uniform(.4,.95)) for _ in range(w)]
        for t in range(4):
            a=np.zeros((H,w+6,4),"u1")
            for x,l,b,c in B:
                for j in range(int(l)):q=j/l;xx=int(x+3+b*q*q+(t-1.5)*.8*q*q);a[H-1-j,min(w+5,max(0,xx))]=[*R[int(np.clip((.25+c*.6*q+.1)*len(R),0,len(R)-1))],255]
            f.append(a)
        o.append(f)
    return o
