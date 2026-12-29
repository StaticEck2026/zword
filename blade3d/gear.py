"""The hard kit and the head: helmet, visor, gloves, skates, collar, stick, face. Every piece is a form of clay.py round the man of figure.py."""
from suit import *
hc=V(0,-.067,1.678);E=lambda P:P-hc
def side(Q):A=Q.copy();A[:,0]=abs(A[:,0]);return A
full=lambda n:(lambda C,N:np.full(len(C),n,object))
class Piece:
    def __init__(s,name,f,lo,hi,h,faces,paint,cuts=(),tie=None,mirror=False,lines=()):s.__dict__.update(locals())
def tube(rows,r,sides=5,flat=1.):
    "a wire through the points given: corners, faces, normals"
    p=np.asarray(rows,float);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-12;u=np.cross(t[0],V(.31,.52,.79));u=unit(u);v=[];n=[];f=[];m=len(p)
    for i in range(m):
        u=unit(u-t[i]*(u@t[i]));w=np.cross(t[i],u)
        for k in range(sides):a=2*pi*k/sides;q=u*cos(a)+w*sin(a)*flat;v.append(p[i]+q*r);n.append(q)
    for i in range(m-1):
        for k in range(sides):a,b=i*sides+k,i*sides+(k+1)%sides;f+=[(a,b,b+sides),(a,b+sides,a+sides)]
    for e,s in((0,-1),(m-1,1)):
        o=len(v);v.append(p[e]+t[e]*s*r*.4);n.append(t[e]*s);f+=[((e*sides+k),(e*sides+(k+1)%sides),o)[::-1 if s<0 else 1] for k in range(sides)]
    return np.array(v),np.array(f),np.array(n)
def tubes(list_):
    v=[];f=[];n=[];o=0
    for r_ in list_:a,b,c=tube(*r_);v.append(a);f.append(b+o);n.append(c);o+=len(a)
    return np.concatenate(v),np.concatenate(f),np.concatenate(n)
def bend(P,Q,n=6,out=V(0,0,0)):t=np.linspace(0,1,n)[:,None];return np.asarray(P)*(1-t)+np.asarray(Q)*t+out*(4*t*(1-t))
class Net:
    "a piece given as a mesh: make(fineness) -> corners, faces, normals"
    def __init__(s,name,make,kind,tie,mirror=False,lines=(),paint=None):s.__dict__.update(locals())
def swept(loops,capn=True):
    "closed loops of the same number of points, one after the other, become a skin; both ends shut. corners, faces, soft normals"
    L=np.array(loops,float);m,k=L.shape[:2];v=L.reshape(-1,3);f=[]
    for i in range(m-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k)]
    v=np.r_[v,[L[0].mean(0),L[-1].mean(0)]];n0=m*k
    for j in range(k):f+=[((j+1)%k,j,n0),((m-1)*k+j,(m-1)*k+(j+1)%k,n0+1)]
    f=np.array(f);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (np.einsum("ij,ij->i",c,v[f].mean(1)-v.mean(0))).sum()<0:f=f[:,::-1];c=-c
    N=np.zeros_like(v)
    for i in range(3):np.add.at(N,f[:,i],c)
    return v,f,N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def onto(f,p,d,far=.06):
    "where a ray from p along d meets the form"
    p=np.asarray(p,float);d=unit(d);t=np.linspace(0,far,160);q=f(p+t[:,None]*d);i=np.argmax(q<0);return p+d*t[i if q[i]<0 else -1]
Mh=(lambda u,s_:np.stack([u,s_,np.cross(u,s_)]))(fd,unit(V(0,-1,0)-fd*(V(0,-1,0)@fd)));H=lambda P,G=1.:((P-wr)@Mh.T)/G   # the hand: along the arm, to the thumb, out of the palm
def round_hand(a,b,G=1.):p=np.array([wr+Mh.T@(V(x,y,z)*G) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]);return p.min(0),p.max(0)
def ear(P):A=side(E(P));return .0245-np.sqrt((A[:,1]-.020)**2+((A[:,2]+.010)*.78)**2)-np.where(A[:,0]<.06,1,0)
def shell(P,grow=0.):
    "the outer form of the helmet without its openings: longer than wide, flat on top and at the temples"
    Q=E(P);A=side(Q);x,y,z=A[:,0]/.0985,(A[:,1]-.010)/.1300,(A[:,2]-.030)/np.where(A[:,2]>.030,.1120,.120)
    r=(x**2.6+abs(y)**2.35+abs(z)**2.35)**(1/2.4);d=(r-1)*.108*np.clip(.55+.45*r,.5,2);d=melt(d,egg(Q,V(0,.096,.004),V(.060,.052,.050)),.026)
    return d-grow
