"""The bare body: a standing man out of the free (CC0) base figure of the MakeHuman project, mixed from its shapes to our measures.
python person.py -> tex/person_NAME.npz: corners, faces, joints. 1 unit = 1 metre, soles at 0, looks towards -y, his left is +x."""
import numpy as np,gzip,os,sys
D=os.environ.get("HUMAN","tex/human")+"/";T=D+"targets/"
def load():
    v=[];g=None;F={};
    for l in open(D+"3dobjs/base.obj"):
        q=l.split()
        if not q:continue
        if q[0]=="v":v.append([float(x) for x in q[1:4]])
        elif q[0]=="g":g=q[1]
        elif q[0]=="f":F.setdefault(g,[]).append([int(x.split("/")[0])-1 for x in q[1:]])
    return np.array(v),F
def target(n,v,k):
    for l in gzip.open(T+n+".target.gz","rt"):
        q=l.split()
        if len(q)==4 and l[0]!="#":v[int(q[0])]+=k*np.array([float(x) for x in q[1:]])
def body(mix):
    v,F=load()
    for n,k in mix.items():target(n,v,k)
    J={g[6:]:v[sorted({i for f in fs for i in f})].mean(0) for g,fs in F.items() if g.startswith("joint-")}
    ax=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)*.1
    v=ax(v);J={k:ax(p) for k,p in J.items()};z=min(v[i][2] for f in F["body"] for i in f);v[:,2]-=z
    for p in J.values():p[2]-=z
    return v,F,J
M="macrodetails/";MEN=dict(
 athlete={M+"caucasian-male-young":.6,M+"african-male-young":.25,M+"asian-male-young":.15,M+"universal-male-young-maxmuscle-averageweight":.62,M+"universal-male-young-averagemuscle-averageweight":.38,
  M+"proportions/male-young-maxmuscle-averageweight-idealproportions":.55,"arms/measure-upperarm-length-incr":.45,"neck/measure-neck-circ-incr":.45,"neck/measure-neck-height-decr":.35,**{"eyes/%s-eye-height%d-incr"%(s,i):.55 for s in "lr" for i in(1,2,3)},**{"eyes/%s-eye-scale-incr"%s:.25 for s in "lr"}})
# ---- the body bends: the figure's own weights, gathered on the bones of the game (fingers apart)
def turn(ax,a):
    x,y,z=np.asarray(ax,float)/np.linalg.norm(ax);c,s=np.cos(a),np.sin(a);C=1-c;return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def owner(n):
    b,_,k=n.partition(".");k="."+k if k else ""
    if b.startswith(("spine05","root")):return "hips"
    if b.startswith("pelvis"):return "hips"
    if b.startswith(("spine04","spine03")):return "spine"
    if b.startswith(("spine02","spine01","breast")):return "chest"
    if b.startswith("clavicle"):return "clav"+k
    if b.startswith("shoulder"):return "clav"+k
    if b.startswith("neck"):return "neck"
    if b.startswith("upperarm"):return "arm"+k
    if b.startswith("lowerarm"):return "fore"+k
    if b.startswith(("wrist","metacarpal")):return "hand"+k
    if b.startswith("finger"):return b+k
    if b.startswith("upperleg"):return "thigh"+k
    if b.startswith("lowerleg"):return "shin"+k
    if b.startswith(("foot","toe")):return "foot"+k
    return "head"
def weights(n):
    import json
    w=json.load(open(D+"rigs/standard/weights.default.json"));w=w.get("weights",w);O=sorted({owner(b) for b in w});W=np.zeros((n,len(O)))
    for b,l in w.items():
        j=O.index(owner(b))
        for i,x in l:W[i,j]+=x
    W[W.sum(1)==0,O.index("head")]=1;return O,W/W.sum(1)[:,None]
UP=dict(spine="hips",chest="spine",neck="chest",head="neck",clav="chest",arm="clav",fore="arm",hand="fore",thigh="hips",shin="thigh",foot="shin")
def places(J):
    P=dict(hips=J["pelvis"],spine=J["spine-4"],chest=J["spine-2"],neck=J["neck"],head=J["head"])
    for k,s in(("L","l"),("R","r")):
        for b,j in(("clav","clavicle"),("arm","shoulder"),("fore","elbow"),("hand","hand"),("thigh","upper-leg"),("shin","knee"),("foot","ankle")):P[b+"."+k]=J[s+"-"+j]
        for f in range(1,6):
            for i in range(1,5):P["finger%d-%d.%s"%(f,i,k)]=J["%s-finger-%d-%d"%(s,f,i)]
    return P
def over(b):
    n,_,k=b.partition(".")
    if n.startswith("finger"):f,i=n[6:].split("-");return "hand."+k if i=="1" else "finger%s-%d.%s"%(f,int(i)-1,k)
    p=UP.get(n);return p and (p+"."+k if p in("clav","arm","fore","thigh","shin") else p)
