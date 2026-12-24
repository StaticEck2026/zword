import sys;sys.path.insert(0,".")
from le import *;import os,glob,collections
from spr import mch
D=bytes(imgs[1]);B=0x50000;fx=dict(fix)
files={os.path.basename(f).upper():f for f in glob.glob("raw/*")}
names={k[:-4] for k in files if k.endswith(".MCH")}
def u(a,n=2,s=False): return int.from_bytes(D[a-B:a-B+n],"little",signed=s)
def lists():
    L=[];a=0
    while a<len(D)-12:
        if D[a+4:a+12].decode("latin1").strip().upper() in names and len(D[a+4:a+12].strip())>1:
            b,n=struct.unpack_from("<HH",D,a)
            if 0<n<64 and b<256:
                N=[D[a+4+8*i:a+12+8*i].decode("latin1").strip().upper() for i in range(n)]
                if all(x in names for x in N): L.append((B+a,b,N));a+=4+8*n;continue
        a+=1
    return L
if __name__=="__main__":
    L=lists();seen=collections.Counter()
    for a,b,N in L: print(hex(a),hex(b),len(N)," ".join(N));seen.update(N)
    print(len(seen),"missing",sorted(names-set(seen)))
    refs={}
    for l in open("code.asm"):
        for a,_,_ in L:
            if hex(a) in l: refs.setdefault(hex(a),[]).append(l.split()[0])
    print(refs)
