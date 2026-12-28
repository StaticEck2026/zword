"""python crowd.py -> app/crowd.bin: a spectator for the seats, sitting and jumping up with the arms in the air, in three finenesses;
the shader (app/fan.gdshader) puts one of the five heads on him. Looks along -x, z up, on the floor before his seat. python crowd.py PIC also draws them."""
import bpy,sys,struct,numpy as np
from math import *
SIT=dict(hip=(.00,0,.50),waist=(.055,0,.70),chest=(.075,0,.92),neck=(.05,0,1.075),head=(.02,0,1.235),sh=(.065,.205,1.0),el=(-.03,.285,.74),ha=(-.24,.15,.62),th=(-.02,.10,.50),kn=(-.43,.125,.505),an=(-.40,.13,.10),to=(-.56,.15,.045))
UP=dict(hip=(-.12,0,.92),waist=(-.13,0,1.10),chest=(-.12,0,1.33),neck=(-.13,0,1.485),head=(-.155,0,1.645),sh=(-.12,.205,1.41),el=(-.19,.37,1.62),ha=(-.23,.33,1.92),th=(-.12,.095,.92),kn=(-.17,.115,.50),an=(-.11,.13,.10),to=(-.27,.15,.045))
SKIN,SHIRT,TRIM,LEGS,SHOE,HAIR,LONG,CAP,FOAM,WOOL,EYE,SEAT=range(12)
V=lambda p:np.array(p,float)
class Fan:
    def __init__(s,fine):s.fine=fine;s.a=[];s.b=[];s.info=[];s.f=[]
    def rings(s,ra,rb,cls,part,ao,ends=(True,True)):
        """rings of corners in both poses, joined to a skin"""
        k0=len(s.a);f0=len(s.f);n=len(ra[0]);m=len(ra)
        for i in range(m):
            for j in range(n):s.a.append(ra[i][j]);s.b.append(rb[i][j]);s.info.append((cls[i] if isinstance(cls,(list,tuple)) else cls,ao[i] if isinstance(ao,(list,tuple)) else ao,part))
        for i in range(m-1):
            for j in range(n):p,q=k0+i*n+j,k0+i*n+(j+1)%n;s.f+=[(p,q,q+n),(p,q+n,p+n)]
        for e,on in((0,ends[0]),(m-1,ends[1])):
            if on:
                o=k0+e*n
                for j in range(1,n-1):s.f.append((o,o+j+1,o+j) if e==0 else (o,o+j,o+j+1))
        # closed lumps: the sign of the volume tells which side is out
        P=np.array(s.a);F=np.array(s.f[f0:]);c=P[k0:].mean(0)
        if np.einsum("ij,ij->i",P[F[:,0]]-c,np.cross(P[F[:,1]]-c,P[F[:,2]]-c)).sum()<0:s.f[f0:]=[(a,c_,b) for a,b,c_ in s.f[f0:]]
    def tube(s,pa,pb,r,n,cls,part,ao):
        def make(P):
            P=[V(p) for p in P];out=[]
            for i,p in enumerate(P):
                d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);d/=np.linalg.norm(d);u=np.cross(d,(0,1,0) if abs(d[1])<.8 else (1,0,0));u/=np.linalg.norm(u);w=np.cross(d,u);out.append([p+(u*cos(a)+w*sin(a))*(r[i] if not isinstance(r[i],tuple) else 1)*1 if not isinstance(r[i],tuple) else p+u*cos(a)*r[i][0]+w*sin(a)*r[i][1] for a in [2*pi*(j+.5)/n for j in range(n)]])
            return out
        s.rings(make(pa),make(pb),cls,part,ao)
    def ball(s,ca,cb,rad,n,m,cls,part,ao,shape=lambda v:v,lo=0.,hi=1.):
        """a rounded lump; the same in both poses, moved"""
        out=[]
        for i in range(m+1):
            t=pi*(lo+(hi-lo)*i/m);z=-cos(t);q=max(sin(t),.02);out.append([shape(V((q*cos(2*pi*(j+.5)/n),q*sin(2*pi*(j+.5)/n),z)))*V(rad) for j in range(n)])
        s.rings([[V(ca)+p for p in r] for r in out],[[V(cb)+p for p in r] for r in out],cls,part,ao)
