"""python trip.py WHO   -> v/tripo/WHO_rest.npz   One of the three men Tripo made, taken apart into what he wears and led from his T into the stance our bones belong to."""
import sys;sys.path.insert(0,"tripo")
from suit import *
from parts import *
import cloth
S_=lambda *a:np.array(a,float)
ARM=dict(a=1.475,b=1.465,c=1.478);WR=dict(a=1.445,b=1.432,c=1.445);KN=dict(a=.190,b=.185,c=.212);AN=dict(a=.255,b=.245,c=.283);HEMT=dict(a=.885,b=.885,c=.905)
SIDE=dict(arm="fore",fore="hand",hand=None,thigh="shin",shin="foot",foot=None)
def joints(k):
    T={"hips":S_(0,0,.985),"spine":S_(0,.010,1.05),"chest":S_(0,.030,1.265),"neck":S_(0,.020,1.575),"head":S_(0,.002,1.668)}
    L=dict(arm=S_(.205,.030,ARM[k]),fore=S_(.455,.075,(ARM[k]+WR[k])/2),hand=S_(.700,.085,WR[k]),thigh=S_(.110,.0,.955),shin=S_(KN[k],-.012,.585),foot=S_(AN[k],.055,.165))
    for b,p in L.items():T[b+".L"]=p;T[b+".R"]=p*MIR
    return T
def frame_(d,s):d=unit(d);s=unit(s-d*(s@d));return np.stack([d,s,np.cross(d,s)],1)
def bones(k,V,J,L):
    "for every bone: what takes a point of the T to the stance"
    T=joints(k);M=np.zeros((17,3,3));t=np.zeros((17,3));n=np.cross(V[J[:,1]]-V[J[:,0]],V[J[:,2]]-V[J[:,0]]);c=V[J].mean(1)
    for i,b in enumerate(BN):
        a,_,s=b.partition(".");m=MIR if s=="R" else 1.;F=-Y
        if b in("hips","head"):R=np.eye(3)
        elif b in("spine","chest","neck"):
            q={"spine":"chest","chest":"neck","neck":"head"}[b];u,w=T[q]-T[b],globals()["J_"][q]-J_[b]
            if b=="neck":R=np.eye(3)
            else:A,B=frame_(u,F),frame_(w,F);R=B@np.diag([np.linalg.norm(w)/np.linalg.norm(u),1,1])@A.T
        elif a=="hand":R=frame_((J_[b]-J_["fore."+s]),F)@frame_((T[b]-T["fore."+s])*S_(1,0,0),F).T
        elif a=="foot":
            g=(L==3)&((c[:,0]>0)==(s=="L"));d=g&(n[:,2]<-.8*np.linalg.norm(n,axis=1));down=unit(n[d].sum(0));p=c[g];y=p[:,1];toe=p[y<np.quantile(y,.12)].mean(0)-p[y>np.quantile(y,.80)].mean(0);A=frame_(-down,toe);B=frame_(Z,F);R=B@A.T
            h=(c[d]@down);sole=np.quantile(h,.5);q=(p-T[b])@R.T;low=-(sole-T[b]@down);heel=np.quantile(q[:,1],.995);M[i]=R;mid=(q[:,0].max()+q[:,0].min())/2
            t[i]=S_(J_[b][0]-mid,.104-heel,.0800-low)-R@T[b];print("   ",b,"pitch",np.degrees(np.arcsin(-down[1])).round(1),"lean",np.degrees(np.arcsin(down[0])).round(1),"long",np.ptp(q[:,1]).round(3),"wide",np.ptp(q[:,0]).round(3));continue
        else:q=SIDE[a]+"."+s;u,w=T[q]-T[b],J_[q]-J_[b];R=frame_(w,F)@np.diag([np.linalg.norm(w)/np.linalg.norm(u),1,1])@frame_(u,F).T
        M[i]=R;t[i]=J_[b]-R@T[b]
    return M,t
J_=J
def near_bones(P,BT,W,k=24,soft=.03):
    d,i=cKDTree(BT).query(P,k,workers=4);w=np.exp(-((d-d[:,:1])/soft)**2);w/=w.sum(1)[:,None];return (W[i]*w[...,None]).sum(1)
def soften(x,A,n,a=.5):
    for _ in range(n):x=x+(A@x-x)*a
    return x
def ring_of(F,n):
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr();A.data[:]=1;return diags(1/np.maximum(1,np.asarray(A.sum(1))[:,0]))@A
def rims(F):
    "the open edges of a part, loop by loop"
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);k=np.sort(E,1);_,i,n=np.unique(k,axis=0,return_index=True,return_counts=True);e=E[i[n==1]];nx={}
    for a,b in e:nx.setdefault(a,[]).append(b)
    out=[]
    while nx:
        a=next(iter(nx));l=[a]
        while l[-1] in nx:
            b=nx[l[-1]].pop()
            if not nx[l[-1]]:del nx[l[-1]]
            if b==l[0]:break
            l.append(b)
        out.append(np.array(l))
    return sorted(out,key=len,reverse=True)
