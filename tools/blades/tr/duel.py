"""how fights end: level, seed -> winner, pictures, life left, how often held / shirts pulled. The left man presses like somebody who knows the buttons a little."""
import subprocess,random,sys,os,re
from concurrent.futures import ThreadPoolExecutor as T
D=os.path.dirname(os.path.abspath(__file__))+"/../"
def one(a):
    lv,s=a;r=random.Random(s);t=50;w=["0:"]
    while t<6000:
        k=r.choice(["b","b","rb","rb","db","ub","r","r","a","da","ab","a","l"]);n=r.randint(3,6) if "b" in k or k in "a" and r.random()<.6 else r.randint(10,24);w+=["%d:%s"%(t,k),"%d:"%(t+n)];t+=n+r.randint(4,16)
    E=dict(os.environ,BOT="2",SHIFT="1",BRAWL="1",FIGHT=" ".join(w),CPU="1");p=subprocess.run([D+"rs/target/release/blades_bench","256x240",D+"v/zz_","0:S 700:","5600","3724:28=%x"%lv],env=E,capture_output=True,text=True).stdout
    q=[l for l in p.split("\n") if l.startswith("b ")]
    if not q:return lv,s,None
    A=[[int(v) for v in re.findall(r"^b (\d+) (\d+) \| (\d+) (\d+) \S+ (\d+) \| (\d+) (\d+) \S+ (\d+)",l)[0]] for l in q]
    e=next((a for a in A if a[4]==0 or a[7]==0),None);held=sum(1 for a,b in zip(A,A[1:]) if a[2]!=15 and b[2]==15 and a[2]!=16);over=[sum(1 for a,b in zip(A,A[1:]) if a[c]!=18 and b[c]==18) for c in(5,2)]
    return lv,s,("left" if e[7]==0 else "right",e[1],e[4],e[7],held,over,len(A)) if e else ("-",A[-1])
with T(4) as ex:
    for r in ex.map(one,[(l,s) for l in range(3) for s in range(int(sys.argv[1]))]):print(*r,flush=True)
