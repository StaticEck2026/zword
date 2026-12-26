import sys;sys.path[:0]=["../w","../hd2"]
import os;os.chdir(os.path.dirname(os.path.abspath(__file__))+"/../w")
from lev import *
import struct
o=b"";L=[]
print(STAGE)
for W in range(9):
    for A in range(NR[W]):
        r=rnd_of(W,A);c=[(q[2],q[3]) for q in STAGE if q[0]==W and q[1]==r and q[2]<=A] or [min((abs(q[2]-A),q[2],q[3]) for q in STAGE if q[0]==W and (q[1]==r or r==3))[1:]]
        via,p=max(c)
        if W==0:via,p={0:(1,0),1:(1,0),2:(3,1),3:(3,1),4:(1,0),5:(3,1)}[A]
        cols=WID[W,A];o+=struct.pack("<8B",W,A,r,via,p,cols,0,0)+blocks(W,r).astype("<u2").tobytes();L.append((W,A,r,via,p,cols))
open("../hd2/rooms.bin","wb").write(o)
open("../hd2/rooms.txt","w").write("\n".join("%d %d %d %d %d %d"%q for q in L)+"\n");print(L)
