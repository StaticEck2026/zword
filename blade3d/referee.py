"""The referee: the figure of skater.py with a slimmer kit: striped shirt with an armband on each side, long black trousers, bare hands,
no visor, no stick. And, cut from the same cloth, the man who drives the ice machine: a coat, a cap, a moustache. The stripes are drawn by the game; here every corner only learns how far round the body or the arm it lies."""
import numpy as np
from math import *
from clay import *
import skater as K
ROUND=13;SLEEVE=6;BAND=(.165,.232)
def measures():return dict(K.KIND["power"],body=1.30,sleeve=1.30,leg=1.20,glove=1.30,skate=1.42)
def pieces(S,driver=False):
    J,L=K.pieces(S,"power");sh,el,wr=J["arm.L"],J["fore.L"],J["hand.L"];ud=unit(el-sh);fd=unit(wr-el);nz=S["neck"];big=S["body"];g=S["leg"];ax=S["sx"];X=V(1,0,0);m=V(-1,1,1);out=[]
    A=lambda C:np.c_[abs(C[:,0]),C[:,1:]];sleeve=lambda C:(A(C)[:,0]>ax+.02)&(np.minimum(cone(A(C),sh,el,0,0),cone(A(C),el,wr,0,0))<.155*S["sleeve"])
    for p in L:
        if p.name=="Jersey":
            neck=p.lines[1]
            def paint(C,N,neck=neck):o=np.full(len(C),"number",object);o[neck(C)>0]="dark";t=(A(C)-sh)@ud;o[sleeve(C)&(t>BAND[0])&(t<BAND[1])]="red";return o
            p.paint=paint;p.lines=(neck,);p.cuts=[((sh+ud*q)*(m if s<0 else 1),ud*(m if s<0 else 1),(lambda s:lambda C:sleeve(C)&(C[:,0]*s>0))(s)) for q in(.10,)+BAND for s in(1,-1)]
            if driver:
                hem=S["hip"]-.075;cz=S["chest"];p.lines=(neck,);y0,y1=cz-.185,cz-.125;Z=V(0,0,1);body=lambda C:~sleeve(C)
                def coat(C,N,paint=paint,neck=neck):
                    o=paint(C,N);o[o=="number"]="jersey";o[o=="red"]="jersey2";z=C[:,2];b=~sleeve(C);o[b&(z>y0)&(z<y1)]="jersey2";o[b&(C[:,1]<-.03)&(abs(C[:,0])<.022)]="dark";o[neck(C)>0]="red";return o
                p.paint=coat;p.cuts=p.cuts+[(V(0,0,z),Z,body) for z in(y0,y1)]+[(V(s*.022,0,0),X,lambda C:body(C)&(C[:,1]<-.03)&(abs(C[:,0])<.1)) for s in(-1,1)]
        if driver and p.name in("Holder","Steel","Strap","Lace"):continue
        if p.name=="Pants":p.paint=lambda C,N:np.full(len(C),"pants",object);p.cuts=[]
        if p.name=="Sock":  # the lower part of the trousers
            kn,an,h_=J["shin.L"],J["foot.L"],J["thigh.L"];top=kn+(h_-kn)*.36;ld=unit(an-kn)
            def leg(P):
                d=cone(P,top,kn,.098*g,.086*g);d=melt(d,cone(P,kn,an+V(0,.0,.02),.086*g,.074*g),.03);d=melt(d,egg(P,kn+V(0,-.022*g,.0),V(.074*g,.066*g,.08)),.03)
                return d+K.folds(P,top,kn+ld*.05,4,.008)+K.folds(P,kn-ld*.02,an+V(0,0,.0),5,.010)
            p.f=leg;p.paint=lambda C,N:np.full(len(C),"pants",object);p.cuts=[];p.lo=(an[0]-.17*g,-.17*g,an[2]-.05)
        if p.name=="Boot":
            old=p.paint;p.paint=(lambda C,N:np.full(len(C),"boot",object)) if driver else lambda C,N,old=old:np.where(old(C,N)=="holder","holder","boot").astype(object);p.lines=()
        if p.name=="Glove":
            G=S["glove"];u=fd;s_=unit(V(0,-1,0)-u*(V(0,-1,0)@u));n_=np.cross(u,s_);M=np.stack([u,s_,n_]);H=lambda P,M=M,G=G:((P-wr)@M.T)/G
            def hand(P):
                Q=H(P);d=cone(Q,(-.10,0,0),(-.005,0,0),.031,.029,(V(0,0,1),.80));d=melt(d,box(Q,(.034,-.002,.0),(.046,.040,.0155),.0145),.016)
                for i,l in enumerate((.074,.083,.076,.058)):
                    y=.0305-.0212*i;a,b,c=(.070,y,.0),(.070+l*.52,y*1.06,.007),(.070+l*.94,y*1.06,.028);f=melt(cone(Q,a,b,.0112,.0106),cone(Q,b,c,.0106,.0094),.004);d=melt(d,f,.0045)
                t=melt(cone(Q,(.004,.026,.006),(.044,.058,.013),.0165,.0135),cone(Q,(.044,.058,.013),(.078,.060,.024),.0130,.0108),.005);return melt(d,t,.012)*G
            c=np.array([wr+M.T@(V(a,b,c)*G) for a in(-.11,.175) for b in(-.06,.085) for c in(-.045,.06)]);p.f=hand;p.lo=c.min(0);p.hi=c.max(0);p.h=.0042*G;p.faces=1400;p.paint=lambda C,N:np.full(len(C),"skin",object);p.cuts=[];p.lines=()
        if p.name=="Helmet":
            deep=p.lines[1];ear=p.lines[0]
            p.paint=lambda C,N:np.where((ear(C)>0)|(deep(C)>0),"dark","helmet").astype(object);p.cuts=[]
            if driver:
                h=S["hs"];hc=V(0,-.004,S["head"]);E=lambda P:(P-hc)/h
                def cap(P):
                    Q=E(P);d=egg(Q,(0,.012,.040),(.090,.112,.098));d=np.maximum(d,.030-.10*(Q[:,1]*.2)-Q[:,2]);d=melt(d,egg(Q,(0,-.105,.036),(.072,.075,.013)),.010);d=melt(d,egg(Q,(0,.012,.138),(.013,.013,.008)),.004);return cut(d,egg(Q,(0,.010,.020),(.080,.100,.080)),.003)*h
                def pc(C,N):Q=E(C);o=np.full(len(C),"helmet",object);o[(Q[:,1]<-.088)&(Q[:,2]<.058)]="helmet2";return o
                p.f=cap;p.paint=pc;p.lines=();p.lo=hc+V(-.11,-.20,.0)*h;p.hi=hc+V(.11,.14,.155)*h;p.faces=1300;p.cuts=[]
        if driver and p.name=="Head":
            h=S["hs"];hc=V(0,-.004,S["head"]);E=lambda P:(P-hc)/h;old=p.paint;bare=p.f;lips=p.lines[1]
            def hair(P):Q=E(P);x=abs(Q[:,0]);return np.minimum(np.minimum(Q[:,2]+.055+.5*(.02-Q[:,1])*(Q[:,1]<.02),Q[:,1]+.018),.12-Q[:,2])
            p.paint=lambda C,N,old=old,hair=hair:np.where(hair(C)>0,"brow",old(C,N)).astype(object);p.lines=(hair,lips)
        if driver and p.name=="Brows":
            old=p.f;h=S["hs"];hc=V(0,-.004,S["head"]);E=lambda P:(P-hc)/h
            def mous(P,old=old):A=E(P);A[:,0]=abs(A[:,0]);return np.minimum(old(P),np.minimum(cone(A,(.004,-.106,-.036),(.024,-.100,-.041),.0095,.0085),cone(A,(.024,-.100,-.041),(.042,-.080,-.058),.0085,.0045))*h)
            p.f=mous;p.lo=hc+V(-.07,-.125,-.075)*h;p.hi=hc+V(.07,-.05,.04)*h;p.faces=420
        out.append(p)
    return J,out
