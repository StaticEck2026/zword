"""The desert from above: level 1 (and 24-31, which lie on the same map). A map of heights is built, then lit by a low sun."""
from works import *
from scipy.ndimage import binary_fill_holes as fillh,binary_closing as closing
def march(H,n=46,slope=.92,dx=1.,dy=.8):
    "how deep every dot lies in the shadow of what is higher towards the sun (upper left)"
    d=np.zeros_like(H);h,w=H.shape
    for t in range(1,n):
        a,b=int(round(t*dx)),int(round(t*dy));q=H[:h-b,:w-a]-t*slope*1.25;d[b:,a:]=np.maximum(d[b:,a:],q-H[b:,a:])
    return d
def dome(H,cx,cy,rx,ry,z,r,lump=.10,power=.5,mask=None,flat=0.):
    h,w=H.shape;x0,x1,y0,y1=max(0,int(cx-rx-3)),min(w,int(cx+rx+4)),max(0,int(cy-ry-3)),min(h,int(cy+ry+4))
    if x1<=x0 or y1<=y0:return None
    Y,X=np.mgrid[y0:y1,x0:x1];a=np.arctan2(Y-cy,X-cx);n=1+sum(lump/(k*.6)*np.sin(k*a+r.uniform(0,6.3)) for k in(2,3,5,7));d=np.hypot((X-cx)/rx,(Y-cy)/ry)/n;v=np.clip(1-d*d,0,1)**power
    if flat:v=np.minimum(v,1-flat)/(1-flat)
    return (slice(y0,y1),slice(x0,x1)),v*z,d<1
