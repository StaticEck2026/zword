"""python fans.py [see]  -> app/crowd4.bin, app/fans{0,1,2}_{look,kit}.png   The four supporters Tripo made, led from their T into the seats.
Every one gets four poses: sitting, getting up, up with the arms in the air, clapping. A joint does not pull its corners straight across: each corner
turns a part of the way round it, so that elbows, knees and hips keep their thickness. They look along -x, z up, on the floor before their seat."""
import sys;sys.path.insert(0,"tripo")
import numpy as np,struct,json,subprocess,os,time
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt,gaussian_filter
from PIL import Image
V=lambda *a:np.array(a,float)
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def step(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rotvec(R):
    c=np.clip((np.trace(R)-1)/2,-1,1);a=np.arccos(c)
    if a<1e-7:return np.zeros(3)
    w=V(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]);return w/(2*np.sin(a))*a
def turn(p,o,r,t):
    "p round o by the part t of the turn r"
    a=np.linalg.norm(r)
    if a<1e-7:return p
    k=r/a;q=p-o;th=(a*t)[:,None];return o+q*np.cos(th)+np.cross(k,q)*np.sin(th)+k*(q@k)[:,None]*(1-np.cos(th))
def R_(r):
    a=np.linalg.norm(r)
    if a<1e-7:return np.eye(3)
    k=r/a;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def lead(a,b):
    "the shortest turn from a to b"
    a,b=unit(a),unit(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.zeros(3) if s<1e-7 else c/s*np.arctan2(s,a@b)
def frame(d,n):d=unit(d);n=unit(n-d*(n@d));return np.stack([d,n,np.cross(d,n)],1)
def reach(a,b,l1,l2,hint):
    "where the joint between two bones comes when they reach from a to b"
    d=b-a;L=min(np.linalg.norm(d),(l1+l2)*.995);d=unit(d);x=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-x*x,0));n=unit(hint-d*(hint@d));return a+d*x+n*h,a+d*L
TALL=dict(m=1.80,h=1.78,w=1.68,k=1.42)
WANT=dict(m=(2700,760,170),h=(2900,820,180),w=(2700,760,170),k=(2500,700,160))
SHOE=dict(m=.095,h=.10,w=.145,k=.12)
# wrists and the rest by pose, in metres for a man of 1.80; hip: where the hip joints are; lean: degrees forward; bow: the head; hint: where the elbow goes
POSE=dict(
 m=[dict(hip=(-.015,.555),lean=25,bow=-14,spread=15,ank=(-.43,.15),wr=(-.47,.065,.70),hint=(.1,1,-.6),palm=(0,-1,-.3),hand=(-1,-.55,-.35)),
    dict(hip=(-.15,.76),lean=34,bow=-20,spread=9,ank=(-.20,.13),wr=(-.52,.26,1.10),hint=(.3,1,-.8),palm=(0,-.6,-1),hand=(-1,0,.3)),
    dict(hip=(-.10,.945),lean=-3,bow=-6,spread=0,ank=(-.08,.14),wr=(-.20,.42,1.93),hint=(-.2,1,0),palm=(-1,-.2,0),hand=(-.1,.15,1)),
    dict(hip=(-.10,.945),lean=4,bow=0,spread=0,ank=(-.08,.14),wr=(-.42,.085,1.28),hint=(.2,1,-.8),palm=(0,-1,0),hand=(-.75,-.12,.8))],
 h=[dict(hip=(-.050,.575),lean=-3,bow=4,spread=21,ank=(-.44,.19),wr=(-.37,.20,.712),hint=(.2,1,-.3),palm=(0,-.25,-1),hand=(-1,-.35,-.10)),
    dict(hip=(-.17,.76),lean=27,bow=-14,spread=14,ank=(-.20,.16),wr=(-.50,.30,1.05),hint=(.3,1,-.6),palm=(0,-.5,-1),hand=(-1,0,.2)),
    dict(hip=(-.12,.935),lean=-5,bow=-4,spread=0,ank=(-.08,.17),wr=(-.24,.50,1.78),hint=(-.2,1,-.3),palm=(-1,-.2,0),hand=(-.1,.1,1)),
    dict(hip=(-.12,.935),lean=2,bow=4,spread=0,ank=(-.08,.17),wr=(-.50,.085,1.24),hint=(.2,1,-.8),palm=(0,-1,0),hand=(-.75,-.12,.8))],
 w=[dict(hip=(-.015,.575),lean=6,bow=0,spread=5,ank=(-.45,.085),wr=(-.36,.070,.712),hint=(.25,1,-.4),palm=(0,-.35,-1),hand=(-.85,-.60,-.10)),
    dict(hip=(-.15,.76),lean=30,bow=-16,spread=5,ank=(-.20,.09),wr=(-.50,.20,1.12),hint=(.3,1,-.8),palm=(0,-.8,-1),hand=(-1,0,.4)),
    dict(hip=(-.10,.945),lean=-3,bow=-6,spread=0,ank=(-.08,.10),wr=(-.20,.33,1.97),hint=(-.2,1,0),palm=(-1,-.2,0),hand=(-.1,.05,1)),
    dict(hip=(-.10,.945),lean=3,bow=0,spread=0,ank=(-.08,.10),wr=(-.40,.080,1.34),hint=(.2,1,-.8),palm=(0,-1,0),hand=(-.65,-.12,.9))],
 k=[dict(hip=(.010,.545),lean=9,bow=-4,spread=11,ank=(-.48,.11),wr=(-.45,.13,.655),hint=(.3,1,-.2),palm=(0,-.15,-1),hand=(-1,-.15,-.35)),
    dict(hip=(-.18,.80),lean=28,bow=-14,spread=8,ank=(-.24,.12),wr=(-.54,.26,1.20),hint=(.3,1,-.8),palm=(0,-.6,-1),hand=(-1,0,.4)),
    dict(hip=(-.12,.945),lean=-4,bow=-8,spread=0,ank=(-.10,.13),wr=(-.18,.36,1.99),hint=(-.2,1,0),palm=(-1,-.2,0),hand=(-.1,.1,1)),
    dict(hip=(-.12,.945),lean=3,bow=-4,spread=0,ank=(-.10,.13),wr=(-.42,.085,1.34),hint=(.2,1,-.8),palm=(0,-1,0),hand=(-.65,-.12,.9))])
