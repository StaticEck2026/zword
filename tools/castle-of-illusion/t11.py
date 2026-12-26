from t7 import *
import sys
ims=[]
def sc(s,k,c4=0,c3=0,cb=0,cond=RIGHT):
    restore(s)
    for a in(0x6f,0x70,0x71,0x75,0x76,0xab,0xac,0xad):s.ram[a]=0
    s.ram[0xb9]=k;s.ram[0xba]=0;s.ram[0xc4]=c4;s.ram[0xc3]=c3;s.ram[0xcb]=cb;s.ram[0xca]=0;s.ram[0x60]=14
if __name__=='__main__':
  for k,c4,q in((2,7,0),(2,0,1),(2,0x18,0),(6,0,0),(5,0,0),(5,0,1)):
      s=boot();s.ram[0xc5]=q;sc(s,k,c4,0x80,0)
      for n in range(12):
          s.run(120,RIGHT if n in(1,2) else 0);ims.append(s.img())
      print("X",k,c4,q,int(s.ram[0x60]),int(s.ram[0xb9]),int(s.ram[0xba]))
  sheet(ims,12,"se.png",0.7)
