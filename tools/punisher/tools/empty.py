import sys,zlib,collections
sys.path.insert(0,'./tools')
import survey
from concurrent.futures import ProcessPoolExecutor as Ex
I=survey.I
def again():I.f=open(I.f.name,"rb",buffering=0)
def one(q):
    C=collections.Counter();ex=[]
    for n,o,s,p in survey.entries(q)[0]:
        d=I.read(q,o,p); z=d.count(0)==len(d) and p>0; x=n.rsplit('.',1)[-1].lower()
        C[x,'empty' if z else 'there']+=1; C[x,'bytes empty' if z else 'bytes there']+=p
        if z and len(ex)<3: ex.append(n)
    return q,C,ex
if __name__=='__main__':
    T=collections.Counter()
    with Ex(4,initializer=again) as X:
        for q,C,ex in X.map(one,[q for q in I.files if q.endswith('.VPP')]):
            T+=C
            if ex: print(q[17:],sum(v for k,v in C.items() if k[1]=='empty'),'of',sum(v for k,v in C.items() if k[1] in('empty','there')),ex)
    for k,v in sorted(T.items()): print(k,v)
