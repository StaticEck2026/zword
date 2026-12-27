import subprocess,os,sys,random,shutil
from concurrent.futures import ThreadPoolExecutor
def run(i):
    r=random.Random(i);k=r.randrange(8);s=[];f=60
    while f<900:s.append("%d:%s"%(f,r.choice(("r","r","ra","rb","b","l","db"))));f+=r.choice((15,30,60))
    d="v/act%d"%(10+i%4);d="v/l%d"%i;os.makedirs(d+"/v",exist_ok=True)
    o=subprocess.run([os.path.abspath("rs/target/release/bench"),"play",str(k),"-","0: "+" ".join(s),"900"],cwd=d,env=dict(os.environ,LADDER="1",SLIDE="1",GIVE="1"),timeout=20,capture_output=True,text=True).stdout
    if "ladder" in o:
        n=int(o.split()[1]);print(i,k,n,sorted(os.listdir(d+"/v"))[:3])
with ThreadPoolExecutor(4) as p:list(p.map(run,range(int(sys.argv[1]),int(sys.argv[2]))))
