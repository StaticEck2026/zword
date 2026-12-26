# sound: Rust synth beside psg.c (checked against mednafen before), with the music of the game
import os;os.environ["CMPLIB"]="libcmpr"
import sms,ctypes as C,numpy as np,random
from sms import *
s=SMS();p=C.CDLL("./libpsg.so");p.reset();r=C.CDLL("./libcmpr.so");R=48000;ph=C.c_double(0)
A=[];B=[];rnd=random.Random(3);pos=0;fs=R/59.9227
import wave
for f in range(3600):
    s.run(1,(B1 if f%50<3 else rnd.choice([0,RIGHT,RIGHT|B1])if f>1500 else 0))
    L=s.psg();n=int((f+1)*fs)-pos;pos+=n
    for e in L["v"]:p.wr(int(e));r.rs_synth(int(e),0,None,C.c_double(R))
    a=np.zeros(n,"i2");p.gen(a.ctypes.data_as(C.c_void_p),n,C.byref(ph),C.c_double(3579545.0),C.c_double(R));A.append(a)
    b=np.zeros(n,"f4");r.rs_synth(-1,n,b.ctypes.data_as(C.c_void_p),C.c_double(R));B.append(b)
A=np.concatenate(A).astype(float)/6500;B=np.concatenate(B)/.2
print("samples",len(A),"loudest",abs(A).max(),abs(B).max()*.2,"largest difference",abs(A-B).max(),"correlation",np.corrcoef(A,B)[0,1])
