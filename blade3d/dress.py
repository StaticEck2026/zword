"""python dress.py WHO   -> app/player_WHO.bin and its three pictures (look, kit, fold)   Tripo's man made fit for the game: put right where he was wrong, in any team's colours, at three finenesses."""
import sys,os,json,subprocess,ctypes,time
from trip import *
from grasp import close
import gear,wear,sticks
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt,median_filter
W_=dict(jersey=11500,pants=4600,sock=4200,boot=3600,glove=8600,head=3600,helmet=4200);LV=(1.,.36,.10);N_=2048
CLS=dict(jersey="jersey",pants="pants",sock="sock",boot="boot",glove="glove",head="skin",helmet="helmet")
ix=BN.index
class Cloth:
    def __init__(s,d):s.v,s.f,s.w,s.uv,s.t=(d[k].copy() for k in("v","f","w","uv","t"));s.s=np.zeros(len(s.v));s.hold=[]
    def A(s):return ring_of(s.f,len(s.v))
    def rims(s):return rims(s.f)
    def spread(s,at,d,n=25):
        "a push at some corners, dying away round them"
        A=s.A();x=np.zeros((len(s.v),3));x[at]=d;g=np.zeros(len(s.v));g[at]=1
        for _ in range(n):x=A@x;g=A@g;x[at]=d;g[at]=1
        return x
    def even(s,r,axis,order=2,both=True,n=25):
        "a rim that wanders becomes a clean curve"
        axis=unit(axis);p=s.v[r];c=p.mean(0);u=unit(np.cross(axis,X if abs(axis[0])<.8 else Y));v=np.cross(axis,u);a=np.arctan2((p-c)@v,(p-c)@u);h=(p-c)@axis;B=np.c_[[np.ones(len(a))]+[g(k*a) for k in range(1,order+1) for g in(np.cos,np.sin)]].T;g=np.ones(len(a),bool)
        for _ in range(4):q=np.linalg.lstsq(B[g],h[g],rcond=None)[0];e=abs(h-B@q);g=e<max(.004,2.*np.median(e[g])+1e-4)
        s.v+=s.spread(r,(B@q-h)[:,None]*axis,n);return abs(h-B@q).max()
    def lip(s,r,rings):
        "the edge turned in or led on out of sight; rings: how a point of the rim is moved each time, and who holds it"
        s.hold.append(r);any_=np.zeros(len(s.v),int);any_[s.f.ravel()]=np.arange(len(s.f)*3);q=s.uv.reshape(-1,2)[any_[r]];last=r
        for mv,wt in rings:
            o=len(s.v);p=mv(s.v[r]);s.v=np.r_[s.v,p];s.t=np.r_[s.t,s.t[r]];s.s=np.r_[s.s,np.ones(len(r))];s.w=np.r_[s.w,s.w[r] if wt is None else wt(s.w[r])];new=o+np.arange(len(r));n=len(r);j=(np.arange(n)+1)%n
            F=np.r_[np.c_[last[j],last,new],np.c_[last[j],new,new[j]]];U=np.r_[np.stack([q[j],q,q],1),np.stack([q[j],q,q[j]],1)];s.f=np.r_[s.f,F];s.uv=np.r_[s.uv,U];last=new
    def fill(s,r):
        any_=np.zeros(len(s.v),int);any_[s.f.ravel()]=np.arange(len(s.f)*3);q=s.uv.reshape(-1,2)[any_[r]];o=len(s.v);s.v=np.r_[s.v,s.v[r].mean(0)[None]];s.t=np.r_[s.t,s.t[r].mean(0)[None]];s.w=np.r_[s.w,s.w[r].mean(0)[None]];s.s=np.r_[s.s,[1.]];n=len(r);j=(np.arange(n)+1)%n;s.f=np.r_[s.f,np.c_[r[j],r,np.full(n,o)]];s.uv=np.r_[s.uv,np.stack([q[j],q,np.repeat(q[:1],n,0)],1)]
