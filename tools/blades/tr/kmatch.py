
import sys,os,subprocess,numpy as np;from PIL import Image
from keep import run,N
# pictures of the saves in a match: kmatch.py K OUT ZOOM [kinds]
k=sys.argv[1];env={"K":k} if k[0]!="c" else {"BOT":"2","SHIFT":k[1:]};R=run(env);want=sys.argv[4:];ev=[];last=-99
for a,b in zip(R,R[1:]):
    for n in(0,1):
        o=13+6*n
        if a[o]!=b[o] and int(b[o]) and N[int(b[o])] in want and int(b[1])==7 and int(b[0])-last>70:ev.append((int(b[0]),n,N[int(b[o])]));last=int(b[0])
seen={};ev=[e for e in ev if seen.setdefault((e[1],e[2]),0)<int(os.environ.get("EACH",1)) and not seen.__setitem__((e[1],e[2]),seen[(e[1],e[2])]+1)][:int(os.environ.get("MAX",6))]
off=list(range(-6,60,int(os.environ.get("STEP",7))))[:9];z=int(sys.argv[3]);rows=[]
for f,n,kd in ev:
    e=dict(os.environ,KNEAR=str(n),**env);b=subprocess.run(["rs/target/release/blades_bench","426x266","tr/z","0:S 700:",",".join(str(f+o) for o in off)],env=e,stdout=subprocess.PIPE).stdout
    A=np.frombuffer(b[:len(off)*96*72*3],"u1").reshape(len(off),72,96,3);rows.append(np.concatenate(list(A),1));print(f,"left" if n==0 else "right",kd)
I=np.concatenate(rows);Image.fromarray(I).resize((I.shape[1]*z,I.shape[0]*z),0).save(sys.argv[2])
