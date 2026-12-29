"""The goalkeeper's kit, made after photographs of real ones: mask with a cat-eye cage and a clear throat guard, trapper with a laced web,
blocker, leg pads, skates. Forms of clay.py, wires and laces as bent tubes."""
from gear import *
GK=1.32;KG=lambda P:H(P,GK)
# ------------------------------------------------ leg pad: beside, behind, how high on the pad (0.2 the ankle, 0.475 the knee)
up_=unit(kn-an);xs=unit(X-up_*(X@up_));ys=np.cross(up_,xs);LEG=np.stack([xs,ys,up_]);LL=np.linalg.norm(kn-an);PX=.012
def shank(P):Q=(P-an)@LEG.T;s=Q[:,2];z=np.where(s<0,.2+s*1.10,np.where(s<LL,.2+s*.275/LL,.475+(s-LL)*1.28));return np.c_[Q[:,0]-PX,Q[:,1],z],s
TOP=.755;yc=lambda z:-.128-.205*step(.262,.075,z)-.028*step(.47,.76,z)
wide=lambda z:.143+.008*step(.20,.40,z)-.016*step(.62,.76,z)-.004*step(.2,.05,z)
def lift(z):return np.where(z<.2,(z-.2)/1.10,np.where(z<.475,(z-.2)*LL/.275,LL+(z-.475)/1.28))
def place(x,y,z):return an+np.c_[np.asarray(x)+PX,y,lift(np.asarray(z))]@LEG
SEAMS=((.222,.0110),(.335,.0045),(.430,.0085),(.492,.0085),(.554,.0085),(.655,.0045))
def pad(l):
    "one flat board with square shoulders, seams across, a bound inner edge and the roll down the outer one"
    T=.043;z=[.072,.076,.086,.12,.16,.195]
    for h,k in SEAMS:z+=[h-.0075,h-.0035,h,h+.0035,h+.0075] if l==0 else [h-.007,h,h+.007]
    z=sorted(set(z+[.28,.38,.60,.70,.738,.749,.755]));R=[]
    for q in z:
        w=float(wide(q));e=min(q-.072,TOP-q);t=T-.018*(1-min(1,e/.016))**2;w1=w-.014*(1-min(1,e/.016))**2;g=max([k*np.exp(-((q-h)/.0034)**2) for h,k in SEAMS]);k=.016*float(step(.21,.06,q));y=float(yc(q))
        F=-t+g;p=[(-w1,t*.55),(-w1-.002,.0),(-w1-.0005,-t*.62),(-w1+.004,-t*.92),(-w1+.011,F-.0025),(-w1+.018,F-.0015),(-w1+.022,F+.0030),(-w1+.028,F)]                     # inner edge with its binding
        p+=[(x,F) for x in((-.07,-.03,.01,.05) if l==0 else(-.03,.03))]+[(.084,F),(.0885,F+.006)]
        r=.0262*(1 if .2<q<.72 else .86);cx=w1-.0175;n=8 if l==0 else 5
        p+=[(cx+r*sin(a),-T*.40-r*1.18*cos(a)+g*.35) for a in np.linspace(-1.05,2.5,n)]                                                                                    # the outer roll
        p+=[(w1-.012,t*.75),(w1-.03,t),(0,t),(-w1+.02,t)];p=np.array(p);R.append(place(p[:,0]+k,p[:,1]+y,np.full(len(p),q)))
    return swept(R)
def wraps(P):
    "behind it: knee block, calf and thigh wings"
    Q,s=shank(P);B=np.c_[Q[:,0],(P-an)@ys,s];d=box(B,(.100,-.040,LL*.50),(.013,.074,.155),.010);d=melt(d,box(B,(.102,-.046,LL+.03),(.013,.070,.062),.010),.012);d=np.minimum(d,box(B,(-.098,-.058,LL*.97),(.016,.054,.070),.012));return melt(d,box(B,(-.090,-.055,LL*.45),(.011,.049,.120),.010),.012)