def inward(p,axis,by):c=p.mean(0);d=p-c;d=d-np.outer(d@unit(axis),unit(axis));return p-d/np.linalg.norm(d,axis=1)[:,None]*by
def narrow(p,axis,k):c=p.mean(0);d=p-c;h=np.outer(d@unit(axis),unit(axis));return c+h*min(1,k)+(d-h)*k
def table(v,zs,n=72,y0=0.,pick=max):
    "how far out he reaches, by height and way round"
    a=((np.arctan2(v[:,0],-(v[:,1]-y0))/(2*pi)+.5)*n).astype(int)%n;r=np.hypot(v[:,0],v[:,1]-y0);k=np.digitize(v[:,2],zs)-1;T=np.full((len(zs)-1,n),np.nan);m=(k>=0)&(k<len(zs)-1)
    for i,j,q in zip(k[m],a[m],r[m]):T[i,j]=q if np.isnan(T[i,j]) else pick(T[i,j],q)
    for i in range(len(T)):
        g=~np.isnan(T[i])
        if g.sum()>n*.3:T[i]=np.interp(np.arange(n),np.r_[np.flatnonzero(g)-n,np.flatnonzero(g),np.flatnonzero(g)+n],np.tile(T[i][g],3))
    return T
def look_up(T,v,zs,y0=0.):
    n=T.shape[1];a=(np.arctan2(v[:,0],-(v[:,1]-y0))/(2*pi)+.5)*n-.5;i=np.floor(a).astype(int);u=a-i;z=np.clip((v[:,2]-zs[0])/(zs[1]-zs[0])-.5,0,len(T)-1.001);k=z.astype(int);w=z-k;g=lambda p,q:T[p,q%n];return (g(k,i)*(1-u)+g(k,i+1)*u)*(1-w)+(g(k+1,i)*(1-u)+g(k+1,i+1)*u)*w