class Man:
    def __init__(s,k):
        d=np.load(f"v/tripo/fans/{k}.npz");s.k=k;s.T=d["T"];P=d["P"]*V(-1,-1,1);s.H=TALL[k];s.q=s.H/1.8
        v,w=np.unique(P.round(6),axis=0,return_inverse=True);s.v=v;s.f=w.ravel()[d["I"]];s.uv=d["U"][d["I"]]
        g=(s.f[:,0]!=s.f[:,1])&(s.f[:,1]!=s.f[:,2])&(s.f[:,0]!=s.f[:,2]);s.f=s.f[g];s.uv=s.uv[g]
        E=np.concatenate([s.f[:,[0,1]],s.f[:,[1,2]],s.f[:,[2,0]]]);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(v),)*2).tocsr();A.data[:]=1;s.A=diags(1/np.maximum(1,np.asarray(A.sum(1))[:,0]))@A
        s.n=s.normals(s.v);s.col=s.T[np.clip((s.uv.mean(1)[:,1]*2048).astype(int),0,2047),np.clip((s.uv.mean(1)[:,0]*2048).astype(int),0,2047)].astype(float)
        s.joints();s.weigh()
    def normals(s,v,f=None):
        f=s.f if f is None else f;c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v)
        for i in range(3):np.add.at(N,f[:,i],c)
        return unit(N)
    def soft(s,x,n):
        for _ in range(n):x=s.A@x
        return x
    def mid(s,g):q=s.v[g];return (q.min(0)+q.max(0))/2
    def joints(s):
        v,H=s.v,s.H;X=abs(v[:,1]);J={}
        for sd in(1,-1):
            o=v[:,1]*sd>0;at=lambda y:s.mid(o&(abs(X-y*H)<.012)&(v[:,2]>.6*H))
            e=at(.245);w=at(.383);a=at(.205);a=V(a[0],sd*.108*H,a[2]+.006*H);leg=lambda z:s.mid(o&(abs(v[:,2]-z*H)<.012)&(X<.25*H))
            kn=leg(.285);an=leg(.075 if s.k!="w" else .10);an[0]=leg(.11)[0];an[2]=.05*H;th=leg(.45);J[sd]=dict(sh=a,el=e,wr=w,hip=V(th[0],sd*.052*H,.520*H),kn=kn,an=an)
        nk=v[(X<.03)&(v[:,2]>.5*H)];s.J=J;s.zn=dict(m=.845,h=.845,w=.845,k=.80)[s.k]*H;s.nk=V(np.median(v[(abs(v[:,2]-s.zn)<.01)&(X<.07),0]),0,s.zn);s.pel=V((J[1]["hip"][0]+J[-1]["hip"][0])/2,0,.520*H)
        print(s.k,"joints",{a:np.round(b,3).tolist() for a,b in J[1].items()},"neck",np.round(s.nk,3))
    def weigh(s):
        v,H,q=s.v,s.H,s.q;X=abs(v[:,1]);z=v[:,2];s.sd=np.where(v[:,1]>=0,1,-1);zs=s.J[1]["sh"][2];big=s.k=="h"
        u=(X-.108*H)*.80+np.minimum(z-zs,.05*q)*.60;s.a=step(-.055*q,.085*q,u)*(z>.55*H);s.a=s.soft(s.a,25);s.lift=s.soft(step(-.14*q,.05*q,u)*(z>.6*H),25)*step(.075*q,.14*q,X)
        s.e=step(.245*H-.060*q,.245*H+.060*q,X)*(z>.6*H);s.w=step(.383*H-.030*q,.383*H+.024*q,X)*(z>.6*H);s.tw=step(.27*H,.383*H,X)*(z>.6*H)
        hz=.520*H;s.h=step(hz+.085*q,hz-.095*q,z)*(1-s.a);kz=s.J[1]["kn"][2];s.kn=step(kz+.080*q,kz-.080*q,z);s.an=step(.105*q,.045*q,z) if s.k!="w" else step(.15,.08,z)
        s.side=step(-.022,.022,v[:,1]);s.side=np.where(z<.44*H,(v[:,1]>0)*1.,s.side)
        s.sp=step(hz-.02,hz+.34*q,z)
        # what belongs to the head turns with it: skin, hair, hat
        C=s.col;r,g,b=C.T;c=v[s.f].mean(1);blue=(b>r+28)&(b>g+12);white=(C.min(1)>150);hd=(c[:,2]>s.zn-.10*q)&(abs(c[:,1])<.13*q)&~blue&~white
        if s.k=="h":hd|=(c[:,2]>s.zn+.045)&(abs(c[:,1])<.12)&(c[:,2]>1.50)
        if s.k=="k":hd|=(c[:,2]>s.zn+.075)
        t=np.zeros(len(v));t[s.f[hd]]=1
        s.hd=s.soft(t,3)*step(s.zn-.035*q,s.zn+.045*q,z) if s.k!="w" else s.soft(t,3)*np.maximum(step(s.zn-.035,s.zn+.045,z),step(.060,.075,np.hypot(X,np.maximum(0,v[:,0]-s.nk[0]))))
        s.hd=np.maximum(s.hd,step(s.zn+.03*q,s.zn+.09*q,z)*(t>.5));s.hd=s.soft(s.hd,4);s.a*=1-s.hd;s.lift*=1-s.hd
    def pose(s,c,p=None,i=None):
        "all corners (or the corners p with the weights of the corners i) in one pose"
        p=s.v if p is None else p;g=slice(None) if i is None else i;W=lambda a:a[g];H,q=s.H,s.q;k=s.k;S=q if k!="k" else .80;cz=lambda z:z*(s.H/1.8);sit=c["spread"]>0 and c["hip"][1]<.7
        hipz=c["hip"][1] if sit else c["hip"][1]*q;out=[];pel=V(c["hip"][0],0,hipz);move=pel-s.pel;le=-np.radians(c["lean"]);SP=V(0,1,0)*le;SP0=SP*(.25 if sit else .15)
        up=lambda z:z*q if not sit else hipz+(z-c["hip"][1])*q
        for sd in(1,-1):
            J=s.J[sd];m=V(1,sd,1);x=p.copy()
            # the arm, from the hand upwards
            sh,el,wr=J["sh"],J["el"],J["wr"];l1,l2=np.linalg.norm(el-sh),np.linalg.norm(wr-el)
            high=c["wr"][2]>1.6;lift=V(0,0,.045*q) if high else V(0,-.016*sd,-.010)*q;body=lambda o:turn(turn(o[None],s.pel,SP0,np.ones(1)),s.pel,SP-SP0,np.array([step(s.pel[2]-.02,s.pel[2]+.34*q,o[2])]))[0]+move
            shw=body(sh)+lift;goal=V(c["wr"][0]*(q if k!="k" else .86),c["wr"][1]*q,up(c["wr"][2]))*m;elw,wrw=reach(shw,goal,l1,l2,V(*c["hint"])*m)
            Rb=R_(SP);a1=lead(el-sh,Rb.T@(elw-shw));A1=R_(a1);a2=lead(wr-el,(Rb@A1).T@(wrw-elw));A2=R_(a2)
            want=frame(V(*c["hand"])*m,V(*c["palm"])*m)@frame(V(0,sd,-.03),V(0,0,-1)).T;loc=(Rb@A1@A2).T@want;ax=unit(wr-el);d2=loc@ax;sw=lead(ax,d2);tw=rotvec(R_(sw).T@loc);a=np.arctan2(0,1);ang=tw@ax
            x=turn(x,wr,ax*ang,W(s.tw));x=turn(x,wr,sw,W(s.w));x=turn(x,el,a2,W(s.e));x=turn(x,sh,a1,W(s.a))
            if not high:b_=W(s.a);b_=4*b_*(1-b_)*step(-.02*q,.05*q,x[:,2]-(sh[2]-.02));x=x-V(0,sd,.35)*(.026*q*b_)[:,None]                      # the cap of the shoulder lies closer when the arm hangs
            x=x+lift*W(s.lift)[:,None]
            # the leg
            hp,kn,an=J["hip"],J["kn"],J["an"];hw=V(pel[0],hp[1],pel[2]);ank=V(c["ank"][0]*(1 if k!="k" else .84),c["ank"][1]*q*sd,an[2])
            l1,l2=np.linalg.norm(kn-hp),np.linalg.norm(an-kn)
            if sit:
                r=np.radians(c["spread"]);kw=hw+l1*unit(V(-np.cos(r),np.sin(r)*sd,{"m":-.04,"h":-.03,"w":-.03,"k":.0}[k]));d=ank-kw;hor=np.linalg.norm(d[:2]);dz=-np.sqrt(max(l2*l2-min(hor,l2*.5)**2,0));d=V(*(d[:2]*min(1,l2*.5/max(hor,1e-6))),dz);aw=kw+d
            else:kw,aw=reach(hw,V(ank[0],ank[1],an[2]),l1,l2,V(-1,.15*sd,0))
            b1=lead(kn-hp,kw-hw);B1=R_(b1);b2=lead(an-kn,B1.T@(aw-kw));B2=R_(b2);toe=V(-1,.16*sd,0) if k!="k" or not sit else V(-1,.1*sd,-.25);b3=rotvec((B1@B2).T@frame(toe,V(0,0,1))@frame(V(-1,(.34 if k!="h" else .3)*sd,0),V(0,0,1)).T)
            y=x;y=turn(y,an,b3,W(s.an));y=turn(y,kn,b2,W(s.kn));y=turn(y,hp,b1,W(s.h))
            out.append(np.where((W(s.sd)==sd)[:,None]|True,y,x))
        t=W(s.side)[:,None];arm=W(s.a)>.001;x=out[0]*t+out[1]*(1-t)
        hh=W(s.hd);x=turn(x,s.nk,V(0,1,0)*-np.radians(c["bow"]),hh)
        bend=1-W(s.h);x=turn(x,s.pel,SP0,bend);x=turn(x,s.pel,SP-SP0,W(s.sp)*bend)+move
        if sit:                                                                                       # the cloth lies on the seat and against its back
            lo=.447+.012*np.tanh(np.maximum(0,.447-x[:,2])/.03)*-1+.012;on=step(-.27,-.21,x[:,0]);x[:,2]=np.where(x[:,2]<lo,x[:,2]+(np.maximum(lo,x[:,2])-x[:,2])*on,x[:,2]);bk=.108+.04*np.clip((x[:,2]-.44)/.42,0,1.2);x[:,0]=np.where(x[:,2]<.90,np.minimum(x[:,0],bk),x[:,0])
        return x