tail=lambda P:(lambda Q:Q[0][:,1]-yc(Q[0][:,2])-.024)(shank(P))
face_=lambda P:(lambda Q,s:Q[:,1]-yc(Q[:,2])<-.010)(*shank(P))
def art(P):
    "the painted pattern: a blade-like slash over the shin and a broad one over the thigh, the roll in the team's colour"
    Q,s=shank(P);x,z=Q[:,0],Q[:,2];lo=np.minimum(z-(.236+.42*(x+.13)),(.330+.42*(x+.13))-z);th_=np.minimum(z-(.520-.30*(x+.13)),(.640-.30*(x+.13))-z);return np.maximum(lo,th_),np.maximum(lo-.016,th_-.018),x-.0885-.0*z,.222-z,x-.1010
gate=lambda g:(lambda P:np.where(face_(P)|(g==2),art(P)[g],-.02))
def p_pad(C,N):
    a,b,r,t,_=art(C);o=np.full(len(C),"pad",object);f=face_(C);o[f&(a>0)&(r<0)]="pad2";o[f&(b>0)&(r<0)]="red";o[(r>0)&(shank(C)[0][:,2]>.222)]="pad";o[(r>0)&(_<0)&(shank(C)[0][:,2]>.222)]="pad2";o[(tail(C)>0)]="inner";return o
def straps(P):
    Q=(P-an)@LEG.T;d=np.full(len(P),9.)
    for s,r in((.10,.086),(.24,.100),(LL-.03,.104)):c=(abs(Q[:,0]-PX)**2+(Q[:,1]*.96+.004)**2)**.5;d=np.minimum(d,np.sqrt(np.maximum(abs(c-r)-.002,0)**2+np.maximum(abs(Q[:,2]-s)-.011,0)**2)-.0025)
    return np.maximum(d,-.050-Q[:,1])
def toe(l):
    "the laces from the tip of the pad to the skate"
    F=lambda x,y,z:O+V(x,y,z);w=[]
    for s in(-1,1):w.append((bend(F(.012+s*.040,-.292,.050),F(s*.012,-.170,.056),5,V(0,0,-.010)),.0034,4))
    return tubes(w)
# ------------------------------------------------ trapper. a: along the hand, b: to the thumb, c: out of the palm
C0=V(.058,.026);TW=radians(38)
def polar(Q):x=Q[:,0]-C0[0];y=Q[:,1]-C0[1];return np.hypot(x,y),np.arctan2(y,x)
away=lambda t:np.arctan2(np.sin(t-TW),np.cos(t-TW))
def brimr(t):q=away(t);return .102+.030*np.exp(-(q/.75)**2)+.010*np.exp(-((abs(q)-1.75)/.5)**2)-.006*np.exp(-((abs(q)-pi)/.5)**2)
def brimc(t):q=away(t);return .030+.024*np.cos(2*q)*np.where(abs(q)<pi/2,.55,1.)+.012*np.exp(-((abs(q)-1.2)/.45)**2)
def bowl(r,t):k=np.clip(r/brimr(t),0,1.3);return brimc(t)*k**2.3-.052*(1-k**2.6)
webbed=lambda Q:(lambda r,t:np.minimum(.52-abs(away(t)),np.minimum(r-.052,brimr(t)-.010-r)))(*polar(Q))
def trapper(P):
    Q=KG(P);r,t=polar(Q);c=Q[:,2];R=brimr(t);k=np.clip(r/R,0,1.2);slope_=1/np.sqrt(1+(1.9*k**1.5)**2);th=.0075+.006*step(.9,.3,k)
    d=np.maximum((abs(c-bowl(r,t))*slope_-th),r-R);d=cut(d,np.maximum(-webbed(Q),abs(c-bowl(r,t))-.03),.002)                      # the shell, open where the web is
    for q in(-.052,-.020,.012):d=melt(d,cone(Q,(-.005,q,-.054),(.105,q-.010,-.026),.0135,.0115),.005)                          # fingers on the back
    d=melt(d,cone(Q,(-.01,.055,-.040),(.045,.108,.006),.018,.014),.007)                                                       # thumb
    e=np.c_[Q[:,0]+.070,Q[:,1],Q[:,2]+.8*Q[:,1]**2*0];w=np.hypot(Q[:,1]*.86,Q[:,2]+.004)                                       # the cuff: a stiff board bent round the wrist
    f=np.maximum(np.maximum(abs(w-.066)-.0095,abs(Q[:,0]+.082)-.044),Q[:,2]-.030);f=both(f,abs(Q[:,0]+.082)-.044,.008);f+=.004*np.exp(-((Q[:,0]+.050)/.0035)**2)
    d=melt(d,f,.006);d=melt(d,cone(Q,(-.115,0,-.004),(-.03,0,-.004),.052,.050,(Z,.80)),.004);d=cut(d,np.maximum(bowl(r,t)+.0055-c,r-R+.003),.002);d=np.maximum(d,-.132-Q[:,0]);d=cut(d,cone(Q,(-.17,0,-.004),(-.066,0,-.008),.047,.040,(Z,.80)),.003);return d*GK
