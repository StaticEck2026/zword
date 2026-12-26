from boss2 import *
def go(s,c,n=700):
    s.ram[0x23f]=c
    for r in range(40):
        s.run(1)
        if s.ram[0x60]!=3:break
    for r in range(n):
        s.run(1)
        if s.ram[0x60]==3:break
    return r
def witch(s):
    goboss(s,5);s.run(60)
    # walk to the left door by itself: room 1 -> room 0
    go(s,2);
if __name__=="__main__":
    s=boot();ims=[];witch(s);ims.append(s.img());print("W",s.ram[0x60],int(s.ram[0x90]),s.ram[0x70:0x77])
    for n in range(23):
        if n==6:print("W go",go(s,0x80))
        for q in range(50):s.run(1,(RIGHT if n<6 else 0)|(B1 if (q//25)&1 else 0));s.ram[0x222]&=0x9f;s.ram[0xc8]=9
        ims.append(s.img());print("W",n,s.ram[0x60],int(s.ram[0x90]),[hex(s.ram[0x300+32*i]) for i in range(20) if s.ram[0x300+32*i]],hex(s.ram[0x20d]),s.ram[0x70:0x72])
    sheet(ims,6,"witch.png")
