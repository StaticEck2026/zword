import sys,os;W=os.path.abspath("../w");os.chdir(W);sys.path.insert(0,W);from shots import *
s=SMS();last=None;D={};pl=None
for f in range(6300):
    s.fast(1)
    if f>5200:
        n=bytes(s.vram[0x3800+16*64:0x3800+24*64]);c=bytes(s.cram[:16])
        if n!=last:
            D.setdefault(n,len(D));print(f,"soldiers",D[n]);last=n
        if c!=pl:print(f," ".join("%02x"%x for x in c[:16]));pl=c
import numpy as np
for n,i in D.items():a=np.frombuffer(n,"u1").reshape(8,32,2);print(i);print((a[...,0].astype(int)|(a[...,1].astype(int)<<8))[:,:8])