def p_trap(C,N):
    Q=KG(C);r,t=polar(Q);c=Q[:,2];n=(N@Mh.T)[:,2];o=np.full(len(C),"pad",object);k=r/brimr(t);o[(n>.0)&(k<1.)&(Q[:,0]>-.052)&(c>bowl(r,t)-.004)]="felt";o[(k<.90)&(n<-.1)&(Q[:,0]>-.036)]="pad2"
    q=Q[:,0]+.082;w=(q<.030)&(Q[:,0]<-.045);o[w&(abs(q+.004)<.022)]="pad2";o[w&(abs(q+.004)<.010)]="red";o[(np.hypot(Q[:,1]*.86,c+.004)<.0560)&(Q[:,0]<-.05)&((r>brimr(t))|(c<bowl(r,t)-.004))]="inner";return o
def handback(a,b,c):return wr+Mh.T@(V(a,b,c)*GK)
def web(l):
    "the T of leather straps and the laces that hold it"
    w=[];s=4
    at=lambda r,t:handback(C0[0]+r*cos(t),C0[1]+r*sin(t),float(bowl(V(r),V(t))[0])+.0045)
    line=lambda r0,t0,r1,t1,n=4:[at(r0+(r1-r0)*i/(n-1),t0+(t1-t0)*i/(n-1)) for i in range(n)]
    R=lambda t:float(brimr(V(t))[0])
    for q in(-.055,.055):w.append((line(.046,TW+q*2.2,R(TW+q)-.004,TW+q,6),.0074,6,.55))                                        # two leather straps side by side
    for i in range(6 if l==0 else 4):
        u=.060+i*(.058 if l==0 else .056)/(5 if l==0 else 3)
        for s in(-1,1):w.append((line(u,TW+s*.10,u+.006,TW+s*.54,3),.0030,4))
        w.append((line(u+.004,TW-.13,u+.004,TW+.13,3),.0032,4))
    for s in(-1,1):w.append((line(.054,TW+s*.33,R(TW+s*.33)-.004,TW+s*.31,5),.0030,4))
    return tubes(w)
def rim(l):
    "the bound edge all round"
    n=40 if l==0 else 20;P=[];
    for i in range(n+1):t=TW+pi+2*pi*i/n;P.append(handback(C0[0]+brimr(V(t))[0]*cos(t),C0[1]+brimr(V(t))[0]*sin(t),brimc(V(t))[0]))
    return tube(P,.0125,7 if l==0 else 5)
def rimlace(l):
    "the lacing over the rim, on both sides of the web"
    w=[]
    for s in(-1,1):
        for i in range(7):
            t=TW+s*(.72+i*.20);R=float(brimr(V(t))[0]);c=float(brimc(V(t))[0]);t2=t+s*.07;f=lambda r,h,q:handback(C0[0]+r*cos(q),C0[1]+r*sin(q),h);w.append(([f(R-.013,c-.004,t),f(R-.004,c+.0104,(t+t2)/2),f(R+.0104,c-.001,t2)],.0027,4))
    return tubes(w)
