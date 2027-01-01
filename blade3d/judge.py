"""python judge.py   -> app/player_r.bin and its three pictures   The referee Tripo made, put right and made fit for the game, at three finenesses."""
import copy,judgecut,trip,dress
from dress import *
from judgecut import cut,JN
from keep import blur,line,row,lin
K_="r";ARM[K_],WR[K_],KN[K_],AN[K_]=1.458,1.452,.167,.236
WJ=dict(shirt=14000,pants=9500,boot=4200,hand=5200,head=12500);CJ=dict(shirt="jersey",pants="pants",boot="boot",hand="skin",head="helmet");HEMR=1.015;CUF=.722
def joints_r(k):
    T=trip.joints0(k);S=lambda *a:np.array(a,float)
    for b,p in dict(arm=S(.190,.028,1.462),fore=S(.455,.040,1.455),hand=S(.745,.030,1.455)).items():T[b+".L"]=p;T[b+".R"]=p*MIR
    return T
trip.joints0=trip.joints;trip.joints=joints_r
def curl(v):
    "the flat hand eased: the fingers bent a little at the knuckles and again further on, each a little more than the one before"
    s=np.sign(v[:,0]);x=abs(v[:,0]);y=v[:,1];z=v[:,2].copy();x=x.copy();thumb=(y<-.030-.0*(x))&(x<.868)&(y<np.interp(x,[.76,.80,.87],[-.02,-.035,-.052]))
    lean=np.interp(y,[-.05,.07],[.75,1.25])
    for xk,a in((.836,15),(.872,20),(.897,12)):
        # a joint at xk: everything further out turns down about it, softly
        a=radians(a)*lean;zc=1.452;w=step(xk-.012,xk+.012,x);w=np.where(thumb,0,w);t=a*w;dx=x-xk;dz=z-zc;x=np.where(w>0,xk+dx*np.cos(t)+dz*np.sin(t),x);z=np.where(w>0,zc-dx*np.sin(t)+dz*np.cos(t),z)
    return np.c_[x*s,y,z]
TAG={}
WIRE=np.array([(.0752,1.738),(.0752,1.705),(.0735,1.692),(.068,1.6835),(.053,1.678),(.040,1.678),(.031,1.681),(.0217,1.6886),(.0180,1.6925)])
def wire(t):
    "how far from the wire that ran round his eyes, in the front view"
    p=np.c_[abs(t[:,0]),t[:,2]];d=np.full(len(t),9.)
    for a,b in zip(WIRE[:-1],WIRE[1:]):u=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1);d=np.minimum(d,np.linalg.norm(p-a-u[:,None]*(b-a),axis=1))
    return np.where(t[:,1]<-.05,d,9.)
