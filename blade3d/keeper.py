"""The goalkeeper: the power skater's body under leg pads, catching glove, blocker, a mask with a cage and a stick with a paddle.
rig.build("keeper") puts him together; the bones are the same, only the stick is held lower (SHAFT in rules/core/src/body.rs)."""
from skater import *
import skater
def pieces(S):
    J,L=skater.pieces(S,"power");L=[p for p in L if p.name not in("Glove","Helmet","Strap","Brows")];g=S["leg"];kn,an=J["shin.L"],J["foot.L"];X,Z=V(1,0,0),V(0,0,1)
    full=lambda n:(lambda C,N:np.full(len(C),n,object));ox=an[0]+.012
    for p in L:
        if p.name=="Head":p.faces=1100
        if p.name=="Sock":p.faces=500
        if p.name=="Boot":p.f=(lambda f:lambda P:np.maximum(f(P),an[1]-.150-P[:,1]))(p.f)   # the toe stays behind the pad
    # ------------------------------------------------ leg pads: a thick board before the shin, over the knee and flaring over the skate
    top=.735;yc=lambda z:-.150-.165*step(.30,.05,z)-.020*step(.50,.74,z)+.012*np.sin((z-.1)*5)
    def pad(P):
        Q=P.copy();z=Q[:,2];Q[:,0]-=ox;Q[:,1]-=yc(z);w=.150+.012*step(.25,.50,z)-.020*step(.60,.75,z)-.012*step(.2,.05,z)
        d=np.sqrt(np.maximum(abs(Q[:,0])-w+.032,0)**2+np.maximum(abs(Q[:,1]+.10*Q[:,0]**2*4)-.050+.032,0)**2)+np.minimum(np.maximum(abs(Q[:,0])-w,abs(Q[:,1])-.050)+.032,0)-.032
        d=both(d,abs(z-(top+.075)/2)-(top-.075)/2+.0,.05)
        # rolls: the thick outer edge, the stitched breaks above and below the knee, one groove down the face
        d=melt(d,cone(P,V(ox+.128,-.205,.16),V(ox+.142,-.182,.66),.026,.024),.014)
        f=step(-.010,-.030,Q[:,1])
        for h in(.215,.345,.565,.640):d+=.011*np.exp(-((z-h-.04*abs(Q[:,0]))/.0065)**2)*f
        d+=.009*np.exp(-((Q[:,0]+.052)/.006)**2)*f*step(.16,.20,z)*step(.70,.66,z)
        # wings behind it round the calf and the knee
        d=melt(d,box(P,V(ox+.105,-.06,.32),V(.018,.062,.13),.015),.02);d=melt(d,box(P,V(ox+.108,-.06,.52),V(.020,.066,.075),.016),.02);d=melt(d,box(P,V(ox-.100,-.075,.50),V(.018,.050,.085),.016),.02)
        return d
    p1,p2,p3,p4=.385,.420,.500,.535
    def pp(C,N):
        z=C[:,2];o=np.full(len(C),"pad",object);f=N[:,1]<.2;o[f&(z>p1)&(z<p4)]="pad2";o[f&(z>p2)&(z<p3)]="red";o[(N[:,1]>.55)]="dark";return o
    L.append(Piece("Pad",pad,(ox-.19,-.42,.05),(ox+.20,.03,top+.03),.0075,2100,pp,[(V(0,0,h),Z,None) for h in(p1,p2,p3,p4)],["shin.L"],True))
    def straps(P):
        d=np.full(len(P),9.)
        for z in(.27,.40,.545):
            Q=P-V(ox-.004,-.02,z);q=np.sqrt((Q[:,0]/1.05)**2+(Q[:,1]*.92)**2);d=np.minimum(d,np.sqrt(np.maximum(abs(q-(.112 if z>.3 else .098)*g/1.34)-.003,0)**2+np.maximum(abs(Q[:,2])-.013,0)**2)-.003)
        return np.maximum(d,-.045-P[:,1])
    L.append(Piece("Straps",straps,(ox-.16,-.05,.24),(ox+.16,.14,.58),.0068,420,full("dark"),(),["shin.L"],True))
    # ------------------------------------------------ hands. u along the arm, s to the thumb, n out of the palm
    G=S["glove"];wr,el=J["hand.L"],J["fore.L"];u=unit(wr-el);s_=unit(V(0,-1,0)-u*(V(0,-1,0)@u));n_=np.cross(u,s_);M=np.stack([u,s_,n_]);H=lambda P:((P-wr)@M.T)/G
    def catcher(P):
        Q=H(P);a,b,c=Q[:,0],Q[:,1],Q[:,2];d=cone(Q,(-.115,0,-.004),(-.03,0,-.004),.066,.060,(Z,.80));d=np.maximum(d,-.105-a);d=cut(d,cone(Q,(-.14,0,-.004),(-.085,0,-.004),.056,.050,(Z,.80)),.003)
        # the big hand: a bowl with a web between thumb and fingers
        r=np.sqrt(((a-.052)/1.10)**2+((b-.004)/1.02)**2);bowl=both(np.sqrt(((a-.050)/1.12)**2+((b-.004)/1.04)**2+(c/.62)**2)-.108,-(np.sqrt(((a-.054)/1.06)**2+((b-.008)/1.0)**2+((c-.050)/.62)**2)-.094),.006)
        d=melt(d,bowl,.018);d=melt(d,np.sqrt((r-.099)**2+((c-.030)*.9)**2)-.0135,.008)                 # its thick rim
        for q in(-.045,-.015,.015):d=melt(d,cone(Q,(.02,q-.012,-.052),(.125,q-.014,-.030),.013,.010),.007)   # fingers on the back
        d=melt(d,cone(Q,(.00,.050,-.02),(.070,.100,.004),.022,.017),.012);return d*G
    mouth=lambda P:(lambda Q:np.minimum(.088-np.sqrt(((Q[:,0]-.052)/1.10)**2+((Q[:,1]-.004)/1.02)**2),Q[:,2]+.012))(H(P))
    def pc(C,N):
        Q=H(C);n=N@M.T;o=np.full(len(C),"glove",object);r=np.sqrt(((Q[:,0]-.052)/1.10)**2+((Q[:,1]-.004)/1.02)**2);o[(mouth(C)>0)&(n[:,2]>-.2)]="dark";o[(r>.088)&(Q[:,2]>.012)&(Q[:,0]>-.05)]="pad";o[Q[:,0]<-.060]="pad";o[(Q[:,0]<-.074)&(Q[:,0]>-.092)]="red";return o
    P8=np.array([wr+M.T@(V(a,b,c)*G) for a in(-.135,.19) for b in(-.125,.135) for c in(-.095,.075)])
    L.append(Piece("Catcher",catcher,P8.min(0),P8.max(0),.0072,1500,pc,[(wr+u*a*G,u,None) for a in(-.060,-.074,-.092)],["hand.L"],False,(mouth,)))
    mm=V(-1,1,1);glove=[p for p in skater.pieces(S,"power")[1] if p.name=="Glove"][0]
    def onhand(f):return lambda P:f(P*mm)
    L.append(Piece("Glove",onhand(glove.f),glove.lo*mm*V(1,1,1)-V(glove.hi[0]-glove.lo[0],0,0)*0+V(0,0,0) if 0 else V(-glove.hi[0],glove.lo[1],glove.lo[2]),V(-glove.lo[0],glove.hi[1],glove.hi[2]),glove.h,900,lambda C,N:np.where(H(C*mm)[:,0]<-.045,"glove2","glove").astype(object),(),["hand.R"]))
    def board(P):   # flat, a little bent back at both ends, sewn into three fields
        Q=H(P*mm);a,b,c=Q[:,0]-.006,Q[:,1]-.002,Q[:,2]+.076+.9*(Q[:,0]-.01)**2;d=box(np.c_[a,b,c],(0,0,0),(.128,.086,.019),.013);f=step(-.004,-.014,c)
        for h in(-.045,.048):d+=.0045*np.exp(-((a-h)/.0045)**2)*f
        d=melt(d,box(np.c_[a,b,c],(.0,-.078,.022),(.085,.011,.030),.009),.010);return d*G
    def pk(C,N):
        a=H(C*mm)[:,0]-.006;n=(N*mm)@M.T;o=np.full(len(C),"pad",object);o[(a>-.045)&(a<.048)]="pad2";o[(a>-.030)&(a<.033)]="red";o[n[:,2]>.6]="dark";return o
    P8=np.array([wr+M.T@(V(a,b,c)*G) for a in(-.135,.150) for b in(-.100,.100) for c in(-.120,-.010)])*mm
    L.append(Piece("Blocker",board,P8.min(0),P8.max(0),.0062,700,pk,[((wr+u*(a+.006)*G)*mm,u*mm,None) for a in(-.045,-.030,.033,.048)],["hand.R"]))
    # ------------------------------------------------ mask: a shell over head and jaw, open before the face behind a cage
    h=S["hs"];hc=V(0,-.004,S["head"]);E=lambda P:(P-hc)/h
    def mask(P):
        Q=E(P);A=Q.copy();A[:,0]=abs(A[:,0]);d=egg(Q,(0,.006,.030),(.106,.128,.122));d=melt(d,egg(Q,(0,-.040,-.055),(.082,.086,.078)),.05);d=melt(d,cone(Q,(0,-.108,-.098),(0,-.100,-.115),.026,.022),.035)
        d=melt(d,cone(A,(.060,-.075,.075),(.088,.030,.055),.012,.012),.018)      # ridge, brow lines
        low=-.120+.085*step(-.02,.09,Q[:,1]);d=np.maximum(d,low-Q[:,2]);inner=egg(Q,(0,.006,.026),(.092,.112,.108));inner=melt(inner,egg(Q,(0,-.034,-.058),(.069,.074,.080)),.04);d=np.maximum(d,-inner) if 1 else d
        # the window
        w=box(np.c_[A[:,0],Q[:,1],Q[:,2]],(0,-.12,-.008),(.062,.075,.046),.026);d=cut(d,w,.006)
        for z in(-.075,-.092):d=cut(d,box(A,(.040,-.105,z),(.012,.04,.0045),.003),.002)                      # air
        d+=.003*np.exp(-((Q[:,1]-.028)/.003)**2);return d*h
    def pm(C,N):
        Q=E(C);x=abs(Q[:,0]);o=np.full(len(C),"helmet",object);o[(Q[:,1]>.028)]="helmet2";f=Q[:,1]<=.028;o[f&(x<.030)&(Q[:,2]>.052)]="pad";o[f&(x<.014)&(Q[:,2]>.052)]="red"
        o[f&(Q[:,2]<-.062)]="pad";o[inside(C)>0]="dark";return o
    inside=lambda P:(lambda Q:.004-np.minimum(egg(Q,(0,.006,.026),(.092,.112,.108)),egg(Q,(0,-.034,-.058),(.069,.074,.080))))(E(P))
    L.append(Piece("Mask",mask,hc-V(.125,.155,.135)*h,hc+V(.125,.150,.175)*h,.0058,2600,pm,[(hc+V(q*h,0,0),X,lambda C:E(C)[:,2]>.045) for q in(-.030,-.014,.014,.030)]+[(hc+V(0,0,-.062)*h,Z,None),(hc+V(0,.028,0)*h,V(0,1,0),None)],["head"]))
    def cage(P):
        Q=E(P);d=np.full(len(P),9.);face=lambda x,z:-.119+.95*x*x*4.2-.012*step(-.02,-.06,z)+.35*max(0,z)**1.5
        for z in(-.046,-.026,-.004,.018,.036):
            for a,b in((-.066,-.036),(-.036,0),(0,.036),(.036,.066)):d=np.minimum(d,cone(Q,(a,face(a,z),z),(b,face(b,z),z),.0036,.0036))
        for x in(-.045,-.016,.016,.045):
            for a,b in((-.056,-.020),(-.020,.012),(.012,.044)):d=np.minimum(d,cone(Q,(x*1.0,face(x,a)-.003,a),(x,face(x,b)-.003,b),.0036,.0036))
        return d*h
    L.append(Piece("Cage",cage,hc+V(-.085,-.150,-.075)*h,hc+V(.085,-.060,.060)*h,.0042,1500,full("cage"),(),["head"]))
    def bib(P):Q=E(P);return box(Q,(0,-.078,-.152),(.050,.007,.036),.007,turn((1,0,0),-.12))*h
    L.append(Piece("Bib",bib,hc+V(-.07,-.11,-.20)*h,hc+V(.07,-.05,-.10)*h,.0062,110,full("cage"),(),["head"]))
    return J,L
