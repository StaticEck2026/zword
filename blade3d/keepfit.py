"""the goalkeeper led from Tripo's T into the stance, every piece of gear where the game has always had it"""
import dress
from dress import *
from keepcut import cut
import guard as gd
from gear import H
for d_,x_ in((ARM,1.462),(WR,1.420),(KN,.215),(AN,.33),(HEMT,.905),(CUFF,.620)):d_["g"]=x_
OLD=np.load("v/tripo/old_keeper.npz") if os.path.exists("v/tripo/old_keeper.npz") else None
def piece(J,V,uv,g,cls=None,calm=14):
    f=J[g];u,i=np.unique(f,return_inverse=True);f=i.reshape(-1,3);v=V[u].copy()
    for r in rims(f):
        q=v[r]
        for _ in range(calm if len(r)>60 else 14):q=q*.4+(np.roll(q,1,0)+np.roll(q,-1,0))*.3
        v[r]=q
    d=dict(v=v,f=f,uv=uv[g],t=V[u].copy(),w=np.zeros((len(v),17)))
    if cls is not None:
        k=np.zeros((len(v),10));np.add.at(k,(f.ravel(),np.repeat(cls[g],3)),1);d["c"]=k.argmax(1)
    return d
def boxfit(q,lo,hi):
    a,b=q.min(0),q.max(0);return lo+(q-a)/(b-a)*(hi-lo)
def stand():
    P,N,U,I,T,V_,J_f,C,L,c,M_=cut();uv=U[I];V=V_;J=J_f
    k="g";M,t=bones_g();Wb=BW[np.unique(BF)];Mb=np.einsum("ij,jkl->ikl",Wb,M);tb=Wb@t;BT=np.linalg.solve(Mb,(BV[np.unique(BF)]-tb)[...,None])[...,0];S={}
    def worn(d,fix):
        W=near_bones(d["v"],BT,Wb);A=ring_of(d["f"],len(d["v"]));W=fix(W,d["v"]);W=soften(W,A,10);W/=W.sum(1)[:,None];d["w"]=W;m=np.einsum("ij,jkl->ikl",W,M);d["v"]=np.einsum("nij,nj->ni",m,d["v"])+W@t;return d
    j=piece(J,V,uv,L==0);v=j["v"];z=v[:,2];hem=np.mean([np.quantile(v[(abs(v[:,0])<.25)&(v[:,1]*s_>.05),2],.002) for s_ in(-1,1)]);f_=(1.27-HEMT[k])/(1.27-hem);d=np.maximum(0,1.30-z);d=np.where(d<.06,d*d/.12,d-.03);v[:,2]-=np.where((abs(v[:,0])<.34)&(z<1.30),d,0)*(f_-1);print("hem",hem.round(3),"longer",round(f_,3))
    def arms(W,v):
        for s in "LR":W[:,ix("fore."+s)]+=W[:,ix("hand."+s)];W[:,ix("hand."+s)]=0
        return W
    S["jersey"]=worn(j,arms)
    def legs(W,v):
        for s in "LR":W[:,ix("shin."+s)]+=W[:,ix("foot."+s)];W[:,ix("foot."+s)]=0
        return W
    S["pants"]=worn(piece(J,V,uv,L==1,None,70),legs)
    def head(W,v):
        h=step(1.535,1.61,v[:,2]);lowest=step(1.56,1.52,v[:,2])[:,None];W=W*(1-lowest);W[:,ix('chest')]+=lowest[:,0];W=W*(1-h)[:,None];W[:,ix("head")]+=h;return W
    h=piece(J,V,uv,(L>=6)&(L<=8),L);S["head"]=worn(h,lambda W,v:np.where((h["c"]!=6)[:,None]&(v[:,1]<.10)[:,None],np.eye(17)[ix("head")],head(W,v)))
    # ---- pads: the old pad's box in the frame of the shin
    oV=lambda n,x:OLD[f"{x}_{n}_v"];names={k_.split("_",1)[1][:-2]:k_.split("_")[0] for k_ in OLD if k_.endswith("_v")};o=lambda n:OLD[f"{names[n]}_{n}_v"]
    up=unit(V3(-.235,-.085,1.));xs_=unit(X-up*(X@up));F=np.stack([xs_,np.cross(up,xs_),up]);op=(o("Pad")-gd.an)@gd.LEG.T;print("old pad",op.min(0).round(3),op.max(0).round(3))
    g=(L==2);both_={}
    for s,si in(("L",1),("R",-1)):
        p=piece(J,V,uv,g&(c[:,0]*si>0));q=(p["v"]*V3(si,1,1))@F.T;lo,hi=q.min(0),q.max(0);a,b=op.min(0),op.max(0)
        if s=="L":print("new pad",(hi-lo).round(3),"old",(b-a).round(3))
        x=a[0]+(q[:,0]-lo[0])/(hi[0]-lo[0])*(b[0]-a[0]);z=a[2]+(q[:,2]-lo[2])/(hi[2]-lo[2])*(b[2]-a[2]);tz=p["v"][:,2];mid_=(tz>.38)&(tz<.55);fr=np.quantile(q[mid_,1],.01);y=-.171+(q[:,1]-fr)*PADD;front=step(.13,.03,q[:,1]-fr);y-=front*(FLARE*step(.30,.15,tz)+.030*np.exp(-((tz-.255)/.075)**2))
        p["v"]=(gd.an+np.c_[x,y,z]@gd.LEG)*V3(si,1,1);p["w"][:,ix("shin."+s)]=1;both_[s]=p
    S["pad"]=join(both_["L"],both_["R"])
    # ---- blocker and trapper, in the frame of the hand
    ot=gd.KG(o("Trapper"));og=ot[ot[:,0]>-.03];p=piece(J,V,uv,L==5);v=p["v"];q=np.c_[v[:,0],v[:,2],-v[:,1]];gl=q[:,0]>.70;a,b=q[gl].min(0),q[gl].max(0);oa,ob=og.min(0),og.max(0);print("trapper new",(b-a).round(3),"old",((ob-oa)*gd.GK).round(3));s_=TRAPS;q=(oa+ob)/2*gd.GK+(q-(a+b)/2)*s_+V3(*TRAPO);p["v"]=wr+q@gd.Mh;p["w"][:,ix("hand.L")]=1;S["trapper"]=p
    ob_=gd.KG(o("Blocker")*MIR)*gd.GK;p=piece(J,V,uv,L==4);v=p["v"]*MIR;q=np.c_[v[:,0],-(v[:,2]-1.42),v[:,1]];a,b=q.min(0),q.max(0);oa,ob=ob_.min(0),ob_.max(0);print("blocker new",(b-a).round(3),"old",oa.round(3),ob.round(3))
    r=q.copy();r[:,0]=oa[0]+(q[:,0]-a[0])/(b[0]-a[0])*(ob[0]-oa[0]);r[:,1]=(oa[1]+ob[1])/2+(q[:,1]-(a[1]+b[1])/2)*(ob[1]-oa[1])/(b[1]-a[1])*1.02;r[:,2]=BLO+(q[:,2]-a[2])*BLT;p["v"]=(wr+r@gd.Mh)*MIR;p["w"][:,ix("hand.R")]=1;S["blocker"]=p
    for n,p in S.items():
        a=p["v"][p["f"]];n_=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);b=p["t"][p["f"]];vol=lambda a:np.einsum("ni,ni->",a[:,0]-a.mean((0,1)),np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))
        if vol(a)<0:p["f"]=p["f"][:,::-1];p["uv"]=p["uv"][:,::-1];print("   turned",n)
    return S,T
