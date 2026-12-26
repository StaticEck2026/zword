# plays a found run and keeps what every picture shows: hdrec.py RUN
import sys,pickle
from hdcommon import *
s=boot();R=s.ram;pl,h,x=pickle.load(open("../hd/%s.pkl"%sys.argv[1],"rb"));restore(s);enter(s,0,1,0x30,0x80,pl);s.fast(30,0)
s.l.setbp((C.c_uint32*2)(0xff5635,0xff1ca6),2);out=[]
print("list start",0x1ca6)
for a,n in h+[(0,30)]:
    for k in range(n):
        s.bps();s.fast(1,a if k<n-3 else a&~B2);e=s.bps()
        ix=[int(q["ix"]) for q in e if int(q["pc"])==0x5635]
        out.append((R.tobytes(),s.vram.tobytes() if len(out)%1==0 else None,s.cram.tobytes(),s.vr.tobytes(),ix))
import zlib
pickle.dump([(o[0],zlib.compress(o[1],1),*o[2:]) for o in out],open("../hd/rec_%s.pkl"%sys.argv[1],"wb"));print(len(out),[len(o[4]) for o in out[:12]],[hex(i) for i in out[40][4]])
