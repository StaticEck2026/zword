"""python suit.py PIECE...  -> tex/suit_PIECE.npz   The soft kit, laid on the bare man of figure.py: pads, pants, socks, jersey."""
import bpy,sys,os,time
import numpy as np
from math import *
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from clay import *
import cloth
D=np.load("tex/figure.npz");BV=D["v"];BF=D["f_body"];BW=D["w"];BN=list(D["bones"]);J={b:D["joints"][i] for i,b in enumerate(BN)}
sh,el,wr,th,kn,an=(J[b+".L"] for b in("arm","fore","hand","thigh","shin","foot"));ud,fd,td,ld=unit(el-sh),unit(wr-el),unit(kn-th),unit(an-kn);X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1);MIR=V(-1,1,1)
def fold(P):Q=P.copy();Q[:,0]=abs(Q[:,0]);return Q
class Skin:
    "distance to the bare man, off a grid"
    def __init__(s):
        from scipy.ndimage import gaussian_filter as G_;s.h=.01;s.lo=V(-.72,-.52,-.02);s.n=(145,96,190);fn="tex/skinfield.npy"
        if os.path.exists(fn) and os.path.getmtime(fn)>os.path.getmtime("tex/figure.npz"):s.g=np.load(fn);s.s=G_(s.g,1.6);return
        N=cloth.normals(BV,BF);u=np.unique(BF);t=np.concatenate([BF[:,[0,1,2]],BF[:,[0,2,3]]]);C=[BV[u]];M=[N[u]]
        for w in((1,1,1),(4,1,1),(1,4,1),(1,1,4)):w=np.array(w)/sum(w);C.append((BV[t]*w[None,:,None]).sum(1));M.append((N[t]*w[None,:,None]).sum(1))
        C,M=np.concatenate(C),np.concatenate(M);k=cKDTree(C);G=np.stack(np.meshgrid(*[s.lo[i]+s.h*np.arange(s.n[i]) for i in range(3)],indexing="ij"),-1).reshape(-1,3);d,i=k.query(G,8,workers=4)
        q=((G[:,None]-C[i])*M[i]).sum(2);w=1/(d+1e-4)**4;sg=np.sign((q*w).sum(1));s.g=(sg*np.where(d[:,0]<.012,abs((q*w).sum(1)/w.sum(1)),d[:,0])).reshape(s.n).astype("f4");np.save(fn,s.g);s.s=G_(s.g,1.6)
    def __call__(s,P,soft=False):q=((P-s.lo)/s.h).T;return map_coordinates(s.s if soft else s.g,q,order=1,mode="nearest")
bare=Skin()
near=lambda Q,p,r:np.exp(-(((Q-p)/r)**2).sum(1))
def pads(P):
    "shoulder caps, chest and back shells, elbow pads: as thick as each is, following the man"
    Q=fold(P);t=.010+.026*near(Q,sh+V(.028,.0,.022),V(.075,.11,.065))+.010*near(Q,sh+V(-.05,.0,.05),V(.07,.12,.05))+.015*near(Q,V(.085,-.13,sh[2]-.11),V(.10,.09,.09))+.014*near(Q,V(.08,.10,sh[2]-.10),V(.11,.09,.13))+.022*near(Q,el+V(0,.02,0),V(.06,.06,.065))+.012*near(Q,sh+ud*.13,V(.06,.07,.07))
    d=bare(P,True)-t;d=np.maximum(d,Q[:,2]-1.56);d=np.maximum(d,1.12-Q[:,2]);d=np.maximum(d,(Q-wr)@fd+.105);return d
# ------------------------------------------------ pants: a stiff shell with thigh, hip and tail pads
low=kn+(th-kn)*.035
def pants(P):
    Q=fold(P);b=bare(P,True);d=tower(Q,[(.93,.184,.140,.012),(1.03,.184,.140,.014),(1.10,.170,.126,.006),(1.17,.158,.116,.004)],2.7);a=cone(Q,th+V(.008,-.002,-.02),low+V(.008,.004,-.01),.114,.104,(X,.98))
    m=th*.36+low*.64;F=np.stack([X,unit(np.cross(td,X)),td]);a=melt(a,box(Q,m+V(.010,-.088,.0),V(.066,.026,.150),.016,F),.016);a=melt(a,box(Q,m+V(.092,.004,.030),V(.026,.066,.140),.016,F),.016);d=melt(d,a,.045)
    d=np.minimum(d,b-.022);d=np.maximum(d,(Q-low)@td-.03);return np.maximum(d,Q[:,2]-1.165)
