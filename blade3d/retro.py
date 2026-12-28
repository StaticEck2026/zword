"""The third skater: few flat faces, and on them real pixels, one and a half centimetres each. The pixels are painted here,
with three shades and chequers between them, as in the 8-bit games."""
import numpy as np
from math import *
from PIL import Image
from clay import *
T=.0150
PAL=dict(jersey=(0x3f78e6,0x1c4fb8,0x12337e),white=(0xffffff,0xdfe6f2,0xa3afc8),red=(0xf0485c,0xd4213a,0x8c1230),navy=(0x2b3f86,0x182452,0x0c1330),skin=(0xf2c09a,0xd99c74,0x9c6246),hair=(0x6e4426,0x4a2c1c,0x2c180e),black=(0x3a4152,0x1a1e29,0x0a0c12),tan=(0xd8c6a4,0xb9a680,0x7e6c4e),steel=(0xf2f8fc,0xb9c8d4,0x74869a),line=(0x0c1330,)*3,mouth=(0xb8705a,0xa05a48,0x7c4234))
G={"1":["..#..",".##..","..#..","..#..","..#..","..#..",".###."],"7":["#####","....#","...#.","...#.","..#..","..#..","..#.."]}
def big(t):
    "numerals of 5 x 7 made twice as large, with a rim"
    a=np.concatenate([np.array([[c=="#" for c in r] for r in G[d]]+[[0]*5]*0) for d in t for _ in(0,)],1) if len(t)==1 else np.concatenate([np.pad(np.array([[c=="#" for c in r] for r in G[d]]),((0,0),(0,1))) for d in t],1)[:,:-1]
    a=np.kron(a,np.ones((2,2),bool)).astype(bool);p=np.pad(a,1);rim=np.zeros_like(p)
    for y in(-1,0,1):
        for x in(-1,0,1):rim|=np.roll(np.roll(p,y,0),x,1)
    return p,rim&~p
class Sheet:
    def __init__(s,n=256):s.a=np.zeros((n,n,3),"u1");s.n=n;s.x=s.y=s.h=0
    def room(s,w,h):
        if s.x+w>s.n:s.x=0;s.y+=s.h;s.h=0
        q=s.x,s.y;s.x+=w;s.h=max(s.h,h);assert s.y+h<=s.n,"sheet full";return q
def oval(c,a,b,n,power=2.6,turned=.5):
    "a ring of n corners round c; a and b are its half axes as vectors"
    R=[]
    for i in range(n):
        w=2*pi*(i+turned)/n;x,y=cos(w),sin(w);k=(abs(x)**power+abs(y)**power)**(-1/power);R.append(c+a*x*k+b*y*k)
    return np.array(R)
