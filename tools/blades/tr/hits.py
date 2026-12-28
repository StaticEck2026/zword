
import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor as T
N=int(sys.argv[1]);bot=sys.argv[2];lim=int(sys.argv[3]) if len(sys.argv)>3 else 4
def run(k):return subprocess.run(["rs/target/release/blades_bench","426x240","v/h%d"%k,"0:S 700:",str(N)],env=dict(os.environ,EV="1",BOT=bot,SHIFT=str(k)),stdout=subprocess.PIPE,text=True).stdout
C={};F=[];B=[];G=0
with T(4) as t:
    for o in t.map(run,range(lim)):
        for l in o.splitlines():
            v=l.split()
            if v and v[0]=="e":
                k=int(v[2]);C[k]=C.get(k,0)+1
                if k in(1,3) and v[-1]=="3":F.append(float(v[7]))
                if k==2 and float(v[6])>15.5:G+=1
                if k==1:B.append(float(v[7]))
n="? BODY PUCK MAN_OUT PUCK_OUT RING OVER CHECK".split();print(bot,round(N*lim/3606,1),"min",{n[k]:c for k,c in sorted(C.items())},"fallen into boards",sorted(F,reverse=True)[:30],"puck on glass",G,"hits>2.6:",sum(b>2.6 for b in B),">3.4:",sum(b>3.4 for b in B))