def build(k):
    raw,T=stand(k);P={n:Cloth(d) for n,d in raw.items()};j,p,so,bo,gl,he,hm=(P[n] for n in NAMES[:7])
    # --- gloves closed round the stick
    for s in(1,-1):
        g=gl.v[:,0]*s>0;u=np.flatnonzero(g);m=np.full(len(gl.v),-1);m[u]=np.arange(len(u));f=m[gl.f[g[gl.f[:,0]]]][:,::s];gl.v[u]=close(gl.v[u]*V(s,1,1),f,k,ring_of)*V(s,1,1)
    # --- no balloon shoulders: the sleeves closer to the arm
    am=dict(a=.07,b=.02,c=.17)[k];Q=fold(j.v);R=Q-sh;t_=R@ud;rad=R-np.outer(t_,ud);wa=j.w[:,[ix("arm.L"),ix("arm.R")]].sum(1);g=am*step(.15,.8,wa)*step(-.16,-.02,t_)*(1-step(.17,.30,t_));d=-rad*g[:,None];d[:,0]*=np.sign(j.v[:,0]);d=soften(d,j.A(),12);j.v+=d
    # --- the sweater hangs outside the trousers
    hem=max((r for r in j.rims() if j.v[r,2].mean()<1.1),key=len);print("  hem off a clean line",round(j.even(hem,Z,2)*1000,1),"mm");low=np.sort(j.v[hem,2]);zs=np.arange(.86,1.13,.015);body=lambda c:np.flatnonzero((c.v[:,2]>zs[0])&(c.v[:,2]<zs[-1])&(c.w[:,5:11].sum(1)<.5))
    b=body(j);Tp=table(p.v,zs);top_=np.nanmin(Tp,1);Tp=np.where(np.isnan(Tp),0,Tp);v=j.v[b];need=look_up(Tp,v,zs)+.011;r=np.hypot(v[:,0],v[:,1]);z=v[:,2];k_=step(1.10,1.00,z);add=np.maximum(0,need-r)*k_;j.v[b,:2]+=v[:,:2]/r[:,None]*add[:,None];A=j.A();q=soften(j.v,A,6);m=np.zeros(len(j.v));m[b]=step(.0,.004,add);m=soften(m,A,8)[:,None];j.v=j.v*(1-m)+q*m
    Tj=table(j.v[body(j)],zs,pick=min);g=~np.isnan(Tj).any(1);Tj=np.where(np.isnan(Tj),9,Tj);lo=j.v[hem,2].min();b=np.flatnonzero(p.v[:,2]>lo-.02);v=p.v[b];lim=look_up(Tj,v,zs)-.012-.014*step(lo+.01,lo+.05,v[:,2]);r=np.hypot(v[:,0],v[:,1]);cut_=np.minimum(r,np.where(v[:,2]>lo+.004,lim,r));p.v[b,:2]=v[:,:2]/r[:,None]*cut_[:,None]
    # what lies under the sweater bends exactly as it does
    from scipy.spatial import cKDTree
    o_=j.w[:,5:11].sum(1)<.3;kd=cKDTree(j.v[o_]);d_,i_=kd.query(p.v[b],6);wj=j.w[o_][i_].mean(1);e=step(lo-.005,lo+.045,p.v[b,2])[:,None];p.w[b]=p.w[b]*(1-e)+wj*e
    # --- clean edges everywhere, every opening turned in, everything underneath led on
    fo=lambda w_,s,k=1.:(lambda w:(lambda q:(q.__setitem__((slice(None),ix(w_+s)),1),q)[1])(np.zeros_like(w)))
    hem=max((r for r in j.rims() if j.v[r,2].mean()<1.1),key=len);j.lip(hem,[(lambda q:inward(q,Z,.007)+Z*.001,None),(lambda q:inward(q,Z,.011)+Z*.045,None)])
    for r in j.rims():
        c=j.t[r].mean(0)
        if c[2]>1.45 and abs(c[0])<.1:j.lip(r,[(lambda q:inward(q,Z,.005),None),(lambda q:inward(q,Z,.006)-Z*.03,None)])
        elif abs(c[0])>.5:s=np.sign(c[0]);m=V(s,1,1);j.even(r,fd*m,2);j.lip(r,[(lambda q:inward(q,fd*m,.007),None),(lambda q:inward(q,fd*m,.010)-fd*m*.04,None)])
    for r in p.rims():
        c=p.v[r].mean(0)
        if c[2]>.9:p.lip(r,[(lambda q:inward(q,Z,.010)+Z*.05,None)])
        else:m=V(np.sign(c[0]),1,1);p.even(r,td*m,2);p.lip(r,[(lambda q:inward(q,td*m,.009),None),(lambda q:inward(q,td*m,.014)-td*m*.05,None)])
    for r in so.rims():
        c=so.v[r].mean(0);m=V(np.sign(c[0]),1,1)
        if len(r)<40:so.fill(r);continue
        if c[2]>.45:so.even(r,td*m,2);so.lip(r,[(lambda q:inward(q,td*m,.008)-td*m*.045,None),(lambda q:inward(q,td*m,.012)-td*m*.12,None)])
        else:print("  sock off a clean line",round(so.even(r,ld*m,1,n=60)*1000,1),"mm");so.lip(r,[(lambda q:inward(q,ld*m,.006),None),(lambda q:inward(q,ld*m,.009)-ld*m*.04,None)])
    bo.v[:,2]=np.maximum(bo.v[:,2],.0798)
    for r in bo.rims():
        c=bo.v[r].mean(0);s="L" if c[0]>0 else "R"
        if c[2]<.13 or len(r)<50:bo.v[r,2]=np.minimum(bo.v[r,2],.0805) if c[2]<.1 else bo.v[r,2];bo.fill(r)
        else:bo.even(r,Z,1,n=12);m=V(np.sign(c[0]),1,1);bo.lip(r,[(lambda q:narrow(q,Z,.90)-ld*m*.012,fo("shin.",s)),(lambda q:narrow(q,Z,.78)-ld*m*.055,fo("shin.",s))])
    for r in gl.rims():
        c=gl.v[r].mean(0);m=V(np.sign(c[0]),1,1);s="L" if c[0]>0 else "R";w1=np.zeros((1,17))
        if len(r)<40:gl.fill(r);continue
        gl.even(r,fd*m,1);half=lambda w:(lambda q:(q.__setitem__((slice(None),ix("fore."+s)),.5),q.__setitem__((slice(None),ix("hand."+s)),.5),q)[2])(np.zeros_like(w));gl.lip(r,[(lambda q:narrow(q,fd*m,.90)+fd*m*.004,None),(lambda q:narrow(q,fd*m,.72)-fd*m*.02,half),(lambda q:narrow(q,fd*m,.66)-fd*m*.085,fo("fore.",s))])
    for c_ in(he,hm):
        for r in c_.rims():
            if c_ is he and c_.v[r,2].mean()<1.6:c_.lip(r,[(lambda q:narrow(q,Z,.97)-Z*.03,None),(lambda q:narrow(q,Z,.98)-Z*.075,lambda w:(lambda q:(q.__setitem__((slice(None),ix("chest")),1),q)[1])(np.zeros_like(w)))])
    return P,T