def holes(Q):
    "the openings, below 0: two long ones up the brow, three over the temple, a grille at the back of the side, slits behind"
    A=side(Q);x,y,z=A.T;o=lambda u,v,a,b,r:np.hypot(np.maximum(abs(u)-a+r,0),np.maximum(abs(v)-b+r,0))-r
    d=np.where((y<-.02)&(z>.06),np.minimum(o(x-.033-.05*(y+.08),y+.078,.0048,.026,.0045),o(x-.054-.05*(y+.08),y+.066,.0048,.022,.0045)),9.)
    t=(z>.045)&(y>-.03)&(y<.10);d=np.where(t,np.minimum(d,np.minimum(o(x-.034,y-.040,.0050,.026,.0045),o(x-.055,y-.050,.0050,.026,.0045))),d)
    k=z-.052-.10*y;u=y-.050-.45*k;e=(x>.055)&(y>.0);d=np.where(e,np.minimum(d,np.minimum(o(u,k,.0175,.0105,.005),o(u-.036+.15*k,k+.003,.0110,.0085,.004))),d)
    e=(x>.055)&(y<.0);d=np.where(e,np.minimum(d,o(z-.044-.18*(y+.045),y+.047,.0050,.022,.0045)),d)
    return np.where((y>.09)&(z<.07),np.minimum(d,np.minimum(np.minimum(o(z-.052,x-.026,.0036,.015,.003),o(z-.034,x-.026,.0036,.015,.003)),o(z-.016,x-.026,.0036,.013,.003))),d)
hole_=lambda P:holes(E(P))
def crown(Q):A=side(Q);return np.minimum(.0150+.030*step(-.05,.10,A[:,1])*0-A[:,0],(A[:,2]-.040)*.6)
seam_=lambda Q:Q[:,1]-.012-.30*(Q[:,2]-.03)
def helmet(P):
    Q=E(P);A=side(Q);d=shell(P);x,y,z=A.T;w=.0310+.010*step(-.09,.02,y)
    d-=.0042*step(-.0034,.0034,crown(Q))                                                                          # raised crown between two edges
    d-=.0030*step(.0,.0032,z-.062-.10*y)*step(w+.004,w+.008,x)*step(-.115,-.10,y)*0
    d-=.0036*step(.0032,-.0032,seam_(Q))                                                                    # the front shell lies over the back one
    d-=.0050*step(.024,.016,z-.02*0)*step(-.050,-.085,y)                                                                         # a rim over the brow
    low=-.022+.030*step(-.010,-.045,y)-.030*step(.035,.095,y);d=np.maximum(d,low-z);d=np.maximum(d,-both(egg(Q,(0,.006,.026),(.0890,.1105,.103)),z-.2))
    d=cut(d,box(Q,(0,-.150,-.060),(.095,.100,.0935),.012),.002)                                                                  # brow edge
    return np.where((h:=holes(Q))<.0040,np.maximum(d,shell(P)+.0068*step(.0012,-.0012,h)),d)
def p_helmet(C,N):o=np.full(len(C),"helmet",object);o[holes(E(C))<0]="dark";o[shell(C)<-.0085]="dark";return o
def earloop(l):
    "the loops round the ears"
    w=[]
    for s_ in(-1,1):
        P=[]
        for t in np.linspace(-.35,pi+.35,12 if l==0 else 6):y=.012+.036*cos(t);z=-.016-.046*max(0,sin(t))-.0*t;P.append(hc+V(s_*(.0935-.010*max(0,sin(t))-.9*(y-.012)**2*3),y,z))
        w.append((P,.0068,6,.45))
    return tubes(w)