def see(ms):
    from look import look,sheet
    ims=[]
    for k in ms:
        m=Man(k);C=(m.T,m.uv)
        for i,c in enumerate(POSE[k]):
            w=m.pose(c);b=lambda az:look(w[m.f]@np.array([[0,-1,0],[1,0,0],[0,0,1.]]).T,C,az,4,(0,.15,.85 if i<2 else 1.05),1.5 if i<2 else 2.1,(700,700),back=True)
            ims+=[b(25),b(90)] if i!=0 else [b(0),b(40),b(90)]
    sheet(ims,9,"v/tripo/fans/pose.png")
# ---- light versions
def light(m):
    "fewer triangles: head, hands and the rest each with a share of their own, the seams between them stay"
    LOD="/dev/shm/lod_fans_"+m.k;os.makedirs(LOD,exist_ok=True);v,f=m.v,m.f;c=v[f].mean(1);X=abs(c[:,1]);H=m.H
    hd=m.hd[f].mean(1)>.5;ha=(X>.383*H-.004)&(c[:,2]>.5*H);ft=c[:,2]<.09*H;L=np.where(hd,1,np.where(ha,2,np.where(ft,3,0)))
    from collections import Counter
    for _ in range(3):                                                                               # calm the borders
        E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);k=np.sort(E,1);k=k[:,0]*len(v)+k[:,1];o=np.argsort(k);t=np.tile(np.arange(len(f)),3)[o];k=k[o];e=np.flatnonzero(k[1:]==k[:-1]);A,B=t[e],t[e+1];vt=np.zeros((len(f),4));vt[np.arange(len(f)),L]=1.1;np.add.at(vt,(A,L[B]),1);np.add.at(vt,(B,L[A]),1);L=vt.argmax(1)
    SHARE=[(.48,.28,.14,.10),(.58,.24,.12,.06),(.70,.22,.05,.03)];out=[];F=f;Lb=L
    sm=m.soft(m.v,6);ns=m.normals(sm)
    for q in range(3):
        jobs=[];W=WANT[m.k][q]
        for r in range(4):
            g=F[Lb==r];u,i=np.unique(g,return_inverse=True);i=i.reshape(-1,3);nm=f"{m.k}{q}{r}";v[u].astype("f4").tofile(f"{LOD}/{nm}.pos");np.c_[ns[u]*1.,np.zeros((len(u),2))].astype("f4").tofile(f"{LOD}/{nm}.att")
            other=np.zeros(len(v),bool);other[F[Lb!=r]]=1;lock=other[u]&(q<1);lock.astype("u1").tofile(f"{LOD}/{nm}.lock");i.astype("u4").tofile(f"{LOD}/{nm}.idx");jobs.append(dict(name=nm,want=[int(W*SHARE[q][r])],wn=[.014,.03,.05][q] if r!=1 else .03,wu=0.,u=u))
        if q<1:
            json.dump([{a:b for a,b in j.items() if a!="u"} for j in jobs],open(LOD+"/jobs.json","w"));print("  ",subprocess.run(["node","tripo/lod.mjs",LOD],capture_output=True,text=True).stdout.replace("\n"," | "));R=[j["u"][np.fromfile(f"{LOD}/{j['name']}.0","u4").astype(int).reshape(-1,3)] for j in jobs];F=np.concatenate(R);Lb=np.concatenate([np.full(len(r),i) for i,r in enumerate(R)]);out.append(F)
        else:                                                                                        # further off all in one, the head counts more by being blown up
            s_=np.ones(len(v));u,i=np.unique(F,return_inverse=True);i=i.reshape(-1,3);p=v[u].copy();h=m.hd[u][:,None];p=p+(p-m.nk)*h*(.9 if q==1 else .5);nm=f"{m.k}{q}";p.astype("f4").tofile(f"{LOD}/{nm}.pos");np.c_[ns[u],np.zeros((len(u),2))].astype("f4").tofile(f"{LOD}/{nm}.att");np.zeros(len(u),"u1").tofile(f"{LOD}/{nm}.lock");i.astype("u4").tofile(f"{LOD}/{nm}.idx")
            json.dump([dict(name=nm,want=[W],wn=.02,wu=0.)],open(LOD+"/jobs.json","w"));print("  ",subprocess.run(["node","tripo/lod.mjs",LOD],capture_output=True,text=True).stdout.strip());out.append(u[np.fromfile(f"{LOD}/{nm}.0","u4").astype(int).reshape(-1,3)])
    return out