def sharpen(P):
    "folds and seams drawn out of the soft surface again"
    for n,(k,it) in dict(jersey=(.95,22),pants=(.8,16),sock=(.7,14),glove=(.45,8),helmet=(.35,6),boot=(.3,6),head=(.15,5)).items():
        c=P[n];A=c.A();s=soften(c.v,A,it);d=c.v-s;Ns_=cloth.normals(soften(c.v,A,3),c.f.tolist());d=Ns_*np.clip((d*Ns_).sum(1),-.007,.007)[:,None];free=np.ones(len(c.v))
        for r in c.rims():free[r]=0
        free[c.s>0]=0
        for r in c.hold:free[r]=0
        keep=free.copy();free=soften(free,A,4)**1.5*keep;c.base=c.v.copy();c.v=c.v+d*(k*free)[:,None]
        Nr=cloth.normals(c.v,c.f.tolist());c.hollow=((soften(c.v,A,9)-c.v)*Nr).sum(1);e=c.v+(c.v-soften(c.v,A,6))*.6*free[:,None];c.fine=cloth.normals(e,c.f.tolist());c.n=cloth.normals(soften(c.v,A,14 if n=="helmet" else 4),c.f.tolist());bad=np.linalg.norm(c.n,axis=1)<.5;c.n[bad]=Nr[bad]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055)
def around(a,order=4):return np.c_[[np.ones(len(a))]+[g(q*a) for q in range(1,order+1) for g in(np.cos,np.sin)]].T
def stripes(s,a,red,white,name,edge=None):
    "where the three bands begin and end, as clean lines round the body: white, red, white"
    n=40;b=((a/(2*pi)+.5)*n).astype(int)%n;K=[]
    for i in range(n):
        g=b==i;r=s[g&red];w=s[g&white]
        if len(r)<12 or len(w)<12:K.append([np.nan]*4);continue
        r0,r1=np.quantile(r,[.03,.97]);w=w[(w>r0-.05)&(w<r1+.05)];l=w[w<(r0+r1)/2];h=w[w>(r0+r1)/2];K.append([np.quantile(l,.03) if len(l)>5 else np.nan,r0,r1,np.quantile(h,.97) if len(h)>5 else np.nan])
    K=np.array(K);t=(np.arange(n)+.5)/n*2*pi-pi;out=[]
    for c in K.T:
        g=~np.isnan(c)
        for _ in range(4):q=np.linalg.lstsq(around(t[g],3),c[g],rcond=None)[0];e=abs(np.nan_to_num(c,nan=9)-around(t,3)@q);g=e<max(.0025,2.5*np.median(e[g]))
        out.append(q)
    wid=[np.mean(around(t,3)@(out[i+1]-out[i])) for i in range(3)];print("   ",name,"bands",np.round(np.array(wid)*1000,1),"mm, found in",g.sum(),"of",n);B=around(a,3);med=np.nanmedian(K,0)
    if edge is not None:                                                                          # as far from the hem everywhere
        h=np.array([np.quantile(edge[1][(((edge[0]/(2*pi)+.5)*n).astype(int)%n)==i],.01) for i in range(n)]);H_=np.c_[around(t,8)];q=np.linalg.lstsq(H_,h,rcond=None)[0];off=np.nanmedian(K-h[:,None],0);base=around(a,8)@q;print("     above the hem",np.round(off*1000,1));return [base+o for o in off]
    mid=np.linalg.lstsq(around(t[g],2),(K[:,1:3].mean(1))[g],rcond=None)[0];mid=around(a,2)@mid;return [mid+(med[i]-(med[1]+med[2])/2) for i in range(4)]
