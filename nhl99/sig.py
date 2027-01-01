# libultra: functions of Revenge with a known name that are found here (address parts masked)
import struct,importlib.util,sys,os
def load(d,n):
    sys.path.insert(0,d); 
    for k in ('mips','natives','sweep'): sys.modules.pop(k,None)
    import mips,natives; sys.path.pop(0); return mips,natives
W=os.path.abspath('../wr')
m1,n1=load(W,'a'); N=n1.N; R=struct.unpack('>%dI'%(len(m1.D)//4),m1.D[:len(m1.D)//4*4])
def mask(x):
    o=x>>26
    if o in(2,3): return o<<26
    if o in(15,9,8,13) or 32<=o<64: return x&0xffff0000
    return x
b0=m1.SEG['m']
C=open('code.bin','rb').read()[:0x91030]; w=[mask(x) for x in struct.unpack('>%dI'%(len(C)//4),C)]; wb=struct.pack('>%dI'%len(w),*w)
import re
for a,nm in sorted(N.items()):
    f=m1.func(a,'m'); n=len(f); o=(a-b0[0]+b0[1])//4; s=[mask(x) for x in R[o:o+n]]
    for L in (n,min(n,16),min(n,10)):
        k=struct.pack('>%dI'%L,*s[:L]); h=[0x800053d0+i.start() for i in re.finditer(re.escape(k),wb) if i.start()%4==0]
        if h: break
    print('%x %-16s len %d/%d: %s'%(a,nm,L,n,' '.join('%x'%x for x in h[:5])))