# ---- pictures
SIZE=(1024,512,256)
def unfold(m,F,size):
    import xatlas
    u,i=np.unique(F,return_inverse=True);i=i.reshape(-1,3);p=m.v[u].copy();h=m.hd[u][:,None];p=p+(p-m.nk)*h*.45                # the face gets more of the picture
    a=xatlas.Atlas();a.add_mesh(p.astype("f4"),i.astype("u4"),m.ns[u].astype("f4"));c=xatlas.ChartOptions();c.max_cost=8. if size>300 else 16.;c.normal_deviation_weight=1.;c.max_iterations=4;k=xatlas.PackOptions();k.resolution=size;k.padding=3 if size>300 else 2;k.bilinear=True;k.rotate_charts=True
    a.generate(c,k);mp,j,uv=a[0];print("   ",len(F),"faces",len(u),"->",len(mp),"corners",a.chart_count,"charts, full",round(a.utilization,2),a.width,a.height);return u[mp],j.astype(int),uv*V(a.width,a.height)/max(a.width,a.height,1)
def raster(uv,f,N):
    import ctypes
    UV=uv[f].astype("f4");i=np.zeros(N*N,"i4");b=np.zeros((N*N,2),"f4");ctypes.CDLL("tripo/ras.so").ras(UV.ravel().ctypes.data_as(ctypes.c_void_p),len(UV),N,i.ctypes.data_as(ctypes.c_void_p),b.ctypes.data_as(ctypes.c_void_p));return i,b
