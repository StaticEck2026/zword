# who reads which data: rdp.py JOB OF SEED SECONDS -> rdp/JOB.npy
import sys,time,os
from jobs import *
import numpy as np
job,of,SD,T=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);t0=time.time();os.makedirs("rdp",exist_ok=True)
A=np.zeros(0x80000,"u4")
s=SMS();s.fast(3000 if job%3 else 9000,0)
A=s.rdpc.copy();s=boot();b=s.save();J=alljobs(SD);J=[j for j in J if j[0]=="s"]+[j for j in J if j[0]!="s"];n=0
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-t0>T:break
    s.load(b);restore(s);play(s,j,random.Random(k));n+=1
r=s.rdpc;A=np.where(A==0,r,A);np.save("rdp/%d.npy"%job,A);c=np.array(s.cov);np.save("rdp/c%d.npy"%job,c);print(job,n,(A>0).sum())
