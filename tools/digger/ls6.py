# dis.py BANK START N : linear listing
import sys;from op import *
prg=open("rom/digger.nes","rb").read()[16:];b=int(sys.argv[1]);a=int(sys.argv[2],16)
for i in range(int(sys.argv[3])):
    m,k,v,l,raw=dec(prg,b,a);print("%04X  %-9s %s %s"%(a,raw.hex(" "),m,F[k]%v if l>1 else ""));a+=l