def cloud(m):
    "close points on the fine man with colour and way out"
    rng=np.random.default_rng(1);T=m.v[m.f];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)*(1+2*m.hd[m.f].mean(1));t=rng.choice(len(T),1500000,p=ar/ar.sum());r=rng.random((len(t),2));r=np.where(r.sum(1)[:,None]>1,1-r,r);b=np.c_[1-r.sum(1),r];p=np.einsum("ni,nij->nj",b,T[t]);uv=np.einsum("ni,nij->nj",b,m.uv[t]);n=unit(np.einsum("ni,nij->nj",b,m.n[m.f[t]]))
    return p,n,m.T[np.clip((uv[:,1]*2048).astype(int),0,2047),np.clip((uv[:,0]*2048).astype(int),0,2047)].astype("f4"),unit(np.einsum("ni,nij->nj",b,m.ns[m.f[t]])),m.hd[m.f[t]].mean(1)
def sort_(m,p,C,hd):
    "shirt, trim, trousers, hair, skin: how much each, and light and dark against its usual colour"
    r,g,b=C.T;mn,mx=C.min(1),C.max(1);z=p[:,2];q=m.q;k=m.k;sat=(mx-mn)/np.maximum(mx,1)
    head=hd>.5;blue=step(14,34,b-r)*step(4,16,b-g);skin=step(8,26,r-b)*step(3,14,r-g)*step(60,92,r);M=np.zeros((len(p),5))
    low=z<dict(m=.915,h=.965,w=.84,k=.69)[k]
    if k=="h":low=(z<1.0)&((b<98)&(mn<100))
    shoe=z<SHOE[k];leg=low&(blue*(b>100)<.5)&~shoe&(mn<(140 if k!="h" else 120))&(abs(p[:,1])<.30*m.H);arm=abs(p[:,1])>.36*m.H
    M[:,2]=leg;rest=~leg&~shoe;M[:,0]=rest*blue;M[:,4]=rest*(1-blue)*skin*(head|arm)
    white=step(118,160,mn)*step(.32,.16,sat)
    if k=="h":white=np.where(z>m.zn-.13,step(190,214,mn)*step(.16,.08,sat),white)*~head
    if k in "mw":white=white*(z<m.zn+.055*q)
    if k=="k":white=white*((z<m.zn+.03)|(z>m.zn+.085))
    M[:,1]=rest*(1-blue)*(1-M[:,4])*white;M[:,3]=rest*head*(1-blue)*(1-M[:,4])*(1-M[:,1])
    if k=="h":g_=head&rest&(blue<.5)&(z<m.zn+.13)&(sat<.34);M[g_,3]=step(.36,.22,sat[g_]);M[g_,4]=1-M[g_,3]
    if k=='h':g_=rest&~head&(blue<.3)&(M[:,1]<.5)&(z>m.zn-.13)&(p[:,0]<m.nk[0]-.02)&(abs(p[:,1])<.09)&(mn>70);M[g_]=(0,0,0,1,0)
    return np.clip(M,0,1)
