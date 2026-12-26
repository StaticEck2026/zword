# how often the original needs more than one picture for a step: lag.py JOB OF SEED SECONDS
import sys,time,collections
import ctypes as C,shutil
_c=shutil.copy
shutil.copy=lambda a,b:_c(a.replace("libsms","libsmslag") if a.endswith("libsms.so") else a,b)
from jobs import *
job,of,SD,T=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);t0=time.time()
s=boot();b=s.save();R=s.ram;J=[j for j in alljobs(SD) if j[0] in "zor"];tot=collections.Counter();lag=collections.Counter();n=0
of_=s.fast
def fast(m=1,pad=0):
    for i in range(m):
        # 0xc061 still set when the picture ends: the step was finished in time
        of_(1,pad);k=(int(R[0x90]),int(R[0x92]))
        if R[0x60]==3:
            tot[k]+=1
            if s.l.lagged():lag[k]+=1
    return s
s.fast=fast
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-t0>T:break
    s.load(b);restore(s);play(s,j,random.Random(k));n+=1
import pickle;pickle.dump((tot,lag),open("lag%d.pkl"%job,"wb"));print(job,n,sum(tot.values()),sum(lag.values()),[(k,lag[k],tot[k]) for k,_ in lag.most_common(8)])
