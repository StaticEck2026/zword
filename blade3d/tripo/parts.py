"""which triangle of Tripo's man belongs to what he wears: by its colour and where it lies"""
import sys;sys.path.insert(0,"tripo")
from load import *
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
NAMES=["jersey","pants","sock","boot","glove","head","helmet","blade","flap"]
CUFF=dict(a=.648,b=.664,c=.656)
SOLE=dict(a=((-.14,.066),(.05,.112)),b=((-.10,.064),(.06,.108)),c=((-.14,.068),(.06,.100)))
def tint(T,U,I):
    "the colour of each triangle: middle of seven samples"
    W=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4],[2,2,.5],[.5,2,2],[2,.5,2]],float);W/=W.sum(1)[:,None];q=np.einsum("ki,nij->nkj",W,U[I]);return np.median(T[np.clip((q[...,1]*2048).astype(int),0,2047),np.clip((q[...,0]*2048).astype(int),0,2047)].astype(float),1)
def weld(P,I):q,w=np.unique(P.round(6),axis=0,return_inverse=True);return q,w.ravel()[I]
def nextto(J,n):
    E=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);t=np.tile(np.arange(len(J)),3);o=np.sort(E,1);k=o[:,0]*n+o[:,1];s=np.argsort(k);k=k[s];t=t[s];m=np.flatnonzero(k[1:]==k[:-1]);return t[m],t[m+1]
def split(k):
    P,N,U,I,T=man(k);V,J=weld(P,I);C=tint(T,U,I);r,g,b=C.T;c=V[J].mean(1);x,y,z=c.T;X=abs(x);mx,mn=C.max(1),C.min(1)
    skin=(r>95)&(r>g*1.15)&(g>b*1.0)&(g>45);white=mn>135;red=(r>130)&(g<70)&(b<80);blue=(b>r+45)&(b>98);navy=(b>r+12)&~blue;dark=~(skin|white|red|blue|navy)
    L=np.full(len(J),-1);arm=(X>.5)&(z>1.2)
    L[arm]=np.where(X[arm]<CUFF[k],0,4)
    if k!="c":m=arm&(X>CUFF[k]-.03)&(X<CUFF[k]+.03);L[m]=np.where((blue|white|red)[m],0,4)
    leg=z<.78;L[leg]=np.where((navy|dark)[leg]&(z[leg]>.5),1,2);L[leg&(z<.30)&(dark|white|(navy&(b<60)))&(z<.30)]=3
    if k=="b":L[leg&(z<.37)&(z>.255)&(dark|navy&(b<60)|(y>.128))&(y>.085)]=8
    (y0,z0),(y1,z1)=SOLE[k];low=z<np.interp(y,(y0,y1),(z0,z1));L[leg&(z<.13)&low]=7
    mid=~arm&~leg&(z<1.25);L[mid]=np.where((navy|dark)[mid]&(z[mid]<1.06),1,0)
    top=~arm&~leg&~mid;L[top]=np.where((z[top]<1.5)|(X[top]>.13),0,5)
    q=top&(L==5);hard=q&~skin&~dark|(q&(z>1.76));A,B=nextto(J,len(V));m=hard[A]&hard[B];n=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),(len(J),)*2))[1]
    base=top&(L==0);nb=(hard[A]&base[B])|(hard[B]&base[A]);low=set(n[A[nb&hard[A]]])|set(n[B[nb&hard[B]]]);top_=n[np.argmax(np.where(top,z,0))];print(k,"helmet touches the shirt" if top_ in low else "helmet free",len(low))
    L[hard&np.isin(n,[i for i in low if i!=top_])]=0;L[hard&(L==5)]=6
    # calm the borders: every triangle joins most of its surroundings
    for it in range(12):
        v=np.zeros((len(J),9));v[np.arange(len(J)),L]=1.2
        np.add.at(v,(A,L[B]),1);np.add.at(v,(B,L[A]),1);hold=(L==6)|(L==5)
        new=v.argmax(1);L=np.where(hold,L,new)
    return P,N,U,I,T,V,J,C,L
if __name__=="__main__":
    for k in sys.argv[1]:
        P,N,U,I,T,V,J,C,L=split(k);A,B=nextto(J,len(V))
        for i,nm in enumerate(NAMES):
            m=(L[A]==i)&(L[B]==i);s=L==i
            if s.any():n=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),(len(J),)*2))[1][s];w=np.sort(np.bincount(np.unique(n,return_inverse=True)[1]))[::-1];print("  ",nm,s.sum(),"pieces",len(w),w[:8])
        col=np.array([[40,90,220],[150,60,160],[60,190,90],[220,160,40],[230,70,60],[240,190,150],[60,200,220],[250,250,250],[255,0,255]])[L]
        S=900;im=np.zeros((int(1.9*S),int(3.0*S),3),'u1')+60;c=V[J].mean(1);M=np.cross(V[J[:,1]]-V[J[:,0]],V[J[:,2]]-V[J[:,0]]);M/=np.linalg.norm(M,axis=1)[:,None]+1e-12
        for ax,sg,x0 in((0,1,-.02),(0,-1,.98),(1,1,2.2)):
            o=1-ax;dep=c[:,o]*(sg if ax==0 else -1);f=(M[:,o]*(sg if ax==0 else -1)<.05)&(c[:,0]>-.02);q=np.flatnonzero(f);q=q[np.argsort(-dep[q])]
            for w in([1,1,1],[3,1,1],[1,3,1],[1,1,3]):
                p=np.einsum("i,nij->nj",np.array(w)/sum(w),V[J[q]]);u=((p[:,ax]*(1)+(-x0 if ax==0 and sg==1 else x0))*S).astype(int);h=((1.88-p[:,2])*S).astype(int);im[np.clip(h,0,len(im)-1),np.clip(u,0,im.shape[1]-1)]=(col[q]*(.35+.65*abs(M[q,o]))[:,None])
        Image.fromarray(im).save(f"v/tripo/p_{k}.png")