def paint(k,P,T,ns=None,more={}):
    "the three pictures: look (light and dark, and own colours), kit (which colour of the team), fold (which way the surface turns)"
    ns=ns or NAMES[:7];F=[];off=0;tab=[]
    for i,n in enumerate(ns):
        c=P[n];real=c.s[c.f].max(1)==0;tab.append((n,real));F.append(c.uv[real])
    UV=np.concatenate(F).astype("f4");own=np.concatenate([np.full(r.sum(),i) for i,(n,r) in enumerate(tab)]);idm=np.zeros(N_*N_,"i4");ba=np.zeros((N_*N_,2),"f4");ctypes.CDLL("tripo/ras.so").ras(UV.ravel().ctypes.data_as(ctypes.c_void_p),len(UV),N_,idm.ctypes.data_as(ctypes.c_void_p),ba.ctypes.data_as(ctypes.c_void_p))
    at=np.flatnonzero(idm>=0);tr=idm[at];bw=np.c_[1-ba[at].sum(1),ba[at]];cat=lambda q:np.concatenate([getattr(P[n],q)[P[n].f[r]] for n,r in tab]);mix=lambda q:(lambda C:np.einsum("ni,nij->nj",bw,C[tr]) if C.ndim==3 else (bw*C[tr]).sum(1))(cat(q))
    t=mix("t");pos=mix("v");Ns=mix("n");Nf=mix("fine");hol=mix("hollow");part=own[tr];Ns/=np.linalg.norm(Ns,axis=1)[:,None]+1e-9;Nf/=np.linalg.norm(Nf,axis=1)[:,None]+1e-9
    col=T.reshape(-1,3)[at].astype(float);r,g,b=col.T;mn,mx=col.min(1),col.max(1);C=lin(col/255);lum=C@[.25,.6,.15]
    white=step(120,175,mn);red=step(70,125,r-np.maximum(g,b))*step(110,150,r)*step(105,70,g);blue=(b>r+22)&(b>g+8);M=np.zeros((len(at),4));look=C*.5;H=np.zeros(len(at));line=lambda d,w:np.exp(-(d/w)**2)
    cav=1-.42*np.clip(hol/.0035,-.45,1.)
    for i,n in enumerate(ns):
        m=part==i;q=t[m];x,y,z=q.T
        if n in more:M[m],look[m],H[m]=more[n](dict(P=P[n],own=tr[m]-sum(r.sum() for _,r in tab[:i]),real=tab[i][1],bw=bw[m],at=at[m],t=q,C=C[m],lum=lum[m],white=white[m],red=red[m],blue=blue[m],cav=cav[m]));continue
        if n in("jersey","sock","pants","glove"):
            w=white[m];rd=red[m];pr=blue[m]&(w<.05);ref=np.median(lum[m][pr]);a=np.where(pr,np.clip(lum[m]/ref,.3,1.7)**(.55 if n!="glove" else .75),1.)
            if n=="glove":
                dark=(mx[m]<62)&(b[m]<r[m]+16) if k!="b" else np.zeros(m.sum(),bool);im=np.zeros(N_*N_);im[at[m]]=dark;im=gaussian_filter(im.reshape(N_,N_),1.2).ravel()[at[m]];M[m,0]=1-im;look[m]=np.where(im[:,None]>.5,np.clip(C[m],.006,.03)*.5+.004,.5*a[:,None]);look[m]*=cav[m][:,None]
                hh=np.zeros(N_*N_);hh[at[m]]=np.log(a+.05);hh=hh.reshape(N_,N_);H[m]=(gaussian_filter(hh,1.)-gaussian_filter(hh,7)).ravel()[at[m]]*.0016;continue
            A=np.zeros(m.sum());R=np.zeros(m.sum());soft=.0009
            def band(g,s,an,nm,edge=None):
                e=stripes(s[g],an[g],rd[g]>.6,w[g]>.6,nm,edge);inn=lambda a_,b_:step(-soft,soft,s[g]-a_)*step(-soft,soft,b_-s[g]);o=inn(e[0],e[3]);r_=inn(e[1],e[2]);A[g]=o*(1-r_);R[g]=r_
                for c_ in(e[0],e[3]):h[g]-=.0007*line(s[g]-c_,.0011)
            h=np.zeros(m.sum())
            if n=="jersey":
                X=abs(x);yc=.03+.05*step(.2,.5,X);zc=np.interp(X,[.2,.7],[ARM[k],WR[k]]);ang=np.arctan2(z-zc,y-yc);bodyang=np.arctan2(x,-y);tor=(X<.36)&(z<1.25);band(tor,z,bodyang,"hem",(bodyang[tor],z[tor]))
                for s_,nm in((1,"left arm"),(-1,"right arm")):band((x*s_>.37),X,ang,nm)
                nk=(z>1.47)&(np.hypot(x,(y-.02)*.8)<.135);A[nk]=w[nk];R[nk]=rd[nk]
                arm=X>.235;u=np.where(arm,X,z);v_=np.where(arm,ang*.085,np.where(abs(y)>.09,x,y));kn=np.sin(u*2*pi/.0042)*np.sin(v_*2*pi/.0042);h+=.00010*kn;a=a*(1+.05*kn)
                seams=[(X-.226-.05*(1.47-z)*0,(z>1.30)&(X>.19)&(X<.27)),(z-(1.447-.10*np.maximum(0,X-.06)),(y<.0)&(X<.226)&(X>.045)),(z-1.462,(y>.05)&(X<.226)),(y-.012,(z<1.30)&(X>.12)&(X<.34))]
                for d,g_ in seams:
                    al=np.where(g_,1,0);h-=.0016*line(d,.0014)*al;ds=np.where(abs(abs(d)-.0045)<.0008,1,0)*(np.sin((x+y+z)*2*pi/.0060)>-.2)*al;a=a*(1-.30*line(d,.0016)*al)*(1+.16*ds);h+=.0005*ds
                lo=np.interp(bodyang,*(lambda b_,hh_:(b_,hh_))(*(lambda e:((np.arange(48)+.5)/48*2*pi-pi,np.array([np.quantile(z[tor&(((bodyang/(2*pi)+.5)*48).astype(int)%48==i)],.02) for i in range(48)])))(0)))
                d=np.where(tor,z-lo-.018,9);h-=.0009*line(d,.0012);a=a*(1-.18*line(d,.0014));d=np.where(X>.55,X-(CUFF[k]-.020),9);h-=.0009*line(d,.0012);a=a*(1-.18*line(d,.0014))
            if n=="sock":
                for s_,nm in((1,"left sock"),(-1,"right sock")):g1=x*s_>0;f_=np.clip((z-.165)/(.585-.165),0,1);xc=AN[k]+(KN[k]-AN[k])*f_;yc=.055+(-.012-.055)*f_;band(g1,z,np.arctan2(x*s_-xc,y-yc),nm)
                kn=np.sin(z*2*pi/.0046)*.5+.5;h+=.00016*kn;a=a*(1+.05*(kn-.5))
            M[m,1]=A;M[m,2]=R;M[m,0]=1-A-R;look[m]=(.5*a*cav[m])[:,None];H[m]=h
        elif n=="helmet":
            pr=blue[m];ref=np.quantile(lum[m][pr],.60);im=np.zeros(N_*N_);im[at[m]]=pr;im=gaussian_filter(im.reshape(N_,N_),.8).ravel()[at[m]];M[m,0]=step(.3,.7,im);a=np.clip(lum[m]/ref,.12,1.06)**.9;gr=np.repeat(np.minimum(lum[m],.9)[:,None],3,1);look[m]=np.where((im>.5)[:,None],.5*np.repeat(a[:,None],3,1),gr*.5)*cav[m][:,None]
        elif n=="head":
            sk=(r[m]>75)&(r[m]>g[m]*1.12)&(g[m]>b[m]*.98);im=np.zeros(N_*N_);im[at[m]]=sk;im=gaussian_filter(im.reshape(N_,N_),1.).ravel()[at[m]];M[m,3]=step(.25,.75,im);hr=~sk&(r[m]<135)&(r[m]>b[m]*1.12)&(r[m]>24);ih=np.zeros(N_*N_);ih[at[m]]=hr;ih=gaussian_filter(ih.reshape(N_,N_),1.).ravel()[at[m]];M[m,0]=step(.25,.75,ih)*(1-M[m,3]);fr=y<np.quantile(y[sk],.35);ms=np.median(C[m][sk&fr],0);mh=np.median(C[m][hr&(fr|(hr.mean()<.05))],0)*1.25;print("    skin",np.round(ms,3),"hair",np.round(mh,3),round(hr.mean(),2));wS,wH=M[m,3][:,None],M[m,0][:,None];look[m]=(C[m]/ms*wS+C[m]/mh*wH+C[m]/V(.47,.26,.18)*(1-wS-wH))*.2*(1-.5*(1-cav[m]))[:,None]
        else:look[m]=C[m]*.5*cav[m][:,None]
    # the lie of the surface against the soft one, in the picture's own directions
    TR=np.concatenate([P[n].v[P[n].f[r_]] for n,r_ in tab]);e1,e2=TR[:,1]-TR[:,0],TR[:,2]-TR[:,0];d1,d2=UV[:,1]-UV[:,0],UV[:,2]-UV[:,0];det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];det=np.where(abs(det)<1e-12,1e-12,det);Tu=(e1*d2[:,1:2]-e2*d1[:,1:2])/det[:,None];Tv=(e2*d1[:,:1]-e1*d2[:,:1])/det[:,None];su,sv=np.linalg.norm(Tu,axis=1),np.linalg.norm(Tv,axis=1);tu=Tu[tr];tu-=Ns*(tu*Ns).sum(1)[:,None];tu/=np.linalg.norm(tu,axis=1)[:,None]+1e-12;tv=Tv[tr];tv-=Ns*(tv*Ns).sum(1)[:,None];tv-=tu*(tv*tu).sum(1)[:,None];tv/=np.linalg.norm(tv,axis=1)[:,None]+1e-12
    HH=np.zeros(N_*N_);HH[at]=H;near_=distance_transform_edt(idm.reshape(N_,N_)<0,return_distances=False,return_indices=True);fillin=lambda im:im[near_[0],near_[1]];HH=fillin(HH.reshape(N_,N_));gy,gx=np.gradient(HH);mu=np.median(su[tr])/N_;n_=np.c_[(Nf*tu).sum(1)-gx.ravel()[at]/mu,(Nf*tv).sum(1)-gy.ravel()[at]/mu,np.maximum(.3,(Nf*Ns).sum(1))];n_/=np.linalg.norm(n_,axis=1)[:,None]
    def put_(a,name,mode):
        im=np.zeros((N_*N_,a.shape[1]));im[at]=a;im=fillin(im.reshape(N_,N_,-1));im=im.reshape(N_//2,2,N_//2,2,-1).mean((1,3)) if name=="kit" else im;Image.fromarray((np.clip(im,0,1)*255+.5).astype("u1"),mode).save(f"app/player_{k}_{name}.png")
    put_(srgb(np.clip(look,0,1)),"look","RGB");put_(M,"kit","RGBA");put_(np.c_[n_[:,0]*.5+.5,n_[:,1]*.5+.5,n_[:,2]*.5+.5],"fold","RGB");print("   texel",round(mu*1000,2),"mm, covered",round(len(at)/N_/N_,2),flush=True)
def prints(v,f):
    "which side of the sweater a face belongs to, and where its corners lie on the sheet of crest, number and name, or sleeve number"
    m=v[f].mean(1);tm,ym,om=upper(m);k=np.full(len(f),"jersey",object);k[(m[:,1]<-.02)&(m[:,2]>1.1)]="crest";k[(m[:,1]>.02)&(m[:,2]>1.02)]="number";k[armside(fold(m))&(tm>.05)]="jersey";k[armside(fold(m))&(tm>.06)&(tm<.27)&~om]="arm";t_,y,o=upper(v);return k,np.c_[v[:,0],v[:,2]],np.c_[np.sign(v[:,0])*y,t_]
from wear import upper
def wrist(q):
    "a bare wrist between sleeve and glove, so that a hand bent far back leaves no hole there"
    n,t=(14,9,6)[q],np.linspace(-.115,.030,(9,5,3)[q]);a=np.arange(n)/n*2*pi;e=unit(np.cross(fd,Y));g=np.cross(fd,e);o=np.cos(a)[:,None]*e+np.sin(a)[:,None]*g;v=np.concatenate([wr+fd*x+o*(.0295+.05*max(0,-x-.03)) for x in t]);w=np.zeros((len(v),18));h=np.repeat(step(-.030,.026,t),n);w[:,wear.BONES.index("fore.L")]=1-h;w[:,wear.BONES.index("hand.L")]=h
    f=[(r*n+i,r*n+(i+1)%n,(r+1)*n+(i+1)%n) for r in range(len(t)-1) for i in range(n)]+[(r*n+i,(r+1)*n+(i+1)%n,(r+1)*n+i) for r in range(len(t)-1) for i in range(n)];f=np.array(f);N=np.tile(o,(len(t),1))
    if (np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])@N[f[0,0]])<0:f=f[:,::-1]
    return wear.Part("Wrist",v,f,np.full(len(f),"skin",object),N,w)
