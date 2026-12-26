from boss import *
TR={0:(0,0x400,0x81),1:(1,0x400,0x87),2:(1,0,0x80),3:(2,0x450,0x81),4:(2,0x4a0,0x80),5:(0,0,0x82)}
def goboss(s,L):
    A,cam,c=TR[L];enter(s,L,A,cam+128);restore(s)
    s.ram[0x23f]=c
    for r in range(300):
        s.run(1)
        if s.ram[0x60]!=3:break
    for r in range(600):
        s.run(1)
        if s.ram[0x60]==3:break
    return r
if __name__=="__main__":
    s=boot();b=s.save();ims=[]
    for L in range(6):
        s.load(b);r=goboss(s,L)
        for n in(2,40,100,100,100,150):s.run(n);s.ram[0x222]=0;ims.append(s.img())
        print("boss",L,r,s.ram[0x60],s.ram[0x6d],s.ram[0x90],hex(s.ram[0x70]|s.ram[0x71]<<8),[hex(s.ram[0x300+32*i]) for i in range(20)])
    sheet(ims,6,"boss2.png")
