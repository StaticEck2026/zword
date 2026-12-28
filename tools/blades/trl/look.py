"look.py OUT COLUMNS name:first:step:count ...   e.g. b22:2540:20:12 (b=BOT, digit, shift); pictures of 480x270"
import subprocess,os,sys,numpy as np;from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
def shots(name,fr,keys="0:S 700:",poke=(),**env):
    e=dict(os.environ,Z="1",**env)
    if name[0]=="b":e.update(BOT=name[1],SHIFT=name[2:])
    b=subprocess.run(["rs/target/release/blades_bench","480x270","-",keys,",".join(map(str,fr)),*poke],env=e,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE).stdout
    A=list(np.frombuffer(b[:len(b)//388800*388800],"u1").reshape(-1,270,480,3));return A+[A[-1]*0]*(len(fr)-len(A))
if __name__=="__main__":
    n=int(sys.argv[2])
    def one(q):
        a,f,s,c=q.split(":");return shots(a,[int(f)+int(s)*i for i in range(int(c))])
    with T(4) as t:A=sum(t.map(one,sys.argv[3:]),[])
    while len(A)%n:A.append(A[-1]*0)
    Image.fromarray(np.concatenate([np.concatenate(A[i:i+n],1) for i in range(0,len(A),n)])).save(sys.argv[1])