# ------------------------------------------------ blocker
BL=(.146,.080)
bent=lambda a:-.070-.55*(a-.01)**2-.45*step(.075,.16,a)*np.maximum(a-.075,0)
def flat_(Q):return np.c_[Q[:,0]-.012,Q[:,1]-.004,Q[:,2]-bent(Q[:,0])]
def board(l):
    "a bent slab: bound edge, two layers of foam, two seams across"
    A,B_=BL;T=.0155;a=[-A,-A+.0015,-A+.006,-A+.014,-A+.017,-A+.021]
    for h in(-.052,.060):a+=[h-.006,h-.0028,h,h+.0028,h+.006] if l==0 else [h-.006,h,h+.006]
    a=sorted(a+[-.09,0,.025,.09]+[A-.021,A-.017,A-.014,A-.006,A-.0015,A]);R=[]
    for q in a:
        e=A-abs(q);i=.006*(1-min(1,e/.006))**2;w=B_-i;t=T-i;g=max(.0060*np.exp(-((q-h)/.0030)**2) for h in(-.052,.060));u=.0026*np.exp(-((e-.017)/.0022)**2);f=-t+max(g,u)
        p=[(w-.005,t),(w-.0008,t-.004),(w,.0030),(w-.0030,.0008),(w-.0030,-.0008),(w,-.0030),(w-.0008,-t+.0050),(w-.0055,-t),(w-.013,-t),(w-.0165,min(0,f+.0026)),(w-.020,f),(.030,f),(-.030,f),(-w+.020,f),(-w+.0165,min(0,f+.0026)),(-w+.013,-t),(-w+.0055,-t),(-w+.0008,-t+.0050),(-w,-.0030),(-w+.0030,-.0008),(-w+.0030,.0008),(-w,.0030),(-w+.0008,t-.004),(-w+.005,t)]
        x=q+.012;p=np.array(p);R.append((wr+(np.c_[np.full(len(p),x),p[:,0]+.004,p[:,1]+float(bent(V(x))[0])]*GK)@Mh)*MIR)
    return swept(R)
def palmside(P):
    "what lies between board and hand: the fingers' guard and the wrist's"
    B=flat_(KG(P*MIR));d=box(B,(.040,-.068,.034),(.082,.0090,.036),.007);d=melt(d,box(B,(.110,-.030,.030),(.0115,.046,.030),.007),.010);return np.minimum(d,box(B,(-.070,.060,.030),(.046,.010,.026),.007))*GK
def blart(P):B=flat_(KG(P*MIR));a,b=B[:,0],B[:,1];q=a-.55*b;return .056-abs(q-.004),.038-abs(q-.004),B[:,2]
def p_board(C,N):a,b,c=blart(C);B=flat_(KG(C*MIR));o=np.full(len(C),"pad",object);f=c<-.0025;o[f&(a>0)]="pad2";o[f&(b>0)]="red";o[(abs(c)<.0029)&(np.minimum(BL[1]-abs(B[:,1]),BL[0]-abs(B[:,0]))<.0034)]="inner";o[c>.0145]="inner";return o
# ------------------------------------------------ mask
open_=lambda Q:(lambda x,z:np.hypot(np.maximum(abs(x)-.026,0)/.050,np.maximum(abs(z+.012)-.018,0)/.040)-1)(Q[:,0],Q[:,2])   # the hole before the face
def dome(Q):
    A=side(Q);d=egg(Q,(0,.010,.030),(.1040,.1280,.1200));d=melt(d,egg(Q,(0,-.030,-.050),(.0840,.0980,.0800)),.045);d=melt(d,cone(Q,(-.020,-.104,-.104),(.020,-.104,-.104),.020,.020),.040)
    d=melt(d,cone(A,(.046,-.090,.070),(.088,.000,.052),.010,.010),.022);d=melt(d,cone(A,(.082,-.030,-.050),(.046,-.098,-.100),.010,.012),.024)                                            # brow and jaw edges
    d=d-.0050*step(.020,.012,A[:,0])*step(.060,.085,Q[:,2])*step(.07,.03,Q[:,1])                                                                                                         # ridge over the crown
    return d