def fan(fine):
    s=Fan(fine);n,l,h=[(10,6,(10,7)),(5,3,(6,4)),(4,3,(5,3))][fine];A,B=SIT,UP
    # body: hips, waist, chest, shoulders, neck
    def trunk(P):
        out=[]
        for k,o,rx,ry in(("hip",-.08,.12,.155),("hip",.04,.135,.17),("waist",0,.125,.165),("chest",-.03,.135,.195),("chest",.085,.10,.185),("neck",-.02,.055,.07)) if fine<2 else (("hip",-.06,.13,.17),("chest",.02,.135,.20),("neck",-.01,.05,.07)):
            c=V(P[k])+(0,0,o);out.append([c+(rx*cos(a),ry*sin(a),0) for a in [2*pi*(j+.5)/n for j in range(n)]])
        return out
    s.rings(trunk(A),trunk(B),[SHIRT,SHIRT,TRIM,SHIRT,SHIRT,SHIRT] if fine<2 else SHIRT,0.,[.35,.45,.62,.85,1.,.8] if fine<2 else [.4,.9,.9])
    for q in(1,-1):
        m=lambda P,k:tuple(V(P[k])*(1,q,1));t=lambda P,a,b,f:tuple(V(m(P,a))*(1-f)+V(m(P,b))*f)
        if fine<2:
            s.tube([m(A,"sh"),m(A,"el"),t(A,"el","ha",.72)],[m(B,"sh"),m(B,"el"),t(B,"el","ha",.72)],[.075,.062,.048],l,SHIRT,.5,[.95,.75,.7])
            s.tube([t(A,"el","ha",.72),m(A,"ha")],[t(B,"el","ha",.72),m(B,"ha")],[.036,.046],l,SKIN,.5,.8)
            s.tube([m(A,"th"),m(A,"kn"),m(A,"an")],[m(B,"th"),m(B,"kn"),m(B,"an")],[.095,.075,.055],l,LEGS,0.,[.35,.75,.35])
            s.tube([tuple(V(m(A,"an"))+(.04,0,-.05)),m(A,"to")],[tuple(V(m(B,"an"))+(.04,0,-.05)),m(B,"to")],[.05,.045],l,SHOE,0.,.35)
        else:
            s.tube([m(A,"sh"),m(A,"ha")],[m(B,"sh"),m(B,"ha")],[.085,.05],l,[SHIRT,SKIN],.5,[.95,.8]);s.tube([m(A,"th"),m(A,"kn")],[m(B,"th"),m(B,"an")],[.10,.08],l,LEGS,0.,[.4,.7])
    # the head, and what may sit on it
    ha,hb=A["head"],B["head"];r=(.118,.105,.142);chin=lambda v:v*V((1.-.10*max(-v[2],0),1.-.22*max(-v[2],0)**1.5,1.))
    s.ball(ha,hb,r,*h,SKIN,1.,[.55]+[.95]*(h[1]),chin)
    up=lambda c,x,z:tuple(V(c)+(x,0,z))
    s.ball(up(ha,.012,.012),up(hb,.012,.012),(.128,.118,.145),h[0],max(h[1]-3,2),HAIR,1.,1.,chin,.50 if fine<2 else .55,1.)
    if fine<2:
        s.ball(up(ha,.03,-.02),up(hb,.03,-.02),(.125,.135,.175),h[0],h[1]-(1 if fine==0 else 2),LONG,1.,.9,lambda v:v*(1,1,1) if v[2]>.2 else v*V((1,1.,1))+V((.22 if v[0]<-.2 else 0,0,0)),.14,1.)
        s.ball(up(ha,.0,.03),up(hb,.0,.03),(.133,.123,.135),h[0],3-fine,CAP,1.,1.,lambda v:v,.52,1.)
        for z in(0,):  # the peak
            P=lambda c:[[V(c)+(-.09,y,.075+z2) for y,z2 in((-.09,0),(.09,0),(.09,.02),(-.09,.02))],[V(c)+(-.235,y,.05+z2) for y,z2 in((-.06,0),(.06,0),(.06,.018),(-.06,.018))]]
            s.rings(P(ha),P(hb),CAP,1.,.9)
        s.ball(up(ha,.012,.025),up(hb,.012,.025),(.140,.130,.155),h[0],3-fine,WOOL,1.,1.,lambda v:v,.48,1.);s.ball(up(ha,.012,.195),up(hb,.012,.195),(.045,.045,.045),5,3,WOOL,1.,1.) if fine==0 else 0
        # a big foam hand on the right
        g=lambda P:[[V(P["ha"])*(1,-1,1)+(x*w,y*w2,z) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))] for z,w,w2 in((.0,.03,.06),(.10,.035,.12),(.30,.035,.125),(.33,.03,.05),(.56,.03,.045))]
        s.rings(g(A),g(B),FOAM,.5,1.)
        if fine==0:
            for y in(.042,-.042):
                e=lambda c:[[V(c)+(x,y+u,.012+z) for u,z in((-.013,-.017),(.013,-.017),(.013,.017),(-.013,.017))] for x in(-.100,-.113)]
                s.rings(e(ha),e(hb),EYE,1.,1.)
            s.ball(up(ha,-.115,-.018),up(hb,-.115,-.018),(.022,.018,.026),5,3,SKIN,1.,.9)
    # his seat, let down
    def box(x0,x1,y,z0,z1,lean=0.):
        q=lambda z,l:[V((x+l,yy,z)) for x,yy in((x0,-y),(x1,-y),(x1,y),(x0,y))];r=[q(z0,0.),q(z1,lean)];s.rings(r,r,SEAT,0.,[.45,.9])
    box(.115,.15,.235,.44,.86,.04)
    if fine<2:box(-.24,.12,.22,.40,.44)
    return s
