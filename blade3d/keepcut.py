"""the goalkeeper Tripo made, taken apart: which triangle belongs to what he wears"""
import sys;sys.path.insert(0,"tripo")
from parts import *
import bpy
from mathutils.bvhtree import BVHTree;from mathutils import Vector
GN=["jersey","pants","pad","boot","blocker","trapper","face","mask","cage","drop"]
def slender(V,J,c,M,who,far=.0062):
    "wires: wherever one looks from the middle of them, across, the other side is near"
    B=BVHTree.FromPolygons(V.tolist(),J.tolist());o=np.zeros(len(J),bool)
    for i in who:
        n=Vector(M[i]);h=B.ray_cast(Vector(c[i])-n*.0003,-n,.013)
        if h[0] is None:continue
        m=(Vector(c[i])+h[0])/2;t=n.orthogonal().normalized();b=n.cross(t);k=99
        for a in np.arange(8)/8*np.pi:
            d=t*np.cos(a)+b*np.sin(a);p=B.ray_cast(m,d,.03);q=B.ray_cast(m,-d,.03);k=min(k,(p[3] if p[0] else 9)+(q[3] if q[0] else 9))
        o[i]=k<far*2
    return o
def cut():
    P,N,U,I,T=man("g");V,J=weld(P,I);C=tint(T,U,I);r,g,b=C.T;c=V[J].mean(1);x,y,z=c.T;X=abs(x);mx,mn=C.max(1),C.min(1);M=np.cross(V[J[:,1]]-V[J[:,0]],V[J[:,2]]-V[J[:,0]]);M/=np.linalg.norm(M,axis=1)[:,None]+1e-15
    white=mn>105;red=(r>110)&(g<70)&(b<90);blue=(b>r+45)&(b>98);dark=mx<75;skin=(r>70)&(r>g*1.12)&(g>b*1.02)&(g>35)
    A,B=nextto(J,len(V));n9=len(GN)
    def vote(L,who,it,own=1.2):
        "triangles join most of their neighbours"
        for _ in range(it):
            v=np.zeros((len(J),n9));v[np.arange(len(J)),L]=own;np.add.at(v,(A,L[B]),1);np.add.at(v,(B,L[A]),1);L=np.where(who,v.argmax(1),L)
        return L
    def crumbs(L,who,small):
        "pieces that are too small go to whoever is round them"
        for _ in range(8):
            m=L[A]==L[B];q=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),(len(J),)*2))[1];bad=(np.bincount(q)[q]<small)&who
            if not bad.any():break
            v=np.zeros((len(J),n9));g=bad[A]&~bad[B];np.add.at(v,(A[g],L[B[g]]),1);g=bad[B]&~bad[A];np.add.at(v,(B[g],L[A[g]]),1);L=np.where(bad&(v.sum(1)>0),v.argmax(1),L)
        return L
    L=np.zeros(len(J),int);leg=z<1.0;L[leg]=1
    plate=(y<np.interp(X,[.09,.31],[-.112,-.068]))&(z<np.interp(X,[.09,.31],[.785,.825]));L[leg&((z<.64)|plate|(z<.70)&(y>-.07)&(white|(red|(b>r+70))&(X<.16)&(z<.655))|(z<.825)&(X>.27)&(y<-.06)&white)]=2
    sole=.137+.10*(y+.2);L[leg&(z<.19)&((z<sole-.006)|dark&(z<.18))]=3
    L=vote(L,leg,10);L=crumbs(L,leg,4000)
    R=np.hypot(y-.065,z-1.42);L[(x<-.608)&~((blue|dark)&(R<.112)&(X<.655)&~white)]=4;L[(x>.580)&~((blue|dark)&(R<.108)&(X<.645)&~white)]=5
    L=vote(L,X>.5,10);L=crumbs(L,X>.5,3000)
    h=(z>1.50)&(X<.15)&(y<.145);tq=np.load("v/tripo/gk_field.npz")["th"];collar=1.597+.62*(y-.03)
    guard=h&(tq<.0125)&(y<-.045)&(blue|(z>1.6));L[h&((z>collar)&(np.hypot(x,(y-.03)*.9)<.118)|(z>1.655)|guard|skin&(y<.03))]=7;L[h&(y<-.088)&(z>1.535)]=7;L[h&(white|red)&(z<collar+.03)&((y>-.088)|(z<1.535))&(z<1.64)&~skin]=0
    wire=slender(V,J,c,M,np.flatnonzero(h&(z>1.595)&(y<.06)&(z<1.80)));L[wire]=8;q=h&((L==7)|(L==8));L=vote(L,q,6);L=crumbs(L,q&(L==8),150)
    L[(L==7)&skin&~blue&(X<.083)&(tq>.02)]=6;L[(L==7)&~blue&(z<1.632)&(y>-.066)&(tq>.02)&(np.hypot(x,y-.02)<.10)]=6;q=(L==7)|(L==6);L=vote(L,q,8);L=crumbs(L,(L==6)|(L==7),250)
    L=crumbs(L,h,60)
    return P,N,U,I,T,V,J,C,L,c,M
COL=np.array([[40,90,220],[150,60,160],[240,240,240],[220,160,40],[230,70,60],[60,190,90],[240,190,150],[60,200,220],[255,255,0],[255,60,200]])
if __name__=="__main__":
    from look import *
    P,N,U,I,T,V,J,C,L,c,M=cut();A,B=nextto(J,len(V));v=V[J];np.savez("v/tripo/gk_lab.npz",L=L)
    for i,nm in enumerate(GN):
        m=(L[A]==i)&(L[B]==i);s=L==i
        if s.any():n=connected_components(coo_matrix((np.ones(m.sum()),(A[m],B[m])),(len(J),)*2))[1][s];w=np.sort(np.bincount(np.unique(n,return_inverse=True)[1]))[::-1];print("  ",nm,s.sum(),"pieces",len(w),w[:8])
    col=COL[L].astype(float);k=(560,560);s=lambda m,*a:look(v[m],col[m],*a,k);e=L>=0
    sheet([s(e,15,0,(0,0,.93),1.9),s(e,195,0,(0,0,.93),1.9),s(e,30,5,(.3,0,.4),.95),s(e,-90,5,(.3,0,.45),.95) if 0 else s(c[:,0]>0,-80,5,(.3,0,.45),.95),
      s(e,30,10,(0,-.03,1.7),.4),s(e,90,0,(0,-.03,1.7),.4),s(L==6,20,5,(0,-.03,1.7),.4),s(L==7,20,5,(0,-.03,1.7),.4),
      s(L!=8,0,0,(0,-.03,1.7),.4),s(e,-60,-20,(-.75,0,1.43),.45),s(e,20,-20,(.72,0,1.43),.45),s(e,160,20,(.3,0,.12),.5)],4,"v/tripo/gk_e.png")