def desert():
    L=lev(1);m=L["m"];im=L["im"].astype(float);S_=2048;r=G(77);k=kinds(L)==1;Y,X=np.mgrid[:S_,:S_]
    B=lambda *b:np.isin(m,b);lum=im@[.3,.59,.11]/160
    craft=B(1,2,3,0x17,0x18,0x19,0x1c,0x1d,0x1e);walls=B(0x79,0x7a,0x7d,0x86,0x9c,0x9d,0x9f)
    # what kind of rock stands where
    lab,n=label(k);stone1=np.zeros((64,64),bool);obj=find_objects(lab);sz=np.bincount(lab.ravel());big=np.zeros_like(k);items=[]
    k2=k.copy();rows=np.argwhere(B(4))
    for y,x in rows:k2[y*4:y*4+4,x*4:x*4+4]=False                       # single round stones are placed one by one
    domes=[]                                                             # round houses: 70 7b over 7c 59 (door)
    for y,x in np.argwhere(B(0x70)):
        domes.append((x,y));k2[y*4:y*4+8,x*4:x*4+8]=False
    for y,x in np.argwhere(walls):k2[y*4:y*4+4,x*4:x*4+4]=False
    for y,x in np.argwhere(craft):k2[y*4:y*4+4,x*4:x*4+4]=False
    lab,n=label(k2);mids=[];caves=[]
    for i,o in enumerate(find_objects(lab)):
        q=lab[o]==i+1;h_,w_=q.shape;c=int(q.sum())
        if h_<=20 and w_<=24 and c>=20:mids.append((o,q,c))
        elif c>=20:big[o]|=q
    nb=(walls|craft|B(4)|B(0x70,0x7b,0x7c,0x59)).repeat(4,0).repeat(4,1);big|=closing(np.pad(big,2,mode='edge'),np.ones((3,3)))[2:-2,2:-2]&~nb;hl,n=label(~big);hs=np.bincount(hl.ravel());big|=(~big)&(hs[hl]<26)&~nb
    # sand
    H=noise(S_,S_,210,r,2)*7+noise(S_,S_,70,r,2)*2.4
    wx=noise(S_,S_,60,r,2)*15;ang=noise(S_,S_,300,r)*.5;ph=(X*.42+Y*.86+wx+ang*22)/5.6
    soft=np.clip(.5+noise(S_,S_,90,r,2)*1.0,0,1);calm=gauss(B(0x93).repeat(32,0).repeat(32,1).astype(float),14);rip=(np.sin(ph)+.35*np.sin(2*ph+.8))*(.16+.50*soft*(.35+.65*calm));H+=rip*1.15
    big_d=(X*.75+Y*.55+noise(S_,S_,160,r,2)*46)/62;crest=np.abs(((big_d+.5)%1)-.5)*2;dune=np.where((big_d%1)<.72,(big_d%1)/.72,(1-(big_d%1))/.28);H+=dune**1.3*4.2*calm
    Hsand=H.copy()
    # high rock: steep edge, ledges, a broken top
    rk=np.zeros((S_,S_),bool);rock=np.zeros((S_,S_),bool)
    ro=rough(big,r,8.,19);lb,nn=label(ro);tb=up8(ero(big));has=np.bincount(lb.ravel(),tb.ravel())>0;ro&=has[lb];lb,nn=label(~ro);hs=np.bincount(lb.ravel());ro|=(~ro)&(hs[lb]<900);ro=np.where(up8(ero(big)),True,ro)&~up8(dil(craft.repeat(4,0).repeat(4,1))&~big);e=edt(np.pad(ro,1,mode="edge"))[1:-1,1:-1]+noise(S_,S_,26,r,3)*5*0
    n1=noise(S_,S_,64,r,4);n2=noise(S_,S_,15,r,3);n3=noise(S_,S_,5,r,2);id_,jo,_,_=stones(S_,S_,30,r,24,.9)
    big_i,bj,_,_=stones(S_,S_,104,r,84,1.6);gen=np.random.default_rng(5);hv=gauss(gen.uniform(-1,1,big_i.max()+1)[big_i],1.6);tilt=gen.uniform(-1,1,(big_i.max()+1,2));tl=(np.sin(X/31.)*tilt[big_i,0]+np.sin(Y/27.)*tilt[big_i,1])
    ridge_=1-np.abs(noise(S_,S_,52,r,4))*1.9;wear=np.clip(.5+noise(S_,S_,80,r,2)*1.4,0,1)
    z=np.minimum(e,7)*1.7+np.clip(e-9,0,8)*1.1+np.clip(e-26,0,12)*.55
    z=z+(n1*13+hv*5.5+tl*1.6+ridge_*4)*np.clip(e/24,0,1)+n2*3.0*np.clip(e/7,.15,1)*(.5+.5*wear)+n3*1.0-np.clip(4-bj,0,4)*1.0*np.clip(e/14,0,1)*wear-np.clip(2.2-jo,0,2.2)*.8*np.clip(e/14,0,1)*np.clip(wear*2-1,0,1);st=3.4;zf=(z+n2*1.5)/st;zq=(np.floor(zf)+np.clip((zf%1)*2.6-.8,0,1))*st;z=z*.35+zq*.65
    H=np.where(ro,np.maximum(H*.35+z,0),H);rock|=ro
    cr=np.zeros((S_,S_),bool);dark=np.zeros((S_,S_),bool)
    # single hills, stones; those with an opening
    hole=up32(B(0x25,0x2d,0x2e,0x2f,0x52,0x53,0x54,0x51,0x68));isd=(lum<.36)
    for o,q,c in mids:
        y0,x0=o[0].start*8,o[1].start*8;h_,w_=q.shape[0]*8,q.shape[1]*8;q=fillh(closing(np.pad(q,4),np.ones((3,3)),iterations=2)[4:-4,4:-4]);g=rough(np.pad(q,1),r,6.,15);e2=edt(g);mx=e2.max();v=np.clip(e2/mx,0,1);zt=min(26,8+mx*.72);yy=slice(max(0,y0-8),y0+h_+8);xx=slice(max(0,x0-8),x0+w_+8);cut=(slice(8-(y0-yy.start) if y0<8 else 0,None),slice(8-(x0-xx.start) if x0<8 else 0,None))
        z=np.sqrt(1-(1-v)**2)*zt;z=z[cut];g=g[cut];hh,ww=H[yy,xx].shape;z=z[:hh,:ww];g=g[:hh,:ww];kk=np.clip(z/9,0,1);z=z+(n2[yy,xx]*3.0+n3[yy,xx]*1.1-np.clip(2.2-jo[yy,xx],0,2.2)*1.0)*kk;zf=z/3.2;z=z*.5+(np.floor(zf)+np.clip((zf%1)*2.4-.7,0,1))*3.2*.5
        H[yy,xx]=np.where(g,H[yy,xx]*.3+np.maximum(z,0),H[yy,xx]);rock[yy,xx]|=g
    # openings of the caves: found by their dark dots
    ho=isd&dil(up32(B(0x25,0x2e,0x2d,0x2f,0x53,0x52,0x54)),iterations=2);ho=binary_opening(ho,np.ones((5,5)));lab3,n3_=label(ho)
    for i,o in enumerate(find_objects(lab3)):
        q=lab3[o]==i+1
        if q.sum()<250:continue
        cx=(o[1].start+o[1].stop)/2;yb=o[0].stop-1;w2=(o[1].stop-o[1].start)/2;hh=max(12,min(30,o[0].stop-o[0].start+4));xs=slice(int(cx-w2-8),int(cx+w2+9));ys=slice(int(yb-hh-8),int(yb+3));YY,XX=Y[ys,xs],X[ys,xs];u=(XX-cx)/w2;t=(yb-YY)/hh;arch=(t>=-.02)&(u*u*.96+np.clip(t,0,2)**2.2<1);rim=(t>=-.02)&~arch&((u/1.22)**2+np.clip(t,0,2)**2.2/1.5<1)
        H[ys,xs]=np.where(rim,H[ys,xs]*.5+13+n3[ys,xs],H[ys,xs]);caves.append((cx,yb,w2,hh,ys,xs,arch,t,u));rock[ys,xs]|=rim
        a=slice(yb-1,yb+26);b_=slice(int(cx-w2*.93),int(cx+w2*.93)+1);q=np.clip((np.arange(27)[:,None]+n3[a,b_]*3)/3,0,1);H[a,b_]=Hsand[a,b_]+1.5*(1-q);rock[a,b_]=False
    for y,x in rows:
        R_=r.uniform(13,16.5);q=dome(H,x*32+16+r.uniform(-1.5,1.5),y*32+16+r.uniform(-1.5,1.5),R_,R_*r.uniform(.86,1),r.uniform(12,17),r,.12,.55);s,z,in_=q;kk=np.clip(z/6,0,1);z=z+(n2[s]*2.2+n3[s]*1.0)*kk;cut=(np.cos(r.uniform(0,6.3))*(X[s]-x*32-16)+np.sin(r.uniform(0,6.3))*(Y[s]-y*32-16));z=np.where(cut>R_*.45,z*.72,z);H[s]=np.where(in_,np.maximum(H[s]*.3+z,H[s]),H[s]);rock[s]|=in_
    # pebbles where the original has them
    det=np.zeros((64,64));bl=lum.reshape(64,32,64,32)
    det=((bl>.80)|(bl<.45)).mean((1,3));det[B(0x93,0x94,0x92,0x95)]*=.25;det=np.clip(det,0,.12);det[craft]=0;dn=gauss(det.repeat(32,0).repeat(32,1),12)
    peb=np.zeros((S_,S_),bool)
    for _ in range(26000):
        x,y=r.uniform(0,S_),r.uniform(0,S_)
        if rock[int(y),int(x)] or r.random()>dn[int(y),int(x)]*15+.012:continue
        R_=min(6.5,1.1+r.exponential(1.0));q=dome(H,x,y,R_,R_*.85,R_*1.05,r,.14,.55);s,z,in_=q;H[s]=np.where(in_,np.maximum(H[s],H[int(y),int(x)]*1.0+z),H[s]);peb[s]|=in_
    # tracks left by the big crawler
    tr=B(0x8a);tk=np.zeros((S_,S_))
    for y,x in np.argwhere(tr):
        for a in(-13,-4,5,14):
            for t in range(-24,25):
                px,py=x*32+16+t*.62+a*.9,y*32+16+t*.78-a*.62
                if 0<=px<S_-3 and 0<=py<S_-3 and t%4<2 and r.random()<.93-abs(t)*.012:tk[int(py):int(py)+2,int(px):int(px)+3]=1
    tk[rock]=0;H-=gauss(tk,.5)*1.5
    # light
    sh=march(H,64);Hs=gauss(H,.6);gy,gx=np.gradient(Hs);sun=np.array([-.62,-.52,.58]);sun/=np.linalg.norm(sun);nl=1/np.sqrt(gx*gx*.62+gy*gy*.62+1);lam=(-gx*.79*sun[0]-gy*.79*sun[1]+sun[2])*nl
    ao=np.clip((gauss(H,9)-H)*.022,-.10,.20)+np.clip((gauss(H,3)-H)*.04,-.08,.16)
    S1=np.clip(sh/2.2,0,1);l=.10+lam*.80-ao;l=l-S1*(.30+.16*np.clip(l-.4,0,1));soft_n=noise(S_,S_,120,r,3)*.05+noise(S_,S_,3,r)*.022
    ls=np.clip(l+soft_n+.03,.03,.985);lr=np.clip(l+soft_n*1.4+n3*.03-.03,.02,.985)
    Rs=ramp("2c1420","5c2c2c","8c4c34","b87440","d89c58","eec07c","fbe0a8","fff6d8",n=16);Rr=ramp("180c18","381824","602c2c","8c4834","b06c44","d09460","ecc490","fff0d0",n=16);Rr2=ramp("1c1020","402030","6c3c3c","985c44","bc8458","dcb07c","f4dcb0","fff8e4",n=16)
    p=Pic(S_,S_);c=tone(ls,Rs,dith=.8);strat=(np.floor((H+n1*4)/6)%2==0);fill_=ro&(e>16)&((gauss(H,12)-H)+n2*1.4>2.4);cr_=np.where(strat[...,None],tone(lr,Rr,dith=.8),tone(lr,Rr2,dith=.8));c=np.where(((rock|peb)&~fill_)[...,None],cr_,c);p.c[:]=c;p.a[:]=True
    for cx,yb,w2,hh,ys,xs,arch,t,u in caves:                            # the dark inside, a little of the floor is lit
        q=np.clip(.30-.30*t-.15*abs(u)+np.clip(.16-t,0,.2)*1.6-np.clip(-u*.2-.0,0,.2),0,.6);c=tone(q,ramp("060408","140a14","2c1620","54302c","8c5c40",n=8));p.c[ys,xs][arch]=c[arch]
    # round houses with a door
    M=Metal(S_,S_,1);W=ramp("2c1828","5c3c40","946850","c49c74","e8ccA0","fcecd0","fffcf0",n=14);O=Out(p);common(O,r)
    for x,y in domes:
        cx,cy=x*32+31,y*32+27;R_=25;Yq,Xq=np.mgrid[cy-32:cy+40,cx-30:cx+44];d=np.hypot(Xq-cx,Yq-cy);sd=(np.hypot(Xq-cx-10,(Yq-cy-9)*1.05)<R_+1)&(d>R_);ok=(Yq<S_)&(Xq<S_)&(Xq>=0)&(Yq>=0)
        def put(k_,col):
            k_=k_&ok;p.c[Yq[k_],Xq[k_]]=col[k_] if getattr(col,"ndim",1)==3 else col
        ys_,xs_=np.clip(Yq,0,S_-1),np.clip(Xq,0,S_-1);put(sd,(p.c[ys_,xs_]*[.44,.42,.52]).astype("u1"))
        z=np.sqrt(np.clip(1-(d/R_)**2,0,1));v=.16+.80*np.clip(-(Xq-cx)/R_*.60-(Yq-cy)/R_*.50+z*.50,0,1)+n3[ys_,xs_]*.03+n2[ys_,xs_]*.03;v=np.where(abs(d-R_*.80)<.7,v-.09,v);v=np.where(abs(d-R_*.80+1.4)<.7,v+.05,v);v=np.where((d>21)&(np.abs(np.sin(np.arctan2(Yq-cy,Xq-cx)*7))<.10),v-.10,v);v=v+(noise(72,74,6,r,2)*.05);put(d<=R_,tone(np.clip(v,.03,.98),W))
        d2=np.hypot(Xq-cx,Yq-cy+1);bx=(abs(Xq-cx+3)<6)&(abs(Yq-cy+4)<4);put((abs(Xq-cx)<6)&(abs(Yq-cy+1)<4),(np.zeros((72,74,3))+hx("7c5840")).astype("u1"));put(bx,tone(np.clip(.70-(Xq-cx)*.02-(Yq-cy)*.03,0,.98),W));put(bx&(Yq==cy-1),hx("6c4838"));put((abs(Xq-cx+3)<3)&(Yq==cy-4),hx("8c6448"));put((abs(Xq-cx-7)<1)&(Yq>cy-13)&(Yq<cy-3),hx("40343c"));put((abs(Xq-cx-7)<2)&(Yq==cy-13),hx("c8ccd0"))
        for q in(-1,1):
            put((abs(Xq-cx-q*13)<3)&(abs(Yq-cy-10)<2.4),hx("30202c"));put((abs(Xq-cx-q*13)<3)&(abs(Yq-cy-12)<.6),hx("ffcc70"))
        dr=(abs(Xq-cx-4)<8)&(Yq>cy+15)&(Yq<cy+31);put((abs(Xq-cx-4)<11)&(Yq>cy+12)&(Yq<cy+32),tone(np.clip(.78-(Xq-cx)*.022-(Yq-cy-12)*.012,0,.98),W));put(dr,tone(np.clip(.05+(Yq-cy-15)*.012,0,.5),ramp("080410","281420","60342c","a06840",n=7)));put(dr&(Yq>cy+27),hx("a87048"))
        O.add("warm",8,8,cx+4-26,cy+26-26,r.uniform(20,40),52.)
    # the wall round the settlement, from the drawing's light and dark lines
    wl=up32(walls);b=im@[.3,.59,.11];hi=(b>190)&wl;lo=(b<75)&wl;lo2=(b<110)&wl
    def line(q):
        lb,nn=label(dil(q,np.ones((3,3))));s=np.bincount(lb.ravel());return q&(s[lb]>90)
    hi,lo=line(hi),line(lo);sha=dil(lo,iterations=2)&wl&~dil(hi,iterations=1);p.c[sha]=(p.c[sha]*[.5,.46,.55]).astype("u1");t_=dil(hi,iterations=2);tt=np.clip(.62+n3*.05+n2*.06,0,.98);p.c[t_]=tone(tt,W)[t_];t1=hi;p.c[t1]=tone(np.clip(.90+n3*.06,0,.98),W)[t1];ed=t_&~np.roll(np.roll(t_,-1,0),-1,1)|t_&~np.roll(t_,-1,0);p.c[ed]=tone(np.clip(.34+n3*.05,0,1),W)[ed]
    # the crawler in the corner
    u=(X[:140,:140]+Y[:140,:140]);v=(X[:140,:140]-Y[:140,:140]);lm=lum[:140,:140];im_=Image.new("1",(140,140));ImageDraw.Draw(im_).polygon([(0,0),(94,0),(94,31),(79,47),(95,65),(65,95),(47,79),(31,94),(0,94)],fill=1);q=np.asarray(im_).copy();s_=np.zeros((160,170),bool);s_[9:149,11:151]=q;s_=s_[:160,:160]&~np.pad(q,((0,20),(0,20)));c_=p.c[:160,:160];c_[s_]=(c_[s_]*[.42,.38,.48]).astype("u1")
    w_=im[:140,:140]@[.3,.59,.11]/255;d=np.minimum(edt(np.pad(q,((1,1),(1,1)),mode="edge"))[1:-1,1:-1],8);l=.20+w_*.72+gauss(w_,1.2)*.18+noise(140,140,4,r)*.03+noise(140,140,22,r,2)*.07;ed=q&~np.roll(np.roll(q,-1,0),-1,1);l=np.where(ed,.10,l);l=np.where((d<3)&~ed,l+.07,l);p.c[:140,:140][q]=tone(np.clip(l,.02,.98),ramp("140810","341818","5c2c20","885034","b47c4c","dcac74","fce0b0",n=13))[q]
    for y,x in np.argwhere((w_>.62)&q)[::23]:O.add("tipy",7,8,x,y,r.uniform(20,60),r.uniform(20,60))
    # small vaporators, plants, bones
    for y,x in np.argwhere(B(0x58)):
        cx,cy=x*32+9,y*32+8
        for t in range(26):p.c[cy+3+t*4//5:cy+6+t*4//5,cx+2+t:cx+3+t]=(p.c[cy+3+t*4//5:cy+6+t*4//5,cx+2+t:cx+3+t]*[.5,.46,.56]).astype("u1")
        for a in range(-7,8):
            for b_,c_ in((-1,"d8dce0"),(0,"8890a0"),(1,"3c4050")):
                if 0<=cy+b_:p.c[cy+b_,cx+a]=hx(c_);p.c[cy+a,cx+b_]=hx(c_)
        Yq,Xq=np.mgrid[-5:6,-5:6];d=np.hypot(Yq,Xq);q=d<5;v=tone(np.clip(.62-(Xq+Yq)*.075,0,.98),ramp("202430","586070","a0a8b0","f4f8f4",n=8));p.c[cy-5:cy+6,cx-5:cx+6][q]=v[q];O.add("tip" if (x+y)%2 else "tipg",7,8,cx,cy-1,34.,50.)
    for y,x in np.argwhere(B(0x8e)):
        q=im[y*32:y*32+32,x*32:x*32+32];gr=(q[...,1]>q[...,0]*1.7)&(q[...,1]>60);dk=gr&(q.max(2)<130);s=dil(gr);Yq,Xq=np.nonzero(s);p.c[np.minimum(y*32+Yq+2,S_-1),np.minimum(x*32+Xq+2,S_-1)]=(p.c[np.minimum(y*32+Yq+2,S_-1),np.minimum(x*32+Xq+2,S_-1)]*.72).astype("u1");c_=p.c[y*32:y*32+32,x*32:x*32+32];Yc=np.mgrid[:32,:32];v=np.clip(.62-(Yc[0]+Yc[1]-32)*.008+n3[:32,:32]*.10,0,.98);t=tone(v,ramp("0c2820","1c5034","3c8444","7cb858","c8e888",n=9));c_[s]=hx("143828");c_[gr]=t[gr];c_[dk]=hx("1c5034")
    for y,x in np.argwhere(B(0x8f)):
        q=lum[y*32:y*32+32,x*32:x*32+32];c_=p.c[y*32:y*32+32,x*32:x*32+32];li=q>1.25;li=li&(np.mgrid[:32,:32][1]>1);dk=dil(li)&~li;dk[:,0]=False;c_[np.roll(dk,1,(0,1))]=(c_[np.roll(dk,1,(0,1))]*.6).astype("u1");c_[dk]=hx("7c5440");Yc=np.mgrid[:32,:32];c_[li]=tone(np.clip(.86+n3[:32,:32]*.14,0,.98),ramp("8c6c58","c8b498","f0e8d0","fffcf0",n=6))[li]
    O.c_=(H,sh);return p,O,r
def life(O,r):
    "birds with their shadows, sand in the wind, a ship high above"
    b=[pix(z,dict(a="281c24",b="6c5048",c="d8b890")) for z in ("b.......b\nab.....ba\n.abb.bba.\n..abcba..\n...aca...\n....b....",".........\n.bb...bb.\nbaabcbaab\n...bcb...\n...aca...\n....b....",".........\n....c....\n..bbcbb..\n.baacaab.\n.b..b..b.\n....b....",".........\n.bb...bb.\nbaabcbaab\n...bcb...\n...aca...\n....b....")];O.sprite("bird9",b)
    s=[np.where(q[...,3:]>0,np.array([0,0,0,255],"u1"),0).astype("u1") for q in b];O.sprite("birds",s)
    for i,(x,y,vx,vy) in enumerate(((0,60,1.15,.32),(26,84,1.15,.32),(-18,100,1.15,.32),(500,300,-.9,.5),(300,200,.7,-.45))):O.add("birds",10,8,x+24,y+30,vx,vy,1.,6.);O.add("bird9",9,9,x,y,vx,vy,1.,6.)
    def wisp(w,h):
        o=[];n=noise(h,w*2,5,r,2,16)
        for t in range(6):
            q=n[:,t*9:t*9+w];Y,X=np.mgrid[:h,:w];e=np.clip(1-abs(X-w/2)/(w/2),0,1)**.8*np.clip(1-abs(Y-h/2-np.sin(X*.09+t)*2)/(h/2),0,1);v=(q*.6+.55)*e;m=v>.34+by(h,w)*.62;a=np.zeros((h,w,4),"u1");a[m]=[*hx("ffeec4"),255];m2=m&(v<.62);a[m2]=[*hx("f0cc90"),255];o.append(a)
        return o
    O.sprite("wisp",wisp(96,18));O.sprite("wisp2",wisp(58,11))
    for i in range(9):O.add(("wisp","wisp2")[i%2],9,8,r.uniform(0,900),r.uniform(0,500),r.uniform(1.5,2.6),r.uniform(.25,.5),0.,9.)
    # a freighter far above: only its shadow crosses the sand
    Y,X=np.mgrid[:58,:110];u=(X-50)/50;v=(Y-29)/28;m=((u*u+v*v*1.15)<.62)|((X>78)&(X<106)&(abs(Y-20)<5))|((X>78)&(X<106)&(abs(Y-38)<5))|((X<14)&(abs(Y-29)<9));m&=~((X>88)&(abs(Y-29)<4));a=np.zeros((58,110,4),"u1");a[m,3]=255;a[m,0]=1;O.sprite("shad",[a]);O.add("shad",10,8,100,100,2.1,.35,0.,0.)
if __name__=="__main__":
    p,O,r=desert();life(O,r);O.solid=np.zeros((1,1),bool);O.save(1);p.im().save(HERE+"/../v/c01.png");v=HERE+"/../v/";p.im().crop((0,0,900,700)).resize((1800,1400),0).save(v+"t1.png");p.im().crop((1150,1000,2048,2048)).resize((1347,1572),0).save(v+"t2.png")
