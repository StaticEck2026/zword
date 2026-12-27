from sw import *;import sys,time
j=int(sys.argv[1]);sd=int(sys.argv[2]) if len(sys.argv)>2 else 1;T=float(sys.argv[3]) if len(sys.argv)>3 else 50
b=boot(True);cov=b.cov.copy()*0;spins={};calls=set();t0=time.time();r=random.Random(sd*100+j);n_=0;jam=[]
K=[k for k in range(2,0x50) if SEQ[k]];R=0
import re
def take(n):
    global cov
    cov|=n.cov
    for k,v in n.text(0).items():spins[k]=spins.get(k,0)+v
    calls.update(tuple(map(int,x)) for x in re.findall(r"\((\d+), (\d+)\)",n.text(1)))
seen=set()
while time.time()-t0<T:
    k=K[(j+4*R)%len(K)] if R*4<len(K)+4 else r.choice(K);R+=1
    n=b.clone();to(n,k,True);st={};god=r.random()<.7
    for f in range(r.choice([600,1500,3000])):
        v=n.m(0x31c);seen.add((n.m(0x300)))
        if god:n.ram[0x729:0x72c]=0x40
        p=play(r,f,st)
        if SEQ[k]>=0x40 and SEQ[k]<0x80 or r.random()<.002:p=r.choice([0,A_,STA,SEL,0,0])
        e=n.ideal(p);n_+=1
        if e:jam.append((k,f,e,hex(n.jam),hex(n.pc)));break
    take(n);n.free()
take(b)
pickle.dump((cov,spins,calls),open("cov/h%d_%d.pkl"%(sd,j),"wb"));print(j,"pictures",n_,"starts",R,"jams",jam[:8],len(jam),"steps",sorted(seen))