def stick(S):
    "along -z from the hand; above it the rest of the shaft, below the broad paddle, then the blade"
    k=S["stick"];l=.81;v=[];f=[];c=[]
    def tube(rows,mats):
        o=len(v);n=len(rows[0])
        for r in rows:v.extend([V(*p) for p in r])
        for i in range(len(rows)-1):
            for j in range(n):f.append((o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j));c.append(mats[i])
        f.append(tuple(o+j for j in range(n))[::-1]);c.append(mats[0]);f.append(tuple(o+(len(rows)-1)*n+j for j in range(n)));c.append(mats[-1])
    def ring(z,a,b,q=.35,m=0.):a*=k;b*=k;return[(x*a,y*b+m,z) for x,y in((1,-q),(1,q),(q,1),(-q,1),(-1,q),(-1,-q),(-q,-1),(q,-1))]
    tube([ring(.565,.016,.020),ring(.530,.016,.020),ring(.528,.0100,.0150),ring(.20,.0100,.0150),ring(-.13,.0100,.0150),ring(-.20,.0100,.036,.6,.012),ring(-.44,.0100,.037,.6,.012),ring(-.56,.0100,.037,.6,.012),ring(-l+.05,.0100,.037,.6,.012),ring(-l+.0,.0085,.030,.6,.004)],["tape","tape","shaft","shaft","pad","pad","pad2","pad","pad"])
    lie=radians(48);d=V(0,-cos(lie),-sin(lie));up=V(0,-sin(lie),cos(lie));p=V(0,0,-l+.03);R=[];M=[];N=9
    for i in range(N):
        q=i/(N-1);le=.300*k*q;hgt=(.088+.004*step(0,.45,q))*k*(1 if q<.93 else .75);th=(.0085-.0032*q)*k;c0=p+d*(le-.02)+V(-.024*k*q**1.9,0,0)+up*(.008*k*q**4);lo=c0-up*.030*k;hi=lo+up*hgt;tw=V(1,0,0)+d*.16*q;R.append([lo+tw*th,hi+tw*th*.8,hi-tw*th*.8,lo-tw*th]);M.append("tape" if .15<q<.90 else "pad")
    tube(R,M);return np.array(v),f,c
