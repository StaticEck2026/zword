# stands still for a while, then the found run: hdstand.py RUN WAIT
import sys,pickle,zlib
from hdcommon import *
s=boot();R=s.ram;pl,h,x=pickle.load(open("../hd/%s.pkl"%sys.argv[1],"rb"));restore(s);enter(s,0,1,0x30,0x80,pl);s.fast(30,0);s.l.setbp((C.c_uint32*2)(0xff5635,0xff1ca6),2);out=[];e0=int(R[0x9a])
for a,n in [(0,int(sys.argv[2]))]+h+[(0,30)]:
    for k in range(n):
        s.bps();s.fast(1,a if k<n-3 or a==0 else a&~B2);e=s.bps();out.append((R.tobytes(),zlib.compress(s.vram.tobytes(),1),s.cram.tobytes(),s.vr.tobytes(),[int(q["ix"]) for q in e if int(q["pc"])==0x5635]))
X=int(R[0x71])+256*int(R[0x72])+int(R[0x20d]);print(sys.argv[1:],"reaches",X,"of",x,"energy",int(R[0x9a]),"lives",int(R[0x9d]),"room",int(R[0x92]))
pickle.dump(out,open("../hd/rec_s%s_%s.pkl"%(sys.argv[1],sys.argv[2]),"wb"))
