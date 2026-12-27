"""The hangars of the battle station: levels 13 and 23."""
from works import *
from bay import FAL as F4
from ds import deep
import figs
def space(w,h,r,planet=True):
    "stars, thin nebula and a planet; repeats sideways"
    a=stars(w,h,r,int(w*h/420));Y,X=np.mgrid[:h,:w]
    n=noise(h,w,90,r,4);e=np.clip((X-(w-120))/120,0,1);n=n*(1-e)+n[:,:1]*e;v=np.clip(.12+n*.16,0,.5);c=tone(v,ramp("03040c","080c20","101840","20205c","382870","5c3c80",n=8),dith=.9);s=a.max(2)>90;a=np.where(s[...,None],a,c)
    if planet:
        cx,cy,R_=w*.62,h*.46,58;d=np.hypot(X-cx,Y-cy);m=d<R_;z=np.sqrt(np.clip(1-(d/R_)**2,0,1));g=noise(h,w,16,r,3,30);l=np.clip(.10+.95*np.clip(-(X-cx)/R_*.62-(Y-cy)/R_*.46+z*.42,0,1),0,.99);sea=ramp("04081c","0c2450","1c5890","44a0d0","a0e0f0",n=10);land=ramp("0c0c14","2c3828","5c7040","a0a060","e8e0a8",n=10);cl=noise(h,w,9,r,3,26)>.42;c=np.where((g>.12)[...,None],tone(l,land),tone(l,sea));c=np.where(cl[...,None],tone(np.clip(l*1.1,0,.99),ramp("0c1020","485878","a0b4cc","f0f8ff",n=9)),c);a[m]=c[m];rim=(d>=R_)&(d<R_+2)&((X-cx)+(Y-cy)<R_*.5);a[rim]=hx("4c90d0")
    return a
def teeth(M,k4,m,r,St,N):
    "steel teeth along what carries them, their points glow"
    h,w=k4.shape;sol=M._sol
    def cone(x,y,dx,dy,L):
        for j in range(L):
            b=(1-j/L)**.8*3.8+.2
            for q in range(int(-b-.5),int(b+.5)+1):
                X=int(x+dx*j+(q if dy else 0));Y=int(y+dy*j+(q if dx else 0))
                if 0<=X<M.w and 0<=Y<M.h:u=q/(b+.4);M.m[Y,X]=N if j>L-6 else St;M.l[Y,X]=(.62 if u<-.3 else .92 if u<.2 else .36)-(1-j/L)*.18 if j<=L-6 else .62+(j-L+6)*.07
    lab,n=label(k4)
    for y in range(h):
        for x in range(w):
            if not k4[y,x]:continue
            if y+1<h and sol[y+1,x]:cone(x*8+3,y*8+7,0,-1,14+int(r.integers(5)))
            elif y>0 and sol[y-1,x]:cone(x*8+3,y*8,0,1,14+int(r.integers(5)))
            elif x>0 and sol[y,x-1]:cone(x*8,y*8+3,1,0,14+int(r.integers(5)))
            elif x+1<w and sol[y,x+1]:cone(x*8+7,y*8+3,-1,0,14+int(r.integers(5)))
