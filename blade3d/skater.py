"""python skater.py KIND  -> out/skater_KIND.blend   KIND: pro, power, retro
A hockey player in full kit: every piece is a form of clay.py, cut along its colours, tied to the bones of rig.py."""
import sys,json,time
import numpy as np
from math import *
from clay import *
COL=dict(jersey=0x1c4fb8,jersey2=0xf2f5fa,red=0xd4213a,navy=0x14214a,pants=0x182650,pants2=0x1f3064,sock=0x1c4fb8,helmet=0x1c4fb8,helmet2=0x173f96,dark=0x10131c,skin=0xd9a07c,skin2=0xb97a5a,beard=0x4a2c1c,lip=0xa85c4c,eye=0xf4f4f0,iris=0x1b2430,brow=0x3c2418,
    glove=0x1c4fb8,glove2=0xf2f5fa,palm=0xb9a68a,boot=0x14171f,boot2=0x2b303c,lace=0xe9edf2,holder=0xf1f4f8,steel=0xb9c4cf,shaft=0x20242e,shaft2=0xd4213a,tape=0xeceff2,tape2=0x15171c,visor=0x9fc4d8,cage=0xd6dde4,pad=0xf2f5fa,pad2=0x1c4fb8,number=0xffffff,crest=0xffffff)
# measures of the kinds: how tall and wide things are
KIND=dict(
 pro=dict(hip=1.00,knee=.565,ankle=.165,hx=.105,kx=.125,ax=.13,waist=1.14,chest=1.38,neck=1.575,head=1.735,sx=.205,sh=1.515,arm=(.300,.270),spread=.62,hs=1.0,body=1.,sleeve=1.,leg=1.,glove=1.,skate=1.,stick=1.),
 power=dict(hip=.80,knee=.475,ankle=.20,hx=.140,kx=.185,ax=.20,waist=.93,chest=1.20,neck=1.405,head=1.590,sx=.305,sh=1.335,arm=(.300,.265),spread=.66,hs=1.34,body=1.48,sleeve=1.52,leg=1.34,glove=1.62,skate=1.45,stick=1.36),
 retro=dict(hip=.86,knee=.50,ankle=.17,hx=.115,kx=.14,ax=.15,waist=.99,chest=1.25,neck=1.45,head=1.63,sx=.245,sh=1.39,arm=(.290,.260),spread=.62,hs=1.2,body=1.2,sleeve=1.2,leg=1.15,glove=1.3,skate=1.2,stick=1.2))
def joints(S):
    a=S["spread"];d=V(sin(a+.12),0,-cos(a+.12)) if 0 else V(sin(pi/2-a),0,-sin(a));J=dict(hips=V(0,.0,S["hip"]),spine=V(0,.0,S["waist"]),chest=V(0,.01,S["chest"]-.06),neck=V(0,.015,S["neck"]-.02),head=V(0,.0,S["head"]-.09))
    sh=V(S["sx"],.012,S["sh"]);el=sh+d*S["arm"][0]+V(0,.012,0);wr=el+unit(d+V(0,-.13,0))*S["arm"][1]
    for s,k in((1,"L"),(-1,"R")):
        m=V(s,1,1);J["arm."+k]=sh*m;J["fore."+k]=el*m;J["hand."+k]=wr*m;J["thigh."+k]=V(S["hx"],0,S["hip"]-.03)*m;J["shin."+k]=V(S["kx"],-.012,S["knee"])*m;J["foot."+k]=V(S["ax"],.02,S["ankle"])*m
    return J
ends=dict(hips="spine",spine="chest",chest="neck",neck="head",arm="fore",fore="hand",thigh="shin",shin="foot")
def bones(J,S):
    "every bone with its beginning and end"
    B={}
    for n,p in J.items():
        b,_,k=n.partition(".");e=J[ends[b]+("."+k if k else "")] if b in ends else p+(V(0,0,.2) if b=="head" else unit(J["hand."+k]-J["fore."+k])*.1*S["glove"] if b=="hand" else V(0,-.15*S["skate"],-.06))
        B[n]=(p,e)
    return B
class Piece:
    def __init__(s,name,f,lo,hi,h,faces,paint,cuts=(),tie=None,mirror=False,lines=()):s.__dict__.update(locals())
