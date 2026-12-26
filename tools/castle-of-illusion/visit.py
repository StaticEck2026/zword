from spr import *
import sys,pickle,collections,ctypes
from obj import objs,en
RECS=[w(0x20bc+2*i) for i in range(32)]
import fmt
WID={(L,A):len(fmt.roommap(L,A)[1])//12 for L in range(10) for A in range(fmt.NR[L])}
def enter(s,L,A,x,y=0x30,facing=1):
    lim=max(0,WID[L,A]//16-1);sc=min(max(0,x-128),lim*256);rec=bytes([0,sc&255,sc>>8,0,lim,facing,y,(x-sc)&255,A])
    for r in RECS:
        for i,v in enumerate(rec):s.rom[r+i]=bytes([v])
    s.ram[0x6d]=L;s.ram[0xab]=s.ram[0xac]=0;s.ram[0x60]=2
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==3:break
    s.ram[0x90]=A;s.ram[0x60]=RST
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==3:break
    return r
RST=13
def restore(s):
    for r in RECS:
        for i in range(9):s.rom[r+i]=bytes([ROM[r+i]])
if __name__=="__main__":
    ims=[];s=boot();b=s.save()
    for L,A,x in((0,1,300),(1,1,600),(2,3,650),(3,5,900),(4,2,500),(5,4,900),(5,7,300),(1,3,936)):
        s.load(b);r=enter(s,L,A,x);s.run(150);ims.append(s.img());print(L,A,r,s.ram[0x60],[hex(v) for v in s.ram[0x6f:0x77]],s.ram[0x90],[hex(s.ram[0x300+32*i]) for i in range(20)])
    sheet(ims,4,"vis.png")
