"""The desert town: level 3. Clay houses with sky between them, hangar gates, crates, a street of sand."""
from metal import *
from pack import *
F5={'A':"010101111101101",'B':"110101110101110",'C':"011100100100011",'D':"110101101101110",'E':"111100110100111",'G':"011100101101011",'H':"101101111101101",'I':"111010010010111",'N':"111101101101101",'O':"010101101101010",'R':"110101110101101",'S':"011100010001110",'T':"111010010010010",'X':"101101010101101",'0':"111101101101111",'1':"010110010010111",'2':"110001010100111",'3':"110001010001110",'4':"101101111001001",'5':"111100110001110",'6':"011100111101111",'7':"111001010010010",'8':"111101111101111",'9':"111101111001110",'-':"000000111000000",' ':"0"*15}
def text(M,x,y,t,m,l=.95,k=1):
    for ch in t:
        for i,v in enumerate(F5[ch]):
            if v=="1":M.fill(x+i%3*k,y+i//3*k,k,k,m,l)
        x+=4*k
SKY=("10183c","1c3064","30548c","5880a4","9ca49c","e0b080","f8cc88","fce8b0")
def sky(w,h,r,suns=True):
    "late day over the desert: haze, two suns and long clouds; repeats sideways"
    Y,X=np.mgrid[:h,:w];v=.06+.86*(Y/h)**1.15;R=ramp(*SKY,n=15)
    if suns:
        for sx,sy,sr in((w*.36,h*.40,15),(w*.36+44,h*.55,10)):
            d=np.hypot(X-sx,Y-sy);v=np.maximum(v,np.clip(.98-(d-sr)/170,0,.97)*(d<150)*1.0*(1-.25*np.clip((d-sr)/60,0,1)))
    c=tone(np.clip(v,0,.99),R,dith=.8)
    if suns:
        S_=ramp("ffb860","ffd888","fff0b8","fffce8",n=5)
        for sx,sy,sr in((w*.36,h*.40,15),(w*.36+44,h*.55,10)):
            d=np.hypot(X-sx,Y-sy);m=d<sr;c[m]=tone(np.clip(1-d/sr*.75,0,.99),S_)[m]
    return c
def clouds(w,h,r,C):
    "long torn clouds, lit from below left by the low suns"
    a=np.zeros((h,w),bool);l=np.zeros((h,w))
    def lay(y,x0,L,T,sd):
        q=G(sd)
        for _ in range(int(L/7)):
            u=q.uniform(-1,1);cx=x0+u*L/2;rr=T*(1-abs(u)**1.7)*q.uniform(.45,1.);cy=y+q.uniform(-.4,.2)*T
            yy,xx=np.mgrid[int(cy-rr*.7)-1:int(cy+rr*.6)+2,int(cx-rr*2.1)-1:int(cx+rr*2.1)+2];d=((xx-cx)/(rr*2.1))**2+((yy-cy)/(rr*.62))**2;m=(d<1)&(yy>=0)&(yy<h);z=.58-(yy-cy)/(rr+.1)*.34-(xx-cx)/(rr*2.1+.1)*.12+q.uniform(-.06,.06);yy=np.clip(yy,0,h-1);a[yy[m],xx[m]%w]=True;l[yy[m],xx[m]%w]=np.maximum(z[m],l[yy[m],xx[m]%w]*.55)
        b=int(y+T*.35);
    for i in range(11):lay(r.uniform(14,h*.62),r.uniform(0,w),r.uniform(70,210),r.uniform(4,10),i+3)
    return tone(np.clip(l,.02,.98),C,dith=.6),a
def ridge(w,h,r,base,am,R,k0,rough_=2.,strata=0):
    "a line of dunes or table mountains that closes on itself"
    X=np.arange(w);o=np.zeros(w)
    for j in range(1,20):o+=r.normal()*np.sin(2*np.pi*j*X/w+r.uniform(0,6.3))/(1+(j/5)**2)
    o/=abs(o).max()
    if strata:                                             # flat tops with steep sides
        o=np.where(o>.12,.55+np.round(o*3)/6,o*.35);o=gauss(o,1.4,mode="wrap")
    top=base-o*am+np.roll(noise(1,w,3,r)[0],3)*rough_*.5;Y=np.arange(h)[:,None];m=Y>top;d=Y-top;s=np.gradient(gauss(top,2,mode="wrap"));l=k0+.10-s[None]*.20-np.clip(d/90,0,1)*.10+noise(h,w,3,r)*.02
    if strata:l=l+np.sin(d*.9+noise(h,w,40,r)*2)*.035*(d<am*1.4);l=l-np.clip(noise(h,w,6,r,1,9)-.2,0,1)*.10
    else:l=l+np.sin(d*.55+noise(h,w,30,r,1,60)*5)*.030
    l=np.where(d<1.3,l+.10,l);return tone(np.clip(l,.02,.98),R,dith=.65),m
def skyline(w,h,r,base,R,k0,scale=1.):
    "houses in the distance: domes, towers, masts, some lit windows"
    m=np.zeros((h,w),bool);l=np.zeros((h,w));Y,X=np.mgrid[:h,:w];W=[]
    def body(x,top,ww,kind,sh):
        dx=(X-x+w//2)%w-w//2;hw=ww/2
        if kind=="dome":q=(abs(dx)<hw)&(Y>top+hw*.75-np.sqrt(np.clip(hw*hw-dx*dx,0,None))*.75)
        elif kind=="tower":q=(abs(dx)<hw+(Y-top)*.02)&(Y>top)|(abs(dx)<hw*1.35)&(Y>top+3)&(Y<top+9)
        else:q=(abs(dx)<hw)&(Y>top+np.clip(abs(dx)-hw+3,0,3)*1.2)
        q&=Y<h;z=k0+sh-dx/hw*.13-np.clip((Y-top)/70,0,1)*.10;m[q]=True;l[q]=z[q];e=q&~np.roll(q,1,0)&(Y<base);l[e]+=.10;return q
    x=0
    while x<w:
        ww=r.uniform(20,52)*scale;t=r.random();k="dome" if t<.42 else "tower" if t<.58 else "box";ww=ww*.32 if k=="tower" else ww;hh=(r.uniform(12,34) if k!="tower" else r.uniform(38,62))*scale;body(x,base-hh,ww,k,r.uniform(-.05,.05))
        if k=="tower":
            for j in range(int(14*scale)):m[int(base-hh)-j,int(x)%w]=True;l[int(base-hh)-j,int(x)%w]=k0
        else:
            for _ in range(int(ww/9)):W.append((int(x+r.uniform(-.36,.36)*ww)%w,int(base-r.uniform(.15,.6)*hh)))
        x+=ww*r.uniform(.55,1.15)
    m|=Y>base;l=np.where(Y>base,k0-.05-(Y-base)/160,l);c=tone(np.clip(l+noise(h,w,3,r)*.02,.02,.98),R,dith=.6)
    for x,y in W:c[y:y+3,x:x+2]=hx("402838") if r.random()<.55 else hx("ffd070")
    return c,m
def flyers():
    "small craft far away: general shapes in side view"
    P=dict(k="302838",d="58506c",l="a090a0",h="e8d8c8",f="ffb850",g="fff0c0")
    a=pix("""
.....hhll.........
...hhlllldd.......
fghllllllllllddd..
gfdddlldddddddddk.
...kkddkkk........
.....kk...........""",P)
    b=pix("""
..h.......
fllh......
gfllllllhh
.kddkkk...
..k.......""",P)
    c=pix("""
.......hhhhhh........
...hhhhllllllhh......
fgllllllllllllllllhh.
gfdldldldldldldldlldk
.kkddddddddddddddkkk.
....kkkk....kkkk.....""",P)
    return [a],[b],[c]
def birds(c=("2c2030","584858")):
    P=dict(k=c[0],d=c[1]);return [pix(t,P) for t in ("k...k\n.kdk.\n..d..",".....\nkkdkk\n..d..",".....\n.kdk.\nk.d.k",".....\nkkdkk\n..d..")]
def cloth(r,w,h,A,B,st=6):
    "an awning or banner that moves: four pictures"
    o=[]
    for t in range(6):
        a=np.zeros((h+4,w,4),"u1");Y,X=np.mgrid[:h+4,:w];ph=2*np.pi*t/6;wv=np.sin(X*.33+ph)*1.4*(Y/h);l=.62+np.cos(X*.33+ph)*.20*(.3+Y/h)-Y/h*.22;hang=h-1+np.round(np.sin(X*.33+ph+.6)*1.2)-((X//(st//2))%2)*0;m=(Y<=hang);s=((X//st)%2)==0;c=np.where(s[...,None],tone(np.clip(l,.02,.98),A,dith=.3),tone(np.clip(l,.02,.98),B,dith=.3));a[m,:3]=c[m];a[m,3]=255;o.append(a)
    return o
def adobe(M,x0,x1,top,bot,A,Br,r,round_=10,dome=False):
    "a clay wall with a worn edge, patches where the bricks show, stains under the roof"
    w,h=x1-x0,bot-top;Y,X=np.mgrid[:h,:w];sm=noise(h,w,3,r)*.035+noise(h,w,17,r,2)*.055+noise(h,w,60,r,2)*.06;ed=np.minimum(X,w-1-X);wob=noise(1,h,9,r)[0][:,None]*1.2;tp=noise(1,w,13,r)[0]*1.3
    if dome:cx=w/2;q=np.sqrt(np.clip(1-((X-cx)/cx)**2,0,1));yy=h*0+ (1-q)*min(cx*.62,46);k=Y>=yy+tp
    else:rr=round_;q=np.where(ed<rr,rr-np.sqrt(np.clip(rr*rr-(rr-ed)**2,0,None)),0);k=Y>=q+tp+1.5;yy=q
    k&=(ed>=.6+wob);u=(X-w/2)/(w/2);l=.66+sm-u*.10-np.clip(Y/h,0,1)*.06
    if dome:l=l-u*.16+np.clip(1-(Y-yy)/30,0,1)*.08
    d=Y-yy;l=np.where(d<3.5,l+.16,l);l=np.where((ed<4)&(X<w/2),l+.09,l);l=np.where((ed<7)&(X>w/2),l-.10*(1-ed/7),l)
    # trowelled bands
    l+=np.sin(Y*.42+noise(h,w,34,r,1,50)*3)*.014
    n=noise(h,w,30,r,2,24)+noise(h,w,5,r)*.10;pt=(n>1.02)&(d>14)&(ed>6);pe=dil(pt,iterations=1)&~pt;i,e,dx,dy=stones(h,w,9,r,5,.4);z=.55+r.uniform(-.12,.12,i.max()+1)[i]-dy*.25-dx*.12;z=np.where(e<1.,.20,z)
    c=abs(noise(h,w,26,r,2));cr=(c<.010)&(noise(h,w,50,r)>.05)&(d>5);l=np.where(cr,l-.22,l);l=np.where(np.roll(cr,1,1)&~cr,l+.08,l)
    st=np.clip(noise(1,w,3.2,r)[0]*1.0-.25,0,1)*np.exp(-np.maximum(d-8,0)/26)*(d>8);l=l-st*.20
    l=np.where(pe,l+.12,l);l=np.where(dil(pt)&~pt&(np.roll(pt,1,0)),l-.10,l);a,b=max(0,-x0),min(w,M.w-x0);k[:,:a]=False;k[:,b:]=False
    ys,xs=np.nonzero(k);M.l[top+ys,x0+xs]=np.where(pt,z,l)[ys,xs];M.m[top+ys,x0+xs]=np.where(pt,Br,A)[ys,xs]
def crate(M,x,y,Gm,Rm,r):
    "a cargo container of 32 x 32"
    v=r.uniform(-.05,.06);M.plate(x,y,32,32,Gm,.52+v,.22,True,2);M.sunk(x+4,y+4,24,24,Gm,.36+v,.16);t=int(r.integers(3))
    for j in range(24):                                    # the crossed ribs
        for q,s in((0,.60),(1,.66),(2,.44)):
            M.l[y+4+j,min(x+27,x+4+j+q)]=s+v
            if t==0:M.l[y+4+j,max(x+4,x+27-j-q)]=s+v-.04
    M.plate(x+10,y+10,12,12,Gm,.56+v,.2,True,3);M.fill(x+14,y+14,4,4,Gm,.20);M.fill(x+14,y+17,4,1,Gm,.72)
    for a,b in((3,3),(27,3),(3,27),(27,27)):M.fill(x+a,y+b,2,2,Gm,.86);M.add(x+a,y+b+2,2,1,-.3)
    b=M.box(x,y,32,32);n=noise(34,34,5,r,2)[:b[3]-b[1],:b[2]-b[0]];q=n>.86;M.m[b[1]:b[3],b[0]:b[2]][q]=Rm;M.l[b[1]:b[3],b[0]:b[2]][q]=.42+n[q]*.12
def town(l=3):
    L=lev(l);m=L["m"];w,h=L["w"]*32,292;r=G(33);M=Metal(w,h,3)
    A=M.mat("1c0c18","4c2428","8c4c38","c08050","e4b478","f8dca4","fff4d4",n=11);Br=M.mat("1c0c14","4c2018","8c4028","b86840","dc9c64","f4cc94",n=8);Gm=M.mat("04140c","0c3020","1c5838","388c54","74c080","c4f0b8",n=9);Rm=M.mat("1c0c08","4c2010","8c4418","c07830",n=6);S=M.mat("0c0e16","1e222e","363c4a","555e6c","7c8894","a8b4bc","e4ecf0",n=9);D=M.mat("08080e","1a1620","302838","4c4450","786c74","a89c98",n=8);Bl=M.mat("040c20","0c2848","1c5480","3c8cb8","80ccdc","e0fcff",n=9);Wd=M.mat("140808","341810","602c18","905028","c08048",n=7);Ye=M.mat("301404","704008","c87c14","fcc038","fff4b0",n=7);Rd=M.mat("180408","4c1018","942420","d85034","ff9c70",n=7);Sa=M.mat("30141c","6c3428","a86440","d49c60","f0cc8c","fcecc0",n=10);Bd=M.mat("1c0c14","58281c","984c28","cc7c3c","f0b468",n=8)
    B=lambda *b:np.isin(m[:8],b)
    # what hangs on the walls: nothing of it may stick out over the roof
    need=np.full(w,170);feat=np.zeros(w,bool)
    for y,x in np.argwhere(~B(0,0xa,0xb,0x1,0x2,0x3,0x4,0x5,0x21,0x28,0x50,0x38,0x45,0x48,0x51,0x52,0x53,0x22,0x23,0x24,0xc,0xd,0xe,0xf,0x10,0x11,0x12,0x17,0x18)):
        t=y*32;x0=x*32;
        if m[y,x] in(6,7,8,9,0x13,0x14,0x15,0x16,0x19,0x1a):continue
        need[x0:x0+32]=np.minimum(need[x0:x0+32],t+(10 if y==2 or y==1 else 0));feat[max(0,x0-6):x0+38]=True
    # houses
    x=0;H=[];q=G(5)
    while x<w:
        n=int(q.integers(120,250));e=min(w,x+n)
        while e<w and feat[min(w-1,e-4):e+30].any():e+=2
        e=min(w,e);t=int(max(34,need[x:e].min()-q.integers(16,34)));t=min(t,int(q.integers(74,128)))
        H.append((x,e,t));gap=int(q.integers(16,38));k=e
        while k<e+gap and k<w and not feat[k]:k+=1
        x=k
    lowm=164
    adobe(M,0,w,lowm,226,A,Br,r,1)                         # the low wall between the houses, in their shadow
    M.l[lowm:226]-=.12
    roofs=[]
    for i,(a,b,t) in enumerate(H):
        dome=(b-a)<190 and need[a:b].min()>t+44 and i%3==1
        if dome:t=max(40,t-14)
        # what stands on the roof
        for _ in range(int(q.integers(1,4))):
            xx=int(q.integers(a+16,max(a+17,b-20)));u=q.random();ty=t+(18 if dome and abs(xx-(a+b)/2)>(b-a)*.25 else 2)
            if u<.34:M.pipe(xx,ty-30,xx,ty+4,1.3,S,.5,.4);M.pipe(xx-6,ty-22,xx+6,ty-22,1,S,.5,.3);M.pipe(xx-4,ty-27,xx+4,ty-27,1,S,.5,.3);M.disc(xx,ty-31,2,Rd,.8);roofs.append((xx-1,ty-32))
            elif u<.62:M.plate(xx-9,ty-11,18,15,D,.5,.2,True,2);M.vent(xx-6,ty-8,12,8,D);M.pipe(xx+6,ty-18,xx+6,ty-9,2,S,.5,.4)
            elif u<.85:M.pipe(xx,ty-22,xx,ty+4,3,S,.5,.42,rings=9);M.plate(xx-5,ty-26,10,6,S,.6,.2,True,2);M.pipe(xx-7,ty-14,xx-7,ty+4,1,S,.5,.4);M.pipe(xx-7,ty-14,xx,ty-14,1,S,.5,.4)
        adobe(M,a,b,t,226,A,Br,r,int(q.integers(5,15)),dome)
        if not dome:                                       # beam ends under the roof
            yb=t+12
            for xx in range(a+14,b-12,15):
                M.disc(xx,yb,3,Wd,.55,.4);M.fill(xx-1,yb-1,2,1,Wd,.88)
                for j in range(9):M.add(xx-1+j//2,yb+4+j,4,1,-.16*(1-j/9))
        # small round holes and niches where the wall is empty
        for _ in range(int((b-a)/70)):
            xx=int(q.integers(a+18,max(a+19,b-20)))
            if not feat[xx-12:xx+12].any() and t<120:M.disc(xx,t+34,5,A,.10,.0);M.disc(xx,t+35,3.6,D,.10,.1);M.add(xx-3,t+39,7,1,.2)
    # painted band along the foot
    for a,b,t in H:
        M.add(a,204,b-a,1,.16)
        yy=np.arange(205,226)[:,None]
        ok=M.m[205:226,a:b]==A;M.m[205:226,a:b][ok]=Bd;M.l[205:226,a:b][ok]+=(.06-(np.broadcast_to(yy,ok.shape)-205)/21*.22)[ok]
        M.add(a,203,b-a,1,-.14)
    shadow=np.zeros((h,w))
    def sh(x,y,w_,h_,k=.30,dx=7,dy=9):
        a,b,c,d=M.box(x+dx,y+dy,w_,h_);shadow[b:d,a:c]=np.maximum(shadow[b:d,a:c],k)
    # pipes from roof to ground
    for x_ in range(L["w"]):
        ys=np.flatnonzero(np.isin(m[:7,x_],[0x22,0x23,0x24,0x51,0x46]))
        if len(ys)>=3:
            X0=x_*32;t=max(36,next((t for a,b,t in H if a<=X0+4<b),60)+6);e=ys.max()*32+32;sh(X0+1,t,6,e-t,.26,5,6);M.pipe(X0+4,t,X0+4,min(224,e),3.6,S,.48,.44,rings=17)
            for yy in range(t+12,min(220,e),46):M.plate(X0-2,yy,13,5,D,.5,.2)
    # windows
    lit=[]
    for y,x_ in np.argwhere(B(0x29)):
        X0,Y0=x_*32,y*32;sh(X0+2,Y0+2,28,28,.22,4,5);M.plate(X0+1,Y0+1,30,30,A,.74,.20,True,5);M.sunk(X0+5,Y0+5,22,22,D,.10,.2);on=(x_*7+y)%3!=0
        for j in range(18):M.fill(X0+7,Y0+7+j,18,1,Ye if on else Bl,(.92-j*.030) if on else .10+j*.012)
        for j in(5,11):M.fill(X0+7,Y0+7+j,18,1,Wd,.35)
        M.fill(X0+15,Y0+7,2,18,Wd,.4);M.plate(X0-1,Y0+28,34,5,A,.80,.2)
        if on:lit.append((X0+16,Y0+16))
    for y,x_ in np.argwhere(B(0x4d)):
        X0,Y0=x_*32,y*32;sh(X0+2,Y0+2,60,28,.22,4,5);M.plate(X0+1,Y0+1,62,30,A,.74,.20,True,5);M.sunk(X0+5,Y0+6,54,20,D,.10,.2)
        for j in range(16):M.fill(X0+7,Y0+8+j,50,1,Ye,.92-j*.032)
        for j in range(12,50,12):M.fill(X0+6+j,Y0+8,2,16,Wd,.35)
        for hx_,hh in((14,9),(26,11),(44,8)):M.disc(X0+hx_,Y0+24-hh,3,Wd,.10,.05);M.fill(X0+hx_-4,Y0+27-hh,9,hh-3,Wd,.10)
        M.plate(X0-1,Y0+28,66,5,A,.80,.2);lit.append((X0+32,Y0+16))
    # hangar gates
    HB=B(0x2a,0x2b,0x2c,0x2d,0x2e,0x2f,0x30,0x25,0x26,0x27,0x46,0x47,*range(0x31,0x38),*range(0x39,0x41),0x1b,0x1c) ;lab,n=label(HB);names=iter(("44-45","49","54-55","59","94-95","99"))
    gates=[o for o in find_objects(lab) if (o[1].stop-o[1].start)>=3];gates.sort(key=lambda o:o[1].start)
    lamps=[]
    for o in gates:
        X0,X1,Y0,Y1=o[1].start*32,o[1].stop*32,o[0].start*32+15,o[0].stop*32;W0=X1-X0;nm=next(names,"77");Y1=min(Y1,224);sh(X0,Y0,W0,Y1-Y0,.28,6,7);M.plate(X0,Y0,W0,Y1-Y0,D,.42,.2,True,4)
        M.plate(X0+2,Y0+2,W0-4,26,S,.42,.18,True,3);M.rivets(X0+2,Y0+2,W0-4,26,11,.22);tx="HANGAR "+nm if W0>120 else "HANGAR "+nm;k=2 if W0>120 else 1;tw=len(tx)*4*k;M.sunk(X0+W0//2-tw//2-6,Y0+6,tw+10,(5*k)+8,D,.08);text(M,X0+W0//2-tw//2,Y0+10,tx,Ye,.93,k)
        for xx in(X0+9,X1-14):M.lamp(xx,Y0+12,5,5,Rd,.9);lamps.append((xx+2,Y0+14))
        for yy in range(Y0+30,Y1,8):                       # the roller shutter
            e=min(8,Y1-yy)
            for j,v in enumerate((.12,.70,.60,.52,.46,.40,.32,.22)[:e]):M.fill(X0+12,yy+j,W0-24,1,Bd,v*.86+.02)
        for xx in range(X0+44,X1-30,48):M.add(xx,Y0+30,1,Y1-Y0-30,-.10);M.add(xx+1,Y0+30,1,Y1-Y0-30,.07)
        for xx in(X0+2,X1-12):M.plate(xx,Y0+29,10,Y1-Y0-29,S,.44,.2);[M.fill(xx+3,yy,4,3,D,.2) for yy in range(Y0+34,Y1-4,9)]
        for j in range(5):M.add(X0+12,Y0+30+j,W0-24,1,-.26*(1-j/5))
    # doors
    def door(X0,Y1,open_=False):
        t=Y1-46;sh(X0,t,32,46,.24,5,5);M.plate(X0,t,32,46,S,.60,.2,True,5);M.sunk(X0+4,t+5,24,41,D,.12)
        if not open_:
            M.plate(X0+5,t+6,22,40,Bl,.42,.18,True,2)
            for j in range(4):M.sunk(X0+8,t+10+j*9,16,6,Bl,.30);M.fill(X0+9,t+14+j*9,14,1,Bl,.62)
            M.fill(X0+15,t+7,1,38,Bl,.12)
        else:
            for j in range(39):M.fill(X0+5,t+7+j,22,1,Bl,.08+j*.006)
        for j in range(4):M.lamp(X0+5+j*6,t-6,3,3,Ye,.92)
        M.plate(X0+1,t-9,30,9,D,.40,.18);[M.lamp(X0+4+j*7,t-6,3,3,Ye,.92) for j in range(4)]
    for y,x_ in np.argwhere(B(0x1d,0x1e)):door(x_*32,y*32+32,m[y,x_]==0x1e)
    # the bar
    for y,x_ in np.argwhere(B(0x4b)):
        X0,Y0=x_*32,y*32;sh(X0,Y0-34,64,98,.28,7,7);M.plate(X0-2,Y0-32,68,94,A,.70,.2,True,8);M.plate(X0+2,Y0-28,60,24,D,.36,.2,True,3);[M.fill(X0+5+j,Y0-26,1,20,D,.16+.10*(j%2)) for j in range(54)];text(M,X0+5,Y0-21,"CANTINA",Ye,.95,2)
        M.plate(X0+4,Y0+2,56,62,S,.44,.2,True,6);M.sunk(X0+9,Y0+8,46,54,D,.10)
        for j in range(52):M.fill(X0+10,Y0+10+j,44,1,Rd,.10+max(0,j-8)*.0125)
        for hx_,hh in((20,26),(43,22)):M.disc(X0+hx_,Y0+62-hh,4,D,.06,.03);M.fill(X0+hx_-5,Y0+65-hh,11,hh-3,D,.06)
        for xx in(X0+9,X0+45):M.plate(xx,Y0+8,10,54,Bd,.42,.2,True,2);M.fill(xx+4,Y0+14,2,40,Bd,.2)
        lit.append((X0+32,Y0+46));lamps.append((X0+32,Y0-16))
    # gateways through the houses, with a view of the town behind
    holes=np.zeros((h,w),bool)
    for y,x_ in np.argwhere(B(0x41)):
        X0,Y0=x_*32,y*32;Y,X=np.mgrid[:h,X0-8:X0+72];cx=X0+32
        def arch(rr,top,base):return (abs(X-cx+.5)<rr)&(Y>=top+rr-np.sqrt(np.clip(rr*rr-(X-cx+.5)**2,0,None)))&(Y<base)
        o=arch(36,Y0-6,224);i1=arch(29,Y0+1,226);i2=arch(20,Y0+18,218);i,e,dx,dy=stones(h,80,14,r,11,.6)
        N_=min(w,X0+72)-X0+8;V=np.zeros((h,80));Q=np.zeros((h,80),'i2');V[:,:N_]=M.l[:,X0-8:X0+72];Q[:,:N_]=M.m[:,X0-8:X0+72];z=.60+r.uniform(-.09,.09,i.max()+1)[i]-dy*.22-dx*.16;V[o]=np.where(e<1.1,.18,z)[o];Q[o]=Bd;V[i1]=(.30-(X-cx)*.004+noise(h,80,4,r)*.03-(Y-Y0)*.0008)[i1];Q[i1]=A;ed=i1&~arch(27,Y0+3,226);V[ed]=.12
        rim=dil(i2,iterations=2)&~i2&i1;V[rim]=.62;Q[rim]=A;Q[i2]=-1;V[i2&(Y>=208)]=0;Q[i2&(Y>=208)]=Sa;V[i2&(Y>=208)]=.72
        M.l[:,X0-8:X0+72]=V[:,:N_];M.m[:,X0-8:X0+72]=Q[:,:N_]
        M.lamp(X0+3,Y0+42,3,4,Gm,.92);lamps.append((X0+4,Y0+44,1))
    # canopies in front of the gates
    k=kinds(L)
    for x_,y_,n in runs((k[:28]==2)):
        if y_*8>=224:continue
        X0,Y0,W0=x_*8,y_*8,n*8;sh(X0+2,Y0+12,W0,20,.36,8,0);M.plate(X0,Y0,W0,13,S,.52,.2,True,0);M.fill(X0,Y0,W0,1,S,.86);M.fill(X0,Y0+1,W0,2,S,.97);M.fill(X0,Y0+3,W0,1,S,.36)
        for xx in range(X0+6,X0+W0-10,24):M.fill(xx,Y0+7,12,2,D,.2);M.fill(xx+1,Y0+7,4,1,Ye,.9)
        for xx in range(X0+10,X0+W0-8,64):M.pipe(xx,Y0+13,xx+9,Y0+24,1.5,S,.42,.3)
    M.l-=shadow
    # crates and the shadow they throw on the wall
    cs=np.zeros((h,w))
    CR=[];lab,n_=label(k[:30]==1)
    for i_,o_ in enumerate(find_objects(lab),1):
        q=lab[o_]==i_;bt=q.shape[0]
        while bt>0:
            row=q[bt-4:bt].all(0)
            for x_,_,n in runs(row[None]):CR.append(((o_[1].start+x_)*8,(o_[0].start+bt-4)*8,n*8,32))
            bt-=4
    for X0,Y0,W0,H0 in CR:
        a,b,c,d=M.box(X0+9,Y0+7,W0+9,min(H0,226-Y0));cs[b:d,a:c]=.30
    M.l=np.where(cs>0,M.l-gauss(cs,1.2),M.l)
    # the street
    Y,X=np.mgrid[224:h,:w];n=noise(h-224,w,4,r,1,16)*.05+noise(h-224,w,24,r,2,80)*.10;z=.36+np.clip((Y-224)/16,0,1)*.30+n+np.sin((Y-224)*1.5+noise(h-224,w,30,r,1,46)*6)*.03;z=np.where(Y>=246,z-.10-(Y-246)*.006,z);z=np.where(Y<227,z-.12,z)
    for X0,Y0,W0,H0 in CR:
        if Y0+H0>=240:a=slice(max(0,X0+4),min(w,X0+W0+20));z[4:18,a]-=.16
    M.l[224:h]=z;M.m[224:h]=Sa
    for _ in range(w//9):                                  # pebbles
        x_,y_,s=int(r.integers(2,w-6)),int(r.integers(228,h-5)),r.uniform(1,3.2);M.disc(x_,y_,s,Sa,.62,.4);M.add(x_-s,y_+s,2*s+2,1,-.18)
    for X0,Y0,W0,H0 in CR:
        for yy in range(Y0,min(Y0+H0,240),32):
            for xx in range(X0,X0+W0,32):crate(M,xx,yy,Gm,Rm,r)
    for a,b,t in H:                                        # sand blown against the walls
        for xx in range(a+4,b-20,60):
            if r.random()<.5:
                W1=int(r.integers(26,60));hh=r.uniform(3,7);qx=np.arange(W1);hp=np.sin(qx/W1*np.pi)**1.5*hh
                for i in range(W1):
                    if xx+i<w and not (M.m[222,xx+i] in(Gm,D,Bl,S)):n_=int(hp[i]);M.fill(xx+i,226-n_,1,n_,Sa,.70-i/W1*.18);M.add(xx+i,226-n_,1,1,.1)
    M.n60*=.4;M.grime(k=.03);p=Pic(w,h);M.paint(p,.55)
    for x_,y_ in lit:shine(p,x_,y_,30,"ffb040",16,16,.42)
    for q_ in lamps:shine(p,q_[0],q_[1],12,"60ff90" if len(q_)>2 else "ff6040",3,3,.5)
    # --- depth
    O=Out(p,(0,0),(0,w,46,262));O.solid=(k==1)|(k==2);hh=300;o=O
    sk=sky(1024,hh,r);O.back(sk,.0,.2)
    cc,ca=clouds(1024,hh,r,ramp("6c5880","a8788c","e09880","fcc490","fff0c8",n=7));O.back(cc,.03,.2,.025,ca)
    a,b=ridge(1024,hh,r,172,44,ramp("503858","7c5068","ac6c68","dc9c74","fccc94",n=9),.46,2,1);O.back(a,.12,.3,0,b)
    a,b=skyline(1024,hh,r,186,ramp("381c38","643448","985450","cc8858","f4c080",n=9),.40,1.15);O.back(a,.28,.45,0,b)
    a,b=skyline(1024,hh,r,204,ramp("200c24","482034","7c3c3c","b87048","ecb070",n=9),.34,1.8);O.back(a,.5,.7,0,b)
    f1,f2,f3=flyers();O.sprite("a",f1);O.sprite("b",f2);O.sprite("c",f3);O.sprite("bird",birds());O.sprite("mote",[pix("ab",dict(a="ffe8b0",b="d8a868")),pix("a",dict(a="ffe8b0")),pix("ba",dict(a="ffe8b0",b="d8a868"))]);O.sprite("warm",[glow(26,"ffb050")]);O.sprite("red",[glow(9,"ff5030")]);O.sprite("tip",[np.dstack([np.full((3,3,3),hx("ff5030"),"u1"),np.full((3,3),255,"u1")])])
    O.sprite("aw",cloth(r,34,15,ramp("4c1018","942420","d85034","ff9c70",n=6),ramp("8c6848","d8b888","fff0d0",n=5)));O.sprite("aw2",cloth(r,34,15,ramp("0c2848","1c5480","3c8cb8","90d4e0",n=6),ramp("8c6848","d8b888","fff0d0",n=5)))
    for i,(n_,y,v) in enumerate((("a",70,.34),("b",96,-.55),("c",56,.16),("b",120,.7))):O.add(n_,2,1+i%2,i*260,y,v,.1,2.)
    for i in range(7):O.add("bird",2,2,i*130+r.uniform(0,40),r.uniform(56,116),.45+r.uniform(-.1,.2),.2,5.,7.)
    for i in range(3):O.add("bird",2,3,i*300+90,r.uniform(66,100),-.8,.3,7.,5.)
    for i in range(16):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(.05,.18),r.uniform(22,40),232.,1.)
    for i,(y,x_) in enumerate(np.argwhere(B(0x29))):
        if i%2==0 and y>=2 or i%3==1:O.add("aw" if i%4 else "aw2",0,8,x_*32-1,y*32-6,7.,i*1.7)
    for x_,y_ in roofs:O.add("tip",7,8,x_,y_,40.,60.)
    for x_,y_ in lit:O.add("warm",8,8,x_-26,y_-26,r.uniform(9,20),46.)
    for q_ in lamps:O.add("red",8,8,q_[0]-9,q_[1]-9,14.,60.) if len(q_)==2 else 0
    O.save(l);return p,O
if __name__=="__main__":
    p,O=town();b=np.zeros((p.h,p.w,3),"u1")
    for c,a,fx,fy,d in O.far:
        t=lambda q:np.tile(q[:p.h] if len(q)>=p.h else np.pad(q,((0,p.h-len(q)),)+((0,0),)*(q.ndim-1),mode="edge"),(1,-(-p.w//q.shape[1]))+((1,) if q.ndim==3 else ()))[:,:p.w];aa=t(a);b[aa]=t(c)[aa]
    im=np.asarray(p.im(b))[46:262];Image.fromarray(np.concatenate([im[:,i*896:(i+1)*896] for i in range(4)])).resize((1792,1728),0).save(HERE+"/../v/c03.png")