def bake(m,cl,u,f,uv,N,sitao):
    i,b=raster(uv,f,N);at=np.flatnonzero(i>=0);t=i[at];w=np.c_[1-b[at].sum(1),b[at]];mix=lambda a:np.einsum("ni,nij->nj",w,a[u[f[t]]]) if a.ndim==2 else (w*a[u[f[t]]]).sum(1);P=mix(m.v);n=unit(mix(m.ns));p,pn,C,ps,hd=cl
    if not hasattr(m,"tree"):m.tree=cKDTree(p)
    K=16 if N>=512 else 40;d,j=m.tree.query(P,K,workers=4);ok=np.einsum("nki,ni->nk",pn[j],n)>.25;ok[:,0]|=~ok.any(1);px=np.median(np.linalg.norm(m.v[u[f[:,0]]]-m.v[u[f[:,1]]],axis=1))/np.median(np.linalg.norm(uv[f[:,0]]-uv[f[:,1]],axis=1))/N
    g=np.exp(-(np.maximum(d-d[:,:1],0)/(px*.7))**2)*ok+1e-9;g/=g.sum(1)[:,None];col=np.einsum("nk,nki->ni",g,C[j]);h=(g*hd[j]).sum(1);M=np.einsum("nk,nki->ni",g,m.M[j]);fold=np.einsum("nk,nki->ni",g,pn[j]-ps[j])
    look=np.einsum("nk,nki->ni",g,m.look[j])
    # the finer folds: what turns up is lighter, what turns down darker; and what lies close together lets in less light
    up=mix(m.up);f_=1+np.clip(1.15*(fold*up).sum(1)+.35*(fold@V(-.5,-.3,.5)),-.38,.38)*(1-.6*h);ao=mix(sitao);look=look*(f_*(.45+.55*ao))[:,None]
    assert np.isfinite(look).all() and np.isfinite(M).all();im=np.zeros((N*N,9));im[at]=np.c_[look,M,h];im=im.reshape(N,N,9);near=distance_transform_edt(i.reshape(N,N)<0,return_distances=False,return_indices=True);im=im[near[0],near[1]];return im,len(at)/N/N
def usual(m):
    "every colour against the usual one of its kind"
    p,pn,C,ps,hd=m.cl;M=m.M=sort_(m,p,C,hd);S=C.astype(float);look=np.zeros_like(S);own=np.clip(1-M.sum(1),0,1);med=[]
    for k in range(5):
        g=M[:,k]>.9
        if g.sum()<200:med.append(None);continue
        ref=np.median(S[g],0);med.append(ref.round())
        if k==4:face=g&(hd>.5);ref=np.median(S[face],0);x=np.clip(S/ref,.0,1.6)
        elif k==3:
            x=np.repeat((S.mean(1)/np.quantile(S[g].mean(1),.62))[:,None],3,1)
            if m.k=="k":x=np.where((S.mean(1)>95)[:,None],x/np.median(x[g&(S.mean(1)>95)]),x/np.median(x[g&(S.mean(1)<=95)]))
            x=np.clip(x,.25,1.6)
        else:x=np.repeat(np.clip(S.mean(1)/ref.mean(),.45,1.45)[:,None]**(.8 if k!=2 else .9),3,1)
        look+=x*.5*M[:,k:k+1]
    m.look=look+own[:,None]*S/255.;print("   usual colours",med)