WU={}                                                                                                 # how dearly a wrong place on the picture is paid for
def levels(k,P):
    d=f"/dev/shm/lod_{k}";os.makedirs(d,exist_ok=True);jobs=[];K={}
    for n,c in P.items():
        co=np.c_[np.repeat(c.f.ravel()[:,None],1,1),np.round(c.uv.reshape(-1,2)*16384)].astype(int);u,i=np.unique(co,axis=0,return_inverse=True);i=i.ravel().reshape(-1,3);v=u[:,0];uv=u[:,1:]/16384;K[n]=(v,uv,i);c.v[v].astype("f4").tofile(f"{d}/{n}.pos");np.c_[c.n[v],uv].astype("f4").tofile(f"{d}/{n}.att");np.zeros(len(v),"u1").tofile(f"{d}/{n}.lock");i.astype("u4").tofile(f"{d}/{n}.idx");jobs.append(dict(name=n,want=[int(W_[n]*(l if n not in("head",) or q==0 else l*1.3)) for q,l in enumerate(LV)],wn=.010 if n!="head" else .02,wu=WU.get(n,1.6)))
    json.dump(jobs,open(d+"/jobs.json","w"));print(subprocess.run(["node","tripo/lod.mjs",d],capture_output=True,text=True).stdout);return {n:[np.fromfile(f"{d}/{n}.{q}","u4").astype(int).reshape(-1,3) for q in range(3)] for n in P},K