def tidy(J,L,n):
    "crumbs go to whoever is round them"
    A,B=nextto(J,n);keep=dict(zip(range(9),(1,1,2,2,2,1,1,9,2)))
    for it in range(6):
        m=L[A]==L[B];q=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),(len(J),)*2))[1];s=np.bincount(q);bad=np.zeros(len(J),bool)
        for l in range(9):
            i=np.unique(q[L==l]);i=i[np.argsort(-s[i])];bad|=np.isin(q,i[keep[l]:])&(L==l)
        if not bad.any():break
        v=np.zeros((len(J),9));g=bad[A]&~bad[B];np.add.at(v,(A[g],L[B[g]]),1);g=bad[B]&~bad[A];np.add.at(v,(B[g],L[A[g]]),1);g=bad&(v.sum(1)>0);L=np.where(g,v.argmax(1),L)
    return L
def stand(k):
    P,N,U,I,T,V,J,C,L=split(k);L=tidy(J,L,len(V));M,t=bones(k,V,J,L);print(k,np.bincount(L,minlength=9))
    # the bare man put into Tripo's T tells how the bones hold each corner there
    Wb=BW[np.unique(BF)];Mb=np.einsum("ij,jkl->ikl",Wb,M);tb=Wb@t;BT=np.linalg.solve(Mb,(BV[np.unique(BF)]-tb)[...,None])[...,0]
    parts={}
    for l,nm in enumerate(NAMES[:7]):
        f=J[L==l];u,i=np.unique(f,return_inverse=True);f=i.reshape(-1,3);v=V[u].copy();A=ring_of(f,len(v));rs=[r for r in rims(f)]
        for r in rs:                                                                                      # the zigzag of the cut edge becomes a line
            q=v[r]
            for _ in range(14):q=q*.4+(np.roll(q,1,0)+np.roll(q,-1,0))*.3
            v[r]=q
        b=np.zeros(len(v),bool);b[[i for r in rs for i in r]]=1;q=soften(v,A,2);v=np.where(b[:,None],v,v)
        if nm=="jersey":
            if k=="c":X=abs(v[:,0]);g=np.exp(-((X-.245)/.085)**2)*step(1.44,1.62,v[:,2]);v=v-Z*(.042*g)[:,None];v[:,0]-=np.sign(v[:,0])*.012*np.exp(-((X-.33)/.05)**2)*step(1.50,1.56,v[:,2]);w=np.exp(-((X-.30)/.09)**2)*step(1.44,1.52,v[:,2]);s=soften(v,A,60);v=v+(s-v)*(.75*w)[:,None]
            hem=v[(abs(v[:,0])<.3)&(v[:,2]<1.05),2];hem=np.quantile(hem,.02) if len(hem) else .95;hem=np.mean([np.quantile(v[(abs(v[:,0])<.25)&(v[:,1]*s_>.05),2],.002) for s_ in(-1,1)]);f_=(1.27-HEMT[k])/(1.27-hem);a=abs(v[:,0])<.34;z=v[:,2];d=np.maximum(0,1.30-z);d=np.where(d<.06,d*d/.12,d-.03);v[:,2]-=np.where(z<1.30,d,0)*(f_-1);print("    hem",hem.round(3),"longer",round(f_,3))
        W=near_bones(v,BT,Wb);ix=BN.index
        if nm=="glove":W[:]=0;W[v[:,0]>0,ix("hand.L")]=1;W[v[:,0]<0,ix("hand.R")]=1
        if nm=="helmet":W[:]=0;W[:,ix("head")]=1
        if nm=="jersey":
            for s in "LR":W[:,ix("fore."+s)]+=W[:,ix("hand."+s)];W[:,ix("hand."+s)]=0
        if nm=="boot":
            W[:]=0;up=step(.16,.25,v[:,2])*.9
            for s,g in(("L",v[:,0]>0),("R",v[:,0]<0)):W[g,ix("foot."+s)]=1-up[g];W[g,ix("shin."+s)]=up[g]
        W=soften(W,A,10);W/=W.sum(1)[:,None];m=np.einsum("ij,jkl->ikl",W,M);o=np.einsum("nij,nj->ni",m,v)+W@t
        parts[nm]=dict(v=o,f=f,w=W,uv=U[I][L==l],t=v)
    return parts,T
if __name__=="__main__":
    k=sys.argv[1];p,T=stand(k);np.savez(f"v/tripo/{k}_rest.npz",**{f"{n}_{q}":x for n,d in p.items() for q,x in d.items()},tex=T)
    for n,d in p.items():print("   ",n,len(d["f"]),d["v"].min(0).round(3),d["v"].max(0).round(3),"rims",[len(r) for r in rims(d["f"])][:8])