def closed(m,F,x):
    "how open every corner lies, sitting on the seat"
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    u,i=np.unique(F,return_inverse=True);i=i.reshape(-1,3);S=np.array([[-.24,-.22,.42],[.13,-.22,.42],[.13,.22,.42],[-.24,.22,.42],[.16,-.235,.90],[.16,.235,.90]]);q=np.concatenate([x[u],S]);e=len(u);T=i.tolist()+[[e,e+1,e+2],[e,e+2,e+3],[e+1,e+4,e+5],[e+1,e+5,e+2]];B=BVHTree.FromPolygons(q.tolist(),T);n=np.zeros((len(u),3));c=np.cross(x[u][i[:,1]]-x[u][i[:,0]],x[u][i[:,2]]-x[u][i[:,0]])
    for a in range(3):np.add.at(n,i[:,a],c)
    n=unit(n);rng=np.random.default_rng(3);D=unit(rng.normal(size=(48,3)));D=D[D[:,2]>-.45];o=np.zeros(len(u))
    for a in range(len(u)):
        d=D[(D@n[a])>.08];w=(d@n[a])*(.45+.55*np.maximum(0,d[:,2]));hit=np.array([B.ray_cast(Vector(x[u][a]+n[a]*.006+e_*.004),Vector(e_),.55)[0] is not None for e_ in d]);o[a]=1-(w*hit).sum()/w.sum() if len(w) else .6
    r=np.zeros(len(m.v));r[u]=o;r=np.clip(r,0,1);return r,u
G=lambda P:np.stack([P[:,0],P[:,2],-P[:,1]],1)
def octa(n):
    "a way out in one number"
    n=np.where(np.abs(n).sum(1)[:,None]<.1,V(0,1,0),n);n=n/np.abs(n).sum(1)[:,None];x,y=n[:,0],n[:,2];low=n[:,1]<0;sx,sy=np.where(x>=0,1,-1),np.where(y>=0,1,-1);x,y=np.where(low,(1-abs(y))*sx,x),np.where(low,(1-abs(x))*sy,y);q=lambda a:np.round(np.clip(a*.5+.5,0,1)*255);return q(x)*256+q(y)
def seat(q):
    def box(x0,x1,y,z0,z1,lean=0.):
        c=np.array([(x+l,s*y,z) for z,l in((z0,0.),(z1,lean)) for x,s in((x0,-1),(x1,-1),(x1,1),(x0,1))]);F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)];p,n,f=[],[],[]
        for a in F:
            k=len(p);t=c[list(a)];nn=unit(np.cross(t[1]-t[0],t[2]-t[0]));p+=list(t);n+=[nn]*4;f+=[(k,k+1,k+2),(k,k+2,k+3)]
        return np.array(p),np.array(n),np.array(f),np.clip(.45+.45*(np.array(p)[:,2]-z0)/(z1-z0),0,1)
    b=[box(.115,.15,.235,.44,.86,.04)]+([box(-.24,.12,.22,.40,.44)] if q<2 else []);o=0;P,N,F,A=[],[],[],[]
    for p,n,f,a in b:P.append(p);N.append(n);F.append(f+o);A.append(a);o+=len(p)
    return np.concatenate(P),np.concatenate(N),np.concatenate(F),np.concatenate(A)
