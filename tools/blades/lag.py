from see import *
import random
def go(seed,k):
    r=random.Random(seed);n=Nes();late={};tot={};more=0;h=0;base=n.g(17)
    for i in range(k):
        if more==0:h=r.choice((1,2,UP,DN,LT,RT,RT|1,LT|1,UP|1,DN|2,0,STA if i<1500 else 0));more=r.choice((3,8,20,40))
        more-=1;n.real(h);s=(int(n.ram[0x18]),int(n.ram[0x30]) if n.ram[0x18] in(2,5) else -1);q=n.g(17);tot[s]=tot.get(s,0)+1
        if q!=base:late[s]=late.get(s,0)+q-base;base=q
    return tot,late
s=int(sys.argv[1]);t,l=go(s,30000)
print(s,{k:(v,l.get(k,0)) for k,v in sorted(t.items())})