def bend(v,P,O,W,R):
    "R: bone -> turn about its joint, in the world's axes. gives the bent corners and joints"
    T={}
    def go(b):
        if b in T:return T[b]
        p=over(b);A,o=go(p) if p else (np.eye(3),np.zeros(3));B=R.get(b,np.eye(3));q=A@P[b]+o;N=B@A;T[b]=(N,q-N@P[b]);return T[b]
    for b in P:go(b)
    o=np.zeros_like(v)
    for j,b in enumerate(O):
        A,t=T[b];o+=W[:,j:j+1]*(v@A.T+t)
    return o,{b:T[b][0]@P[b]+T[b][1] for b in P}
def lead(a,b):
    "the shortest turn from direction a to b"
    a=a/np.linalg.norm(a);b=np.asarray(b,float);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-6 else turn(c/s,np.arctan2(s,a@b))
def stand(v,J,O,W,arm,fore,thigh,shin,shrug=.35,fist=0.):
    """arms and legs brought to given directions (for the left side; the right one is its mirror); the hands follow their forearms.
    fist: 0 flat fingers, 1 closed"""
    P=places(J);R={};m=np.array([-1,1,1.])
    for k,s in(("L",np.ones(3)),("R",m)):
        u=P["fore."+k]-P["arm."+k];f=P["hand."+k]-P["fore."+k];t=P["shin."+k]-P["thigh."+k];h=P["foot."+k]-P["shin."+k];a=np.asarray(arm)*s
        full=lead(u,a);ax=np.cross(u,a);an=np.arcsin(np.clip(np.linalg.norm(ax)/np.linalg.norm(u)/np.linalg.norm(a),-1,1));up=turn(ax,an*shrug) if an>1e-4 and a[2]/np.linalg.norm(a)>u[2]/np.linalg.norm(u) else np.eye(3)
        R["clav."+k]=up;R["arm."+k]=lead(up@u,a);A=R["arm."+k]@up;R["fore."+k]=lead(A@f,np.asarray(fore)*s);R["thigh."+k]=lead(t,np.asarray(thigh)*s);B=R["thigh."+k];R["shin."+k]=lead(B@h,np.asarray(shin)*s);R["foot."+k]=(R["shin."+k]@B).T
        if fist:
            H=R["fore."+k]@A
            if fist>.7: # really closed: every joint is led to where it lies in a fist, the thumb over the fingers
                e=lambda q:np.asarray(q,float)/np.linalg.norm(q);w0=e(H@(P["finger3-1."+k]-P["hand."+k]));s0=H@(P["finger2-1."+k]-P["finger5-1."+k]);s0=e(s0-w0*(s0@w0));n0=np.cross(w0,s0)*(1 if k=="L" else -1);F3=H@(P["finger3-3."+k]-P["finger3-1."+k])
                for q in range(1,6):
                    G=H;T_=((.82,.10,.55),(.52,-.55,.40),(.10,-.95,.05)) if q==1 else((.30,.03*(q-3.5),1.),(-.98,.04*(q-3.5),.30),(-.45,.02*(q-3.5),-.85))
                    for i in range(1,4):d=P["finger%d-%d.%s"%(q,i+1,k)]-P["finger%d-%d.%s"%(q,i,k)];x=T_[i-1];M_=lead(G@d,w0*x[0]+s0*x[1]+n0*x[2]);R["finger%d-%d.%s"%(q,i,k)]=M_;G=M_@G
                continue
            for q in range(1,6):
                for i in range(1,4):
                    d=P["finger%d-%d.%s"%(q,i+1,k)]-P["finger%d-%d.%s"%(q,i,k)];w=P["finger2-1."+k]-P["finger5-1."+k]
                    if q>1:R["finger%d-%d.%s"%(q,i,k)]=turn(H@w,fist*(1.15,1.35,.9)[i-1]*(1 if k=="L" else -1))
    return bend(v,P,O,W,R)
if __name__=="__main__":
    for n in sys.argv[1:] or MEN:
        v,F,J=body(MEN[n]);b=[i for f in F["body"] for i in f];p=v[b];print(n,"height",p[:,2].max().round(3),"span",np.ptp(p[:,0]).round(3),"corners",len(set(b)),"faces",len(F["body"]))
        for k in ("l-upper-leg","l-knee","l-ankle","l-shoulder","l-elbow","l-hand","neck","head","spine-1","spine-2","spine-3","spine-4","pelvis","l-clavicle"):
            if k in J:print("  ",k,J[k].round(3))
        np.savez("tex/person_%s.npz"%n,v=v,**{"f_"+k:np.array(f) for k,f in F.items() if len({len(q) for q in f})==1},**{"j_"+k:p for k,p in J.items()})
