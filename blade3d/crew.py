"""The others on the ice, dressed on the same man as the players (wear.py): the referee in a striped sweater with bare hands, the goalkeeper under
pads, mask, catching glove and blocker, and the man who drives the ice machine in coat and cap. python wear.py referee | keeper | driver"""
from gear import *
import figure,guard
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
    L={p.name:p for p in player()};R=[plain(L["Helmet"],paint=p_helmet,cuts=[]),L["Strap"],L["Eyes"],L["Holder"],L["Steel"],L["Lace"],L["Screws"],L["Earloops"],knit("dark"),plain(L["Boot"],f=lambda P:np.maximum(boot(P),P[:,2]-.215),cuts=[(O+V(0,0,.0805),Z,None)],lines=(),paint=lambda C,N:np.where(SF(C)[:,2]<.0805,"holder","boot").astype(object)),
        Piece("Collar",neckband,V(-.12,-.15,1.48),V(.12,.11,1.62),.0040,800,full("dark"),(),"skin")]
    return R
def driving(w):
    L={p.name:p for p in player()};return [L["Eyes"],knit("dark"),plain(L["Boot"],f=lambda P:np.maximum(shoe(P),P[:,2]-.215),cuts=[],lines=(),paint=lambda C,N:np.full(len(C),"boot",object)),Piece("Collar",neckband,V(-.12,-.15,1.48),V(.12,.11,1.62),.0040,800,full("red"),(),"skin"),
        Piece("Cap",cap,hc+V(-.11,-.20,.0),hc+V(.11,.14,.16),.0042,1500,lambda C,N:np.where((E(C)[:,1]<-.092)&(E(C)[:,2]<.056),"helmet2","helmet").astype(object),(),["head"]),Piece("Moustache",moustache,hc+V(-.06,-.125,-.09),hc+V(.06,-.06,-.02),.0028,320,full("brow"),(),["head"])]
ONLY=[x for x in __import__("os").environ.get("ONLY","").split(",") if x]
def stout(p):
    "chest pads, arm pads and wide trousers below the sweater"
    z=p.v[:,2];x=abs(p.v[:,0])
    if p.name=="Jersey":p.v=p.v+p.n*(.016*step(1.58,1.46,z)*step(.62,.46,x)+.012*step(1.12,1.24,z)*step(1.46,1.36,z)*step(.24,.16,x)*(p.v[:,1]<0))[:,None]
    if p.name=="Pants":p.v=p.v+p.n*(.012*step(.98,.90,z))[:,None]
def cast(who,w):
    P={"referee":official,"driver":driving,"keeper":guard.goalie}[who](w)
    def make(l):
        q=w.FINE[l];o=[]
        if ONLY:
            for p in P:
                if p.name in ONLY:o+=w.form(p,q*(1.3 if l==2 else 1))
            return o
        if who=="keeper":o=[p for p in w.player(l) if p.name in("Jersey","Pants","Head")]+[p for p in w.player(min(l+1,2)) if p.name in("Sock","Sock.R")];[stout(p) for p in o]
        else:o=sweater(w,l,who=="driver")+slacks(w,l)+hands(w,q*(1.6 if l else 1))
        for p in P:
            if l==2 and p.name in w.TINY:continue
            o+=w.form(p,max(q,.6) if p.name=="Eyes" and l<2 else q*(1.3 if l==2 else 1))
        if who!="keeper":o+=w.head(q,who!="driver" or "cap")
        else:v,f,c=w.sticks.keeper(l<2);o+=w.loose("Stick",v,f,c,["stick"])
        return o
    return make,P
