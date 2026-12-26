# plays every room as both characters and all scenes, to see what runs; harvest.py PART OF SEED
from visit import *
import sys,pickle,time
job,of,seed=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
s=boot();b=s.save();T0=time.time();LIM=float(sys.argv[4]) if len(sys.argv)>4 else 95
J=[("r",W,A,p,x) for W in range(9) for A in range(NR[W]) for p in(0,1) for x in range(60,WID[W,A]*16-60,420)]
J+=[("s",k,q) for k in range(18) for q in range(6)]+[("i",q) for q in range(6)]+[("c",W,p) for W in range(9) for p in range(4)]
R0=random.Random(seed);R0.shuffle(J)
CH=[RIGHT,RIGHT,RIGHT|B2,RIGHT|B1,LEFT,LEFT|B2,B1,B2,DOWN,DOWN|B1,UP,RIGHT|DOWN,B1|B2,UP|B1,0,LEFT|B1,RIGHT|B1|B2]
st={};OT=[];n=0;done=0
def play(n,rnd,alive=1,hold=17):
    pad=0
    for f in range(n):
        if f%hold==0:pad=rnd.choice(CH)
        s.fast(1,pad)
        if alive:
            if s.ram[0x9a]<3:s.ram[0x9a]=3
            if s.ram[0xa3]==0:s.ram[0xa3]=4
        st[int(s.ram[0x60])]=st.get(int(s.ram[0x60]),0)+1
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-T0>LIM:break
    rnd=random.Random(seed*1000+k);s.load(b);restore(s);done+=1
    if j[0]=="r":
        _,W,A,p,x=j;enter(s,W,A,x,rnd.choice([0x20,0x40,0x60,0x80]),p);v=s.save();s.ram[0x9b]=3
        for q in(0,1):
            if q:s.load(v)
            s.ram[0x9e]=rnd.choice([0,5,0x15]);s.ram[0xa4]=0
            play(260,rnd,1,rnd.choice([7,17,29]))
    elif j[0]=="s":
        _,k2,q=j;R=s.ram;R[0x90]=q;R[0xb6]=q%3;R[0xb8]=q&1;R[0x8f]=[0,1,0x80,0x83,5,2][q];R[0xb7]=[0,1,3,7,0xff,0][q];R[0xd2]=[0,7,1,3,0,0][q];R[0x60]=k2
        for f in range(1500):s.fast(1,(rnd.choice([0,0,0,B1,B2,RIGHT,LEFT,UP,DOWN]) if f%31<4 and q%3 else 0))
        st[k2]=st.get(k2,0)+1
    elif j[0]=="i":
        z=SMS()
        for f in range(9000):z.fast(1,rnd.choice([B1,DOWN,UP,LEFT,RIGHT]) if j[1]>1 and f%(97+30*j[1])<4 and f>300*j[1] else 0)
        OT.append(z)
    else:   # dying, time over
        _,W,p=j;enter(s,W,0,200,0x40,p&1);s.ram[0x9b]=3
        if p<2:s.ram[0xa2]=2;s.ram[0xa3]=0;s.ram[0x9d]=p
        else:s.ram[0x24]=2;s.ram[0x224]=1+p%3
        play(1500,rnd,0)
    if j[0]=="i":pass
    n+=1
E={};cv=s.cov.copy()
for z in OT:cv|=z.cov
for a,q,c in sum([z.edges().tolist() for z in OT],s.edges().tolist()):E.setdefault(a,set()).add(q)
pickle.dump((cv,E,s.slots.copy()),open("hv%d_%d.pkl"%(seed,job),"wb"))
print(job,done,len([1 for k in range(len(J)) if k%of==job]),int((cv&1).sum()),st,time.time()-T0)
