import sys
from gen import *
seed();follow()
print('nodes',len(S),'entries',len(entries),'bad',len(bad))
for k,v in bad.most_common(60):print(' ',k,v)
# everything the reference program executed must be reached
import glob
P=sorted((p,n) for n,p in POS.items())
miss=collections.OrderedDict();seen=0
off={}
for n in S:off.setdefault((n[0],(n[1]-BASE[n[0]])*16+n[2]),set()).add(n)
for f in glob.glob(B+'w/*.cov'):
    for l in open(f):
        x=l.split()
        if x[0]!='I' or x[1]!='1':continue
        t=int(x[2],16)
        u=max((p,n) for p,n in P if p<=t)[1];o=t-POS[u];seen+=1
        if (u,o) not in off:miss[(u,o,int(x[3],16),int(x[4],16))]=x[5]
print('executed',seen,'not reached',len(miss));last=None
for k in sorted(miss):
    if last and k[0]==last[0] and 0<k[1]-last[1]<16:last=k;continue
    last=k;print('  %d %04x %04x   # %x %s'%(k[0],k[2],k[3],k[1],miss[k]))
