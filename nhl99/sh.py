import sys
from flow import *
from natives import N
for x in sys.argv[2:]:
    s=sys.argv[1];a=int(x,16);f=STARTS[s].get(a) or (a,a+0x80,'?');b=SEG[s][0]
    print("%x-%x %s: "%(f[0],f[1],f[2])+"|".join(("%x %s %s"%(p&0xffffff,m,o)).strip()+(" <"+N[int(o,16)]+">" if m=="jal" and int(o,16) in N else "") for p,m,o in dis(f[0],s,f[1]-f[0]) if m!="nop"))