def screw(l):
    "the screws that hold visor and shells"
    w=[]
    for x,y,z in((.1,-.052,.030),(.1,.040,.010),(.1,-.052,.006)):
        for s_ in(-1,1):
            p=onto(helmet,hc+V(s_*.13,y,z),V(-s_,.0,0),.06);n=unit(V(s_*.095,y*.62,.0));w.append(([p-n*.001,p+n*.0022],.0052,6))
    return tubes(w)
def strap(P):A=side(E(P));return np.minimum(cone(A,(.081,.010,-.040),(.058,-.028,-.098),.0042,.0042,(X,.5)),cone(A,(.058,-.028,-.098),(0,-.052,-.116),.0042,.0062))
def visor(l):
    "a clear curved half shield from the brow to the tip of the nose"
    v=[];f=[];n,m=(22,5) if l==0 else (10,2);a0=1.36
    for j in range(m+1):
        for i in range(n+1):
            q=-1+2*i/n;a=q*a0;b=j/m;k=abs(q);top=.052-.010*k**2;lowz=-.036-.004*(1-k)+.034*step(.70,1.,k);z=top+(lowz-top)*b;w=1+.045*b*(1-k*.7);v.append(hc+V(sin(a)*.1085,.004-cos(a)*.1385*w,z))
    for j in range(m):
        for i in range(n):q=j*(n+1)+i;f+=[(q,q+n+1,q+n+2),(q,q+n+2,q+1)]
    v=np.array(v);f=np.array(f);N=unit3((v-hc)*V(1,.7,.25));return v,f,N
unit3=lambda a:a/np.linalg.norm(a,axis=1)[:,None]
def chin(l):
    "the strap from ear to ear with its cup"
    P=[(.086,.004,-.052),(.074,-.020,-.078),(.056,-.052,-.099),(.030,-.084,-.1135),(.0,-.094,-.1165)];P=P+[(-x,y,z) for x,y,z in P[-2::-1]];P=[hc+V(*p) for p in P];return tubes([(P,.0052,5,.42),(P[3:6],.0100,6,.45)])
def collar(P):
    c0=V(0,-.022,1.556);R=P-c0;z=R[:,2]-.34*(R[:,1])+.16*np.maximum(0,-R[:,1]-.045);q=np.sqrt(R[:,0]**2+(R[:,1]*.95)**2);d=np.sqrt(np.maximum(abs(q-.0775+.30*z)-.0012,0)**2+np.maximum(abs(z+.0060)-.0185,0)**2)-.0030
    return cut(d,np.maximum(np.maximum(abs(R[:,0])-.0075-.55*np.maximum(0,z+.010),R[:,1]),-.006-z),.002)
# ---- glove: cuff, rolls on the back of the hand, four curled fingers in two joints each, thumb
GL=1.06
def glove(P):
    Q=H(P,GL);d=cone(Q,(-.112,0,-.004),(-.02,0,-.005),.052,.047,(Z,.86));d=np.maximum(d,-.100-Q[:,0]);d=cut(d,cone(Q,(-.15,0,-.004),(-.085,0,-.004),.045,.042,(Z,.86)),.002)
    for a,w,t in((-.088,.056,.0125),(-.055,.052,.0135),(-.024,.050,.0135)):d=melt(d,box(np.c_[Q[:,0],Q[:,1],Q[:,2]-5.*Q[:,1]**2],(a,-.002,-.047),(.0135,w,t),.0065),.0010)
    d+=.0042*np.exp(-((Q[:,1]+.002)/.0030)**2)*step(-.040,-.046,Q[:,2])*step(-.075,-.068,Q[:,0])*step(.052,.046,Q[:,0])
    d=melt(d,box(Q,(.022,-.002,-.008),(.046,.046,.023),.016),.008)
    for i,w in enumerate((.046,.047)):d=melt(d,box(Q,(.007+i*.030,-.002,-.034+.004*i),(.0140,w,.0130),.0062),.0010)
    f=np.full(len(P),9.)
    for i in range(4):
        y=.0345-.0235*i;K=[(.070,y,-.014),(.102,y,.008),(.096,y,.040),(.066,y,.049)];r=.0138
        for q,(a,b) in enumerate(zip(K,K[1:])):f=np.minimum(f,cone(Q,V(*a)*(.94 if q else 1)+V(*b)*(.06 if q else 0),b,r-.0008*q,r-.0012))
    d=melt(d,f,.003);T=np.minimum(cone(Q,(.004,.042,.0),(.042,.060,.026),.0195,.0165),cone(Q,(.045,.060,.028),(.074,.046,.050),.0165,.0135));return melt(d,T,.004)*GL