def normals(P,F):
    N=np.zeros_like(P);t=P[F];c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    for k in range(3):np.add.at(N,F[:,k],c)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
G=lambda P:np.stack([P[:,0],P[:,2],-P[:,1]],1).astype("<f4")   # to the axes of the game
with open("app/crowd.bin","wb") as f:
    f.write(struct.pack("<I",3))
    for k in range(3):
        s=fan(k);P=np.array(s.a);Q=np.array(s.b);F=np.array(s.f)
        # outward: the lumps are closed, so the sign of their volume tells
        n=normals(P,F);I=np.array(s.info);print("fineness",k,len(P),"corners",len(F),"faces, volume",round(float(np.einsum("ij,ij->i",P[F[:,0]],np.cross(P[F[:,1]],P[F[:,2]])).sum()/6),3))
        f.write(struct.pack("<II",len(P),F.size));f.write(G(P).tobytes());f.write(G(n).tobytes());f.write(np.stack([I[:,0],I[:,1]],1).astype("<f4").tobytes());f.write(np.stack([I[:,2],I[:,2]*0],1).astype("<f4").tobytes());f.write(np.c_[G(Q-P),np.zeros(len(P))].astype("<f4").tobytes());f.write(F[:,::-1].astype("<i4").tobytes())
        if len(sys.argv)>1:
            for w,X in((0,P),(1,Q)):
                m=bpy.data.meshes.new("fan");m.from_pydata((X+[0,(k*2+w)*1.,0]).tolist(),[],F.tolist());o=bpy.data.objects.new("fan%d%d"%(k,w),m);bpy.context.scene.collection.objects.link(o)
if len(sys.argv)>1:bpy.ops.wm.save_as_mainfile(filepath="tex/crowd.blend")
