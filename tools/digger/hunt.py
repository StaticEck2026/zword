# lets the game play from many places in every cave and collects a picture of each figure: v/h/<kind+table>_<cave>
import subprocess,os,sys,random,glob;import numpy as np;from PIL import Image
from concurrent.futures import ThreadPoolExecutor
D="v/hw";os.makedirs(D,exist_ok=True)
if not os.path.exists(D+"/v"):os.symlink("..",D+"/v") if 0 else os.symlink(os.path.abspath("v"),D+"/v")
def run(a):
    k,x,y,seed=a;r=random.Random(seed);s=[];f=55
    while f<700:s.append("%d:%s"%(f,r.choice(("r","l","ra","la","rb","lb","db","u","d","a","b","s","ub",""))));f+=r.choice((8,20,40,70))
    try:subprocess.run([os.path.abspath("rs/target/release/bench"),"play",str(k),"%d,%d"%(x,y),"0: "+" ".join(s),"700"],cwd=D,env=dict(os.environ,HUNT="1",GIVE=str(seed%4)),timeout=20,capture_output=True)
    except subprocess.TimeoutExpired:pass
r=random.Random(int(sys.argv[1]));J=[]
for k in range(9):
    for i in range(int(sys.argv[2])):J.append((k,r.randrange(3,60)*16,r.randrange(2,60)*16,r.randrange(1<<30)))
with ThreadPoolExecutor(4) as p:list(p.map(run,J))
F=sorted(glob.glob("v/h/*[0-9]"));print(len(F),"figures",len({os.path.basename(f)[:5] for f in F}))
