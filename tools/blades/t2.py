from see import *
n=Nes()
# start a match: 1 player, exhibition, junior, any teams
P=[];log=[]
def press(b,w=25):
    n.ideal(b,3);n.ideal(0,w)
n.ideal(0,300)
for k in range(9):
    P.append(n.image());press(STA if k<2 else A_,60)
    log.append((k,hex(n.ram[0x18]),hex(n.ram[0x30]),hex(n.ram[0x19]),hex(n.ram[0x37])))
print(log)
for k in range(9):n.ideal(0,150);P.append(n.image());log.append((hex(n.ram[0x18]),hex(n.ram[0x30])))
print(log[9:])
a=n.ram.copy();n.ideal(0,60);b=n.ram.copy();n.ideal(0,60);c=n.ram.copy()
print([(hex(i),a[i],b[i],c[i]) for i in range(0x800) if 0<int(a[i])-int(b[i])<3 and 0<=int(b[i])-int(c[i])<3 ])
sheet(P,"v_a.png",6)
