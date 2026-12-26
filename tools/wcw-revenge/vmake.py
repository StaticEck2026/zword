import json,zlib,base64,pickle
from lib import *
import glb
F0=549;blob=bytearray();dr=[]
for i in range(F0,7658):dr.append(len(blob));blob+=get(i)
dr.append(len(blob))
PT={};PL=[]
def pi(p):
    k=tuple(int(x) for x in p)
    if k not in PT:PT[k]=len(PL);PL.append(k)
    return PT[k]
def pp(P):return [[j,m,t,pi(p)] for j,m,t,p in P]
CO={};ch=[]
for c in CH:
    w=c["wid"];H=heads(w);b=body(w);sk=H[0][11];bk="%d_%d"%(b,sk)
    if bk not in CO:CO[bk]=[pp([x for x in wrestler(w,a,0) if x[0] not in(4,5,20)]) for a in range(ncost(b))]
    at=[]
    for k in range(4):
        a=attire(w,k);P=wrestler(w,a[0],a[1],15,a[2]);at.append((pp([x for x in P if x[0] not in(4,5,20)]),a[1]))
    hd=[pp([x for x in wrestler(w,attire(w,0)[0],h,15,attire(w,0)[2]) if x[0] in(4,5,20)]) for h in range(len(H))]
    # neck colour follows attire colour rarely; keep attire heads exact
    for k in range(4):
        a=attire(w,k);e=pp([x for x in wrestler(w,a[0],a[1],15,a[2]) if x[0] in(4,5,20)]);i=a[1] if a[1]<len(H) else 0
        if e!=hd[i]:hd.append(e);i=len(hd)-1
        at[k]=(at[k][0],i)
    ch.append(dict(n=c["name"] if c["slug"]!="eric-bischoff-managers" else "Eric Bischoff (manager)",g=c["group"],h=c["height"],w=c["weight"],s=round(bscale(w),6),bk=bk,at=[x[0] for x in at],ah=[x[1] for x in at],hd=hd,sh=list(c["sheet"]),x=[x for x in(c["m1"],c["m2"]) if 3641<=x<=7657]))
S=pickle.load(open("scenes.pkl","rb"));sc=[]
AN=["Monday Nitro","Souled Out","SuperBrawl","Bash at the Beach","Halloween Havoc","Starrcade","Truck (intro)","Sting bust 1 (intro)","Sting bust 2 (intro)"]
for kk,lab in(("a","Arena: "),("s","Entrance: ")):
    for k,(V,UV,C,TI,tx) in S[kk].items():
        if kk=="s" and k>5:lab=""
        V=np.asarray(V,float).copy();y=90 if kk=="a" else 0
        o=np.argsort(TI,kind="stable");V=V[o];UV=np.asarray(UV,float)[o];C=np.asarray(C,float)[o];T2=np.asarray(TI)[o]
        if (T2<0).any():tx=list(tx)+[(np.full((1,1,4),255,np.uint8),0,0)];T2=np.where(T2<0,len(tx)-1,T2);UV[T2==len(tx)-1]=0
        ts=[]
        for t in tx:ts.append([t[0].shape[1],t[0].shape[0],int(t[1]),int(t[2]),len(blob)]);blob+=np.ascontiguousarray(t[0]).tobytes()
        q=1
        if abs(V).max()>4000:q=4000/abs(V).max()
        off=len(blob);n=len(V)*3;vv=np.round(V.reshape(-1,3)*q*8).astype(">i2").view(np.uint8).reshape(n,6);uu=np.round(np.clip(UV.reshape(-1,2)*32,-32768,32767)).astype(">i2").view(np.uint8).reshape(n,4);cc=np.clip(np.round(C.reshape(-1,3)*255),0,255).astype(np.uint8);blob+=np.concatenate([vv,uu,cc],1).tobytes()
        sc.append(dict(n=lab+AN[k],o=off,n_=n,t=ts,ti=T2.tolist(),y=y))
for s in sc:s["name"]=s.pop("n")
J=dict(f0=F0,dir=dr,order=[int(x) for x in ORDER],par=PAR,rest=REST,pal=PL,ch=ch,co=CO,so=SO,pa={int(a):int(b) for a,b in PA.items()},jobs=[list(j) for j in jobs()],jn=[x.replace("r_","right ").replace("l_","left ") if x[:2] in("r_","l_") else x for x in glb.JN]+["hair"],sc=[dict(n=s["n_"],name=s["name"],o=s["o"],t=s["t"],ti=s["ti"],y=s["y"]) for s in sc])
e=lambda b:base64.b64encode(zlib.compress(b,9)).decode()
h=open("vtpl.html").read().replace("${s.n}</option>","${s.name}</option>").replace("c.at[cs].hd:c.at[0].hd","c.ah[cs]:c.ah[0]").replace("const seam=D0=>D0,SEAM","const SEAM").replace("return pv0(B)}const pv0=b=>b;","}")
h=h.replace("@@J@@",e(json.dumps(J,separators=(",",":")).encode())).replace("@@B@@",e(bytes(blob)))
import os;os.makedirs("out/viewer",exist_ok=True);open("out/viewer/revenge-viewer.html","w").write(h);print(len(h)/1e6,len(PL),len(blob)/1e6,len(CO),sum(map(len,CO.values())))
