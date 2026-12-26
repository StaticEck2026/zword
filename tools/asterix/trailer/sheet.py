"sheet.py OUT ROOMS... : the best two runs of each room, six moments each"
import json,subprocess,sys,os,numpy as np;from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor as E
P=np.array([[(i&3)*85,(i>>2&3)*85,(i>>4&3)*85] for i in range(256)],"u1")
def raw(q,*x,n=330):
    f="v%d_%s_%d_%s"%(os.getpid(),q["r"],hash(q["s"])%99999,len(x));t=f+"t"
    subprocess.run(["./ht",q["r"],str(q["x"]),str(q["y"]),str(q["p"]),str(n),f,q["s"],"free","lives:3",*x],capture_output=True,env=dict(os.environ,TRACE=t,ROOMS="rooms.bin"))
    a=np.fromfile(f,"u1").reshape(-1,180,320);b=np.fromfile(t,"u1").reshape(-1,64);os.remove(f);os.remove(t)
    m=int(q["r"].split(".")[1]);k=int(np.flatnonzero((b[:,0]==3)&(b[:,2]==m))[q["i"]]);return a,k
if __name__=="__main__":
    J=[(r,k,q) for r in sys.argv[2:] if os.path.exists("best_%s.json"%r) for k,q in enumerate(json.load(open("best_%s.json"%r))[:2])]
    def one(j):
        r,k,q=j;a,i=raw(q);m=Image.fromarray(np.hstack([P[a[min(len(a)-1,i+d)]] for d in range(0,200,36)]));ImageDraw.Draw(m).text((2,22),"%s/%d z%.1f p%d"%(r,k,q["z"],q["p"]),fill="white",stroke_width=2,stroke_fill="black");return m
    with E(2) as X:L=list(X.map(one,J))
    C=Image.new("RGB",(1920,180*len(L)))
    for i,m in enumerate(L):C.paste(m,(0,180*i))
    C.save(sys.argv[1]);print(C.size)
