import pickle,glob,sys
from z2c import *
R=[pickle.load(open(f,"rb")) for f in glob.glob("cmpr?*_*.pkl")]
t=sum(r[0] for r in R);o=sum(r[1] for r in R);k=sum(r[2] for r in R)
bad=[i for i in range(len(E_)) if t[i]!=o[i]]
print("routines",len(E_),"tested",(t>0).sum(),"all equal",((t>0)&(t==o)).sum(),"comparisons",t.sum(),"equal",o.sum(),"skipped only",((t==0)&(k>0)).sum(),"never reached",((t==0)&(k==0)).sum())
bad.sort(key=lambda i:len(BODY[E_[i]]))
for i in bad[:40]:print(nm(E_[i]),"%x"%E_[i],t[i],o[i],next(r[3][i] for r in R if r[3][i])[:120])
print("not finishing:",[nm(E_[i]) for i in range(len(E_)) if t[i]==0 and k[i]])
if len(sys.argv)>1:print("never:",[nm(E_[i]) for i in range(len(E_)) if t[i]==0 and k[i]==0])
