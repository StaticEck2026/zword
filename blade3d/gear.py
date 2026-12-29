"""The hard kit and the head: helmet, visor, gloves, skates, collar, stick, face. Every piece is a form of clay.py round the man of figure.py."""
from suit import *
hc=V(0,-.067,1.678);E=lambda P:P-hc
def side(Q):A=Q.copy();A[:,0]=abs(A[:,0]);return A
full=lambda n:(lambda C,N:np.full(len(C),n,object))
class Piece:
    def __init__(s,name,f,lo,hi,h,faces,paint,cuts=(),tie=None,mirror=False,lines=()):s.__dict__.update(locals())
Mh=(lambda u,s_:np.stack([u,s_,np.cross(u,s_)]))(fd,unit(V(0,-1,0)-fd*(V(0,-1,0)@fd)));H=lambda P,G=1.:((P-wr)@Mh.T)/G   # the hand: along the arm, to the thumb, out of the palm
def round_hand(a,b,G=1.):p=np.array([wr+Mh.T@(V(x,y,z)*G) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]);return p.min(0),p.max(0)
def ear(P):A=side(E(P));return .0245-np.sqrt((A[:,1]-.020)**2+((A[:,2]+.010)*.78)**2)-np.where(A[:,0]<.06,1,0)
VENTS=((.050,-.052,.112),(.052,.0,.127),(.050,.058,.120))
def shell(P,grow=0.):
    "the outer form of the helmet without its openings"
    Q=E(P);A=side(Q);d=egg(Q,V(0,.010,.034),V(.0995,.1230,.1140));d=both(d,box(Q,V(0,.014,.024),V(.0945,.122,.125),.046),.010)
    up=step(.055,.085,Q[:,2]);d-=.0065*step(.031,.026,A[:,0])*up*step(-.112,-.095,Q[:,1])                    # raised middle
    r=np.hypot((A[:,0]-.066)/.017,1e-9);d-=.0050*step(1.25,.95,r)*step(.045,.065,Q[:,2])*step(-.085,-.070,Q[:,1])
    return d-.0045*step(.016,.010,abs(Q[:,2]-.024))*step(-.075,-.060,Q[:,1])*step(.105,.090,Q[:,1])-grow
def helmet(P):
    Q=E(P);A=side(Q);d=shell(P);lowest=-.060+.034*step(.03,.10,Q[:,1])+.022*step(-.02,-.05,Q[:,1]);d=np.maximum(d,lowest-Q[:,2])
    d=cut(d,egg(Q,(0,.006,.026),(.0865,.108,.101)),.003)                         # hollow
    d=cut(d,box(Q,(0,-.125,-.058),(.0775,.088,.090),.014),.003)                   # open before the face
    d+=.0042*np.exp(-((Q[:,1]-.034-.12*Q[:,2])/.0024)**2)*(Q[:,2]>.03)+.0036*np.exp(-((Q[:,2]-.062-.12*Q[:,1])/.0022)**2)*(A[:,0]>.05)*(Q[:,1]<.03)
    for x,y,z in VENTS:d=cut(d,box(A,(x,y,z),(.0062,.019,.030),.004),.0015)
    for z in(.030,.052):d=cut(d,box(A,(.03,.128,z),(.012,.03,.004),.003),.0015)
    return cut(d,np.maximum(-ear(P)*1.,-1),.002)
stripe_=(.013,.026)
def p_helmet(C,N):Q=E(C);x=abs(Q[:,0]);o=np.full(len(C),"helmet",object);m=Q[:,2]>.10;o[m&(x<stripe_[1])]="helmet2";o[shell(C)<-.010]="dark";return o
def strap(P):A=side(E(P));return np.minimum(cone(A,(.081,.010,-.040),(.058,-.028,-.098),.0042,.0042,(X,.5)),cone(A,(.058,-.028,-.098),(0,-.052,-.116),.0042,.0062))
def visor():
    "a clear curved pane before the eyes"
    v=[];f=[];n,m=20,6;a0=1.30;r=(.1050,.1390)
    for j in range(m+1):
        for i in range(n+1):
            a=(-1+2*i/n)*a0;b=j/m;q=abs(a/a0);z=.048+(-.030-.010*(1-q*q)+.020*q**3-.048)*b;k=1+.05*b*(1-q);v.append(hc+V(sin(a)*r[0],.012-cos(a)*r[1]*k,z))
    for j in range(m):
        for i in range(n):q=j*(n+1)+i;f.append((q,q+n+1,q+n+2,q+1))
    return np.array(v),f
def collar(P):
    c0=V(0,-.022,1.560);R=P-c0;z=R[:,2]-.34*(R[:,1])+.10*np.maximum(0,-R[:,1]-.05);q=np.sqrt(R[:,0]**2+(R[:,1]*.95)**2);d=np.sqrt(np.maximum(abs(q-.0835+.25*z)-.0015,0)**2+np.maximum(abs(z)-.0085,0)**2)-.0032;return d
