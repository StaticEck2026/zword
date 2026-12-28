import subprocess,random,sys,os,time
from concurrent.futures import ThreadPoolExecutor as T
# random buttons with every picture drawn: no crash allowed; rnd.py FIRST COUNT PICTURES
a,n,N=map(int,sys.argv[1:4])
def run(k):
    r=random.Random(k);s="0:S 700:";f=2200
    while f<N:s+=" %d:%s"%(f,"".join(r.sample("lruaBdb"[:],r.randint(0,3))).replace("b","B"));f+=r.randint(5,60)
    t=time.time();p=subprocess.run(["rs/target/release/blades_bench",["426x240","384x288","512x240","426x266"][k%4],"v/r%d"%k,s,str(N)],env=dict(os.environ,EV="1"),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    e=[l.split()[2] for l in p.stdout.splitlines() if l[:2]=="e "];return k,p.returncode,round(time.time()-t,1),{x:e.count(x) for x in sorted(set(e))},p.stderr[-300:]
with T(4) as t:
    for r in t.map(run,range(a,a+n)):print(*r)