# how far round: an ellipse walked along its edge, so that all stripes are as wide
_t=np.linspace(-pi,pi,721)
def _walk(a,b):l=np.hypot(np.diff(a*np.sin(_t)),np.diff(b*np.cos(_t)));return np.r_[0,np.cumsum(l)]/l.sum()
_w=_walk(.285,.185)
def stripe(S,J,tri):
    "three corners of one face of the shirt -> how many stripes round, continuous within the face"
    sh,el,wr=J["arm.L"],J["fore.L"],J["hand.L"];ud=unit(el-sh);T=np.array(tri);c=T.mean(0);s=-1 if c[0]<0 else 1;q=c*V(s,1,1);Q=T*V(s,1,1)
    if q[0]>S["sx"]+.02 and (q-sh)@ud>.10 and min(cone(q[None],sh,el,0,0)[0],cone(q[None],el,wr,0,0)[0])<.155*S["sleeve"]:
        fd=unit(wr-el);u=ud if (q-el)@unit(ud+fd)<0 else fd;o=sh if u is ud else el;e=unit(np.cross(u,V(0,1,0)));g=np.cross(u,e);r=[atan2((p-o)@g,(p-o)@e)/(2*pi)*SLEEVE for p in Q]
    else:r=[float(np.interp(atan2(p[0]/.285,-(p[1]-.006)/.185),_t,_w))*ROUND for p in T]
    n=ROUND if len(r) and not (q[0]>S["sx"]+.02 and (q-sh)@ud>.10) else SLEEVE
    return [x-n*round((x-r[0])/n) for x in r]