def hollow(Q):return melt(egg(Q,(0,.008,.026),(.092,.114,.108)),egg(Q,(0,-.034,-.058),(.070,.080,.080)),.04)
def mask(P):
    Q=E(P);A=side(Q);d=dome(Q);low=-.128+.090*step(-.035,.085,Q[:,1])-.012*step(-.06,-.10,Q[:,1]);d=np.maximum(d,low-Q[:,2]);d=cut(d,hollow(Q),.0)
    o=np.maximum(open_(Q)*.036,Q[:,1]+.045);d=cut(d,o,.004);d=np.minimum(d,np.maximum(np.maximum(abs(open_(Q)*.036-.006)-.0045,dome(Q)-.0030),np.maximum(-dome(Q)-.008,Q[:,1]+.045)))                      # raised edge round the hole
    for z,x in((-.081,.030),(-.081,.052),(-.098,.026),(-.098,.044)):d=cut(d,box(A,(x,-.11,z),(.0070,.05,.0042),.003),.0015)                                                                # chin vents
    for x,y,z in((.036,-.045,.137),(.062,-.040,.118)):d=cut(d,box(A,(x,y,z),(.0050,.022,.030),.004,turn(X,.15)),.0015)
    for z in(.026,-.002):d=cut(d,box(A,(.10,-.012,z),(.03,.0130,.0045),.004),.0015)                                                                                                       # by the ears
    return d+.0045*np.exp(-((Q[:,1]-.044-.10*Q[:,2])/.0026)**2)                                                                                                                            # seam of the back plate
def marks_(Q):
    "painted: two flashes that sweep back from the brow, the jaw in the second colour"
    x,y,z=abs(Q[:,0]),Q[:,1],Q[:,2];s=np.arctan2(x,.02-y);mid=.066+.026*np.sin(s*1.3)**2;return .0235-abs(z-mid),(-.052-.030*step(.6,1.7,s))-z,.044+.10*z-y,.0125-x
def p_mask(C,N):
    Q=E(C);f,j,b,m=marks_(Q);o=np.full(len(C),"helmet",object);o[f>0]="pad";o[(f>.011)]="red";o[j>0]="pad";o[b<0]="helmet2";o[(b>0)&(m>0)&(f<0)&(Q[:,2]>.075)]="pad";o[hollow(Q)<.0035]="dark";return o