def figure(S,J,path):
    sh=Sheet();out=[];LI=unit(V(-.42,-.55,.80))
    def part(name,rings,paint,ties,mirror=False,ends=(True,True),dark=lambda P,N:0.):
        "rings one behind the other; paint(ring row 0..1, column 0..1, places, normals) names the colours"
        R=np.array(rings);m,n=len(R),len(R[0]);col=[max(1,int(round(max(np.linalg.norm(R[i][(j+1)%n]-R[i][j]) for i in range(m))/T))) for j in range(n)];row=[max(1,int(round(np.mean(np.linalg.norm(R[i+1]-R[i],axis=1))/T))) for i in range(m-1)];W,H=sum(col),sum(row)
        # which way is out
        ctr=R.mean(1);sgn=1 if np.dot(np.cross(R[0][1]-R[0][0],R[1][0]-R[0][0]),R[0][0]-ctr[0]+R[0][1]-ctr[0])>0 else -1
        def tile(w,h,place,normal,pts):
            x0,y0=sh.room(w,h);P=place.reshape(-1,3);N=normal.reshape(-1,3);c=np.array(paint(*pts,P,N),object).reshape(-1);l=N@LI*.52+.50-np.array([dark(p,q) for p,q in zip(P,N)]);yy,xx=np.mgrid[0:h,0:w];ch=((xx+yy)&1).ravel()*.16-.08;k=np.where(l+ch>.88,0,np.where(l+ch>.27,1,2))
            sh.a[y0:y0+h,x0:x0+w]=np.array([[(PAL[a][b]>>s)&255 for s in(16,8,0)] for a,b in zip(c,k)],"u1").reshape(h,w,3);return x0,y0
        pl=np.zeros((H,W,3));no=np.zeros((H,W,3));tv=np.zeros((H,W));tu=np.zeros((H,W));cx=np.cumsum([0]+col);cy=np.cumsum([0]+row);L=np.cumsum([0]+[np.mean(np.linalg.norm(R[i+1]-R[i],axis=1)) for i in range(m-1)]);L=L/L[-1]
        for i in range(m-1):
            for j in range(n):
                a,b,c,d=R[i][j],R[i][(j+1)%n],R[i+1][(j+1)%n],R[i+1][j];u=(np.arange(col[j])+.5)/col[j];v=(np.arange(row[i])+.5)/row[i];U,Q=np.meshgrid(u,v);s_=(slice(cy[i],cy[i+1]),slice(cx[j],cx[j+1]))
                pl[s_]=(a+(b-a)*U[...,None])*(1-Q[...,None])+(d+(c-d)*U[...,None])*Q[...,None];no[s_]=unit(np.cross(c-a,d-b))*sgn;tv[s_]=L[i]+(L[i+1]-L[i])*Q;tu[s_]=(cx[j]+U*col[j])/W
        x0,y0=tile(W,H,pl,no,(tv.ravel(),tu.ravel()));v=R.reshape(-1,3);f=[];uv=[];q=lambda x,y:(x/sh.n,1-y/sh.n);e=.02
        for i in range(m-1):
            for j in range(n):
                g=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j];w=[q(x0+cx[j]+e,y0+cy[i]+e),q(x0+cx[j+1]-e,y0+cy[i]+e),q(x0+cx[j+1]-e,y0+cy[i+1]-e),q(x0+cx[j]+e,y0+cy[i+1]-e)]
                f.append(g if sgn>0 else g[::-1]);uv.append(w if sgn>0 else w[::-1])
        for k,yes in((0,ends[0]),(m-1,ends[1])):
            if not yes:continue
            r=R[k];c=ctr[k];ax=unit(ctr[0]-ctr[1]) if k==0 else unit(ctr[-1]-ctr[-2]);e1=unit((r[0]+r[1])/2-c-ax*(((r[0]+r[1])/2-c)@ax));e2=np.cross(ax,e1);A=(r-c)@e1;B=(r-c)@e2;w=max(1,int(ceil((A.max()-A.min())/T)));h=max(1,int(ceil((B.max()-B.min())/T)));X,Y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h);P=c+e1*(A.min()+X*(A.max()-A.min()))[...,None]+e2*(B.min()+Y*(B.max()-B.min()))[...,None]
            a0,b0=tile(w,h,P,np.broadcast_to(ax,P.shape).copy(),(np.full(w*h,float(k>0)),X.ravel()));g=[k*n+j for j in range(n)];u=[q(a0+e+(A[j]-A.min())/(A.max()-A.min())*(w-2*e),b0+e+(B[j]-B.min())/(B.max()-B.min())*(h-2*e)) for j in range(n)]
            nn=np.cross(r[1]-r[0],r[2]-r[0])@ax
            f.append(g if nn>0 else g[::-1]);uv.append(u if nn>0 else u[::-1])
        out.append((name+(".L" if mirror else ""),v.copy(),f,uv,ties))
        if mirror:out.append((name+".R",v*V(-1,1,1),[g[::-1] for g in f],[u[::-1] for u in uv],[t.replace(".L",".R") for t in ties]))
    ones=lambda c:(lambda v,u,P,N:[c]*len(v));X,Y,Z=np.eye(3);hz,wz,cz,nz,kz,az=S["hip"],S["waist"],S["chest"],S["neck"],S["knee"],S["ankle"]
    # ---- jersey
    hem=hz-.075;rows=[(nz+.01,.095,.092,.015),(nz-.045,.215,.130,.012),(cz+.06,.262,.168,.0),(cz-.06,.255,.172,-.004),(wz+.02,.235,.160,.0),(hem+.045,.262,.178,.006),(hem,.258,.174,.006)];top=nz+.01
    num,rim=big("17");nh,nw=num.shape
    def pj(v,u,P,N):
        o=[]
        for p,n in zip(P,N):
            z=p[2];c="jersey"
            if z>cz+.045-abs(p[0])*.12:c="navy"
            d=z-hem
            if .030<d<.135:c="white"
            if .060<d<.105:c="red"
            if z>nz-.05 and hypot(p[0],p[1]-.012)<.135:c="white"
            if n[1]>.6:
                x=int(floor(-p[0]/T+nw/2));y=int(floor((cz+.075-z)/T))
                if 0<=x<nw and 0<=y<nh:c="white" if num[y,x] else "red" if rim[y,x] else c
            if n[1]<-.6:
                x,y=p[0]/T,(z-(cz-.065))/T;q=x*x+y*y
                if q<6.6**2:c="red" if q>5.6**2 else "navy" if abs(abs(x)-abs(y))<1.0 and q<4.6**2 and not(y<-2.5) else "red" if y<-2.6 and abs(x)<1.7 and q<4.6**2 else "white"
            o.append(c)
        return o
    part("Jersey",[oval(V(0,y,z),X*a,Y*b,12,3.0) for z,a,b,y in rows],pj,["spine","chest","hips"],dark=lambda P,N:.18*float(P[2]<cz-.10)*float(N[1]<-.3)+.12*float(P[2]<wz+.03 and P[2]>hem+.13))
    a,b,c=J["arm.L"],J["fore.L"],J["hand.L"];d1,d2=unit(b-a),unit(c-b);e=lambda d:(unit(np.cross(Y,d)),Y);R=[]
    for p,d,w,h in((a-d1*.095+V(0,0,.0),d1,.075,.085),(a-d1*.03,d1,.128,.128),(a+d1*.09,d1,.118,.120),(b-d1*.05,d1,.094,.098),(b,unit(d1+d2),.104,.108),(b+d2*.06,d2,.094,.098),(c-d2*.055,d2,.092,.094)):s1,s2=e(d);R.append(oval(p,s1*w,s2*h,8,2.8))
    def pa(v,u,P,N):
        q=(P-b)@d2;return["navy" if (p-a)@d1<.075 else "red" if .100<x<.145 else "white" if .070<x<.175 else "jersey" for p,x in zip(P,q)]
    part("Sleeve",R,pa,["arm.L","fore.L","chest"],True,(True,True),lambda P,N:.10*float(abs((P-b)@d1)<.02))
    # ---- pants, socks
    h_,k_=J["thigh.L"],J["shin.L"];g=1.0
    part("Seat",[oval(V(0,.006,z),X*w,Y*d,10,3.) for z,w,d in((wz-.02,.19,.13),(hz-.03,.222,.150),(hz-.13,.205,.135))],ones("navy"),["hips"])
    lo=k_+(h_-k_)*.24
    part("Pants",[oval(h_+(lo-h_)*q+V(.008,-.004,0),X*w,Y*d,8,3.) for q,w,d in((-.16,.105,.128),(.25,.128,.142),(.70,.126,.142),(1.,.118,.130))],lambda v,u,P,N:["red" if n[0]>.6 and abs(p[1])<.022 else "white" if n[0]>.6 and abs(p[1])<.05 else "navy" for p,n in zip(P,N)],["hips","thigh.L"],True,(False,True),lambda P,N:.22*float(P[2]<lo[2]+.02))
    f_=J["foot.L"];s=f_-k_
    part("Sock",[oval(k_+(h_-k_)*.42,X*.085,Y*.090,8,2.8),oval(k_+V(0,-.012,.03),X*.094,Y*.104,8,2.8),oval(k_+s*.16,X*.090,Y*.100,8,2.8),oval(k_+s*.45+V(0,.008,0),X*.088,Y*.098,8,2.8),oval(k_+s*.95,X*.068,Y*.076,8,2.8)],lambda v,u,P,N:["red" if .34<q<.52 else "white" if .24<q<.62 else "jersey" for q in (P-k_)@s/(s@s)],["shin.L","thigh.L"],True,(False,True),lambda P,N:.10*float(abs(P[2]-k_[2]+.045)<.012))
    # ---- skates
    q=S["skate"];O=V(f_[0],0,0);F=lambda y,z,w,h:oval(O+V(0,y,z)*q,X*w*q,Z*h*q,8,3.4)
    part("Boot",[F(.088,.140,.040,.050),F(.030,.138,.048,.054),F(-.055,.134,.050,.050),F(-.120,.124,.050,.040),F(-.180,.116,.040,.030)],lambda v,u,P,N:["white" if n[2]>.6 and int((p[1])/T)%2==0 and p[1]<-.03 and p[1]>-.13 and abs(p[0]-O[0])<.035 else "black" for p,n in zip(P,N)],["foot.L"],True)
    part("Shaft",[oval(O+V(0,.045,.150)*q,X*.056*q,Y*.058*q,8,3.),oval(O+V(0,.030,.245)*q,X*.062*q,Y*.068*q,8,3.)],lambda v,u,P,N:["red" if n[1]>.5 or p[2]>.225*q else "black" for p,n in zip(P,N)],["foot.L","shin.L"],True)
    for nm,z0,z1,w,l0,l1,cc in(("Holder",.092,.048,.015,.150,.128,"white"),("Steel",.048,.004,.005,.150,.138,"steel")):part(nm,[np.array([O+V(x*w,-.040+y*l,z)*q for x,y in((1,1),(1,-1),(-1,-1),(-1,1))]) for z,l in((z0,l0),(z1,l1))],ones(cc),["foot.L"],True)
    # ---- gloves
    G_=S["glove"];u_=d2;s_=unit(-Y-u_*(-Y@u_));n_=np.cross(u_,s_);H=lambda u,s,n:c+(u_*u+s_*s+n_*n)*G_;ov=lambda u,n,w,h:oval(H(u,0,n),s_*w*G_,n_*h*G_,8,3.2)
    part("Glove",[ov(-.095,-.004,.074,.070),ov(-.025,-.006,.060,.056),ov(.010,-.010,.056,.044),ov(.090,-.004,.056,.046)],lambda v,u,P,N:["white" if ((p-c)@u_)/G_<-.075 else "red" if ((p-c)@u_)/G_<-.045 else "tan" if n@n_>.6 else "white" if n@n_<-.6 and int(((p-c)@u_)/T)%3==0 else "jersey" for p,n in zip(P,N)],["hand.L"],True)
    part("Fingers",[oval(H(.062,-.002,.0),u_*.044*G_,s_*.055*G_,8,3.4),oval(H(.078,-.002,.062),u_*.036*G_,s_*.052*G_,8,3.4)],lambda v,u,P,N:["black" if int(floor(((p-c)@s_)/T))%2==0 and abs(((p-c)@s_))<.04*G_ and n@u_>.3 else "jersey" for p,n in zip(P,N)],["hand.L"],True)
    part("Thumb",[oval(H(.010,.050,.004),u_*.022*G_,n_*.024*G_,6,3.),oval(H(.055,.062,.040),u_*.018*G_,n_*.018*G_,6,3.)],ones("jersey"),["hand.L"],True)
    # ---- head: the face is all pixels
    h=S["hs"];hc=V(0,-.004,S["head"]);E=lambda z,w,d,y,n=10,p=2.8:oval(hc+V(0,y,z)*h,X*w*h,Y*d*h,n,p)
    def pf(v,u,P,N):
        o=[]
        for p,n in zip(P,N):
            r=(p-hc)/h;x=int(floor(r[0]/(T/h)));ax=x if x>=0 else -x-1;y=int(floor((r[2]+.002)/(T/h)));c="skin"
            if n[1]<-.2:
                if y in(0,1) and ax in(1,2):c="white" if ax==2 else "line"
                if y==2 and ax in(1,2,3):c="hair"
                if y==-3 and ax<=3 or (y==-4 and ax in(3,)):c="hair"
                if y==-5 and ax<=1:c="mouth"
            if r[1]>.0 and r[2]>-.07:c="hair"
            if abs(r[0])>.055 and r[2]>-.045 and r[1]>-.03:c="hair"
            o.append(c)
        return o
    part("Head",[E(-.19,.058,.062,.030),E(-.105,.056,.064,.018),E(-.100,.050,.076,-.016),E(-.060,.074,.092,-.006),E(.0,.078,.094,.0),E(.060,.078,.094,.004)],pf,["head","neck"])
    part("Nose",[oval(hc+V(0,-.090,.006)*h,X*.010*h,Y*.010*h,4,4.),oval(hc+V(0,-.100,-.026)*h,X*.017*h,Y*.022*h,4,4.)],ones("skin"),["head"])
    def pm(v,u,P,N):return["white" if abs((p-hc)[0])<.030*h and n[2]>.12 else "red" if ((p-hc)/h)[2]<.038 and n[1]<-.3 else "jersey" for p,n in zip(P,N)]
    part("Helmet",[E(.028,.094,.118,.006),E(.070,.097,.121,.008),E(.112,.086,.108,.010),E(.140,.056,.074,.010)],pm,["head"])
    part("Guard",[oval(hc+V(.086,.022,z)*h,X*.016*h,Y*w*h,6,3.) for z,w in((.040,.062),(-.020,.052),(-.048,.030))],lambda v,u,P,N:["black" if abs(((p-hc)/h)[2]+.005)<.014 and abs(((p-hc)/h)[1]-.022)<.018 and n[0]>.5 else "jersey" for p,n in zip(P,N)],["head"],True)
    part("Nape",[oval(hc+V(0,.098,z)*h,X*w*h,Y*.024*h,6,3.) for z,w in((.045,.070),(-.045,.056))],ones("jersey"),["head"])
    Image.fromarray(sh.a).save(path);return out