palm=lambda P:(lambda Q:np.minimum(np.minimum(Q[:,2]-.004,Q[:,0]+.030),np.minimum(.076-Q[:,0],np.minimum(.040-abs(Q[:,1]),.037-Q[:,2]))))(H(P,GL))
def p_glove(C,N):Q=H(C,GL);o=np.full(len(C),"glove",object);o[Q[:,0]<-.0715]="jersey2";o[Q[:,0]<-.0925]="glove";o[palm(C)>0]="palm";return o
# ---- skate
O=V(an[0],.000,0);SF=lambda P:P-O
TOPZ=.262
def boot(P):
    Q=SF(P);A=side(Q);z0=.077;x,y,z=Q.T
    d=cone(Q,(0,.030,.150),(0,.004,.290),.0430,.0455,(X,.84));d=melt(d,egg(Q,(0,.050,.112),(.0345,.0440,.0450)),.022);d=melt(d,cone(Q,(0,.02,.118),(0,-.105,.101),.0385,.0345,(X,1.02)),.030)
    d=melt(d,egg(Q,(0,-.142,.100),(.0410,.0580,.0330)),.012);d=np.maximum(d,z0-z);d=np.maximum(d,z-TOPZ-.30*(y-.01))
    q=facing(Q);d-=.0030*step(.0,-.004,q)                                                                                       # the quarters lie over the toe and the tongue
    d-=.0026*step(.0,.003,heel(Q));d+=.0030*np.exp(-(cap_(Q)/.0022)**2)                                                         # heel shell, seam of the toe cap
    return d
line_=lambda Q,a,b:((Q[:,1]-a[0])*(b[1]-a[1])-(Q[:,2]-a[1])*(b[0]-a[0]))/hypot(b[0]-a[0],b[1]-a[1])       # beside a line from a to b in the side view (y, z)
def facing(Q):
    "below 0: quarter leather; above: what lies open in front between the two rows of eyelets"
    x=abs(Q[:,0]);h=np.clip((Q[:,2]-.115)/(TOPZ-.115),0,1);front=np.minimum(-line_(Q,(-.118,.118),(-.036,.170)),9);return np.minimum(.0175+.004*h-x,np.maximum(-.062-Q[:,1]+.075*h+0*front,-.2))
heel=lambda Q:np.minimum(Q[:,1]-.012-.9*(Q[:,2]-.10)*0,np.minimum(.150+.5*(Q[:,1]-.03)-Q[:,2],1))
cap_=lambda Q:Q[:,1]+.128+.25*(Q[:,2]-.09)
def patch(Q):
    "the two light panels on the side"
    y,z=Q[:,1],Q[:,2];x=abs(Q[:,0]);a=np.minimum(np.minimum(y+.100,-.012-y+.55*(z-.09)),np.minimum(z-.0915-.02*(y+.05),.1125+.22*(y+.05)-z));b=np.minimum(np.minimum(z-.168,.232-z),np.minimum(y+.022+.24*(z-.17),.022-.30*(z-.17)-y));return np.where(x>.012,np.maximum(a,b),-.02)
def p_boot(C,N):Q=SF(C);o=np.full(len(C),"boot",object);o[cap_(Q)<0]="boot2";o[heel(Q)>0]="boot2";o[patch(Q)>0]="trim";o[Q[:,2]<.0805]="dark";return o
def tongue(l):
    "stands up before the shin and leans forward"
    n,m=(8,7) if l==0 else (4,3);R=[]
    for j in range(m+1):
        b=j/m;z=.205+.120*b;y=-.034+.004*b-.030*max(0,b-.30)**1.4*1.5;w=.031*(1-.55*max(0,(b-.72)/.28)**2);F=[];B=[]
        for i in range(n+1):q=-1+2*i/n;F.append(O+V(w*q,y-.010*(1-q*q),z));B.append(O+V(w*q*.96,y+.0065-.007*(1-q*q),z-.002*b))
        R.append(F+B[::-1])
    return swept(R)
