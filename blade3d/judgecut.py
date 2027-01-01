"""python judgecut.py   The referee Tripo made, cut along his own seams: shirt, trousers, boots, hands, head; the blades are left out."""
import sys;sys.path.insert(0,"tripo")
from parts import *
from scipy.sparse.csgraph import maximum_flow,breadth_first_order
from scipy.sparse import csr_matrix
JN=["shirt","pants","boot","hand","head","blade"]
step=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def part(V,J,A,B,g,one,two,k=40.):
    "the cheapest line between what is surely the one and surely the other: short, and down in a groove; g: where it may run"
    i=g[A]&g[B];a,b=A[i],B[i];m=V[J].mean(1);n=np.cross(V[J[:,1]]-V[J[:,0]],V[J[:,2]]-V[J[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-15;d=m[b]-m[a];l=np.linalg.norm(d,axis=1)+1e-9
    dent=np.clip(((n[a]*d).sum(1)-(n[b]*d).sum(1))/l,-1,2);w=1000*np.exp(-np.maximum(dent,0)*6)+30*(dent<=.02);w=np.maximum(1,w*np.sqrt(l/np.median(l))).astype("i4")
    N=len(J);s,t=N,N+1;so=np.flatnonzero(g&one);ta=np.flatnonzero(g&two);r=np.r_[a,b,np.full(len(so),s),ta];c=np.r_[b,a,so,np.full(len(ta),t)];v=np.r_[w,w,np.full(len(so)+len(ta),10**8,"i4")]
    M=csr_matrix((v,(r,c)),(N+2,N+2));f=maximum_flow(M,s,t);R=M-f.flow;R.data[R.data<=0]=0;R.eliminate_zeros();o=breadth_first_order(R,s,return_predecessors=False);q=np.zeros(N+2,bool);q[o]=1;return q[:N]
def cut():
    P,N,U,I,T=man("r");V,J=weld(P,I);C=tint(T,U,I);r,g,b=C.T;c=V[J].mean(1);x,y,z=c.T;X=abs(x);A,B=nextto(J,len(V));skin=(r>95)&(r>g*1.18)&(g>45)&(r<235)&~((r>190)&(b<60));L=np.zeros(len(J),int)
    # shirt or trousers
    zh=1.10+.10*y;q=part(V,J,A,B,(abs(z-zh)<.06)&(X<.3),z>zh+.045,z<zh-.045);L[(z<zh-.05)|(abs(z-zh)<.06)&(X<.3)&~q]=1
    # trousers or boots
    zb=np.interp(y,[-.06,.15],[.190,.155]);lo=(z<.30);q=part(V,J,A,B,abs(z-zb)<.045,z>zb+.030,z<zb-.030);L[lo&((z<zb-.03)|(abs(z-zb)<.045)&~q)]=2
    zs=np.interp(y,[-.13,.12],[.068,.103]);q=part(V,J,A,B,(L==2)&(abs(z-zs)<.022),z>zs+.013,z<zs-.013);L[(L==2)&((z<zs-.013)|(abs(z-zs)<.022)&~q)]=5
    # sleeves or hands
    q=part(V,J,A,B,(X>.66)&(X<.80),X<.690,skin&(X>.755));L[(X>.79)|(X>.66)&(X<.80)&~q]=3
    # collar or neck and helmet
    up=(z>1.47)&(X<.16);zk=1.632;one=up&((z<1.505)&~skin|(X>.115)&(z<1.56)|(y>.05)&(z<1.615));two=up&((z>1.66)|skin&(np.hypot(X,y-.0)<.062));q=part(V,J,A,B,up,one,two);L[up&~q|(z>1.7)]=4
    return P,N,U,I,T,V,J,C,L,A,B
if __name__=="__main__":
    from look import *
    import time;t=time.time();P,N,U,I,T,V,J,C,L,A,B=cut();print(np.bincount(L),round(time.time()-t,1))
    for i,nm in enumerate(JN):
        m=(L[A]==i)&(L[B]==i);s=L==i;n=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),(len(J),)*2))[1][s];print("  ",nm,s.sum(),np.sort(np.unique(n,return_counts=True)[1])[::-1][:8])
    col=np.array([[90,140,230],[90,190,90],[220,150,50],[240,190,150],[190,90,170],[230,230,230]],float)[L];W=V[J];x=(900,900);w=lambda az,el,at,s:look(W,col,az,el,at,s,x)
    sheet([w(0,0,(0,0,1.0),2.0),w(180,0,(0,0,1.0),2.0),w(25,10,(0,0,1.08),.5),w(200,-10,(0,0,1.08),.5),w(30,5,(.24,0,.15),.42),w(100,0,(.24,0,.15),.42),w(200,0,(.24,0,.15),.42),w(0,60,(.78,0,1.45),.34),w(0,0,(0,0,1.57),.40),w(60,0,(0,0,1.57),.40),w(180,0,(0,0,1.57),.40),w(0,-50,(.78,0,1.45),.34)],4,"v/tripo/jc.png")