# ------------------------------------------------ sock over the shin pad and the knee cap
def shin(P):
    Q=fold(P);d=bare(P,True)-.007;F=np.stack([unit(np.cross(Y,-ld)),unit(np.cross(-ld,np.cross(Y,-ld))),-ld]);c=kn*.52+an*.48+V(0,-.030,.010)
    B=(Q-c)@F.T;w=.050-.016*step(.02,-.16,B[:,2]);d=melt(d,box(np.c_[B[:,0]/w*.05,B[:,1]+2.2*B[:,0]**2-.0,B[:,2]],(0,0,0),(.050,.028,.170),.014),.010)
    d=melt(d,egg(Q,kn+V(0,-.034,-.002),V(.064,.044,.070)),.010);d=melt(d,box(Q,kn+V(.056,-.006,.0),V(.016,.034,.050),.012),.014);return melt(d,box(Q,kn+V(-.054,-.006,.0),V(.012,.034,.050),.010),.014)
def sock(P):Q=fold(P);d=shin(P)-.004;top=kn+(th-kn)*.32;d=np.maximum(d,(top-Q)@td);return np.maximum(d,(Q-an)@ld+.070)
# ------------------------------------------------ jersey
HEM=.915;end=wr-fd*.074;NK=J["neck"]
ROWS=[(HEM-.06,.232,.180,.010),(1.00,.229,.176,.010),(1.12,.214,.160,.004),(1.26,.208,.154,-.006),(1.36,.204,.152,-.012),(1.45,.185,.136,-.014),(1.52,.120,.110,-.006),(1.58,.080,.084,-.012)]
def jersey(P):
    Q=fold(P);T=Q.copy();T[:,2]-=.30*(P[:,1]+.02)*step(1.42,1.55,P[:,2]);d=tower(T,ROWS,2.6);d=melt(d,np.maximum(pants(P)-.014,Q[:,2]-1.10),.03);a=cone(Q,sh+V(-.02,0,-.012),el,.086,.076);a=melt(a,cone(Q,el,end+fd*.03,.076,.066),.03);d=melt(d,a,.05);d=np.minimum(d,pads(P)-.007);return d+.0045*np.sin(P[:,0]*31+P[:,2]*9+1.3)*np.sin(P[:,2]*23-P[:,1]*27+P[:,0]*6)+.003*np.sin(P[:,0]*13+.7)
SHOLE=lambda P:np.where(P[:,2]>1.46,np.hypot(P[:,0],(P[:,1]+.022)*.95)-.076,.1)
HOLE=lambda P:np.where(P[:,2]>1.46,np.hypot(P[:,0],(P[:,1]+.022)*.95)-.088,.1)
# ------------------------------------------------ the referee: a sweater with no pads below it, long trousers over the boots
cuff=wr-fd*.010;SHEM=.945
TOWER=[(SHEM-.05,.200,.152,.004),(1.03,.192,.146,.002),(1.14,.180,.136,.0),(1.28,.184,.138,-.008),(1.38,.182,.134,-.014),(1.46,.150,.118,-.014),(1.52,.105,.100,-.006),(1.58,.074,.080,-.012)]
def shirt(P):
    Q=fold(P);T=Q.copy();T[:,2]-=.30*(P[:,1]+.02)*step(1.42,1.55,P[:,2]);d=tower(T,TOWER,2.4);a=cone(Q,sh+V(-.02,0,-.004),el,.072,.060);a=melt(a,cone(Q,el,cuff+fd*.03,.060,.044),.03);d=melt(d,a,.05);d=np.minimum(d,np.maximum(bare(P,True)-.012,Q[:,2]-1.49));return d+.004*np.sin(P[:,0]*31+P[:,2]*9+1.3)*np.sin(P[:,2]*23-P[:,1]*27+P[:,0]*6)
def trousers(P):
    Q=fold(P);d=tower(Q,[(.93,.168,.128,.012),(1.03,.166,.126,.012),(1.12,.150,.112,.002)],2.6);a=cone(Q,th+V(.006,0,-.03),kn,.098,.076);a=melt(a,cone(Q,kn,an+ld*.06+V(0,.012,0),.078,.083),.03);d=melt(d,a,.04);d=np.minimum(d,bare(P,True)-.010);return d+.003*np.sin(P[:,2]*37+P[:,0]*21)*np.sin(P[:,1]*31+P[:,2]*11)
LEGEND=.150
bands=dict(hem=(HEM+.040,HEM+.066,HEM+.112,HEM+.138),arm=(.030,.050,.092,.112))
def armside(Q):return (np.minimum(cone(Q,sh,el,0,0),cone(Q,el,wr,0,0))<.15)&((Q-sh)@ud>.10)&(Q[:,0]>sh[0]+.02)
def weigh(P,k=20,soft=.03,hang=False):
    "how the bones hold a corner: as they hold the man near it"
    T=weigh.__dict__.setdefault("t",cKDTree(BV[np.unique(BF)]));u=np.unique(BF);d,i=T.query(P,k,workers=4);w=np.exp(-((d-d[:,:1])/soft)**2);w/=w.sum(1)[:,None];W=(BW[u][i]*w[...,None]).sum(1)
    if hang:
        for b in("thigh.L","thigh.R"):j=BN.index(b);W[:,0]+=W[:,j]*.55;W[:,j]*=.45
        for b in("hand.L","hand.R"):j=BN.index(b);W[:,j-1]+=W[:,j];W[:,j]=0
    W[W<.03]=0;q=np.sort(W,1)[:,-4][:,None];W[W<q]=0;return W/W.sum(1)[:,None]