def tendon(l):
    "the guard behind the tendon"
    n,m=(9,6) if l==0 else (4,3);R=[]
    for j in range(m+1):
        b=j/m;z=.236+.092*b;c=-.004+.004*b;a0=1.30*(1-.10*b)*(1-.45*max(0,(b-.7)/.3)**2);r=.0480+.004*b+.006*b*b;P=[]
        for k,s_ in((r,1),(r-.0065,-1)):P+=[O+V(sin(a*s_)*k*.95,c+cos(a)*k,z) for a in np.linspace(-a0,a0,n)]
        R.append(P)
    return swept(R)
def eyelets(l):
    w=[]
    for i in range(6):
        for s_ in(-1,1):p,n=hole(i,s_);w.append(([p-n*.001,p+n*.0014],.0046,6))
    return tubes(w)
def hole(i,s_,lift=0.):
    "the eyelets: up the instep, from a line inside the boot outwards"
    u=i/5;c=(1-u)**2*V(0,-.092,.100)+2*u*(1-u)*V(0,-.010,.095)+u*u*V(0,-.006,.236);a=1.36-1.20*u**.85;n=V(0,-cos(a),sin(a));x=s_*(.0185+.0035*u);p=onto(boot,O+c+V(x,0,0)+n*.09,-n,.12);return p,unit(n+V(s_*.35,0,0))
def lace(l):
    w=[]
    for i in range(6 if l==0 else 0):
        a,n=hole(i,1);b,m=hole(i,-1);k=unit(n+m);w.append((bend(a,b,5,k*(.0065+.002*i/5))+k*.0012,.0030,4,.7))
        if i<5:c,q=hole(i+1,-1);d_,q2=hole(i+1,1);w.append((bend(a,c,5,k*.0085)+k*.0012,.0028,4,.7));w.append((bend(b,d_,5,k*.0070)+k*.0012,.0028,4,.7))
    a,n=hole(5,1);b,m=hole(5,-1);k=unit(n+m);c=(a+b)/2+k*.013
    for s_ in(-1,1):w.append(([c,c+V(s_*.020,-.008,.010),c+V(s_*.034,-.004,-.004),c+V(s_*.016,-.006,-.006),c],.0024,4));w.append(([c,c+V(s_*.010,-.008,-.016),c+V(s_*.020,-.006,-.036)],.0024,4))
    return tubes(w)
def side2(Q):
    "the holder seen from the side: two towers on a bow"
    y,z=Q[:,1],Q[:,2]
    sole=.0805;t1=box(np.c_[y-.30*(z-.06),z],(-.126,.0560),(.046,.0265),.006);t2=box(np.c_[y+.28*(z-.06),z],(.058,.0560),(.046,.0265),.006);low=box(np.c_[y,z-.9*(y+.036)**2],(-.036,.0335),(.148,.0095),.006);d=melt(melt(t1,low,.018),t2,.018);return d
def holder(P):
    Q=SF(P);z=Q[:,2];w=.0062+.0125*step(.052,.080,z);d=both(side2(Q),abs(Q[:,0])-w,.004);d=np.maximum(d,z-.0815)
    for y in(-.066,-.030,.006):d=np.minimum(d,box(Q,(0,y,.049),(.0035,.0035,.006),.002)) if False else d
    return d
