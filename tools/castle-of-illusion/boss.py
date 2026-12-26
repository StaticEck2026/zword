from visit import *
def boss(s,L,st=16):
    restore(s);s.ram[0x6d]=L;s.ram[0xab]=0;s.ram[0x60]=2
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==3:break
    s.ram[0xab]=1;s.ram[0x60]=st
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==3:break
    return r
def scene(s,k):
    restore(s);s.ram[0xb9]=k;s.ram[0xab]=0;s.ram[0x60]=14;s.run(1)
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==15:break
    return r
if __name__=="__main__":
    s=boot();b=s.save();ims=[]
    for L in range(9):
        s.load(b);r=boss(s,L);
        for n in(60,300,300):s.run(n);ims.append(s.img())
        print("boss",L,r,s.ram[0x60],s.ram[0x90],[hex(s.ram[0x300+32*i]) for i in range(20)])
    for k in range(7):
        s.load(b);r=scene(s,k)
        for n in(60,300,300):s.run(n);ims.append(s.img())
        print("scene",k,r,s.ram[0x60],[hex(s.ram[0x300+32*i]) for i in range(20)])
    sheet(ims,6,"boss.png")