def folds(P,a,b,n,deep,turnby=0.):
    "sharp creases round the way from a to b, strongest in the middle"
    ab=b-a;l=np.linalg.norm(ab);u=ab/l;Q=P-a;t=Q@u/l;e=unit(np.cross(u,V(0,1,0)));g=np.cross(u,e);w=np.arctan2(Q@g,Q@e);s=1-abs(np.sin(t*n*pi+.55*np.sin(w*2+turnby)+.35*np.sin(w*3+t*5)));return deep*s*step(0,.18,t)*step(1,.82,t)
def pieces(S,kind):
    J=joints(S);big=S["body"];L=[];pw=kind=="power";sh,el,wr=J["arm.L"],J["fore.L"],J["hand.L"];hz,wz,cz,nz=S["hip"],S["waist"],S["chest"],S["neck"];hem=hz-.075
    # ------------------------------------------------ jersey
    k=S["sleeve"];ax=S["sx"]
    hw=S['hx']+.119*S['leg']+.016;hd=.119*S['leg']+.036;rows=[(hem-.05,hw,hd,.008),(hz+.02,hw*.965,hd*.97,.008),(wz,max(.180*big**.8,hw*.88),max(.136*big**.8,hd*.9),.006),(cz-.07,.202*big**.9,.143*big**.8,.0),(cz+.03,.212*big,.146*big**.8,.0),(cz+.11,.190*big,.128*big**.8,.008),(nz-.025,.095*big,.088*big**.7,.018),(nz+.03,.074*big**.6,.074*big**.6,.02)]
    ud=unit(el-sh);fd=unit(wr-el);end=wr-fd*.045
    def jersey(P):
        Q=P.copy();Q[:,0]=abs(Q[:,0]);d=tower(Q,rows,2.5)
        d=melt(d,egg(Q,sh+V(-.02,0,.01),V(.118*k,.112*k,.098*k)),.09)                      # shoulder pads
        d=melt(d,box(Q,sh+V(-.005,0,.045*k),V(.07*k,.085*k,.022),.02,turn((0,1,0),-.42)),.05)
        d=melt(d,egg(Q,V(.085*big,-.098*big**.8,cz+.015),V(.095*big,.052*big,.075*big)),.06)    # chest pads
        a=cone(Q,sh,el,.090*k,.084*k);b=cone(Q,el,end,.086*k,.073*k);a=melt(a,b,.03);a=melt(a,egg(Q,el+V(.0,.03,-.005)*k,V(.075,.066,.075)*k),.05)
        d=melt(d,a,.075)
        # cloth: hanging folds below the chest, creases at the elbow and from the armpit
        w=np.arctan2(Q[:,1],Q[:,0]);z=Q[:,2];g=step(cz+.02,hem,z)*step(sh[0]+.05,sh[0]-.03,Q[:,0]);c=1-abs(np.sin(w*4.5+1.6*np.sin(z*9+P[:,0]*3)+.6*np.sin(z*21)))
        d+=(.017 if not pw else .022)*g*c**2.2*step(hem+.004,hem+.05,z)
        d+=folds(Q,sh+ud*.13,el+fd*.13,6 if not pw else 4,.015*k)**1.0*step(ax+.03,ax+.09,Q[:,0])
        dg=(Q[:,2]-(cz-.02))*.75+(Q[:,0]-ax*.8);d+=.013*(1-abs(np.sin(dg*30)))**2*np.exp(-((Q[:,0]-ax*.85)/.07)**2-((Q[:,2]-(cz-.05))/.10)**2)
        # hem and cuffs: a thick edge, hollow inside
        d=np.maximum(d,hem-Q[:,2]);d=melt(d,np.maximum(abs(tower(Q,rows,2.5)-.002)-.0055,abs(Q[:,2]-hem-.010)-.010),.006)
        d=np.maximum(d,(Q-end)@fd)
        d=cut(d,np.maximum(tower(Q,[(r[0]-.03 if i==0 else r[0],r[1]-.040,r[2]-.040,r[3]) for i,r in enumerate(rows[:4])],2.5),Q[:,2]-hem-.05),.004)
        d=cut(d,cone(Q,end-fd*.05,end+fd*.03,.060*k,.060*k))
        # collar
        c0=V(0,.018,nz+.008);R=Q-c0;R[:,2]-=.35*(R[:,1]);q=np.sqrt(R[:,0]**2+(R[:,1]*.98)**2);d=melt(d,np.sqrt((q-.079*big**.55)**2+(R[:,2]*.75)**2)-.0135,.008)
        # seam of the shoulder yoke
        d+=.004*np.exp(-((Q[:,2]-(cz+.075-.15*(Q[:,0]-.1)))/.004)**2)*step(ax+.02,ax-.02,Q[:,0]);return d
    z1,z2,z3,z4=hem+.035,hem+.065,hem+.120,hem+.150;t=lambda P:(P-sh)@ud;tf=lambda P:(P-el)@fd;f1,f2,f3,f4=.045,.068,.112,.135
    nw,n0,n1=.150*big**.8,cz-.165*big**.6,cz+.060*big**.4;cw,c0,c1=.098*big**.9,cz-.125*big**.6,cz+.055
    near=lambda Q:np.minimum(cone(Q,sh,el,0,0),cone(Q,el,wr,0,0))<.155*k
    yoke=lambda P:(lambda Q:np.minimum(Q[:,2]-(cz+.075-.15*(Q[:,0]-.1)),.115-t(Q)))(np.c_[abs(P[:,0]),P[:,1:]])
    neck=lambda P:np.minimum((.0985 if not pw else .083)*big**.55-np.sqrt(P[:,0]**2+((P[:,1]-.012)*.93)**2),P[:,2]-nz+(.085 if not pw else .130))
    def pj(C,N):
        Q=C.copy();Q[:,0]=abs(Q[:,0]);z=Q[:,2];o=np.full(len(C),"jersey",object);armp=(t(Q)>.10)&(Q[:,0]>ax+.03)&near(Q);b=~armp
        o[b&(z>z1)&(z<z4)]="jersey2";o[b&(z>z2)&(z<z3)]="red";o[armp&(tf(Q)>f1)&(tf(Q)<f4)]="jersey2";o[armp&(tf(Q)>f2)&(tf(Q)<f3)]="red"
        o[yoke(C)>0]="navy";o[neck(C)>0]="jersey2"
        o[b&(C[:,1]>.03)&(Q[:,0]<nw)&(z>n0)&(z<n1)]="number";o[b&(C[:,1]<-.03)&(Q[:,0]<cw)&(z>c0)&(z<c1)]="crest";return o
    X=V(1,0,0);Z=V(0,0,1);body=lambda C:~((abs(C[:,0])>ax+.02)&((np.c_[abs(C[:,0]),C[:,1:]]-sh)@ud>.085)&near(np.c_[abs(C[:,0]),C[:,1:]]));arm=lambda C:(C[:,0]>ax+.02)&near(C);armr=lambda C:(C[:,0]<-ax-.02)&near(C*V(-1,1,1))
    back=lambda C:body(C)&(C[:,1]>.03)&(abs(C[:,0])<nw+.03)&(C[:,2]>n0-.03)&(C[:,2]<n1+.03);front=lambda C:body(C)&(C[:,1]<-.03)&(abs(C[:,0])<cw+.03)&(C[:,2]>c0-.03)&(C[:,2]<c1+.03)
    m=V(-1,1,1);yk=unit(V(.15,0,1))
    cuts=[(V(0,0,z),Z,body) for z in(z1,z2,z3,z4)]+[(el+fd*q,fd,arm) for q in(f1,f2,f3,f4)]+[((el+fd*q)*m,fd*m,armr) for q in(f1,f2,f3,f4)]
    cuts+=[(V(s*nw,0,0),X,back) for s in(-1,1)]+[(V(0,0,z),Z,back) for z in(n0,n1)]+[(V(s*cw,0,0),X,front) for s in(-1,1)]+[(V(0,0,z),Z,front) for z in(c0,c1)]
    e=wr[0]+.06;L.append(Piece("Jersey",jersey,(-e,-.30*big,hem-.02),(e,.30*big,nz+.09),.0072 if not pw else .0085,5200,pj,cuts,["spine","chest","arm.L","arm.R","fore.L","fore.R","hips"],False,(yoke,neck)))
    # ------------------------------------------------ pants
    g=S["leg"];kz=S["knee"];h_,kn=J["thigh.L"],J["shin.L"];low=kn+(h_-kn)*.26
    def pants(P):
        Q=P.copy();Q[:,0]=abs(Q[:,0]);d=tower(Q,[(hz-.10,.165*big**.75,.128*big**.75,.012),(hz+.02,.166*big**.75,.130*big**.75,.012),(wz,.155*big**.75,.118*big**.75,.01)],2.6)
        a=cone(Q,h_+V(.005,0,.0),low+V(.004,-.004,0),.119*g,.104*g,(V(1,0,0),.92));a=np.maximum(a,-(Q-low)@unit(h_-low)-.005)
        a=melt(a,box(Q,(h_*.45+low*.55)+V(.0,-.088*g,.0),V(.062*g,.030*g,.105),.018),.022)       # thigh pad
        a=melt(a,box(Q,(h_*.6+low*.4)+V(.092*g,.0,.03),V(.022*g,.062*g,.09),.016),.02)
        d=melt(d,a,.05);d=np.maximum(d,-(Q-low)@unit(h_-low)-.005);d=cut(d,cone(Q,low-V(0,0,.03),low+V(0,0,.030),.078*g,.074*g),.004)
        d=np.maximum(d,.004-Q[:,0]+.6*np.maximum(0,Q[:,2]-(hz-.115))*10*0-.02*step(hz-.13,hz-.08,Q[:,2])*50) if 0 else d
        return d+.004*np.exp(-((Q[:,2]-(low[2]+.035))/.0035)**2)
    s0,s1=.024*g,.046*g
    def pp(C,N):
        o=np.full(len(C),"pants",object);out=(N[:,0]*np.sign(C[:,0])>.35)&(abs(C[:,0])>.1);y=C[:,1]-.004;o[out&(abs(y)<s1)]="jersey2";o[out&(abs(y)<s0)]="red";return o
    side=lambda C:abs(C[:,0])>.12*g
    L.append(Piece("Pants",pants,(-.33*g,-.22*g,low[2]-.03),(.33*g,.24*g,wz+.02),.0075,2300,pp,[(V(0,.004+s,0),V(0,1,0),side) for s in(-s1,-s0,s0,s1)],["hips","thigh.L","thigh.R"]))
    # ------------------------------------------------ sock over the shin pad
    an=J["foot.L"];top=kn+(h_-kn)*.36;ld=unit(an-kn)
    def sock(P):
        d=cone(P,top,kn,.082*g,.079*g);d=melt(d,cone(P,kn+ld*.03,an+V(0,.0,.05),.074*g,.058*g),.03);d=melt(d,egg(P,kn+V(0,.030,-.13)*V(1,g,1),V(.060,.062,.11)*V(g,g,1)),.04)
        d=melt(d,egg(P,kn+V(0,-.032*g,.004),V(.066*g,.058*g,.074)),.022);mid=(kn*.52+an*.48);d=melt(d,box(P,mid+V(0,-.034*g,.0),V(.048*g,.042*g,.125),.022,turn((1,0,0),.035)),.025)
        return d+folds(P,top,kn+ld*.03,5,.005)+folds(P,kn-ld*.0+ld*.24,an+V(0,0,.03),6,.0045)
    r0=np.linalg.norm(an-kn);S1=[.24,.30,.42,.48]
    def ps(C,N):
        q=(C-kn)@ld/r0;o=np.full(len(C),"sock",object);o[(q>S1[0])&(q<S1[3])]="jersey2";o[(q>S1[1])&(q<S1[2])]="red";return o
    L.append(Piece("Sock",sock,(an[0]-.16*g,-.16*g,an[2]-.02),(an[0]+.16*g,.17*g,top[2]+.09*g),.0065,1000,ps,[(kn+ld*r0*q,ld,None) for q in S1],["shin.L","thigh.L"],True))
    # ------------------------------------------------ skate
    q=S["skate"];O=V(an[0],0,0);F=lambda P:(P-O)/q
    def boot(P):
        Q=F(P);z0=.085;d=cone(Q,(0,.040,.150),(0,.026,.250),.050,.054,(V(1,0,0),.86));d=melt(d,egg(Q,(0,.055,.122),(.043,.048,.050)),.03)
        d=melt(d,cone(Q,(0,.03,.122),(0,-.12,.106),.045,.038,(V(1,0,0),1.0)),.035);d=melt(d,egg(Q,(0,-.140,.108),(.046,.058,.037)),.02)
        d=melt(d,box(Q,(0,-.036,.248),(.036,.013,.062),.011,turn((1,0,0),.30)),.012)                         # tongue
        d=np.maximum(d,z0-Q[:,2]);d=melt(d,np.maximum(box(Q,(0,-.035,z0+.004),(.043,.150,.007),.004),-1),.004)
        d=np.minimum(d,1);d+=.0035*np.exp(-((Q[:,1]+.098+.3*(Q[:,2]-.1))/.003)**2)+.0025*np.exp(-((Q[:,1]-.012-.35*(Q[:,2]-.17))/.003)**2)*(abs(Q[:,0])>.02);return d*q
    heel=lambda P:(lambda Q:np.minimum(np.minimum(Q[:,1]-.050-.25*(Q[:,2]-.16),Q[:,2]-.150),.212-Q[:,2]))(F(P))
    def pb(C,N):
        Q=F(C);o=np.full(len(C),"boot",object);o[heel(C)>0]="red";o[(Q[:,1]<-.098-.3*(Q[:,2]-.1))]="boot2";o[(Q[:,2]>.232)&(Q[:,1]<-.012)]="red";o[(Q[:,2]<.0955)]="holder";return o
    R=lambda a,b:(V(an[0]-.075*q,-.21*q,a*q),V(an[0]+.075*q,.13*q,b*q))
    L.append(Piece("Boot",boot,*R(.075,.33),.0052*q,1000,pb,[(O+V(0,-.098,.1)*q,unit(V(0,1,.3)),lambda C:F(C)[:,1]<-.05),(O+V(0,0,.0955)*q,Z,None),(O+V(0,0,.232)*q,Z,None)],["foot.L","shin.L"],True,(heel,)))
    def hold(P):
        Q=F(P);d=box(Q,(0,-.040,.066),(.0125,.142,.026),.006);d=cut(d,cone(Q,(0,-.075,.052),(0,.012,.052),.017,.017,(V(0,0,1),1.)),.004);d=cut(d,egg(Q,(0,-.19,.045),(.05,.030,.020)),.004);return d*q
    def steel(P):
        Q=F(P);d=box(Q,(0,-.040,.026),(.0035,.148,.020),.002);y=(Q[:,1]+.04)/.148;return np.maximum(d,(.010*abs(y)**3+.004)-Q[:,2])*q
    L.append(Piece("Holder",hold,*R(.03,.10),.0036*q,280,lambda C,N:np.full(len(C),"holder",object),(),["foot.L"],True));L.append(Piece("Steel",steel,*R(-.004,.055),.0022*q,140,lambda C,N:np.full(len(C),"steel",object),(),["foot.L"],True))
    def lace(P):
        Q=F(P);d=np.full(len(P),9.)
        for i in range(6):
            u=i/5;c=V(0,-.092+.062*u-.0*u,.150+.0*u) if 0 else V(0,-.100+.058*min(1,u*1.6)+.004*u,.1465+.075*max(0,u-.25)/.75);w=.024+.006*u;s=1 if i%2 else -1
            d=np.minimum(d,cone(Q,c+V(-w,.004,-.004*s),c+V(w,.004,.004*s),.0036,.0036))
        return d*q
    L.append(Piece("Lace",lace,*R(.12,.26),.0028*q,300,lambda C,N:np.full(len(C),"lace",object),(),["foot.L","shin.L"],True))
    # ------------------------------------------------ glove: u along the arm, s towards the thumb, n out of the palm
    G=S["glove"];u=fd;s_=unit(V(0,-1,0)-u*(V(0,-1,0)@u));n_=np.cross(u,s_);M=np.stack([u,s_,n_]);H=lambda P:((P-wr)@M.T)/G
    def glove(P):
        Q=H(P);d=cone(Q,(-.100,0,-.004),(-.02,0,-.004),.070,.053,(V(0,0,1),.86));d=np.maximum(d,-.090-Q[:,0]);d=cut(d,cone(Q,(-.13,0,-.004),(-.072,0,-.004),.061,.055,(V(0,0,1),.86)),.003)
        for i,(a,w) in enumerate(((-.070,.060),(-.030,.054))):d=melt(d,box(Q,(a,0,-.050),(.0165,w,.016),.012),.004)   # rolls on the back of the hand
        d=melt(d,box(Q,(.022,.0,-.010),(.050,.050,.026),.020),.012)
        for i,w in enumerate((.050,.052,.050)):d=melt(d,box(Q,(.000+i*.029,0,-.034+.004*i*i),(.0125,w,.013),.010),.0035)
        for i in range(4):
            y=.0385-.0255*i;K=[(.072,y,-.012),(.108,y,.012),(.098,y,.046),(.066,y,.053)];r=.0152
            f=np.full(len(P),9.)
            for a,b in zip(K,K[1:]):f=melt(f,cone(Q,a,b,r,r-.001),.004)
            d=melt(d,f,.004)
        T=melt(cone(Q,(.005,.046,.0),(.045,.064,.030),.021,.018),cone(Q,(.045,.064,.030),(.076,.050,.052),.018,.015),.006);d=melt(d,T,.010);return d*G
    palm=lambda P:(lambda Q:np.minimum(np.minimum(Q[:,2]-.004,Q[:,0]+.030),np.minimum(.080-Q[:,0],np.minimum(.043-abs(Q[:,1]),.040-Q[:,2]))))(H(P))
    def pg(C,N):
        Q=H(C);n=(N@M.T);o=np.full(len(C),"glove",object);o[(Q[:,0]<-.045)]="jersey2";o[(Q[:,0]<-.074)]="red";o[palm(C)>0]="palm";return o
    P8=np.array([wr+M.T@(V(a,b,c)*G) for a in(-.135,.135) for b in(-.09,.095) for c in(-.085,.085)])
    L.append(Piece("Glove",glove,P8.min(0),P8.max(0),.0050*G**.6,1500,pg,[(wr+u*a*G,u,None) for a in(-.045,-.074)],["hand.L"],True,(palm,)))
    # ------------------------------------------------ head
    h=S["hs"];hc=V(0,-.004,S["head"]);E=lambda P:(P-hc)/h
    def head(P):
        Q=E(P);A=Q.copy();A[:,0]=abs(A[:,0]);d=egg(Q,(0,.008,.028),(.0765,.0965,.092));d=melt(d,egg(Q,(0,-.028,-.045),(.060,.064,.066)),.035);d=melt(d,egg(Q,(0,-.066,-.083),(.030,.026,.022)),.022)  # skull, jaw, chin
        d=melt(d,egg(A,(.045,-.030,-.070),(.024,.040,.028)),.022);d=melt(d,cone(Q,(-.032,-.080,.024),(.032,.080*-1,.024),.0105,.0105),.012)                    # corner of the jaw, brow
        d=melt(d,cone(Q,(0,-.088,.016),(0,-.113,-.018),.0095,.0125),.010);d=melt(d,egg(A,(.0105,-.102,-.021),(.0085,.010,.0075)),.005);d=melt(d,egg(A,(.043,-.066,-.014),(.021,.020,.015)),.018)                 # nose, cheekbones
        d=cut(d,egg(A,(.031,-.095,.004),(.0165,.013,.0105)),.010);d=melt(d,cone(A,(0,-.0925,-.0475),(.018,-.086,-.0490),.0062,.0040),.004);d=melt(d,cone(A,(0,-.0915,-.0565),(.016,-.086,-.0555),.0070,.0045),.004);d+=.004*np.exp(-((Q[:,2]+.0520)/.0022)**2)*(A[:,0]<.024)*(Q[:,1]<-.07)
        d=melt(d,cone(Q,(0,.018,-.07),(0,.020,-.19),.056,.066),.025);return d*h
    def beard(P):
        Q=E(P);x=abs(Q[:,0]);z=Q[:,2];line=-.036-.012*np.exp(-(x/.012)**2)*0+.030*step(.040,.068,x);b=np.minimum(line-z,z+.108);b=np.minimum(b,.016-Q[:,1]);m=np.sqrt((x/.0275)**2+((z+.0535)/.0135)**2)-1;return np.minimum(b,m*.02)
    def lips(P):Q=E(P);return np.where(Q[:,1]<-.07,.010*(1-np.sqrt((abs(Q[:,0])/.0215)**2+((Q[:,2]+.0520)/.0085)**2)),-.01)
    def ph(C,N):
        Q=E(C);x=abs(Q[:,0]);o=np.full(len(C),"skin",object);o[beard(C)>0]="beard" if not pw else "skin";o[lips(C)>0]="lip";return o
    L.append(Piece("Head",head,hc-V(.10,.14,.21)*h,hc+V(.10,.13,.145)*h,.0036*h,2300,ph,[],["head","neck"],False,(beard,lips)))
    def eyes(P):A=E(P);A[:,0]=abs(A[:,0]);return egg(A,(.0300,-.0835,.0050),(.0122,.0095,.0064))*h
    def pe(C,N):Q=E(C);x=abs(Q[:,0]);return np.where((x-.0290)**2+(Q[:,2]-.0055)**2<.0064**2,"iris","eye").astype(object)
    def brows(P):A=E(P);A[:,0]=abs(A[:,0]);return cone(A,(.014,-.0945,.0195),(.046,-.080,.0245),.0048,.0034)*h
    L.append(Piece("Eyes",eyes,hc+V(-.05,-.10,-.01)*h,hc+V(.05,-.07,.02)*h,.0016*h,300,pe,[],["head"]));L.append(Piece("Brows",brows,hc+V(-.06,-.11,.005)*h,hc+V(.06,-.06,.04)*h,.0026*h,120,lambda C,N:np.full(len(C),"brow",object),[],["head"]))
    # ------------------------------------------------ helmet
    hr=V(.0985,.1210,.1130) if not pw else V(.1010,.1240,.1140);ho=V(0,.010,.034)
    def helmet(P):
        Q=E(P);A=Q.copy();A[:,0]=abs(A[:,0]);d=egg(Q,ho,hr);d=both(d,box(Q,ho+V(0,.004,-.01),V(.0935,.121,.125),.050),.012)
        d=melt(d,box(Q,(0,.015,.132),(.030,.090,.018),.016,turn((1,0,0),-.03)),.014)                   # raised middle
        d=melt(d,box(A,(.070,.028,.075),(.016,.066,.020),.014,turn((0,1,0),.30)),.012)
        low=-.052+.030*step(.02,.09,Q[:,1])-.0;d=np.maximum(d,low-Q[:,2])
        # opening of the face: brow above, the ears stay covered
        d=cut(d,box(Q,(0,-.115,-.058),(.0835 if not pw else .086,.088,.092),.022),.004)
        d+=.0038*np.exp(-((Q[:,2]-.066-.10*(Q[:,1]))/.0026)**2)*(A[:,0]>.05)+.0030*np.exp(-((Q[:,1]-.030)/.0028)**2)*(Q[:,2]>.05)
        for x,y,z in((.030*0+.047,-.045,.118),(.047,.0,.131),(.047,.055,.128)):d=cut(d,box(A,(x,y,z+.006),(.0065,.017,.018),.005),.002)     # vents
        d=cut(d,egg(A,(.104,.018,-.012),(.016,.016,.022)),.004);return d*h
    ear=lambda P:(lambda A:.0225-np.sqrt((A[:,1]-.018)**2+((A[:,2]+.012)*.8)**2)-np.where(A[:,0]<.06,1,0))(E(np.c_[P[:,0],P[:,1:]])*V(1,1,1)*np.where(P[:,:1]<0,V(-1,1,1),V(1,1,1)))
    def deep(P):Q=E(P);A=Q.copy();A[:,0]=abs(A[:,0]);d=np.full(len(P),9.);[np.minimum(d,box(A,(x,y,z+.006),(.0065,.017,.018),.005),out=d) for x,y,z in((.047,-.045,.118),(.047,.0,.131),(.047,.055,.128))];return .0012-d
    def pm(C,N):
        Q=E(C);x=abs(Q[:,0]);o=np.full(len(C),"helmet",object);o[(x<.033)&(Q[:,2]>.105)]="helmet2"
        if pw:o[x<.026]="jersey2";o[x<.013]="red";o[deep(C)>0]="dark"
        o[ear(C)>0]="dark";return o
    L.append(Piece("Helmet",helmet,hc-V(.125,.135,.075)*h,hc+V(.125,.155,.175)*h,.0044*h,2400,pm,([(hc+V(s*.033,0,0)*h,X,lambda C:E(C)[:,2]>.09) for s in(-1,1)] if not pw else [(hc+V(q*h,0,0),X,None) for q in(-.026,-.013,.013,.026)]) ,["head"],False,(ear,deep)))
    def strap(P):A=E(P);A[:,0]=abs(A[:,0]);return np.minimum(cone(A,(.082,.004,-.040),(.050,-.030,-.106),.0050,.0050),cone(A,(.050,-.030,-.106),(0,-.044,-.120),.0050,.0070))*h
    L.append(Piece("Strap",strap,hc-V(.10,.08,.14)*h,hc+V(.10,.03,-.02)*h,.0032*h,260,lambda C,N:np.full(len(C),"dark",object),[],["head"]))
    return J,L