def steel(l):
    "the blade: hollow at neither end, curved up at toe and heel"
    R=[]
    for y in np.linspace(-.190,.118,17 if l==0 else 8):
        q=(y+.036)/.154;lo=.0022+.0030*q*q+.30*max(0,abs(q)-.78)**1.9;hi=.0310+.9*(y+.036)**2;hi=max(lo+.003,hi);R.append([O+V(-.0019,y,lo),O+V(.0019,y,lo),O+V(.0019,y,hi),O+V(-.0019,y,hi)])
    v,f,_=swept(R);p=v[f].reshape(-1,3);n=np.cross(p[1::3]-p[::3],p[2::3]-p[::3]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;return p,np.arange(len(p)).reshape(-1,3),np.repeat(n,3,0)
def bolts(l):return tubes([([O+V(s_*.0060,y,.0420),O+V(s_*.0082,y,.0420)],.0050,6) for y in(-.140,.070) for s_ in(-1,1)])
# ---- head: the man's own, painted
M_=lambda P:side(E(P))
MOUTH=1.6255-hc[2]
def brow(P):
    A=M_(P);x=A[:,0];z=A[:,2];c=.0375-.55*np.maximum(x-.036,0)-.10*np.maximum(.026-x,0);w=.0052*step(.058,.028,x)+.0012;b=w-abs(z-c);return np.where((A[:,1]<-.03)&(x<.06),np.minimum(np.minimum(b,(x-.0125)*.6),(.054-x)*.6),-.01)
def lips(P):A=M_(P);return np.where(A[:,1]<-.07,.010*(1-np.sqrt((A[:,0]/.0235)**2+((A[:,2]-MOUTH)/(.0080-.0022*step(-.001,.004,A[:,2]-MOUTH)))**2)),-.01)
def beard(P):
    A=M_(P);x=A[:,0];z=A[:,2];y=A[:,1];line=MOUTH+.0145+.026*step(.040,.072,x);b=np.minimum(line-z,z-(MOUTH-.075)+.55*np.maximum(y+.06,0)*0);b=np.minimum(b,.012-y);b=np.minimum(b,(z-(MOUTH-.052))+np.where(y<-.055,.03,0)+.02)
    m=np.sqrt((x/.0290)**2+((z-MOUTH)/.0125)**2)-1;return np.minimum(b,m*.02)
def hair(P):A=M_(P);z=A[:,2];y=A[:,1];x=A[:,0];front=.078-.030*step(.045,.070,x);line=np.where(y<-.012,front,front-(y+.012)*3.2);line=np.maximum(line,-.052);return np.minimum(z-line,.02)
def p_head(C,N):o=np.full(len(C),"skin",object);o[beard(C)>0]="glove2";o[hair(C)>0]="brow";o[brow(C)>0]="brow";o[lips(C)>0]="lip";return o
eyec=V(.030,-.1335,1.690)
def eyes(P):A=P.copy();A[:,0]=abs(A[:,0]);return np.linalg.norm(A-eyec,axis=1)-.0148
def p_eyes(C,N):A=C.copy();A[:,0]=abs(A[:,0]);r=np.hypot(A[:,0]-eyec[0]+.0008,A[:,2]-eyec[2]+.0010);return np.where(r<.0062,"iris","eye").astype(object)
iris=lambda P:.0062-np.hypot(abs(P[:,0])-eyec[0]+.0008,P[:,2]-eyec[2]+.0010)
def player():
    R=lambda a,b:(O+V(-.075,-.215,a),O+V(.075,.13,b));L=[]
    L.append(Piece("Helmet",helmet,hc-V(.125,.135,.085),hc+V(.125,.155,.175),.0030,6200,p_helmet,[],["head"],False,(hole_,lambda P:hole_(P)-.0032)))
    L.append(Net("Strap",chin,"dark",["head"]));L.append(Net("Earloops",earloop,"guard",["head"]));L.append(Net("Screws",screw,"steel",["head"]));L.append(Net("Visor",visor,"visor",["head"]))
    L.append(Piece("Collar",collar,V(-.13,-.15,1.49),V(.13,.11,1.63),.0038,700,full("dark"),(),"skin"))
    lo,hi=round_hand((-.135,-.09,-.085),(.135,.095,.085),GL);L.append(Piece("Glove",glove,lo,hi,.0036,2900,p_glove,[(wr+fd*a*GL,fd,None) for a in(-.0715,-.0925)],["hand.L"],True,(palm,)))
    w=lambda g:lambda P:g(SF(P));L.append(Piece("Boot",boot,*R(.070,.30),.0040,2300,p_boot,[(O+V(0,0,.0805),Z,None)],"boot",True,(w(patch),w(heel),w(cap_))))
    L.append(Net("Tongue",tongue,"boot","boot",True));L.append(Net("Tendon",tendon,"boot2",["shin.L"],True));L.append(Net("Eyelets",eyelets,"steel","boot",True));L.append(Net("Lace",lace,"lace","boot",True))
    L.append(Piece("Holder",holder,*R(.022,.090),.0031,560,full("holder"),(),["foot.L"],True));L.append(Net("Steel",steel,"steel",["foot.L"],True));L.append(Net("Bolts",bolts,"steel",["foot.L"],True))
    L.append(Piece("Eyes",eyes,V(-.06,-.155,1.66),V(.06,-.11,1.72),.0024,260,p_eyes,(),["head"],False,(iris,)));return L