def pack(rows):
    "corners: place, normal, picture place, print place, colour number and light, bones; a 1 in front says that there is a print place"
    out=[]
    for parts in rows:
        A=[np.concatenate([p[q] for p in parts]) for q in range(7)];o=np.cumsum([0]+[len(p[0]) for p in parts]);I=np.concatenate([p[7]+a for p,a in zip(parts,o)])[:,::-1];v,n,uv,u2,c,b,w=A;ax=lambda q:q[:,[0,2,1]]*(1,1,-1);print("   ",len(I),"triangles",len(v),"corners")
        out.append(struct.pack("<II",len(v)|1<<30,len(I)*3)+b"".join(np.ascontiguousarray(a.astype(t)).tobytes() for a,t in((ax(v),"f4"),(ax(n),"f4"),(uv,"f4"),(u2,"f4"),(c,"f4"),(b,"i4"),(w,"f4"),(I,"i4"))))
    return struct.pack("<I",len(out))+b"".join(out)
if __name__=="__main__":
    import struct
    k=sys.argv[1];t0=time.time();P,T=build(k);print("built",round(time.time()-t0,1));sharpen(P);paint(k,P,T);print("painted",round(time.time()-t0,1));L,K=levels(k,P);print("levels",round(time.time()-t0,1),flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True);hard={p.name:p for p in gear.player() if p.name in("Holder","Steel","Bolts")};rows=[];li=None
    for q in range(3):
        ps=[];body_=[]
        for n,c in P.items():
            v,uv,_=K[n];i=L[n][q];u,j=np.unique(i,return_inverse=True);j=j.ravel().reshape(-1,3);vi=v[u];w=np.zeros((len(vi),18));w[:,:17]=c.w[vi];kind="navy" if n=="glove" and k=="b" else CLS[n];pt=wear.Part(n,c.v[vi],j,np.full(len(j),kind,object),c.n[vi],w,uv[u]);pt.pr=(np.full((len(vi),2),9.),)*2
            if n=="jersey":pt.k,*pt.pr=prints(pt.v,j)
            pt.hid=c.s[vi];body_.append(pt)
        for n,p in hard.items():
            if q==2 and n=="Bolts":continue
            for o in wear.form(p,(.8,.3,.09)[q]):o.pr=None;body_.append(o)
        o=wrist(q);body_+=[o,o.other()]
        for o in body_[-2:]:o.pr=None
        v,f,c=sticks.player(q<2);o=wear.loose("Stick",v,f,c,["stick"])[0];o.pr=None;body_.append(o)
        if li is None:li=wear.light(body_);print("light",round(time.time()-t0,1),flush=True)
        for p in body_:
            ki=np.array([wear.KINDS.index(x) for x in p.k]);key,inv=np.unique(np.c_[p.t.ravel(),np.repeat(ki,3)],axis=0,return_inverse=True);vi=key[:,0];w=p.w[vi];b=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,b,1);ww/=ww.sum(1)[:,None];kd,A=li[p.name];ao=A[kd.query(p.v[vi],3)[1]].mean(1) if q else A[vi];ao=np.maximum(ao,{"Wrist":.40,"Wrist.R":.40,"jersey":.46,"sock":.42,"pants":.34,"glove":.34}.get(p.name,0))
            if p.pr is not None:ao=ao*(1-.75*p.hid[vi])
            ps.append((p.v[vi],p.n[vi],p.uv[vi] if p.uv is not None else np.zeros((len(vi),2)),np.where((key[:,1]==wear.KINDS.index('arm'))[:,None],p.pr[1][vi],p.pr[0][vi]) if p.pr is not None else np.full((len(vi),2),20.),np.c_[key[:,1]/48.,ao,ao*0,ao*0],b,ww,inv.ravel().reshape(-1,3)))
        rows.append(ps)
    open(f"app/player_{k}.bin","wb").write(pack(rows));print("done",round(time.time()-t0,1))
