import sys,os,subprocess,numpy as np;sys.path.insert(0,"tr");from PIL import Image
from keep import run
env={"K":"23"};R=run(env);g=[int(b[0]) for a,b in zip(R,R[1:]) if int(b[1])==8 and int(a[1])==7][:1];print(g);h=[]
for n in(0,1):
    b=subprocess.run(["rs/target/release/blades_bench","426x266","tr/z","0:S 700:",",".join(str(g[0]+o) for o in range(-12,180,24))],env=dict(os.environ,KNEAR=str(n),**env),stdout=subprocess.PIPE).stdout
    m=len(range(-12,180,24));h.append(np.concatenate(list(np.frombuffer(b[:m*96*72*3],"u1").reshape(m,72,96,3)),1)[:,:96*7])
I=np.concatenate(h);Image.fromarray(I).resize((I.shape[1]*3,I.shape[0]*3),0).save("v/s2.png")
