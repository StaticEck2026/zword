"""The others on the ice, dressed on the same man as the players (wear.py): the referee in a striped sweater with bare hands, the goalkeeper under
pads, mask, catching glove and blocker, and the man who drives the ice machine in coat and cap. python wear.py referee | keeper | driver"""
from gear import *
import figure
from scipy.spatial import cKDTree
SOFT=.33                    # how far the bare hands are closed
_g={}
def grip(fist):
    "the man's own hand, bare and closed so far, up into the sleeve"
    if fist not in _g:
        p,G,Q,B,w=figure.make(fist=fist);F=np.array(G["body"]);_g[fist]=(p,F,w)
    p,F,w=_g[fist];d=(BV-wr)@fd;L=(w[:,B_("hand.L")]>.5)|((w[:,B_("fore.L")]>.5)&(d>-.105));f=F[L[F].all(1)];u,i=np.unique(f,return_inverse=True);return p[u],i.reshape(f.shape),cloth.normals(p,F)[u]
B_=lambda n:BN.index(n)
def hands(w,fine,fist=SOFT,most=1500):
    v,f,N=grip(fist);F=cloth.Follow(v,f.tolist());v2,f2=w.thin(v,f.tolist(),most*fine);v2,t=w.carve(v2,f2,(),());F.tie(v2);T=F.t[F.k];n=(N[T]*F.b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    W=np.zeros((len(v2),18));a=step(-.05,-.005,(v2-wr)@fd);W[:,B_("hand.L")]=a;W[:,B_("fore.L")]=1-a;q=w.Part("Hand",v2,t,np.full(len(t),"skin",object),n,W);return [q,q.other()]
# ---- the sweater's stripes: how many from the middle of the front to the side, the same again at the back
HALF=3;ARM=6;BAND=(.135,.205);_a=np.linspace(0,pi/2,181)
_l=np.r_[0,np.cumsum(np.hypot(np.diff(.195*np.sin(_a)),np.diff(.140*np.cos(_a))))];_l/=_l[-1]
def stripes(v):x=abs(v[:,0]);y=abs(v[:,1]+.006);a=np.interp(np.arctan2(x/.195,y/.140),_a,_l);b=x/.225;k=step(1.30,1.42,v[:,2]);return np.c_[(a*(1-k)+b*k)*HALF,v[:,2]*0]
def ring(v):
    Q=fold(v);k=((Q-el)@unit(ud+fd)>0)[:,None];u=np.where(k,fd,ud);o=np.where(k,el,sh);e=np.cross(u,Y);e/=np.linalg.norm(e,axis=1)[:,None];g=np.cross(u,e);a=abs(np.arctan2(((Q-o)*g).sum(1),((Q-o)*e).sum(1)))/pi;return np.c_[a*ARM/2,a*0]
def apart(q,arm):
    "one garment as body and sleeves, so that each has its own stripes"
    o=[]
    for n,k,uv in(("Shirt",~arm,stripes),("Sleeve",arm,ring)):u,i=np.unique(q.t[k],return_inverse=True);o.append((n,u,i.reshape(-1,3),q.k[k],uv))
    return o
def sweater(w,l,coat=False):
    arm=lambda C:armside(C)&((C-sh)@ud>BAND[0]-.001);armr=lambda C:arm(C*MIR);body=lambda C:~arm(fold(C));S=[((sh+ud*q)*m,ud*m,a) for q in BAND for m,a in((V(1,1,1),arm),(MIR,armr))]
    if coat:S+=[(V(s*.020,0,0),X,lambda C:body(C)&(C[:,1]<-.03)&(abs(C[:,0])<.1)) for s in(-1,1)]+[(V(0,0,z),Z,body) for z in(1.10,1.15)]
    else:S+=[(V(0,0,0),X,body)]
    def paint(C):
        Q=fold(C);a=arm(Q);t=(Q-sh)@ud;o=np.full(len(C),"jersey" if coat else "number",object);o[a&(t>BAND[0])&(t<BAND[1])]="jersey2" if coat else "red"
        if coat:o[~a&(C[:,2]>1.10)&(C[:,2]<1.15)]="jersey2";o[~a&(C[:,1]<-.03)&(abs(C[:,0])<.020)]="dark"
        return o
    q,=w.garment("shirt",shirt,(-.64,-.40,.88),(.64,.28,1.62),[.0170,.0310,.058][l],[(cuff,fd,armside),(cuff*MIR,fd*MIR,lambda C:armside(C*MIR)),(V(0,0,SHEM),-Z,lambda C:abs(C[:,0])<.28),(None,SHOLE,None)],S,(),paint,"hang",lambda v:v)
    flat=q.uv;C=flat[q.t].mean(1);q.k=paint(C);return [w.Part(n,q.v[u],i,k,q.n[u],q.w[u],uv(flat[u])) for n,u,i,k,uv in apart(q,arm(fold(C)))]
def slacks(w,l):
    o=w.garment("trousers",trousers,(-.36,-.30,.10),(.36,.30,1.16),[.0205,.0370,.065][l],[(V(0,0,LEGEND),-Z,None),(V(0,0,1.08),Z,None)],(),(),lambda C:np.full(len(C),"pants",object),"skin");w.tuck(o[0]);return o
def neckband(P):
    R=P-V(0,-.020,1.548);z=R[:,2]-.32*R[:,1];q=np.sqrt(R[:,0]**2+(R[:,1]*.95)**2);return np.sqrt(np.maximum(abs(q-.077+.30*z)-.0015,0)**2+np.maximum(abs(z)-.014,0)**2)-.0035
def cap(P):
    Q=E(P);d=egg(Q,(0,.010,.050),(.089,.114,.082));d=np.maximum(d,.034-Q[:,2]);d=melt(d,egg(Q,(0,-.112,.042),(.066,.066,.010)),.010);d=melt(d,egg(Q,(0,.010,.132),(.010,.010,.006)),.004);return cut(d,egg(Q,(0,.008,.034),(.080,.102,.090)),.003)
def moustache(P):A=side(E(P));z=MOUTH+.012;return np.minimum(cone(A,(.003,-.105,z),(.020,-.100,z-.003),.0072,.0070),cone(A,(.020,-.100,z-.003),(.036,-.086,z-.014),.0070,.0035))
def shoe(P):d=boot(P);Q=SF(P);return melt(d,box(Q,(0,-.036,.072),(.040,.146,.012),.004),.004)
def plain(p,**k):p.__dict__.update(k);return p
def knit(c):lo,hi=round_hand((-.07,-.07,-.07),(.015,.07,.07));return Piece("Cuff",lambda P:cut(cone(P,wr-fd*.042,wr-fd*.004,.0455,.0400),cone(P,wr-fd*.09,wr+fd*.05,.040,.033),.002),lo,hi,.0045,360,full(c),(),["fore.L"],True)
def official(w):
    L={p.name:p for p in player()};R=[plain(L["Helmet"],paint=lambda C,N:np.where(shell(C)<-.010,"dark","helmet").astype(object),cuts=[]),L["Strap"],L["Eyes"],L["Holder"],L["Steel"],L["Lace"],knit("dark"),plain(L["Boot"],f=lambda P:np.maximum(boot(P),P[:,2]-.215),cuts=[(O+V(0,0,.0865),Z,None)],paint=lambda C,N:np.where(SF(C)[:,2]<.0865,"holder","boot").astype(object)),
        Piece("Collar",neckband,V(-.12,-.15,1.48),V(.12,.11,1.62),.0040,800,full("dark"),(),"skin")]
    return R
def driving(w):
    L={p.name:p for p in player()};return [L["Eyes"],knit("dark"),plain(L["Boot"],f=lambda P:np.maximum(shoe(P),P[:,2]-.215),cuts=[],paint=lambda C,N:np.full(len(C),"boot",object)),Piece("Collar",neckband,V(-.12,-.15,1.48),V(.12,.11,1.62),.0040,800,full("red"),(),"skin"),
        Piece("Cap",cap,hc+V(-.11,-.20,.0),hc+V(.11,.14,.16),.0042,1500,lambda C,N:np.where((E(C)[:,1]<-.092)&(E(C)[:,2]<.056),"helmet2","helmet").astype(object),(),["head"]),Piece("Moustache",moustache,hc+V(-.06,-.125,-.09),hc+V(.06,-.06,-.02),.0028,320,full("brow"),(),["head"])]
# ---- the goalkeeper
GK=1.32;KG=lambda P:H(P,GK)
up_=unit(kn-an);xs=unit(X-up_*(X@up_));ys=np.cross(up_,xs);LEG=np.stack([xs,ys,up_]);LL=np.linalg.norm(kn-an);PX=.012
def shank(P):
    "a point beside the lower leg: aside, behind, and how high on the pad (0.2 the ankle, 0.475 the knee)"
    Q=(P-an)@LEG.T;s=Q[:,2];z=np.where(s<0,.2+s*1.10,np.where(s<LL,.2+s*.275/LL,.475+(s-LL)*1.28));return np.c_[Q[:,0]-PX,Q[:,1],z],s
TOP=.735;yc=lambda z:-.132-.160*step(.30,.06,z)-.015*step(.50,.74,z)+.010*np.sin((z-.1)*5)
def pad(P):
    Q,s=shank(P);z=Q[:,2];Q[:,1]-=yc(z);w=.134+.010*step(.25,.50,z)-.018*step(.60,.75,z)-.010*step(.2,.05,z);x=abs(Q[:,0])
    d=np.sqrt(np.maximum(x-w+.030,0)**2+np.maximum(abs(Q[:,1]+.36*Q[:,0]**2)-.046+.030,0)**2)+np.minimum(np.maximum(x-w,abs(Q[:,1])-.046)+.030,0)-.030;d=both(d,abs(z-(TOP+.075)/2)-(TOP-.075)/2,.04)
    R=np.c_[Q[:,0],Q[:,1],s];d=melt(d,cone(R,V(.116,-.004,-.02),V(.128,.004,LL+.12),.024,.022),.014);f=step(-.010,-.030,Q[:,1])
    for h in(.215,.330,.440,.560,.645):d+=.009*np.exp(-((z-h-.03*x)/.0055)**2)*f
    d+=.007*np.exp(-((Q[:,0]+.050)/.005)**2)*f*step(.16,.20,z)*step(.70,.66,z)
    B=np.c_[Q[:,0],(P-an)@ys,s];d=melt(d,box(B,(.098,-.045,LL*.52),(.013,.062,.150),.012),.018);d=melt(d,box(B,(.100,-.050,LL+.02),(.014,.062,.060),.012),.018);return melt(d,box(B,(-.094,-.060,LL*.97),(.013,.045,.065),.012),.018)
PB=(.385,.418,.500,.533)
tail=lambda P:(lambda Q:Q[0][:,1]-yc(Q[0][:,2])-.030+.30*Q[0][:,0]**2)(shank(P))
def p_pad(C,N):Q,s=shank(C);z=Q[:,2];o=np.full(len(C),"pad",object);f=(N@ys)<.2;o[f&(z>PB[0])&(z<PB[3])]="pad2";o[f&(z>PB[1])&(z<PB[2])]="red";o[tail(C)>0]="dark";return o
def straps(P):
    Q=(P-an)@LEG.T;d=np.full(len(P),9.)
    for s,r in((.10,.086),(.24,.100),(LL-.03,.104)):c=(abs(Q[:,0]-PX)**2+(Q[:,1]*.96+.004)**2)**.5;d=np.minimum(d,np.sqrt(np.maximum(abs(c-r)-.002,0)**2+np.maximum(abs(Q[:,2]-s)-.013,0)**2)-.003)
    return np.maximum(d,-.050-Q[:,1])
hole_=lambda Q:np.sqrt(((Q[:,0]-.052)/1.10)**2+((Q[:,1]-.004)/1.02)**2)
def catcher(P):
    Q=KG(P);a,b,c=Q.T;d=cone(Q,(-.105,0,-.004),(-.03,0,-.004),.060,.055,(Z,.80));d=np.maximum(d,-.096-a);d=cut(d,cone(Q,(-.14,0,-.004),(-.080,0,-.004),.051,.046,(Z,.80)),.003)
    r=hole_(Q);bowl=both(np.sqrt(((a-.050)/1.12)**2+((b-.004)/1.04)**2+(c/.62)**2)-.108,-(np.sqrt(((a-.054)/1.06)**2+((b-.008)/1.0)**2+((c-.050)/.62)**2)-.094),.006);d=melt(d,bowl,.018);d=melt(d,np.sqrt((r-.099)**2+((c-.030)*.9)**2)-.0125,.008)
    for q in(-.045,-.015,.015):d=melt(d,cone(Q,(.02,q-.012,-.052),(.125,q-.014,-.030),.013,.010),.007)
    return melt(d,cone(Q,(.00,.050,-.02),(.070,.100,.004),.022,.017),.012)*GK
mouth=lambda P:(lambda Q:np.minimum(.088-hole_(Q),Q[:,2]+.012))(KG(P))
rim=lambda P:(lambda Q:np.minimum(np.minimum(hole_(Q)-.088,Q[:,2]-.012),Q[:,0]+.05))(KG(P))
def p_catch(C,N):
    Q=KG(C);n=N@Mh.T;o=np.full(len(C),"glove",object);r=hole_(Q);o[(mouth(C)>0)&(n[:,2]>-.2)]="dark"
    o[rim(C)>0]="pad";o[Q[:,0]<-.058]="pad";o[(Q[:,0]<-.070)&(Q[:,0]>-.086)]="red";return o
def board(P):
    Q=KG(P*MIR);a,b,c=Q[:,0]-.006,Q[:,1]-.002,Q[:,2]+.066+.8*(Q[:,0]-.01)**2;d=box(np.c_[a,b,c],(0,0,0),(.132,.080,.016),.011);f=step(-.004,-.012,c)
    for h in(-.045,.048):d+=.0045*np.exp(-((a-h)/.0045)**2)*f
    return melt(d,box(np.c_[a,b,c],(.0,-.073,.020),(.085,.010,.028),.008),.010)*GK
def p_board(C,N):a=KG(C*MIR)[:,0]-.006;n=(N*MIR)@Mh.T;o=np.full(len(C),"pad",object);o[(a>-.045)&(a<.048)]="pad2";o[(a>-.030)&(a<.033)]="red";o[n[:,2]>.6]="dark";return o
inner=lambda Q:np.minimum(egg(Q,(0,.008,.026),(.091,.113,.107)),egg(Q,(0,-.034,-.058),(.069,.078,.080)))
def mask(P):
    Q=E(P);A=side(Q);d=egg(Q,(0,.008,.030),(.1045,.1290,.1210));d=melt(d,egg(Q,(0,-.038,-.055),(.082,.090,.078)),.05);d=melt(d,cone(Q,(0,-.108,-.098),(0,-.100,-.115),.024,.020),.035);d=melt(d,cone(A,(.060,-.075,.075),(.088,.030,.055),.010,.010),.018)
    d=np.maximum(d,-.120+.085*step(-.02,.09,Q[:,1])-Q[:,2]);d=np.maximum(d,-melt(egg(Q,(0,.008,.026),(.091,.113,.107)),egg(Q,(0,-.034,-.058),(.069,.078,.080)),.04));d=cut(d,box(A,(0,-.12,-.008),(.062,.075,.046),.026),.006)
    for z in(-.075,-.092):d=cut(d,box(A,(.040,-.105,z),(.012,.04,.0045),.003),.002)
    return d+.003*np.exp(-((Q[:,1]-.028)/.003)**2)
def p_mask(C,N):
    Q=E(C);x=abs(Q[:,0]);o=np.full(len(C),"helmet",object);o[Q[:,1]>.028]="helmet2";f=Q[:,1]<=.028;o[f&(x<.030)&(Q[:,2]>.052)]="pad";o[f&(x<.014)&(Q[:,2]>.052)]="red";o[f&(Q[:,2]<-.062)]="pad";o[inner(Q)<.005]="dark";return o
def cage(P):
    Q=E(P);d=np.full(len(P),9.);face=lambda x,z:-.122+4.*x*x-.012*step(-.02,-.06,z)+.35*max(0,z)**1.5
    for z in(-.046,-.026,-.004,.018,.036):
        for a,b in((-.066,-.036),(-.036,0),(0,.036),(.036,.066)):d=np.minimum(d,cone(Q,(a,face(a,z),z),(b,face(b,z),z),.0032,.0032))
    for x in(-.045,-.016,.016,.045):
        for a,b in((-.056,-.020),(-.020,.012),(.012,.044)):d=np.minimum(d,cone(Q,(x,face(x,a)-.003,a),(x,face(x,b)-.003,b),.0032,.0032))
    return d
def around(P):p=np.array(P);return p.min(0)-.01,p.max(0)+.01
def goalie(w):
    L={p.name:p for p in player()};R=[L[n] for n in("Collar","Eyes","Holder","Steel")]
    b=L["Boot"];R.append(plain(b,faces=700))
    lo,hi=around([an+LEG.T@V(x+PX,y,z) for x in(-.17,.17) for y in(-.36,.07) for z in(-.12,LL+.23)]);R.append(Piece("Pad",pad,lo,hi,.0070,2600,p_pad,[(an+up_*((h-.2)*LL/.275 if h<.475 else LL+(h-.475)/1.28),up_,None) for h in PB],["shin.L"],True,(tail,)))
    lo,hi=around([an+LEG.T@V(x,y,z) for x in(-.13,.15) for y in(-.05,.13) for z in(.06,LL+.02)]);R.append(Piece("Straps",straps,lo,hi,.0058,420,full("dark"),(),["shin.L"],True))
    lo,hi=round_hand((-.125,-.125,-.095),(.19,.135,.075),GK);R.append(Piece("Catcher",catcher,lo,hi,.0064,2200,p_catch,[(wr+fd*a*GK,fd,None) for a in(-.058,-.070,-.086)],["hand.L"],False,(mouth,rim)))
    g=L["Glove"];R.append(Piece("Glove",lambda P:glove(P*MIR),V(-g.hi[0],g.lo[1],g.lo[2]),V(-g.lo[0],g.hi[1],g.hi[2]),g.h,1300,lambda C,N:g.paint(C*MIR,N*MIR),(),["hand.R"]))
    lo,hi=round_hand((-.140,-.100,-.110),(.155,.100,-.005),GK);R.append(Piece("Blocker",board,V(-hi[0],lo[1],lo[2]),V(-lo[0],hi[1],hi[2]),.0058,900,p_board,[((wr+fd*(a+.006)*GK)*MIR,fd*MIR,None) for a in(-.045,-.030,.033,.048)],["hand.R"]))
    R.append(Piece("Mask",mask,hc-V(.125,.155,.140),hc+V(.125,.150,.175),.0048,3200,p_mask,[(hc+V(q,0,0),X,lambda C:E(C)[:,2]>.030) for q in(-.030,-.014,.014,.030)]+[(hc+V(0,0,.052),Z,lambda C:(E(C)[:,1]<.03)&(abs(C[:,0])<.05)),(hc+V(0,0,-.062),Z,None),(hc+V(0,.028,0),Y,None)],["head"]))
    R.append(Piece("Cage",cage,hc+V(-.085,-.155,-.075),hc+V(.085,-.060,.060),.0034,1700,full("cage"),(),["head"]));R.append(Piece("Bib",lambda P:box(E(P),(0,-.080,-.152),(.046,.006,.034),.006,turn((1,0,0),-.12)),hc+V(-.07,-.12,-.20),hc+V(.07,-.05,-.10),.0056,140,full("cage"),(),["head"]));return R
def cast(who,w):
    P={"referee":official,"driver":driving,"keeper":goalie}[who](w)
    def make(l):
        q=w.FINE[l];o=[]
        if who=="keeper":o=[p for p in w.player(l) if p.name in("Jersey","Pants","Head")]+[p for p in w.player(min(l+1,2)) if p.name in("Sock","Sock.R")]
        else:o=sweater(w,l,who=="driver")+slacks(w,l)+hands(w,q*(1.6 if l else 1))
        for p in P:
            if l==2 and p.name in("Lace","Eyes","Strap","Straps","Bib"):continue
            o+=w.form(p,max(q,.6) if p.name=="Eyes" and l<2 else q*(1.3 if l==2 else 1)*(1.5 if p.name=="Cage" and l else 1))
        if who!="keeper":o+=w.head(q,who!="driver" or "cap")
        else:v,f,c=w.sticks.keeper();o+=w.loose("Stick",v,f,c,["stick"])
        return o
    return make,P
