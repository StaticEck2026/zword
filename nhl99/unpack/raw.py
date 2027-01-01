import sys,os; sys.path[:0]=['un','.']
from big import *; import ref
fn=[f for f in dir(ref) if 'un' in f.lower() or 'ref' in f.lower() or 'dec' in f.lower()]; print(fn)
f=getattr(ref,fn[0]); d=open('rom/r.z64','rb').read(); k=0
for n,o,b in walk(d):
    if b[:2]==b'\x10\xfb':
        b=f(b); b=b[0] if isinstance(b,tuple) else b
    p='un/files/'+n; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(b); k+=1
print(k)