def write(men):
    "four men by three finenesses: place, way out, picture place, (part, arm), three further poses with the way out of each, the crest's place"
    out=[struct.pack("<I",12)]
    for m in men:
        for q in range(3):
            u,f,uv=m.low[q];x=[p[u] for p in m.x];fn=m.fq[q];N=[m.normals(p,fn)[u] for p in m.x];i=m.no%2,m.no//2;t=(uv+V(*i))*.5;n=len(u);part=np.where(m.hd[u]>.55,1.,0.);cz=dict(m=.735,w=.725,k=.715,h=.7)[m.k]*m.H;s=.105*m.q*2;cr=np.c_[-m.v[u][:,1]/s+.5,.5-(m.v[u][:,2]-cz)/s];front=np.where(m.hd[u]>.02,m.hd[u],-np.clip(.3-m.ns[u][:,0]*.7,.001,1))
            sp,sn,sf,sa=seat(q);k=len(sp);Z=np.zeros((k,3));cat=lambda a,b:np.concatenate([a,b]);wave=m.a[u]*(.35+.65*step(.13*m.H,.5*m.H,abs(m.v[u][:,1])))*np.sign(m.v[u][:,1])
            if m.k=="h":cr[:]=9.
            A=[G(cat(x[0],sp)),G(cat(N[0],sn)),cat(t,np.zeros((k,2))),np.c_[np.r_[part,np.full(k,2.)],np.r_[wave,sa]]];C=[np.c_[G(cat(x[j]-x[0],Z)),octa(G(cat(N[j],sn)))] for j in(1,2,3)];D=np.c_[cat(cr,np.full((k,2),9.)),np.r_[front,np.zeros(k)],np.full(n+k,m.pose(POSE[m.k][0],m.nk[None],np.array([cKDTree(m.v).query(m.nk)[1]]))[0,0])];I=np.concatenate([f,sf+n])[:,::-1]
            out.append(struct.pack("<II",n+k,I.size)+b"".join(np.ascontiguousarray(a.astype("<f4")).tobytes() for a in A+C+[D])+np.ascontiguousarray(I.astype("<i4")).tobytes());print("   ",m.k,q,n+k,"corners",len(I),"triangles")
    open("app/crowd4.bin","wb").write(b"".join(out))
def build(k):
    t0=time.time();m=Man(k);m.no="mhwk".index(k);m.ns=m.normals(m.soft(m.v,10));m.x=[m.pose(c) for c in POSE[k]];m.fq=light(m);m.cl=cloud(m);usual(m)
    e=.01;m.up=np.zeros_like(m.v)                                                                    # which way of the T points up when he sits
    for a in range(3):d=np.zeros(3);d[a]=1;m.up[:,a]=((m.pose(POSE[k][0],m.v+d*e,np.arange(len(m.v)))-m.pose(POSE[k][0],m.v-d*e,np.arange(len(m.v))))/(2*e))[:,2]
    m.up=unit(m.up);ao,u0=closed(m,m.fq[0],m.x[0]);tr=cKDTree(m.v[u0]);_,j=tr.query(m.v,1);ao=m.soft(ao[u0][j],3);m.low=[];m.pic=[]
    for q in range(3):
        u,f,uv=unfold(m,m.fq[q],SIZE[q]);im,full=bake(m,m.cl,u,f,uv,SIZE[q],ao);m.low.append((u,f,uv));m.pic.append(im);print("    picture",q,"covered",round(full,2),round(time.time()-t0,1),"s",flush=True)
    del m.cl,m.tree,m.M,m.look,m.A;return m
def show(men):
    "as the game would: dyed, in the seat and up"
    from look import look,sheet
    dye=[V(.11,.31,.72),V(.95,.96,.98),V(.16,.18,.24),V(.29,.18,.11),V(.85,.65,.52)];ims=[]
    for m in men:
        for q in range(3):
            u,f,uv=m.low[q];im=m.pic[q];M=im[...,3:8];c=im[...,:3]*(1-M.sum(-1,keepdims=True)).clip(0,1)+sum(M[...,i:i+1]*dye[i]*im[...,:3]*2 for i in range(5));T=(np.clip(c,0,1)*255).astype("u1")
            for a,(j,az) in enumerate(((0,25),(0,-60),(2,10)) if q==0 else ((0,25),)):
                x=m.x[j][u]@np.array([[0,-1,0],[1,0,0],[0,0,1.]]).T;n=m.normals(m.x[j],m.fq[q])[u]@np.array([[0,-1,0],[1,0,0],[0,0,1.]]).T;ims.append(look(x[f],(T,uv[f]),az,6,(0,.15,.78 if j==0 else 1.1),1.45 if j==0 else 2.3,(560,560),nrm=n[f],back=False))
    sheet(ims,5,"v/tripo/fans/low.png")
if __name__=="__main__":
    w=sys.argv[1:]
    if w and w[0]=="see":see(w[1] if len(w)>1 else "mhwk")
    else:
        from multiprocessing import get_context
        import bpy,mathutils
        with get_context("fork").Pool(4) as p:men=p.map(build,"mhwk")
        for q in range(3):
            N=SIZE[q];A=np.zeros((N*2,N*2,9))
            for m in men:y,x=m.no//2,m.no%2;A[y*N:(y+1)*N,x*N:(x+1)*N]=m.pic[q]
            A=np.clip(A,0,1);Image.fromarray((np.dstack([A[...,:3],A[...,7]])*255+.5).astype("u1"),"RGBA").save(f"app/fans{q}_look.png");K=A[...,3:7];K=K.reshape(N,2,N,2,4).mean((1,3)) if q<2 else K;Image.fromarray((K*255+.5).astype("u1"),"RGBA").save(f"app/fans{q}_kit.png")
        write(men);show(men)