def visor(S,kind):
    "a curved pane in front of the eyes: corners, faces"
    h=S["hs"];hc=V(0,-.004,S["head"]);pw=kind=="power";r=V(.1035,.1330,.118) if not pw else V(.108,.1520,.121);v=[];f=[];n,m=18,7;a0=1.28
    for j in range(m+1):
        for i in range(n+1):
            a=(-1+2*i/n)*a0;b=j/m;top=.052;bot=(-.022 if not pw else -.034)-.012*(1-abs(a/a0)**2)*(1 if not pw else 1.5)+.018*abs(a/a0)**3;z=top+(bot-top)*b;k=sqrt(max(.05,1-((z-.030)/.150)**2));v.append(hc+V(sin(a)*r[0]*k,.010-cos(a)*r[1]*k,z)*h)
    for j in range(m):
        for i in range(n):q=j*(n+1)+i;f.append((q,q+n+1,q+n+2,q+1))
    return np.array(v),f
def stick(S):
    "along -z from the knob; the blade points to -y and is bent to -x (for a left-handed player). corners, faces, colours"
    k=S["stick"];l=1.42;v=[];f=[];c=[]
    def tube(rows,mats,caps=True):
        o=len(v);n=len(rows[0])
        for r in rows:v.extend([V(*p) for p in r])
        for i in range(len(rows)-1):
            for j in range(n):f.append((o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j));c.append(mats[i])
        if caps:f.append(tuple(o+j for j in range(n))[::-1]);c.append(mats[0]);f.append(tuple(o+(len(rows)-1)*n+j for j in range(n)));c.append(mats[-1])
    def ring(z,a,b,q=.35):a*=k;b*=k;return[(x*a,y*b,z) for x,y in((1,-q),(1,q),(q,1),(-q,1),(-1,q),(-1,-q),(-q,-1),(q,-1))]
    tube([ring(.004,.013,.017),ring(0,.015,.019),ring(-.028,.015,.019),ring(-.030,.0112,.0158),ring(-.17,.0112,.0158),ring(-.172,.0095,.0145),ring(-.62,.0095,.0145),ring(-.98,.0095,.0145),ring(-1.10,.0095,.0145),ring(-l+.06,.0085,.0150),ring(-l+.01,.0070,.0190)],["tape"]*5+["shaft","shaft2","jersey2","shaft","shaft"])
    # blade: rows from heel to toe; lie: the shaft leans, so the lower edge lies flat when the shaft stands at 45 degrees or so - see rig.LIE
    lie=radians(46);d=V(0,-cos(lie-0),-sin(lie-0));up=V(0,-sin(lie),cos(lie));p=V(0,0,-l+.012);R=[];M=[];N=11
    for i in range(N):
        q=i/(N-1);le=.300*k*q;hgt=(.050+.028*step(0,.45,q))*k*(1 if q<.93 else .72);th=(.0068-.0028*q)*k;cu=-.030*k*q**1.9;c0=p+d*(le-.012)+V(cu,0,0)+up*(.010*k*(q**4));lo=c0-up*.020*k;hi=lo+up*hgt
        tw=V(1,0,0)+d*.20*q;R.append([lo+tw*th,hi+tw*th*.8,hi-tw*th*.8,lo-tw*th]);M.append("tape2" if .22<q<.90 else "shaft")
    tube(R,M);return np.array(v),f,c