yf=lambda x,z:.012-.160*sqrt(max(.02,1-(x/.108)**2-((z+.010)/.128)**2))
def cage(l):
    "cat's eyes: two long openings before the eyes, bars below"
    w=[];r=.0024;S=5 if l==0 else 4;n=lambda k:max(3,k if l==0 else k//2)
    def wire(p,rr=r,off=0.):w.append(([hc+V(x,yf(x,z)+off,z) for x,z in p],rr,S))
    A=lambda t:(np.sign(cos(t))*(.026+.055*abs(cos(t))) if abs(cos(t))>.02 else 0,-.012+np.sign(sin(t))*(.016+.045*abs(sin(t)))*(1 if abs(sin(t))>.02 else 0))
    ring=[(.084*np.sign(cos(t))*abs(cos(t))**.70,-.010+.066*np.sign(sin(t))*abs(sin(t))**.78) for t in np.linspace(0,2*pi,n(30))];wire(ring,.0031)
    L=np.linspace(-1,1,n(12))
    wire([(.082*q,-.010-.006*(1-q*q)) for q in L]);wire([(.076*q,-.034) for q in L],r,-.002);wire([(.062*q,-.056) for q in L],r,-.002)
    for s in(-1,1):wire([(s*(.006+.073*u),-.004+.034*sin(pi*(u*.80+.10))) for u in np.linspace(0,1,n(10))]);wire([(s*(.030+.004*u),-.016-.056*u) for u in np.linspace(0,1,n(5))],r,.003);wire([(s*(.058+.0*u),-.016-.044*u) for u in np.linspace(0,1,n(5))],r,.003)
    wire([(0,.054-.066*u) for u in np.linspace(0,1,n(6))],r,.003);wire([(0,-.018-.056*u) for u in np.linspace(0,1,n(5))],r,.003);return tubes(w)
def dangler(l):
    "the clear pane before the throat"
    n,m=(12,5) if l==0 else (6,2);v=[];f=[]
    for j in range(m+1):
        for i in range(n+1):
            q=-1+2*i/n;b=j/m;w=.060*(1-.12*b)*(sqrt(max(0,1-max(0,(b-.55)/.45)**2*.55)) if b>.55 else 1);x=w*q;v.append(hc+V(x,-.136+2.6*x*x*1.0-.010*b,-.098-.070*b*(1-.12*q*q)))
    for j in range(m):
        for i in range(n):a=j*(n+1)+i;f+=[(a,a+n+1,a+n+2),(a,a+n+2,a+1)]
    v=np.array(v);f=np.array(f);N=np.zeros_like(v);k=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(N,f[:,i],k)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    if N[:,1].mean()>0:N=-N;f=f[:,::-1]
    return v,f,N
def ties(l):return tubes([(bend(hc+V(s*.050,-.128,-.066),hc+V(s*.052,-.131,-.104),3,V(0,-.006,0)),.0026,4) for s in(-1,1)])
# ------------------------------------------------ the skate in its white shell
def cowl(P):
    Q=SF(P);d=boot(P)-.0055;d=np.maximum(d,Q[:,2]-(.112+.030*step(-.02,.06,Q[:,1])));return np.maximum(d,.070-Q[:,2])
def around(P):p=np.array(P);return p.min(0)-.01,p.max(0)+.01
def goalie(w):
    L={p.name:p for p in player()};R=[L[n] for n in("Collar","Eyes","Holder","Steel")];b=L["Boot"];b.faces=700;b0=b.f;b.f=lambda P:np.maximum(b0(P),-.166-SF(P)[:,1]);c0=L["Collar"];c0.paint=full("dark");R.append(b)
    lo,hi=around([an+LEG.T@V(x+PX,y,z) for x in(-.19,.19) for y in(-.37,.07) for z in(-.125,LL+.24)]);Hz=(.222,.335,.430,.492,.554,.655)
    zz=lambda h:an+up_*((h-.2)*LL/.275 if h<.475 else LL+(h-.475)/1.28)
    R.append(Net("Pad",pad,None,["shin.L"],True,(gate(0),gate(1),lambda P:tail(P),gate(2),gate(4)),p_pad));R.append(Piece("Wraps",wraps,lo,hi,.0070,700,full("inner"),(),["shin.L"],True))
    lo,hi=around([an+LEG.T@V(x,y,z) for x in(-.13,.15) for y in(-.05,.13) for z in(.06,LL+.02)]);R.append(Piece("Straps",straps,lo,hi,.0058,420,full("dark"),(),["shin.L"],True));R.append(Net("Toe",toe,"lace","toe",True))
    lo,hi=round_hand((-.150,-.125,-.085),(.215,.180,.085),GK);R.append(Piece("Trapper",trapper,lo,hi,.0058,3000,p_trap,[(wr+fd*a*GK,fd,lambda C:KG(C)[:,0]<-.05) for a in(-.108,-.096,-.076,-.064)],["hand.L"],False,(lambda P:.90*brimr(polar(KG(P))[1])-polar(KG(P))[0],)))
    R.append(Net("Rim",rim,"pad",["hand.L"]));R.append(Net("Web",web,"lace",["hand.L"]));R.append(Net("Rimlace",rimlace,"lace",["hand.L"]))
    g=L["Glove"];R.append(Piece("Glove",lambda P:glove(P*MIR),V(-g.hi[0],g.lo[1],g.lo[2]),V(-g.lo[0],g.hi[1],g.hi[2]),g.h,1300,lambda C,N:g.paint(C*MIR,N*MIR),(),["hand.R"]))
    R.append(Net("Blocker",board,None,["hand.R"],False,(lambda P:np.where(blart(P)[2]<-.003,blart(P)[0],-.02),lambda P:np.where(blart(P)[2]<-.003,blart(P)[1],-.02)),p_board))
    lo,hi=round_hand((-.150,-.110,-.090),(.180,.105,.05),GK);R.append(Piece("Guard",palmside,V(-hi[0],lo[1],lo[2]),V(-lo[0],hi[1],hi[2]),.0055,520,full("pad"),(),["hand.R"]))
    keep=lambda i,k=1:(lambda P:(lambda Q:np.where(hollow(Q)>.004,marks_(Q)[i]*k,-.02))(E(P)))
    R.append(Piece("Mask",mask,hc-V(.125,.155,.150),hc+V(.125,.150,.175),.0040,4600,p_mask,[],["head"],False,(lambda P:np.where(hollow(E(P))>.004,marks_(E(P))[0],-.02),lambda P:np.where(hollow(E(P))>.004,marks_(E(P))[0]-.011,-.02),keep(1),keep(2),keep(3))))
    R.append(Net("Cage",cage,"cage",["head"]));R.append(Net("Dangler",dangler,"visor",["head"]));R.append(Net("Ties",ties,"lace",["head"]));return R
