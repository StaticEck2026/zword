"is Mickey seen in every picture of a clip, and unhurt?"
import json,subprocess,numpy as np,plan
from make import MORE
def tr(q,n):
    w=q["r"] if q.get("x") is None else "%s@%s@%s"%(q["r"],q["x"],q["y"]);s=q["s"];m=MORE
    if q["r"]=="boss:5" and not q.get("real"):s="0x640,"+s;m=MORE+["log","poke:200:23f:80"]
    subprocess.run(["./ht",w,str(n),"-",s,*m,"plain","trace:q"],capture_output=True);return np.fromfile("q","u1").reshape(-1,64).astype(int)
def rep(name,q,a,n):
    b=tr(q,a+n)[a:a+n];print("%-7s"%name,"+1:",sorted(set(b[:,17].tolist())),"unseen",int((b[:,17]&1==0).sum()),"power",b[0,3],b[-1,3],"hurt at",np.flatnonzero((b[:,14]==0xa1)|(b[:,14]==0xaa)).tolist(),"y",b[:,27].min(),b[:,27].max())
if __name__=="__main__":
    B=plan.best
    rep("0.3/0",B("0.3/0"),B("0.3/0")["i"]-90,362)
    for c,d,n in(("1.3/0",0,112),("2.1/0",0,112),("3.6/1",0,112),("4.1/0",0,112),("4.2/0",0,112),("5.4/0",20,112),("3.0/1",0,112),("1.0/1",20,50),("0.1/1",60,40),("3.5/0",20,40),("2.2/0",10,40),("4.4/0",40,40),("5.6/0",20,40),("b0/1",5,80),("b1/1",5,80),("b2/1",5,80),("b3/0",5,80),("b4/0",5,80)):rep(c,B(c),B(c)["i"]+d,n)
    q=B("b5/0")
    for a in(1186,q["i"]+3):rep("b5 %d"%a,q,a,80)
    d=B("d/0");rep("dragon",d,d["i"],80)