# ---- glove: cuff, rolls on the back of the hand, four curled fingers in two joints each, thumb
GL=1.06
def glove(P):
    Q=H(P,GL);d=cone(Q,(-.112,0,-.004),(-.02,0,-.005),.052,.047,(Z,.86));d=np.maximum(d,-.100-Q[:,0]);d=cut(d,cone(Q,(-.15,0,-.004),(-.085,0,-.004),.045,.042,(Z,.86)),.002)
    for a,w in((-.084,.049),(-.054,.050),(-.025,.049)):d=melt(d,box(Q,(a,-.002,-.045),(.0125,w,.0135),.008),.0025)
    d=melt(d,box(Q,(.022,-.002,-.008),(.046,.046,.023),.016),.008)
    for i,w in enumerate((.046,.047)):d=melt(d,box(Q,(.006+i*.030,-.002,-.032+.004*i),(.0135,w,.0125),.007),.0025)
    f=np.full(len(P),9.)
    for i in range(4):
        y=.0345-.0235*i;K=[(.070,y,-.014),(.102,y,.008),(.096,y,.040),(.066,y,.049)];r=.0138
        for q,(a,b) in enumerate(zip(K,K[1:])):f=np.minimum(f,cone(Q,V(*a)*(.94 if q else 1)+V(*b)*(.06 if q else 0),b,r-.0008*q,r-.0012))
    d=melt(d,f,.003);T=np.minimum(cone(Q,(.004,.042,.0),(.042,.060,.026),.0195,.0165),cone(Q,(.045,.060,.028),(.074,.046,.050),.0165,.0135));return melt(d,T,.004)*GL
palm=lambda P:(lambda Q:np.minimum(np.minimum(Q[:,2]-.004,Q[:,0]+.030),np.minimum(.076-Q[:,0],np.minimum(.040-abs(Q[:,1]),.037-Q[:,2]))))(H(P,GL))
def p_glove(C,N):Q=H(C,GL);o=np.full(len(C),"glove",object);o[Q[:,0]<-.068]="jersey2";o[palm(C)>0]="palm";return o
# ---- skate
O=V(an[0],.000,0);SF=lambda P:P-O
def boot(P):
    Q=SF(P);z0=.076;d=cone(Q,(0,.036,.140),(0,.018,.245),.045,.044,(X,.86));d=melt(d,egg(Q,(0,.052,.112),(.040,.045,.046)),.022);d=melt(d,cone(Q,(0,.03,.112),(0,-.12,.097),.041,.034),.03)
    d=melt(d,egg(Q,(0,-.140,.100),(.043,.056,.034)),.016);d=melt(d,box(Q,(0,-.040,.196),(.029,.012,.046),.010,turn(X,.42)),.018);d=np.maximum(d,z0-Q[:,2])
    d=melt(d,box(Q,(0,-.035,z0+.004),(.040,.146,.0065),.003),.003);A=side(Q)
    d-=.0035*step(.010,.020,Q[:,1])*step(.182,.176,Q[:,2])*step(.090,.096,Q[:,2])             # heel counter
    d+=.0034*np.exp(-((Q[:,1]+.100+.3*(Q[:,2]-.09))/.0026)**2)+.0028*np.exp(-((Q[:,1]-.004-.38*(Q[:,2]-.16))/.0028)**2)*(A[:,0]>.02);return d
def p_boot(C,N):Q=SF(C);o=np.full(len(C),"boot",object);o[Q[:,1]<-.100-.3*(Q[:,2]-.09)]="boot2";o[(Q[:,1]>.015)&(Q[:,2]>.093)&(Q[:,2]<.179)]="boot2";o[Q[:,2]<.0865]="holder";return o
def holder(P):Q=SF(P);d=box(Q,(0,-.036,.058),(.0115,.138,.024),.005);d=cut(d,cone(Q,(0,-.070,.046),(0,.012,.046),.016,.016),.003);return cut(d,egg(Q,(0,-.186,.038),(.05,.030,.020)),.003)
def steel(P):Q=SF(P);d=box(Q,(0,-.036,.022),(.0030,.144,.018),.0015);y=(Q[:,1]+.036)/.144;return np.maximum(d,(.010*abs(y)**3+.003)-Q[:,2])
def lace(P):
    Q=SF(P);d=np.full(len(P),9.)
    for i in range(7):u=i/6;c=V(0,-.100+.060*min(1,u*1.5),.1370+.092*max(0,u-.28)/.72);w=.021+.006*u;s=.004*(1 if i%2 else -1);d=np.minimum(d,cone(Q,c+V(-w,.003,-s),c+V(w,.003,s),.0031,.0031))
    return d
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
    R=lambda a,b:(O+V(-.075,-.21,a),O+V(.075,.13,b));L=[]
    L.append(Piece("Helmet",helmet,hc-V(.125,.135,.075),hc+V(.125,.155,.175),.0040,3000,p_helmet,[(hc+V(q,0,0),X,lambda C:E(C)[:,2]>.09) for q in(-stripe_[1],stripe_[1])],["head"]))
    L.append(Piece("Strap",strap,hc-V(.10,.09,.135),hc+V(.10,.03,-.02),.0030,260,full("dark"),(),["head"]))
    L.append(Piece("Collar",collar,V(-.13,-.15,1.49),V(.13,.11,1.63),.0042,900,full("jersey2"),(),"skin"))
    lo,hi=round_hand((-.135,-.09,-.085),(.135,.095,.085),GL);L.append(Piece("Glove",glove,lo,hi,.0042,2100,p_glove,[(wr+fd*a*GL,fd,None) for a in(-.068,)],["hand.L"],True,(palm,)))
    L.append(Piece("Boot",boot,*R(.066,.33),.0048,1300,p_boot,[(O+V(0,-.100,.09),unit(V(0,1,.3)),lambda C:SF(C)[:,1]<-.05),(O+V(0,0,.0865),Z,None)],"boot",True))
    L.append(Piece("Holder",holder,*R(.02,.10),.0036,280,full("holder"),(),["foot.L"],True));L.append(Piece("Steel",steel,*R(-.004,.055),.0022,140,full("steel"),(),["foot.L"],True));L.append(Piece("Lace",lace,*R(.11,.26),.0026,340,full("lace"),(),"boot",True))
    L.append(Piece("Eyes",eyes,V(-.06,-.155,1.66),V(.06,-.11,1.72),.0024,260,p_eyes,(),["head"],False,(iris,)));return L