def put(n,flat,v,f,**k):np.savez("tex/suit_%s.npz"%n,flat=flat,v=v,f=np.array([list(q)+[-1]*(8-len(q)) for q in f]),**k)
def get(n):d=np.load("tex/suit_%s.npz"%n);return d["flat"],d["v"],[[i for i in q if i>=0] for q in d["f"].tolist()]
def solid(f,h,lo=(-.7,-.42,.05),hi=(.7,.35,1.62)):
    v,t=skin(f,lo,hi,h);return v,t
if __name__=="__main__":
    for n in sys.argv[1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True);t=time.time()
        if n=="pants":
            v,f=cloth.even(pants,(-.36,-.30,.55),(.36,.30,1.20),.0125,[(low-td*.004,td,lambda C:C[:,0]>0),((low-td*.004)*MIR,td*MIR,lambda C:C[:,0]<0),(V(0,0,1.155),Z,None)])
            u=solid(lambda P:np.minimum(pants(P)+.006,bare(P)-.006),.012,(-.4,-.35,.5),(.4,.35,1.25));q=np.maximum(step(1.10,1.13,v[:,2]),step(-.05,-.02,(fold(v)-low)@td));w=cloth.hang(v,f,[u],q,grow=.018,steps=18,stiff=30,bending=6.,log=n);put(n,v,w,f)
        if n=="sock":
            v,f=cloth.even(lambda P:np.maximum(sock(P),-P[:,0]),(.02,-.24,.12),(.30,.20,.82),.0095,[(an-ld*.088,ld,None),(kn+(th-kn)*.315,-td,None)])
            u=solid(lambda P:np.maximum(shin(P),-P[:,0]),.010,(.0,-.26,.05),(.32,.2,.9));a,b=(v-an)@ld,(v-kn)@td;q=np.maximum(step(-.115,-.094,a),step(-.09,-.115,b));w=cloth.hang(v,f,[u],q,grow=.016,steps=22,stiff=26,bending=.30,log=n);put(n,v,w,f)
        if n=="shirt":
            cuts=[(cuff,fd,lambda C:armside(C)),(cuff*MIR,fd*MIR,lambda C:armside(C*MIR)),(V(0,0,SHEM),-Z,lambda C:abs(C[:,0])<.28),(None,SHOLE,None)];v,f=cloth.even(shirt,(-.64,-.40,.88),(.64,.28,1.62),.0112,cuts);u=solid(lambda P:np.minimum(bare(P,True)-.004,trousers(P)+.004),.012);Q=fold(v);c=(Q-cuff)@fd;q=np.maximum(step(-.030,-.014,c)*(armside(Q)|(c>-.05)&(Q[:,0]>.4)),np.maximum(step(.014,.004,SHOLE(v)),0))
            w=cloth.hang(v,f,[u],q,grow=.07,steps=int(os.environ.get("STEPS",46)),stiff=12,bending=.03,mass=.25,air=2.,log=n);put(n,v,w,f)
        if n=="trousers":
            v,f=cloth.even(trousers,(-.36,-.30,.10),(.36,.30,1.16),.0125,[(V(0,0,LEGEND),-Z,None),(V(0,0,1.08),Z,None)]);u=solid(lambda P:np.minimum(shin(P)+.004,bare(P,True)-.004),.012,(-.4,-.35,.02),(.4,.35,1.2));q=np.maximum(step(1.00,1.05,v[:,2]),step(LEGEND+.012,LEGEND+.002,v[:,2]));w=cloth.hang(v,f,[u],q,grow=.035,steps=34,stiff=16,bending=.12,mass=.3,air=2.,log=n);put(n,v,w,f)
        if n=="jersey":
            _,pv,pf=get("pants");neck=lambda C:(C[:,2]>1.47)&(np.hypot(C[:,0],C[:,1]+.02)<.16)
            cuts=[(end,fd,lambda C:armside(C)),(end*MIR,fd*MIR,lambda C:armside(C*MIR)),(V(0,0,HEM),-Z,lambda C:abs(C[:,0])<.30),(None,HOLE,None)]
            v,f=cloth.even(jersey,(-.62,-.40,.84),(.62,.30,1.62),.0112,cuts)
            u=solid(lambda P:np.minimum(pads(P),bare(P)-.004),.012);Q=fold(v);c=(Q-end)@fd;nk=np.hypot(v[:,0],v[:,1]+.02);q=np.maximum(step(-.036,-.018,c)*(armside(Q)|(c>-.05)&(Q[:,0]>.4)),step(.016,.004,HOLE(v)))
            w=cloth.hang(v,f,[u,(pv,pf)],q,grow=.08,steps=int(os.environ.get("STEPS",50)),stiff=12,bending=.03,mass=.25,air=2.,log=n);put(n,v,w,f)
        print(n,round(time.time()-t,1),"s",flush=True)
