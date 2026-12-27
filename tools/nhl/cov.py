import pickle,glob
from parts import *
done=set()
for p in glob.glob("out/cov*.pkl"):
    for a,n in pickle.load(open(p,"rb")):
        x=a
        while x<a+n and x in ins:done.add(x);x+=ins[x][0]
rest=sorted(a for a in reach if a not in done and not(0x1a1e4>a>0x1a0c0) )
print("tested %d of %d"%(len(done&reach),len(reach)))
runs=[];p=None
for a in rest:
    if p is not None and a-p<14:runs[-1][1]=a;runs[-1][2]+=1
    else:runs.append([a,a,1])
    p=a
runs.sort(key=lambda r:-r[2])
print(" ".join("%x-%x:%d"%tuple(r) for r in runs[:70]))