def unwire(v,f):
    "the bridge over his cheeks is cut out and the skin closed beneath it, bent on smoothly from what lies round it: corners, faces, which faces stay"
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector as V2
    from scipy.sparse.linalg import spsolve
    from scipy.sparse import diags,identity
    c=v[f].mean(1);cut_=(wire(c)<.0112)&(c[:,2]<1.7375);stay=~cut_;A,B=nextto(f,len(v));g=stay[A]&stay[B];lab=connected_components(coo_matrix((np.ones(g.sum()),(A[g],B[g])),(len(f),)*2))[1];lab[~stay]=-1;big=np.bincount(lab[stay]).argmax();stay=lab==big;f0=f[stay];v=v.copy();new=[];U=lambda q:np.c_[q[:,0]+np.sign(q[:,0])*np.maximum(0,abs(q[:,0])-.066)*.9,q[:,2]]
    for r in rims(f0):
        m=v[r].mean(0)
        if m[2]<1.64 or m[1]>-.03:continue
        q=v[r]
        for _ in range(8):q=q*.4+(np.roll(q,1,0)+np.roll(q,-1,0))*.3
        v[r]=q;p=U(q);k=len(r);gx,gy=np.meshgrid(np.arange(p[:,0].min(),p[:,0].max(),.0021),np.arange(p[:,1].min(),p[:,1].max(),.0021));G=np.c_[gx.ravel()+.00105*(np.arange(gy.size)//gx.shape[1]%2),gy.ravel()];d=cKDTree(p).query(G)[0];G=G[d>.0015]
        o,e,t,ov,_,_=delaunay_2d_cdt([V2(x) for x in np.r_[p,G]],[(i,(i+1)%k) for i in range(k)],[],1,1e-7);t=np.array(t);back=[a[0] if a else -1 for a in ov];o=np.array([tuple(x) for x in o]);ids=np.full(len(o),-1);used=np.unique(t)
        for i in used:
            if back[i]>=0 and back[i]<k:ids[i]=r[back[i]]
        nw=[i for i in used if ids[i]<0];_,nr=cKDTree(p).query(o[nw]) if nw else(0,[]);ids[nw]=len(v)+np.arange(len(nw));a=abs(o[nw][:,0]);x=np.sign(o[nw][:,0])*np.where(a>.066,.066+(a-.066)/1.9,a);v=np.r_[v,np.c_[x,q[nr][:,1],o[nw][:,1]]];t=ids[t];n_=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        if (n_[:,1]>0).mean()>.5:t=t[:,::-1]
        new.append(t);print("  cheek closed: rim",k,"new corners",len(nw),"faces",len(t))
    f1=np.concatenate([f0]+new);n0=len(f0);A_=ring_of(f1,len(v)).tocsr();fr=np.unique(np.concatenate(new));
    for _ in range(2):fr=np.unique(np.r_[fr,f1[np.isin(f1,fr).any(1)].ravel()])                                # a little of the skin round it goes along
    Lp=(A_-identity(len(v))).tocsr();B2=(Lp.T@Lp).tocsr();rest=np.setdiff1d(np.unique(f1),fr);x=spsolve(B2[fr][:,fr].tocsc(),-(B2[fr][:,rest]@v[rest]));v[fr]=x;return v,f1,stay,len(f1)-n0
def shield(l):
    "a clear half shield of his own, from the helmet to the tip of the nose, as he stands in the T"
    n,m=((26,6),(14,3),(8,1))[l];X_=np.linspace(-1,1,n+1)*.0935;xs=[0,.03,.045,.06,.078,.0935];ys=[-.1625,-.1560,-.1475,-.1365,-.1185,-.0935];from_=np.polynomial.Polynomial.fit(np.r_[-np.array(xs[::-1]),xs],np.r_[ys[::-1],ys],6);v=[];f=[]
    for j in range(m+1):
        for x in X_:b=j/m;k=abs(x)/.0935;z=1.7635-.006*k*k;z+=(1.684+.022*step(.72,1.,k)-z)*b;v.append((x*(1+.02*b),from_(x)-.0015-.0125*b*(1-.75*k*k),z))
    for j in range(m):
        for i in range(n):q=j*(n+1)+i;f+=[(q,q+n+1,q+n+2),(q,q+n+2,q+1)]
    v=np.array(v);f=np.array(f);N=unit3((v-V(0,-.02,1.72))*V(1,.8,.15));M,t=HEADM;return v@M.T+t,f,N@M.T
unit3=lambda v:v/np.linalg.norm(v,axis=1)[:,None]
def under(a,b,by,g):
    "corners g of a brought under the cloth b wherever they come nearer to it than by"
    for _ in range(6):
        Nb=cloth.normals(soften(b.v,b.A(),2),b.f);d,i=cKDTree(b.v).query(a.v[g]);h=((a.v[g]-b.v[i])*Nb[i]).sum(1);p=np.maximum(0,h+by)*(d<.03);a.v[g]-=Nb[i]*p[:,None]
def over(a,b,z):
    "how far a still comes out of b, above z"
    g=a.v[:,2]>z;Nb=cloth.normals(soften(b.v,b.A(),2),b.f);d,i=cKDTree(b.v).query(a.v[g]);return max(0,(((a.v[g]-b.v[i])*Nb[i]).sum(1)*(d<.03)).max(initial=-1))
def stand():
    P,N,U,I,T,V,J,C,L,A_,B_=cut();Q=np.where(L==2,3,np.where(L==5,7,9));M,t=bones(K_,V,J,Q);Wb=BW[np.unique(BF)];Mb=np.einsum("ij,jkl->ikl",Wb,M);tb=Wb@t;BT=np.linalg.solve(Mb,(BV[np.unique(BF)]-tb)[...,None])[...,0];S={};c=V[J].mean(1)
    X_=abs(c[:,0]);rim_=np.zeros(len(J),bool);g=(L[A_]==0)!=(L[B_]==0);rim_[np.r_[A_[g],B_[g]]]=1;rim_&=(L==0)&(c[:,2]>1.47)&(X_<.14);col_=(L==0)&(c[:,2]>1.44)&(X_<.16);near_=cKDTree(c[rim_]).query(c)[0]
    collar=judgecut.part(V,J,A_,B_,col_,rim_|(near_<.012),(near_>.085)|(c[:,2]<1.475)|(X_>.140)|(X_<.016)&(c[:,1]<-.02)&(c[:,2]<1.500))&col_
    skin_=(C[:,0]>C[:,1]*1.18)&(C[:,0]>45);TAG["shirt"]=collar[L==0];TAG["head"]=skin_[L==4]
    for l,nm in enumerate(JN[:5]):
        f=J[L==l];u,i=np.unique(f,return_inverse=True);f=i.reshape(-1,3);v=V[u].copy();A=ring_of(f,len(v));rs=rims(f)
        for r in rs:
            q=v[r]
            for _ in range(10):q=q*.4+(np.roll(q,1,0)+np.roll(q,-1,0))*.3
            v[r]=q
        b=np.zeros(len(v),bool);b[[i for r in rs for i in r]]=1;q=soften(v,A,2 if nm!="head" else 1);v=np.where(b[:,None],v,q);o_=v.copy();ix=BN.index
        if nm=="head":
            global HEADM;e=BN.index("head");HEADM=M[e],t[e];v,f,stay,n_=unwire(v,f);us,i=np.unique(f,return_inverse=True);v=v[us];f=i.reshape(-1,3);A=ring_of(f,len(v));TAG["head"]=np.r_[TAG["head"][stay],np.ones(n_,bool)];TAG["strip"]=np.r_[np.zeros(stay.sum(),bool),np.ones(n_,bool)];uvh=np.r_[U[I][L==l][stay],np.zeros((n_,3,2))];o_=v.copy()
        if nm=="shirt":                                                                                    # a little longer, so that his back stays covered when he bends
            hem=max((r for r in rims(f) if v[r,2].mean()<1.2),key=len);hz=np.median(v[hem,2]);f_=(1.30-HEMR)/(1.30-hz);a=step(.30,.24,abs(v[:,0]))*1.;z=v[:,2];v=v.copy();v[:,2]=np.where(z<1.30,1.30-(1.30-z)*(1+(f_-1)*a),z)
        if nm=="hand":v=curl(v)
        W=near_bones(v,BT,Wb)
        if nm=="hand":
            W[:]=0;a=step(CUF-.005,CUF+.035,abs(v[:,0]))
            for s,g in(("L",v[:,0]>0),("R",v[:,0]<0)):W[g,ix("hand."+s)]=a[g];W[g,ix("fore."+s)]=1-a[g]
        if nm=="shirt":
            for s in "LR":W[:,ix("fore."+s)]+=W[:,ix("hand."+s)];W[:,ix("hand."+s)]=0
        if nm=="pants":
            for s in "LR":g=W[:,ix("foot."+s)]*.55;W[:,ix("shin."+s)]+=g;W[:,ix("foot."+s)]-=g
        if nm=="boot":
            W[:]=0;up=step(.16,.25,v[:,2])*.9
            for s,g in(("L",v[:,0]>0),("R",v[:,0]<0)):W[g,ix("foot."+s)]=1-up[g];W[g,ix("shin."+s)]=up[g]
        if nm=="head":
            h=step(1.575,1.625,v[:,2]+.30*(v[:,1]<-.05)*1.);W[:]=0;W[:,ix("head")]=h;W[:,ix("neck")]=1-h;low=step(1.56,1.50,v[:,2]);W=W*(1-low)[:,None];W[:,ix("chest")]+=low
        W=soften(W,A,10);W/=W.sum(1)[:,None];o=np.einsum("nij,nj->ni",np.einsum("ij,jkl->ikl",W,M),v)+W@t;S[nm]=dict(v=o,f=f,w=W,uv=U[I][L==l] if nm!="head" else uvh,t=o_)
    return S,T
def build():
    raw,T=stand();P={n:Cloth(d) for n,d in raw.items()};j,p,bo,ha,he=(P[n] for n in JN[:5]);fo=lambda w_,s:(lambda w:(lambda q:(q.__setitem__((slice(None),ix(w_+s)),1),q)[1])(np.zeros_like(w)))
    # the shirt bulges over the waistband, everywhere outside the trousers
    hem=max((r for r in j.rims() if j.v[r,2].mean()<1.15),key=len);print("  hem off a clean line",round(j.even(hem,Z,2)*1000,1),"mm");lo=j.v[hem,2].min();zs=np.arange(.90,1.18,.015);body=lambda c:np.flatnonzero((c.v[:,2]>zs[0])&(c.v[:,2]<zs[-1])&(c.w[:,5:11].sum(1)<.5))
    b=body(j);Tp=table(p.v,zs);Tp=np.where(np.isnan(Tp),0,Tp);v=j.v[b];need=look_up(Tp,v,zs)+.010;r=np.hypot(v[:,0],v[:,1]);z=v[:,2];add=np.maximum(0,need-r)*step(1.16,1.08,z);j.v[b,:2]+=v[:,:2]/r[:,None]*add[:,None];A=j.A();q=soften(j.v,A,5);m=np.zeros(len(j.v));m[b]=step(.0,.004,add);m=soften(m,A,8)[:,None];hv=j.v[hem].copy();j.v=j.v*(1-m)+q*m;j.v[hem]=hv
    Tj=table(j.v[body(j)],zs,pick=min);g=~np.isnan(Tj).any(1);Tj=np.where(np.isnan(Tj),9,Tj);b=np.flatnonzero(p.v[:,2]>lo-.02);v=p.v[b];lim=look_up(Tj,v,zs)-.014-.014*step(lo+.005,lo+.04,v[:,2]);r=np.hypot(v[:,0],v[:,1]);c_=np.minimum(r,np.where(v[:,2]>lo+.004,lim,r));p.v[b,:2]=v[:,:2]/r[:,None]*c_[:,None]
    o_=j.w[:,5:11].sum(1)<.3;_,i_=cKDTree(j.v[o_]).query(p.v[b],6);wj=j.w[o_][i_].mean(1);e=step(lo-.005,lo+.045,p.v[b,2])[:,None];p.w[b]=p.w[b]*(1-e)+wj*e
    n=len(TAG["shirt"]);cf=np.flatnonzero(TAG["shirt"]);m_=j.t[j.f[cf]].mean(1);spot=j.uv[cf[np.argmin(np.linalg.norm(m_-V(.07,.06,1.545),axis=1))]].mean(0)
    j0=copy.copy(j);j0.v=j.v.copy();j0.f=j.f.copy()
    hem=max((r for r in j.rims() if j.v[r,2].mean()<1.15),key=len);j.lip(hem,[(lambda q:inward(q,Z,.007)+Z*.001,None),(lambda q:inward(q,Z,.011)+Z*.030,None)])
    for r in j.rims():
        c=j.t[r].mean(0)
        if c[2]>1.45 and abs(c[0])<.1:j.lip(r,[(lambda q:inward(q,Z,.004)-Z*.006,None),(lambda q:inward(q,Z,.003)-Z*.035,None)])
        elif abs(c[0])>.5:m=V(np.sign(c[0]),1,1);j.even(r,fd*m,1);j.lip(r,[(lambda q:narrow(q,fd*m,.93),None),(lambda q:narrow(q,fd*m,.88)-fd*m*.03,None)])
        else:j.fill(r)
    g=(j.s[j.f].max(1)>0)&(j.t[j.f].mean(1)[:,2]>1.44)&(abs(j.t[j.f].mean(1)[:,0])<.12);j.uv[g]=spot
    b=np.flatnonzero((p.v[:,2]>lo-.07)&(p.v[:,2]<lo+.16));by=-.034+.048*step(lo-.05,lo+.004,p.v[b,2]);under(p,j0,by,b);q=soften(p.v,p.A(),6);e=(step(lo-.07,lo-.02,p.v[b,2])*step(lo+.16,lo+.10,p.v[b,2]))[:,None];p.v[b]=p.v[b]*(1-e)+q[b]*e;under(p,j0,by,b);p0=copy.copy(p);p0.v=p.v.copy();p0.f=p.f.copy();under(j,j0,.005,np.flatnonzero((j.s>0)&(j.v[:,2]<1.2)))
    for r in p.rims():
        c=p.v[r].mean(0);m=V(np.sign(c[0]),1,1)
        if c[2]>.9:p.lip(r,[(lambda q:inward(q,Z,.010)+Z*.05,None)])
        elif len(r)>40:p.even(r,ld*m,1);p.lip(r,[(lambda q:inward(q,ld*m,.005),None),(lambda q:inward(q,ld*m,.007)-ld*m*.024,None)])
        else:p.fill(r)
    under(p,p0,.006,np.flatnonzero((p.s>0)&(p.v[:,2]<.4)))
    bo.v[:,2]=np.maximum(bo.v[:,2],.0798)
    z=bo.v[:,2];bo.v[:,2]=np.where(z>.180,.180+(z-.180)*.35,z);under(bo,p0,.010,np.flatnonzero(bo.v[:,2]>bo.v[:,1]*-.30+.125))
    for r in bo.rims():
        c=bo.v[r].mean(0);s="L" if c[0]>0 else "R";m=V(np.sign(c[0]),1,1)
        if c[2]<.13 or len(r)<50:bo.v[r,2]=np.minimum(bo.v[r,2],.0805) if c[2]<.11 else bo.v[r,2];bo.fill(r)
        else:bo.lip(r,[(lambda q:narrow(q,Z,.86)-ld*m*.004,None),(lambda q:narrow(q,Z,.62)-ld*m*.022,fo("shin.",s))])
    for r in ha.rims():
        c=ha.v[r].mean(0);m=V(np.sign(c[0]),1,1);s="L" if c[0]>0 else "R";ha.lip(r,[(lambda q:narrow(q,fd*m,.97)-fd*m*.02,fo("fore.",s)),(lambda q:narrow(q,fd*m,.97)-fd*m*.07,fo("fore.",s))]) if len(r)>25 else ha.fill(r)
    hs=he.uv[np.argmin(np.linalg.norm(he.t[he.f].mean(1)-V(.03,-.05,1.60),axis=1))].mean(0)
    for r in he.rims():he.lip(r,[(lambda q:narrow(q,Z,.97)-Z*.025,fo("chest","")),(lambda q:narrow(q,Z,.95)-Z*.07,fo("chest",""))]) if len(r)>40 else he.fill(r)
    he.uv[(he.s[he.f].max(1)>0)&(he.t[he.f].mean(1)[:,2]<1.66)]=hs;print('  boot out of the trousers',round(over(bo,p0,.20)*1000,1),'mm, trousers out of the shirt',round(over(p,j0,lo+.01)*1000,1),'mm');return P,T

PN=dict(shirt=(.95,22),pants=(.9,16),boot=(.3,6),hand=(.25,5),head=(.2,5))
def sharp(P):
    for n,(k,it) in PN.items():
        c=P[n];A=c.A();s=soften(c.v,A,it);d=c.v-s;Ns_=cloth.normals(soften(c.v,A,3),c.f);d=Ns_*np.clip((d*Ns_).sum(1),-.007,.007)[:,None];free=np.ones(len(c.v))
        for r in c.rims():free[r]=0
        free[c.s>0]=0
        for r in c.hold:free[r]=0
        keep=free.copy();free=soften(free,A,4)**1.5*keep;c.v=c.v+d*(k*free)[:,None];Nr=cloth.normals(c.v,c.f);c.hollow=((soften(c.v,A,9)-c.v)*Nr).sum(1);c.fine=cloth.normals(c.v+(c.v-soften(c.v,A,6))*(.6 if n in("shirt","pants") else .0)*free[:,None],c.f)
        if n in("head","hand"):c.fine=cloth.normals(soften(c.v,A,2),c.f)
        c.n=cloth.normals(soften(c.v,A,4 if n in("shirt","pants") else 3),c.f);bad=np.linalg.norm(c.n,axis=1)<.5;c.n[bad]=Nr[bad]
        if n=="head":g=wire(c.t)<.0150;q=cloth.normals(soften(c.v,A,18),c.f);c.n[g]=q[g];c.fine[g]=q[g];c.hollow[g]=0
ST=8;SL=6;BLK=.42
_a=np.linspace(0,pi,721);_s=np.r_[0,np.cumsum(np.hypot(np.diff(.190*np.sin(_a)),np.diff(.128*np.cos(_a))))];_s/=_s[-1];PER=.0630
def of_(d,q):return q[d["own"]] if len(q)==d["real"].sum() else q[d["real"]][d["own"]]
def patch(P):
    "the strip where the wire was lay in tiny scraps all over the picture: it gets a clean place of its own there"
    from PIL import ImageDraw
    from scipy.ndimage import binary_dilation
    im=Image.new("L",(N_,N_));dr=ImageDraw.Draw(im);c=P["head"];g=np.zeros(len(c.f),bool);g[:len(TAG["strip"])]=TAG["strip"]
    for n,q in P.items():
        for t in (q.uv[~g] if n=="head" else q.uv)*N_:dr.polygon([tuple(x) for x in t],fill=255)
    full=binary_dilation(np.asarray(im)>0,iterations=4);mm=.00105;print("  strip",g.sum(),"triangles",end=" ")
    for s in(1,-1):
        k=g&(c.t[c.f].mean(1)[:,0]*s>0);t=c.t[c.f[k]];X_=abs(t[...,0]);q=np.stack([X_+np.maximum(0,X_-.066)*.9,-t[...,2]],-1)/mm;q-=q.reshape(-1,2).min(0);w,h=(np.ceil(q.reshape(-1,2).max(0)).astype(int)+6);I=np.zeros((N_+1,N_+1),int);I[1:,1:]=full.cumsum(0).cumsum(1);free=I[h:,w:]-I[:-h,w:]-I[h:,:-w]+I[:-h,:-w]==0;y,x=np.argwhere(free)[0];print((w,h),"at",(x,y),"of",free.sum(),end=" ")
        c.uv[k]=(q+V(x+3,y+3))/N_;full[y:y+h,x:x+w]=1
    print();return g
def count(P,t):
    "the stripes, counted: on the body from the middle outwards (front and back alike), on the sleeve round the arm; black where the count is whole"
    from scipy.ndimage import gaussian_filter1d as G1
    x,y,z=t.T;X=abs(x);u=np.interp(np.arctan2(X/.190,-(y-.030)/.128),_a,_s)*ST;u=ST/2-abs(ST/2-u);k=step(1.31,1.46,z);u=u*(1-k)+X/PER*k
    xs=np.linspace(.18,.74,57);c_=P.t;yc=[];zc=[]
    for q in xs:g=(abs(abs(c_[:,0])-q)<.012)&(c_[:,2]>1.33);yc.append((c_[g,1].min()+c_[g,1].max())/2);zc.append((c_[g,2].min()+c_[g,2].max())/2)
    dy=y-np.interp(X,xs,G1(np.array(yc),3));dz=z-np.interp(X,xs,G1(np.array(zc),3));return u*np.sign(x),np.arctan2(dy,dz)/(2*pi)*SL,np.hypot(dy,dz)
def p_shirt(d):
    "red: always black (collar, cuffs, seams); blue: orange; green: where the stripes run, and how much of the sleeve it is lies in the last channel"
    t=d["t"];x,y,z=t.T;X=abs(x);M=np.zeros((len(t),4));H=np.zeros(len(t));sm=.0010;_,ua,rad=count(d["P"],t)
    seam=np.interp(z,[1.28,1.33,1.38,1.565],[.222,.196,.184,.199]);arm=(X>seam)&(z>1.28);o0,o1=.306,.411
    black=step(sm,-sm,abs(X-seam)-.0045)*(z>1.28);orange=step(-sm,sm,X-o0)*step(-sm,sm,o1-X);edge=step(-sm,sm,X-(o0-.007))*step(-sm,sm,(o1+.007)-X);col=step(.44,.52,(d["bw"]*COL[d["P"].f[d["real"]][d["own"]]]).sum(1));cuff=step(-sm,sm,X-.672);hem=step(1.0150,1.0135,z)
    black=np.maximum.reduce([black,edge,col,cuff]);M[:,0]=black*(1-orange);M[:,2]=orange;M[:,1]=1-M[:,0]-orange;M[:,3]=arm;rib=np.sin(ua/SL*2*pi*rad*2*pi/.0052)*cuff;H=.0005*rib;a=1+.12*rib
    for q in(o0,o1):H-=.0012*line(X-q,.0015);a*=1-.25*line(X-q,.0018)
    H-=.0012*line(X-seam,.0013)*(z>1.28);return M,(.5*a*d["cav"])[:,None]*np.ones(3),H
def striped(c,vi,j):
    "the shirt of one fineness, its corners parted where the count starts anew"
    u,ua,_=count(c,c.t[vi]);U=u[j];A_=ua[j];A_=np.where((A_.max(1)-A_.min(1)>SL/2)[:,None]&(A_<0),A_+SL,A_);q=np.c_[j.ravel(),np.round(U.ravel()*2048),np.round(A_.ravel()*2048)].astype(int);n,i=np.unique(q,axis=0,return_inverse=True);return n[:,0],i.ravel().reshape(-1,3),n[:,1:]/2048
def p_pants(d):
    a=blur(np.clip(d["lum"]/np.median(d["lum"]),.4,1.5),d["at"],5.)**.5;M=np.zeros((len(a),4));M[:,0]=1;return M,(.5*a*d["cav"])[:,None]*np.ones(3),np.zeros(len(a))
def p_boot(d):
    w=step(.25,.55,blur(step(.10,.25,d["C"].min(1)),d["at"],.8));lu=blur(d["lum"]*(1-w),d["at"],2.);a=np.clip(lu/np.median(lu),.5,1.8)**.5*(1-w)+np.clip(d["lum"]/.7,.5,1.1)*w;M=np.zeros((len(w),4));M[:,0]=1-w;M[:,1]=w;return M,(.5*a*d["cav"])[:,None]*np.ones(3),np.zeros(len(w))
def skin_of(d,K,S_,ms):
    o=K/ms;o[:,1]=np.minimum(o[:,1],o[:,0]*.99);o[:,2]=np.minimum(o[:,2],o[:,0]*1.03);o=o*S_[:,None]+K/V(.47,.26,.18)*(1-S_)[:,None];M=np.zeros((len(K),4));M[:,3]=S_;return M,np.clip(o,0,2.4)*.2*(1-.5*(1-d["cav"]))[:,None]
def p_hand(d):K=d["C"];ms=np.median(K,0);return *skin_of(d,ms*(.35+.65*K/ms)*(K>0),np.ones(len(K)),ms),np.zeros(len(K))
def p_head(d):
    from PIL import ImageFilter
    t=d["t"];x,y,z=t.T;X=abs(x);C=d["C"];lab=of_(d,TAG["head"]);im=lin(np.asarray(Image.fromarray(TEX).filter(ImageFilter.MedianFilter(5))).reshape(-1,3)[d["at"]]/255.);eye=(abs(X-.033)<.021)&(abs(z-1.712)<.013);K=np.where((im.sum(1)>0)[:,None]&~eye[:,None],im,C)
    r,g,b=K.T;sk=(r>g*1.22)&(r>.045);ms=np.median(K[sk&(z>1.60)],0);S_=step(.25,.75,blur(sk*1.,d["at"],1.2));low=step(1.572,1.560,z);S_=np.maximum(S_,low);K=K*(1-low)[:,None]+ms*.85*low[:,None];g_lo=.06
    # where the wire was: his own skin from beside it
    w=wire(t);g=(w<.0155)&(z<1.745)|of_(d,TAG["strip"]);o=np.flatnonzero((w>.0140)&(w<.027)&(z<1.732)&(S_>.95)&(r>g_lo));_,i=cKDTree(t[o]).query(t[g],40);e=np.maximum(step(.0155,.0128,w[g]),of_(d,TAG["strip"])[g])[:,None];K[g]=K[g]*(1-e)+np.median(K[o[i]],1)*e;S_[g]=np.maximum(S_[g],e[:,0])
    face=(X<.070)&(z<1.737)&(y<-.055)|(z<1.60);front=(X<.074)&(y<-.085);F=np.where(front,step(1.7385,1.7365,z),np.where(face,1.,step(.35,.65,blur(np.where(d["lum"]>.05,sk,0)*1.,d["at"],3.6))));strap=~front&(z<1.70)&(d["lum"]<.05)&(z>1.57);F=np.where(strap,0.,F);F=np.where(of_(d,TAG["strip"]),np.maximum(step(.0825,.0805,X),step(1.704,1.700,z))*step(1.7385,1.7365,z),F)
    M,l=skin_of(d,K,S_,ms);q=~lab_of(d);h=~face|(F<1);ref=np.quantile(d["lum"][q],.5);a=.5*np.clip(blur(d["lum"]*q,d["at"],1.2)/ref,.45,2.6)**.55*d["cav"]
    F=np.where(q,0.,F);l=l*F[:,None]+(a*(1-F))[:,None];M*=F[:,None];M[:,0]=1-F;return M,l,np.zeros(len(t))
def lab_of(d):return of_(d,SKIN)
def collar(P):
    "the collar's edge as one clean line, not along the corners of his triangles"
    global COL
    c=P["shirt"];n=len(TAG["shirt"]);a=np.zeros(len(c.v));b=np.zeros(len(c.v));np.add.at(a,c.f[:n].ravel(),np.repeat(TAG["shirt"]*1.,3));np.add.at(b,c.f[:n].ravel(),1);a=np.where(b>0,a/np.maximum(b,1),1.);COL=soften(a[:,None]*np.ones(3),c.A(),5)[:,0]
def sides(P):
    "which triangles of the head are drawn as skin: where most round them are"
    global SKIN
    c=P["head"];n=(c.s[c.f].max(1)==0).sum();lab=TAG["head"][:n].astype(float);A,B=nextto(c.f[:n],len(c.v))
    for _ in range(8):
        w=lab*1.2;k=np.full(n,1.2);np.add.at(w,A,lab[B]);np.add.at(w,B,lab[A]);np.add.at(k,A,1);np.add.at(k,B,1);lab=(w/k>.5)*1.
    z=c.t[c.f[:n]].mean(1)[:,2];SKIN=(lab>.5)&(z<1.765)|(z<1.60)|(wire(c.t[c.f[:n]].mean(1))<.0100)&(z<1.745)
    for _ in range(3):k=SKIN.copy();np.logical_or.at(k,A,SKIN[B]);np.logical_or.at(k,B,SKIN[A]);SKIN=k
    return SKIN
if __name__=="__main__":
    import struct
    t0=time.time();P,T=build();TEX=T;print("built",round(time.time()-t0,1));sharp(P);sides(P);collar(P);STRIP=patch(P);paint(K_,P,T,list(P),dict(shirt=p_shirt,pants=p_pants,boot=p_boot,hand=p_hand,head=p_head));print("painted",round(time.time()-t0,1),flush=True)
    if "see" in sys.argv:
        from look import *
        g=[np.stack([np.asarray(c.resize((N_,N_),2)) for c in Image.open(f"app/player_r_{n}.png").convert("RGBA").split()],2).astype(float)/255 for n in("look","kit")];kk=g[1];base=V(.09,.095,.11)*kk[...,:1]+V(.95,.96,.98)*kk[...,1:2]+V(.91,.26,.11)*kk[...,2:3]+V(.91,.75,.63)*kk[...,3:];sk_=kk.sum(2,keepdims=True);base=np.where(sk_<.3,1,base);col=np.clip(base*g[0][...,:3]*2*.76,0,1)*255;fl=np.zeros(0)
        W=np.concatenate([c.v[c.f] for c in P.values()]);UV=np.concatenate([c.uv for c in P.values()]);NN=np.concatenate([c.n[c.f] for c in P.values()]);C=(col,UV);x=(900,900);w=lambda az,el,at,s:look(W,C,az,el,at,s,x,NN)
        v,f,N=shield(0);W=np.r_[W,v[f][::2]] if "vis" in sys.argv else W;UV=np.r_[UV,np.zeros((len(f[::2]),3,2))] if "vis" in sys.argv else UV;NN=np.r_[NN,N[f][::2]] if "vis" in sys.argv else NN;C=(col,UV)
        sheet([w(0,0,(0,0,.95),1.95),w(180,0,(0,0,.95),1.95),w(90,0,(0,0,.95),1.95),w(35,10,(0,0,.95),1.95),w(20,-10,(0,0,1.18),.7),w(160,0,(0,0,1.28),.7),w(30,10,(.18,-.04,.12),.45),w(90,10,(.3,-.02,1.3),.6),w(10,10,(.50,-.25,1.08),.40),w(120,20,(.50,-.25,1.08),.40),w(20,10,(0,-.04,1.65),.40),w(150,10,(0,-.02,1.60),.45)],4,"v/tripo/jb.png");h_=V(0,-.07,1.68);sheet([w(0,0,h_,.27),w(45,0,h_,.27),w(90,0,h_,.27),w(-50,-15,h_,.27),w(150,0,V(0,-.03,1.62),.3),w(30,10,(.18,-.04,.14),.35),w(150,0,(0,0,1.05),.5),w(60,0,(0,0,1.05),.5)],4,"v/tripo/jf.png");sys.exit()
    W_.update(WJ);dress.WU['shirt']=7.;L,K=levels(K_,P);print("levels",round(time.time()-t0,1),flush=True);bpy.ops.wm.read_factory_settings(use_empty=True);hard={p.name:p for p in gear.player() if p.name in("Holder","Steel","Bolts")};rows=[];li=None
    hd=P["head"];n=len(SKIN);corner=np.zeros(len(hd.v));cnt=np.zeros(len(hd.v));np.add.at(corner,hd.f[:n].ravel(),np.repeat(SKIN*1.,3));np.add.at(cnt,hd.f[:n].ravel(),1);corner=np.where(cnt>0,corner/np.maximum(cnt,1),1.)
    for q in range(3):
        body_=[]
        for n,c in P.items():
            v,uv,_=K[n];i=L[n][q];u,j=np.unique(i,return_inverse=True);j=j.ravel().reshape(-1,3);vi=v[u];w=np.zeros((len(vi),18));w[:,:17]=c.w[vi];kd_=np.full(len(j),CJ[n],object)
            if n=="head":kd_[corner[vi][j].mean(1)>.5]="skin"
            pr=np.full((len(vi),2),9.)
            if n=="shirt":at,j,pr=striped(c,vi,j);vi,w,u=vi[at],w[at],u[at]
            pt=wear.Part(n,c.v[vi],j,kd_,c.n[vi],w,uv[u]);pt.pr=(pr,pr);pt.hid=c.s[vi];body_.append(pt)
        v,f,N=shield(q);w=np.zeros((len(v),18));w[:,BN.index('head')]=1;pt=wear.Part('Visor',v,f,np.full(len(f),'visor',object),N,w);pt.pr=None;body_.append(pt)
        for n,p in hard.items():
            if q==2 and n=="Bolts":continue
            for o in wear.form(p,(.8,.3,.09)[q]):o.pr=None;body_.append(o)
        if li is None:li=wear.light(body_);print("light",round(time.time()-t0,1),flush=True)
        rows.append([row(p,li,q) for p in body_]);print("  ",{p.name:len(p.t) for p in body_})
    open("app/player_r.bin","wb").write(pack(rows));print("done",round(time.time()-t0,1))
