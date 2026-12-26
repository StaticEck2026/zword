from t6 import *
def room9(s,cam,x):
    goboss(s,5);s.run(60)
    for R in RECS:
        for i,v in enumerate(bytes([0,cam&255,cam>>8,0,2,1,0x80,x,0])):s.rom[R+i]=bytes([v])
    s.ram[0x90]=0;s.ram[0xab]=0;s.ram[0x60]=13
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==3:break
    restore(s)
def dragon(s):room9(s,0xe8,0x80)
def witch(s,cam=0x100):
    goboss(s,5);s.run(60)
    for R in RECS:
        for i,v in enumerate(bytes([0,cam&255,cam>>8,0,2,1,0x30,0x80,0])):s.rom[R+i]=bytes([v])
    s.ram[0x90]=0;s.ram[0xab]=0;s.ram[0x60]=13
    for r in range(400):
        s.run(1)
        if s.ram[0x60]==3:break
    s.run(20);r=go(s,0x80);restore(s);return r
if __name__=="__main__":
    s=boot();ims=[]
    print("W",witch(s),s.ram[0x60],int(s.ram[0x90]),s.ram[0x6d]);
    for n in range(24):
        for q in range(50):s.run(1,(RIGHT if n%3==0 else LEFT if n%3==1 else 0)|(B1 if (q//25)&1 else 0));s.ram[0x222]&=0x9f;s.ram[0xc8]=9
        ims.append(s.img());print("W",n,s.ram[0x60],int(s.ram[0x90]),[hex(s.ram[0x300+32*i]) for i in range(20) if s.ram[0x300+32*i]],hex(s.ram[0x20d]),s.ram[0x70:0x72])
    sheet(ims,6,"witch.png")