V3=lambda *a:np.array(a,float)
FLARE=.075;PADD=1.0;TRAPS=1.04;TRAPO=(0,0,.0);BLO=-.118;BLT=.50
def join(a,b):return {k:(np.r_[a[k],b[k]] if k!="f" else np.r_[a[k],b[k]+len(a["v"])]) for k in a}
def bones_g():
    import trip
    T=joints("g");T["foot.L"]=V3(.345,.055,.165);T["foot.R"]=T["foot.L"]*MIR;T["shin.L"]=V3(.215,-.005,.60);T["shin.R"]=T["shin.L"]*MIR;T["thigh.L"]=V3(.115,0,.955);T["thigh.R"]=T["thigh.L"]*MIR;M=np.zeros((17,3,3));t=np.zeros((17,3));J_=trip.J_
    for i,b in enumerate(BN):
        a,_,s=b.partition(".");F=-Y
        if b in("hips","head","neck"):R=np.eye(3)
        elif b in("spine","chest"):q={"spine":"chest","chest":"neck"}[b];u,w=T[q]-T[b],J_[q]-J_[b];A,B=frame_(u,F),frame_(w,F);R=B@np.diag([np.linalg.norm(w)/np.linalg.norm(u),1,1])@A.T
        elif a=="hand":R=frame_((J_[b]-J_["fore."+s]),F)@frame_((T[b]-T["fore."+s])*V3(1,0,0),F).T
        elif a=="foot":R=np.eye(3)
        else:q=SIDE[a]+"."+s;u,w=T[q]-T[b],J_[q]-J_[b];R=frame_(w,F)@np.diag([np.linalg.norm(w)/np.linalg.norm(u),1,1])@frame_(u,F).T
        M[i]=R;t[i]=J_[b]-R@T[b]
    return M,t
if __name__=="__main__":
    from look import *
    S,T=stand();np.savez("v/tripo/g_rest.npz",**{f"{n}_{q}":x for n,d in S.items() for q,x in d.items()},tex=T)
    X_=np.concatenate([d["v"][d["f"]] for d in S.values()]);UV=np.concatenate([d["uv"] for d in S.values()]);C=(T,UV);O=np.concatenate([OLD[k][OLD[k[:-1]+"t"]] for k in OLD if k.endswith("_v") and not k.startswith("99")]);oc=np.full((len(O),3),170.)
    names=[k for k in OLD if k.endswith("_v")];hard=[k for k in names if any(x in k for x in("Holder","Steel","Boot","Glove","Guard","Stick"))];Hd=np.concatenate([OLD[k][OLD[k[:-1]+"t"]] for k in hard]);ims=[]
    Xa=np.r_[X_,Hd];col=np.r_[np.zeros((len(X_),3)),np.full((len(Hd),3),150.)];uvm=T[np.clip((UV.mean(1)[:,1]*2048).astype(int),0,2047),np.clip((UV.mean(1)[:,0]*2048).astype(int),0,2047)].astype(float);col[:len(X_)]=uvm
    for az,el_ in((0,5),(40,5),(90,5),(180,5),(-40,5)):ims.append(look(Xa,col,az,el_,(0,-.1,.9),1.95,(520,520)))
    for az,el_ in((0,5),(40,5),(90,5),(180,5),(-40,5)):ims.append(look(O,oc,az,el_,(0,-.1,.9),1.95,(520,520)))
    sheet(ims,5,"v/tripo/gk_f.png")
