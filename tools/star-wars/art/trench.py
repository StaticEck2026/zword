"""The surface of the battle station and its trenches, from above: level 18. Heights first, then the light of a low sun."""
from desert import *
def greeble(H,M,k,z0,r,mats,cell=8,deep=1.,busy=1.):
    "covers k (dots) with plates and machines of many heights; M: which colours"
    h,w=k.shape;gh,gw=h//cell,w//cell;free=np.ones((gh,gw),bool);kc=k[:gh*cell,:gw*cell].reshape(gh,cell,gw,cell).any((1,3));free&=kc;S_=((6,4),(4,4),(4,2),(2,4),(3,3),(3,2),(2,3),(2,2),(4,1),(1,4),(2,1),(1,2),(1,1));P=np.array([.05,.06,.10,.09,.08,.10,.10,.14,.08,.08,.06,.05,.01]);P/=P.sum();pick=r.choice(len(S_),60000,p=P);n=0;out=[]
    for y in range(gh):
        for x in range(gw):
            if not free[y,x]:continue
            for t in range(5):
                a,b=S_[pick[n%60000]] if t<4 else (1,1);n+=1
                if y+b<=gh and x+a<=gw and free[y:y+b,x:x+a].all():break
            free[y:y+b,x:x+a]=False;out.append((x*cell,y*cell,a*cell,b*cell))
    for X,Y,W,L in out:
        z=z0+abs(r.normal(0,1.5))*deep;q=np.full((L,W),z);q[0]=q[-1]=z0-2.;q[:,0]=q[:,-1]=z0-2.;m=np.full((L,W),mats[int(len(mats)*r.random()**1.7)]);u=r.random();v,x_=np.mgrid[:L,:W];ins=(v>2)&(v<L-3)&(x_>2)&(x_<W-3)
        if u<.17*busy:                                                   # ribs
            if W>=L:q=np.where(ins&(x_%4<2),q+1.8,q)
            else:q=np.where(ins&(v%4<2),q+1.8,q)
        elif u<.30*busy and min(W,L)>=16:                                # a tank with a round lid
            cx,cy,R=W/2-.5,L/2-.5,min(W,L)/2-3.5;d=np.hypot(x_-cx,v-cy);q=np.where(d<R,q+1.5+2.6*np.sqrt(np.clip(1-(d/R)**2,0,1)),q);q=np.where(d<R*.4,q-1.2,q);m=np.where(d<R,mats[int(r.integers(len(mats)))],m)
        elif u<.44*busy:                                                 # pads
            c=8 if min(W,L)>=16 else 6;q=np.where(ins&(x_%c>1)&(v%c>1),q+2.2,q);q=np.where(ins&(x_%c>3)&(v%c>3)&(c==8)&(x_%c<7)&(v%c<7),q-1.6,q)
        elif u<.60*busy:                                                 # pipes across
            if W>L:t=(v-1)%7;q=np.where((v>1)&(v<L-2),z0+3.5*np.sqrt(np.clip(1-((t-3)/3.2)**2,0,1)),q);q=np.where((x_%16<2)&(v>1)&(v<L-2),q+1,q)
            else:t=(x_-1)%7;q=np.where((x_>1)&(x_<W-2),z0+3.5*np.sqrt(np.clip(1-((t-3)/3.2)**2,0,1)),q);q=np.where((v%16<2)&(x_>1)&(x_<W-2),q+1,q)
        elif u<.74*busy and min(W,L)>=16:                                # a tower block on the plate
            a,b=int(r.integers(4,W//2)),int(r.integers(4,L//2));c,d=int(r.integers(6,W-a)) if W-a>6 else 4,int(r.integers(6,L-b)) if L-b>6 else 4;q[b:b+d,a:a+c]+=3.5+4*r.random();q[b+2:b+d-2,a+2:a+c-2]+=1.;m[b:b+d,a:a+c]=mats[int(r.integers(len(mats)))]
        elif u<.86*busy and min(W,L)>=16:q[4:-4,4:-4]-=2.6;q[6:-6,6:-6]+=1.4
        H[Y:Y+L,X:X+W]=np.where(k[Y:Y+L,X:X+W],q,H[Y:Y+L,X:X+W]);M[Y:Y+L,X:X+W]=np.where(k[Y:Y+L,X:X+W],m,M[Y:Y+L,X:X+W])
    return out
def trench():
    L=lev(18);m=L["m"];h,w=m.shape;h,w=h*32,w*32;r=G(18);Y,X=np.mgrid[:h,:w];B=lambda *b:np.isin(m,b);u=X%32;v=Y%32;b_=up32(m)
    full_=(b_>=1)&(b_<=0x0d);sur=full_|((b_==0x11)&(u>v))|(((b_==0x12)|(b_==0x13))&(u+v<31))|((b_==0x1e)&(u<=v))
    sur=full_|((b_==0x11)&(u<v+0)&False)|sur
    sur&=~((b_==0x1e)|(b_==0x20)|(b_==0x11));im=L["im"].astype(int);gray=(im.max(2)-im.min(2)<60)&(im.max(2)>90)
    # which half of a slanted block is high: the one with more light grey
    for c in(0x11,0x12,0x1e,0x20):
        ys,xs=np.argwhere(m==c)[0];q=gray[ys*32:ys*32+32,xs*32:xs*32+32];vv,uu=np.mgrid[:32,:32];hv=[(uu>vv),(uu<vv),(uu+vv<31),(uu+vv>31)];best=max(range(4),key=lambda i:q[hv[i]].mean());sel=b_==c;t=[u>=v,u<=v,u+v<=31,u+v>=31][best];sur=np.where(sel,t,sur)
    bridge=B(0x0e);H=np.zeros((h,w));M=np.zeros((h,w),"u1");flo=~sur
    # the floor: long pipes and rails, machines between them
    greeble(H,M,flo,2.,r,(8,8,9,10),8,.8,.9)
    x=0
    while x<w:
        W=int(r.integers(5,13))
        if r.random()<.42:
            y=0
            while y<h:
                L_=int(r.integers(90,520))
                if r.random()<.62:
                    t=(np.arange(W)-(W-1)/2)/(W/2);z=3.5+4.5*np.sqrt(np.clip(1-t*t,0,1));q=np.tile(z,(min(L_,h-y),1));yy=np.arange(q.shape[0])[:,None];q=np.where(yy%40<4,q+1.4,q);q=np.where((yy%40>=4)&(yy%40<5),q-1,q);s=(slice(y,y+q.shape[0]),slice(x,x+W));q=q[:,:w-x];ok=flo[s];H[s]=np.where(ok,q,H[s]);M[s]=np.where(ok,8+int(r.integers(3)),M[s])
                y+=L_+int(r.integers(8,60))
        x+=W+int(r.integers(3,14))
    SUR=34.;greeble(H,M,sur,SUR,r,(0,0,1,2,0,0,2,1,3),8,1.,1.)
    # a strong rim along the edges
    e=edt(sur);rim=(e>0)&(e<=5);H=np.where(rim,SUR+3-.0*(e<2),H);H=np.where((e>5)&(e<=6.5),SUR-2,H);M=np.where(rim,1,M)
    e2=edt(flo);foot=(e2>0)&(e2<=3);H=np.where(foot,5,H)
    lights=[]
    for y,x in np.argwhere(bridge):
        s=(slice(y*32+3,y*32+29),slice(x*32,x*32+32));vv,uu=np.mgrid[:26,:32];z=np.full((26,32),30.);z=np.where((vv<4)|(vv>21),34.,z);z=np.where((vv>5)&(vv<20)&(uu%8<2),32.5,z);z=np.where((vv>10)&(vv<15),31.+2.5*np.sqrt(np.clip(1-((vv-12.5)/2.5)**2,0,1)),z);H[s]=z;M[s]=np.where((vv<4)|(vv>21),4,1);[lights.append((x*32+a,y*32+15,"tipy")) for a in(8,24)]
    def put(x,y,W,L_,z,m_,rnd=0):
        s=(slice(max(0,y),y+L_),slice(max(0,x),x+W));vv,uu=np.mgrid[:H[s].shape[0],:H[s].shape[1]];q=np.full(vv.shape,float(z))
        if rnd==1:q=z-7+7*np.sqrt(np.clip(1-((uu-(W-1)/2)/(W/2))**2,0,1))
        if rnd==2:d=np.hypot(uu-(W-1)/2,vv-(L_-1)/2)/(W/2);q=np.where(d<1,z-6+6*np.sqrt(np.clip(1-d*d,0,1)),H[s]);M[s]=np.where(d<1,m_,M[s])
        elif rnd==3:q=z-abs(uu-(W-1)/2)*.28;q=np.where(uu%5<2,q+1.6,q);M[s]=m_
        else:M[s]=m_
        H[s]=q
    for y,x in np.argwhere(B(0x0f)):                                     # guns that stand in the trench
        X0,Y0=x*32+16,y*32
        put(X0-8,Y0+42,48,20,16,4,3);put(X0+4,Y0+38,24,20,22,5);put(X0+8,Y0+8,16,40,34,5,1);put(X0+10,Y0,12,13,37,1,1);put(X0+10,Y0+26,12,4,37,4);lights.append((X0+15,Y0+16,"tip"))
    for y,x in np.argwhere(B(0x0a)):                                     # and those on the surface
        X0,Y0=x*32,y*32
        if y+1<m.shape[0] and m[y+1,x]!=0x0b:continue
        put(X0-1,Y0+34,24,28,SUR+6,5);put(X0+2,Y0+38,18,20,SUR+13,5);put(X0+7,Y0+10,3,30,SUR+18,1,1);put(X0+14,Y0+10,3,30,SUR+18,1,1);put(X0,Y0-2,22,22,SUR+17,1,2);put(X0+6,Y0+4,10,10,SUR+20,4,2);put(X0+5,Y0+44,12,3,SUR+15,4);lights.append((X0+10,Y0+52,"tip"))
    # the opening that all this is about
    cx,cy=9*32,28*32;d=np.maximum(np.maximum(abs(X-cx),abs(Y-cy)),(abs(X-cx)+abs(Y-cy))*.72);a=(d<58);H=np.where(a,10,H);M=np.where(a,9,M);H=np.where((d<54)&(d>=44),14+((np.arctan2(Y-cy,X-cx)*12/np.pi)%1<.7)*1.6,H);H=np.where((d<44)&(d>=30),12+(d.astype(int)%4<2)*1.5,H);H=np.where((d<30)&(d>=26),18,H);M=np.where((d<30)&(d>=26),4,M);H=np.where(d<26,2+np.clip(26-d,0,26)*-.0,H);M=np.where(d<26,11,M)
    for q in(-13,0,13):H=np.where((d<26)&(abs(X-cx-q)<1.5),6,H)
    for i in(0,1):put(8*32+1+16*i,31*32+4,15,15,14,9,2)
    # light
    sh=march(H,44,.95);gy,gx=np.gradient(gauss(H,.45));sun=np.array([-.62,-.52,.62]);sun/=np.linalg.norm(sun);nl=1/np.sqrt((gx*gx+gy*gy)*.30+1);lam=(-gx*.55*sun[0]-gy*.55*sun[1]+sun[2])*nl;ao=np.clip((gauss(H,7)-H)*.020,-.08,.22)+np.clip((gauss(H,2.2)-H)*.035,-.08,.14)
    gr=noise(h,w,90,r,3)*.06+noise(h,w,12,r,2)*.03+noise(h,w,3,r)*.02;l=.06+lam*.80-ao+gr;s1=np.clip(sh/2.,0,1);l=l-s1*(.26+.18*np.clip(l-.4,0,1));l=np.where(H<20,l-.05,l)
    RR=[ramp("0a0c14","20242e","3e444e","626a72","8c9498","b4babc","dce0dc","fbfbf4",n=15),ramp("0c0e16","282e3a","4c5662","78848e","a4b0b6","ccd6d8","f4f8f8",n=15),ramp("0c0c12","26262c","464448","6c6864","948e84","bcb4a4","e8e0cc",n=15),ramp("0e0a0e","2a1e22","4c3634","705248","967464","bc9c88",n=13),ramp("140e06","483810","8c701c","c8a838","f0dc70","fffcc8",n=12),ramp("081008","1c3018","345428","5c8040","90ac60","ccdc98",n=12),None,None,ramp("04060e","0c1428","182844","2a4268","44648c","7494b4","b4d4e4",n=14),ramp("04060c","101624","222c3e","3a485c","5c6e80","8ea0ac","ccdce0",n=14),ramp("060410","161228","282448","403c70","645e9c","9c98c8",n=13),ramp("000004","040818","0c1c40","1c4488","50a0f0","c0f0ff",n=12)]
    p=Pic(w,h);p.a[:]=True;l=np.clip(l,.015,.985)
    for i,R in enumerate(RR):
        if R is not None:q=M==i;c=tone(l,R,dith=.7);p.c[q]=c[q]
    # small windows: they shine in the shadow and on the walls
    O=Out(p);common(O,r);O.sprite("viol",[glow(16,"5090ff")]);n=0
    for _ in range(9000):
        x,y=int(r.integers(4,w-8)),int(r.integers(4,h-8));dark=l[y,x]<.34
        if not dark and r.random()<.9:continue
        c=("ffe8a0","ffd070","a0e0ff","ffffff")[int(r.random()**1.5*4)] if H[y,x]>25 else ("70d0ff","a0f0ff","4090ff","ffb060")[int(r.random()**1.5*4)]
        for j in range(int(r.integers(1,4))):p.c[y:y+1,x+j*3:x+j*3+(1 if r.random()<.6 else 2)]=hx(c)
    for x,y,s in lights:O.add(s,11,8,x,y,40.,60.,r.uniform(0,100));p.c[y:y+2,x:x+2]=hx("501810")
    # lights that run along the floor of the trench
    col=[x for x in range(24,w-24,8)];
    for _ in range(26):
        y,x=int(r.integers(200,h-700)),int(r.choice(col))
        for j in range(14):
            yy=y-j*36
            if yy>0 and flo[yy:yy+3,x-6:x+8].all() and H[yy,x]<14:O.add("tipb",11,8,x,yy,10.,130.,-j*10.);p.c[yy:yy+2,x:x+2]=hx("102850")
    for y in range(120,h,700):O.add("viol",8,8,cx-16,y,20.,0.)
    O.add("viol",8,8,cx-16,cy-16,14.,190.)
    import people
    f=people.build();ti=[v for (ty,_),v in f.items() if ty==37]
    def black(q):
        a=np.where(q[...,3:]>0,np.array([1,0,0,255],"u1"),0).astype("u1");return a
    q=ti[0][0];q=q.repeat(1,0) if q.shape[2]==4 else q;O.sprite("tsh",[black(q)])
    for i,(x,y,vx,vy) in enumerate(((100,50,1.2,2.6),(140,80,1.2,2.6),(400,300,-1.6,2.2))):O.add("tsh",10,8,x,y,vx,vy,0.,0.)
    O.solid=np.zeros((1,1),bool);O.save(18);p.im().crop((0,26*32,512,26*32+820)).save(HERE+"/../v/t1.png");p.im().crop((0,72*32,512,72*32+820)).save(HERE+"/../v/t2.png");p.im().crop((0,40*32,512,40*32+820)).save(HERE+"/../v/t3.png")
if __name__=="__main__":trench()
