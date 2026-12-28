
import sys,os,subprocess,collections,numpy as np
N="ready butterfly kick glove blocker stick stretch stack smother poke hold pass".split()
def lab(kind,n=60000):
    e=dict(os.environ,KEEP="1",LAB=str(kind));o=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z","0:S 700:",str(n)],env=e,stdout=subprocess.PIPE,text=True).stdout
    S=[];cur=None;ph=7;hit=0
    for l in o.splitlines():
        if l[:5]=="shot ":cur=dict(zip(("f","x","y","aim","v","z"),map(float,l.split()[1:])),r="miss",k="-",d=0);S.append(cur);continue
        if l[:2]!="k " or cur is None:continue
        q=l[2:].replace("|","").split();p=int(q[1])
        if cur["r"]=="miss":
            if int(q[24])==10:cur["r"]="save";cur["k"]=N[int(q[19])];cur["held"]=int(q[2])<128
            elif p==8:cur["r"]="goal";cur["k"]=N[int(q[19])];cur["d"]=float(q[8-2+0]) if 0 else 0
        ph=p
    g=[s for s in S if s["r"]!="miss"];sv=[s for s in g if s["r"]=="save"];print("kind",kind,"shots",len(S),"on goal",len(g),"stopped %.1f%%"%(100*len(sv)/max(1,len(g))),"held %d"%sum(s["held"] for s in sv),"with",dict(collections.Counter(s["k"] for s in sv)),"beaten in",dict(collections.Counter(s["k"] for s in g if s["r"]=="goal")))
    for nm,f in(("far",lambda s:735-s["x"]>110),("mid",lambda s:60<735-s["x"]<=110),("near",lambda s:735-s["x"]<=60),("corner",lambda s:abs(s["aim"]-147)>6.5),("middle",lambda s:abs(s["aim"]-147)<4),("low",lambda s:s["z"]<4),("belly",lambda s:4<=s["z"]<13),("high",lambda s:s["z"]>=13)):
        q=[s for s in g if f(s)]
        if q:print("   %s %.0f%% of %d"%(nm,100*np.mean([s["r"]=="save" for s in q]),len(q)),end="")
    print()
if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor as T
    with T(3) as t:list(t.map(lab,(1,2,3)))