def bulk(M,k01,r,P,t,B):
    "the thick body of the station: heavy plates, seams, pipes, small lit slits; darker the deeper inside"
    h,w=k01.shape;free=k01.copy();e=edt(np.pad(k01,1,mode="edge"))[1:-1,1:-1];M._b=[]
    for y in range(h):
        for x in range(w):
            if not free[y,x]:continue
            for a,b in((3,2),(2,2),(4,1),(2,1),(1,2),(1,1)):
                if (r.random()<.5 or (a,b)==(1,1)) and y+b<=h and x+a<=w and free[y:y+b,x:x+a].all():break
            free[y:y+b,x:x+a]=False;X0,Y0,W0,H0=x*32,y*32,a*32,b*32;dp=min(1,(e[y:y+b,x:x+a].min()-1)/2.5);v=.46-.24*dp+r.uniform(-.04,.04);M.plate(X0,Y0,W0,H0,P,v,.14*(1-dp*.4),True,4);u=r.random()
            if u<.3:
                M.sunk(X0+6,Y0+7,W0-12,H0-14,P,v-.10,.10)
                for q in range(X0+10,X0+W0-12,7):M.add(q,Y0+10,3,H0-20,.07);M.add(q+3,Y0+10,1,H0-20,-.12)
            elif u<.55:
                for yy in range(Y0+7,Y0+H0-6,8):M.add(X0+5,yy,W0-10,3,.06);M.add(X0+5,yy+3,W0-10,1,-.14)
            elif u<.75:
                M.rivets(X0,Y0,W0,H0,9,.13);M.sunk(X0+W0//2-9,Y0+10,18,6,t.D,.12);
                if dp<.7:M.fill(X0+W0//2-7,Y0+12,14,2,B,.80)
            else:
                M.pipe(X0+3,Y0+9,X0+W0-3,Y0+9,3,P,v,.3,rings=22);M.pipe(X0+3,Y0+19,X0+W0-3,Y0+19,4,P,v-.04,.3,rings=30);M.rivets(X0,Y0,W0,H0,12,.10)
def hang(l):
    L=lev(l);m=L["m"].copy();H,W=m.shape;h,w=H*32,W*32;r=G(l*3);k=kinds(L);M=Metal(w,h,l);t=mats(M);P=M.mat("080a12","161c28","2a3444","445060","68788a","98a8b4","dce8ec",n=11);P2=M.mat("060812","101826","1c283c","2c3c54","485c78","7890ac","c0d8e8",n=11);V=M.mat("0c0818","241440","402468","64388c","9060b4","c49cdc","f8ecff",n=9);C=M.mat("101018","30343c","5c6068","90928c","c4c4b4","f4f0dc",n=10);St=M.mat("0c1018","344058","7084a0","b4c4d8","f4fcff",n=9);N=M.mat("04103c","1050b0","30a8f0","a0f0ff","ffffff",n=8)
    B=lambda *b:np.isin(m,b);sol=k==1;M._sol=sol
    if l==13:fl={0x54,0x55};col={2};strip={0x15};lampb={0x56,0x16};dk={1};crates={0x07,0x4b,0x4e,0x4f,0x4c,0x4d,0x50,0x51,0x52,0x53};craftb=set(range(0x17,0x4b))-{0x3e}|set(range(0x5e,0x61))|set(range(0x61,0x94))-{0x8a};deck={0x3e,0x8a};out=outside(m)
    else:fl={0x06,0x12,0x13};col={2,0x48};strip={0x15,0x0e,0x11};lampb={0x14,0x16};dk={1,0x49};crates={4,7,8};craftb=set(range(0x17,0x48))-{0x3e};deck={0x3e};out=np.zeros_like(m,bool)
    deck_=set(np.unique(m[30 if l==13 else 6]))-{1,2,3,4} if l==13 else {0x3e,*range(0x3f,0x48)}
    free=~out&~B(*col,*dk,3,5);lights=wallpanels(M,free,r,P2,t,.75);ff=up32(free);M.l=np.where(ff,M.l*.82,M.l)
    # light strips
    stripx=[]
    for x,y,n in runs(B(*strip),True):
        X,Y,N_=x*32,y*32,n*32;M.plate(X+2,Y,28,N_,P,.42,.14,True,0)
        for q in(7,20):
            M.sunk(X+q-1,Y+2,7,N_-4,t.D,.12)
            for yy in range(Y+4,Y+N_-10,16):
                on=(x*5+yy//16*3+q)%7!=0;M.fill(X+q+1,yy,3,12,t.W if on else N,(.80 if l==13 else .40) if on else .15);M.fill(X+q+2,yy,1,12,t.W if on else N,(.97 if l==13 else .56) if on else .2)
        stripx.append((X+16,Y+N_//2,N_))
    # openings to space or to the shafts
    plain=B(0,0x16,0x14,0x56,0x57,0x58,0x59,0x4a)&free;win=[];used=np.zeros((H,W),bool)
    if l==13:                                              # the great gate between the pillars
        for X in range(4,46):pass
        gates=[(136,736,1384,208)]
    else:gates=[]
    for y in range(1,H-1):
        for x in range(1,W-2):
            a,b=((3,2),(2,2),(1,2),(2,1),(1,1))[int(r.integers(5))]
            if l==13 and y>=22 and x<48:continue
            if y+b<=H and x+a<=W and plain[y:y+b,x:x+a].all() and not used[max(0,y-1):y+b+1,max(0,x-1):x+a+1].any() and r.random()<(.30 if a*b>1 else .12):used[y:y+b,x:x+a]=True;win.append((x*32+6,y*32+6,a*32-12,b*32-12))
    for q in win:window(M,*q,P,t,0)
    if l==13:
        X0,Y0,W0,H0=gates[0];M.fill(X0-8,Y0-32+0,W0+16,H0+72,P2,.30)
        for q in range(X0-8,X0+W0,32):M.plate(q,Y0-10,32,18,P,.46,.18,True,3);M.fill(q+8,Y0-3,16,3,N,.75)
        bw=(W0)//7
        for i in range(7):
            a=X0+i*bw+14;M.plate(a-14,Y0+8,14,H0+40,P,.44,.2);M.pipe(a-7,Y0+8,a-7,Y0+H0+48,5,St,.40,.40,rings=20);b_=bw-14
            Y,X=np.mgrid[Y0+12:Y0+H0+20,a+2:a+b_-2];u,v=X-a-2,Y-Y0-12;ww,hh=b_-4,H0+8;kk=(u+v>=16)&(ww-1-u+v>=16)&(u+hh-1-v>=4)&(ww-1-u+hh-1-v>=4);M.m[Y[kk],X[kk]]=-1;rim=dil(np.pad(kk,3),iterations=3)[3:-3,3:-3]&~kk;M.m[Y[rim],X[rim]]=N;M.l[Y[rim],X[rim]]=.66
            for q in(20,ww-24):M.fill(a+q,Y0+H0+20,8,18,P,.52)
            M.plate(a,Y0+H0+20,b_,22,P2,.40,.16);[M.fill(a+8+j*12,Y0+H0+26,6,2,(N,t.R,t.Y)[(i+j)%3],.8) for j in range(b_//12-1)]
    M.shade(up8(sol),22,.40);M.grime(k=.05)
    # lamps of the original
    for y,x in np.argwhere(B(*lampb)):
        pass
    # the hull outside
    if out.any():bulk(M,out,r,P,t,N);o8=up32(out);M.l=np.where(o8,M.l*.72,M.l)
    bulk(M,B(*dk),r,P,t,N)
    # pillars with ribs
    for x,y,n in runs(B(*col),True):
        X,Y,N_=x*32,y*32,n*32;L_=x>0 and m[y,x-1] in col;R__=x+1<W and m[y,x+1] in col
        for q in range(4):M.pipe(X+q*8+3.5,Y,X+q*8+3.5,Y+N_,4,C,.44,.46,rings=0)
        for yy in range(Y-Y%64+28,Y+N_-5,64):
            if yy>=Y:M.plate(X,yy,32,8,P,.46,.2);[M.fill(X+3+q*8,yy+3,3,2,t.K,.3) for q in range(4)]
    for x,y,n in runs(B(3),True):
        X,Y,N_=x*32,y*32,n*32;M.fill(X,Y,32,N_,P,.36);M.pipe(X+8,Y,X+8,Y+N_,7,St,.44,.42,rings=18);M.fill(X+17,Y,3,N_,N,.9)
        for yy in range(Y,Y+N_,32):M.plate(X+20,yy,12,32,V,.42,.18,True,2);M.fill(X+24,yy+12,4,8,V,.85)
    # floors
    for y in range(H):
        for x,_,n in runs(B(*fl)[y:y+1]):
            X,Y,N_=x*32,y*32,n*32;full_=m[y,x] in(0x06,0x13)
            if full_ and m[y,x]==0x13 or l==23 and m[y,x]==6:
                M.fill(X,Y+20,N_,12,P,.36);[M.plate(q,Y+22,16,10,P,.38,.14) for q in range(X,X+N_,16)]
            M.fill(X,Y,N_,24,P,.3)
            for j,v in enumerate((.90,.99,.80,.60,.44,.12)):M.fill(X,Y+j,N_,1,St,v)
            for q in range(X,X+N_,16):M.plate(q,Y+6,16,11,P,.44,.16);M.fill(q+4,Y+10,8,2,N if (q//16)%3==0 else t.D,.85 if (q//16)%3==0 else .2)
            for j,v in enumerate((.70,.60,.52,.44,.36,.26,.10)):M.fill(X,Y+17+j,N_,1,V,v)
            for q in range(X+4,X+N_,12):M.add(q,Y+18,1,5,-.12)
    # the deck: shining floor
    Dk=up32(B(5));dy=(31 if l==13 else 7)*32
    for x,y,n in runs(B(5)):
        X,Y,N_=x*32,y*32,n*32
        for j in range(32):M.fill(X,Y+j,N_,1,St if j<3 else V,(.86,.99,.74)[j] if j<3 else (.62-.012*j if (j%9)<7 else .22))
        for q in range(X,X+N_,48):M.fill(q+6,Y+5,26,3,N,.88);M.add(q,Y+3,1,29,-.2)
    x0,x1,yb=(128,1760,960) if l==13 else (928,1536,192)
    zz=np.arange(12);[M.fill(x0,yb+20+j,x1-x0,1,St,.44-.024*(11-j)) for j in range(12)];[M.add(q+j//1,yb+20+j,1,1,-.12) for q in range(x0,x1-12,40) for j in range(12)]
    # crates
    Rd=M.mat("180408","5c1018","a02c2c","e06850","ffc0a0",n=9)
    for y,x in np.argwhere(B(*crates)):
        X,Y=x*32,y*32;b=int(m[y,x]);big=(b==0x4c and l==13) or (b==4 and l==23)
        if big:bigbox(M,X,Y,Rd if l==13 else St,t,r)
        elif b==0x4d:[longbox(M,X,Y+j,Rd,r) for j in(0,16)]
        elif 0x50<=b<=0x53 and l==13:
            for i in(0,16):M.plate(X+i,Y+8,16,24,Rd if (b,i) in((0x51,0),(0x52,0),(0x52,16),(0x53,16)) else C,.46,.2,True,4);M.pipe(X+i+8,Y+11,X+i+8,Y+29,4.6,Rd if (b,i) in((0x51,0),(0x52,0),(0x52,16),(0x53,16)) else C,.5,.4,rings=7)
        else:
            for i in(0,16):
                for j in(0,16):q=(i>0)+(j>0)*2;red={0x4b:(0,),0x4e:(2,),0x4f:(0,1,2,3)}.get(b,()) if l==13 else ();blu=b in(7,0x4b) and q==1;box16(M,X+i,Y+j,Rd if q in red else t.B if blu else C,r,1 if blu else 0)
    teeth(M,(k==4),m,r,St,N)
    # lifts and ladders
    for x,y,n in runs(B(9),True):
        X,Y,N_=x*32+6,y*32,n*32;M.fill(X,Y,22,N_,t.K,.35);ladder(M,X,Y,22,N_,V)
    for x,y,n in runs(B(0x0a,0x0b),True):
        X,Y,N_=x*32+4,y*32,n*32;M.fill(X,Y,24,N_,t.K,.4)
        for a in(0,22):M.pipe(X+a+1,Y,X+a+1,Y+N_,2,St,.5,.4,rings=12)
        for j in range(N_):M.fill(X+4,Y+j,16,1,V,.12+.20*(1-abs((j%32)-16)/16))
        for yy in range(Y+6,Y+N_-12,32):
            for j in range(6):M.fill(X+11-j,yy+j,2*j+2,1,N,.78)
            M.fill(X+9,yy+6,6,8,N,.55)
        if m[y,x]==0x0b:M.plate(X-3,Y-1,30,6,St,.7,.2)
    for y,x in np.argwhere(B(0x5a)) if l==13 else ():
        X,Yt=x*32,y*32+12;M.plate(X,Yt,32,52,St,.6,.2,True,5);M.sunk(X+5,Yt+6,22,46,t.K,.2);[M.fill(X+6,Yt+8+j,20,1,V,.10+j*.006) for j in range(44)];M.fill(X+8,Yt+2,16,3,N,.95)
        for j in range(4):M.fill(X+3+j*7,Yt-7,4,4,N,.95)
    p=Pic(w,h);M.n60*=.3;M.paint(p,.5)
    # ships
    R=ramp("08080e","1c2028","343a44","555c64","808890","b0b6b8","dce0dc","fcfcf4",n=12);R2=ramp("040a18","0c2444","1c4c80","3c84b8","90d0e8","ecfcff",n=9);ims=L["im"]
    if l==13:
        keep=set(craftb);ship(p,L,(160,832,656,980),keep,R,R2,(0,111),9,.16,stern=472)
        for a in(736,896,1056):ship(p,L,(a,864,a+128,980),keep,ramp("06080e","181e2c","303a50","505e78","8090a8","c0ccd8","f8fcff",n=12),R2,None,a,.12,2)
        ship(p,L,(1184,736,1408,980),keep,R,R2,None,5,.16,3)
    else:ship(p,L,(1216,64,1536,212),set(craftb),R,R2,(0,111),9,.16)
    # what stands on the deck shines in it
    q=p.c[yb+20-44:yb+20][::-1].astype(float);n_=32;a=np.linspace(.34,.05,n_)[:,None,None];b=p.c[yb+20:yb+20+n_,x0:x1].astype(float);ok=p.a[yb+20-44:yb+20][::-1][:n_,x0:x1];p.c[yb+20:yb+20+n_,x0:x1]=np.where(ok[...,None],np.minimum(255,b*(1-a)+q[:n_,x0:x1]*a*1.25),b).astype("u1")
    O=Out(p,(0,0),(0,w,0,h));O.solid=(k==1)|(k==2);common(O,r)
    if l==13:O.back(space(1024,420,r),.05,.05)
    else:O.back(deep(768,900,r,("04060e","0a1020","141e36","203050","34486c","506c90","80b0d0","d0f0ff")),.4,.33)
    tie=[f for p_,f in figs.types()[37][1] if f];from_=None
    if l==13:
        import people;f=people.build();ti=[v for (ty,_),v in f.items() if ty==37];O.sprite("tie",[ti[0][0]]);O.sprite("tie2",[ti[-1][0]]) ;
        small=[pix(z,dict(a="2c3860",b="5c70a8",c="a8c0e0",d="ffffff")) for z in ("b...b\nbacab\nbbdbb\nbacab\nb...b",)];O.sprite("tis",small)
        for i,(n_,y,v) in enumerate((("tis",60,.9),("tis",70,.9),("tis",110,-.7),("tie",80,1.6),("tis",140,.5))):O.add(n_,2,0,i*210 if i!=1 else 14,y,v,.05,3.,0.)
        O.sprite("shoot",[pix("....a\n...bc\n..b..",dict(a="ffffff",b="7090d0",c="c0d8ff"))])
    for x_,y_ in lights:O.add(("tipb","tipy","tip","tipg")[int(r.integers(4))],7,8,x_+19+5*int(r.integers(4)),y_-3,r.uniform(20,70),r.uniform(20,90))
    for y,x in np.argwhere(B(*lampb)):
        if l==13 and y>=22 and x<48:continue
        if (m[y,x] in(0x56,0x14)):
            X,Y=x*32+3,y*32+26;p.c[Y-2:Y+3,X-2:X+3]=hx("141820");p.c[Y-1:Y+2,X-1:X+2]=hx("ff6848" if l==13 else "d070ff");O.sprite("viol",[glow(16,"b050ff")]) if "viol" not in O.names else 0;O.add("red" if l==13 else "viol",8,8,X-(9 if l==13 else 16),Y-(9 if l==13 else 16),r.uniform(12,30),70.)
    im=L["im"].astype(int)
    for y,x in np.argwhere(B(*craftb)):                    # lights on the ships
        b=im[y*32:y*32+32,x*32:x*32+32];q=b.min(2)>=110
        for yy,xx in np.argwhere(b.max(2)>=220):
            if 1<yy<30 and 1<xx<30 and (b[yy-2,xx]==0).all() and (b[yy+2,xx]==0).all() and (b[yy,xx-2]==0).all() and (b[yy,xx+2]==0).all() and (b[yy-1:yy+2,xx-1:xx+2].max(2)>0).sum()>=5:X_,Y_=x*32+xx,y*32+yy;p.c[Y_-1:Y_+1,X_-1:X_+1]=hx("e0f8ff");O.add("cold",8,8,X_-24,Y_-24,r.uniform(12,30),40.)
    for i in range(10):
        if l==23:
            y,x=np.argwhere(B(0x16))[int(r.integers(B(0x16).sum()))];O.add("steam",0,8,x*32,y*32-8,r.uniform(6,9),r.uniform(0,15))
    if l==13:
        for x_ in(250,470,1220,1390):O.add("steam",0,8,x_,942,r.uniform(6,9),r.uniform(0,15))
    for i in range(6):O.add("mote",5,8,r.uniform(0,420),r.uniform(0,230),r.uniform(.02,.08),r.uniform(4,12),232.,1.)
    O.save(l);return p,O
if __name__=="__main__":
    for l in map(int,sys.argv[1:]):p,O=hang(l);show(p,O,"c%02d.png"%l)
