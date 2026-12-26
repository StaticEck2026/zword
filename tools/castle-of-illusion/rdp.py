import sys,time,random
src=open("harvest.py").read();h,m=src.split('if __name__=="__main__":\n');ns={"__name__":"h"};exec(h,ns);globals().update(ns)
job=int(sys.argv[1]);t0=time.time();A=np.zeros(0x40000,"u4")
s=SMS();
for f in range(3500):s.run(1,B1 if job and f%(150*job)<4 else 0)
def add(s):
    global A
    r=s.rdpc.copy();A=np.where(A==0,r,A)
add(s);s=boot();b=s.save()
jobs=[("r",L,A_,x) for L in range(9) for A_ in range(NR[L]) for x in range(128,WID[L,A_]*16-100,176)]+[("b",L,j) for L in range(6) for j in range(4)]+[("w",q) for q in range(4)]+[("x",q) for q in range(18,26)]+[("s",q,z) for q in range(7) for z in range(4)]
for j,J in enumerate(jobs):
    if j%4!=job or time.time()-t0>50:continue
    rnd=random.Random(j);s.load(b)
    if J[0]=="r":enter(s,*J[1:])
    elif J[0]=="b":goboss(s,J[1])
    elif J[0]=="w":(witch if J[1]%2 else dragon)(s)
    elif J[0]=="x":restore(s);s.ram[0x60]=J[1]
    else:s.ram[0xc5]=J[2]&1;sc(s,J[1],J[2]*3,0x80 if J[1]==2 else 0,0)
    for f in range(700 if J[0] in"rbw" else 2500):
        if f%15==0:pad=rnd.choice([0,RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,DOWN,B2,B2|RIGHT,DOWN|B1,UP])
        s.run(1,pad if J[0] in "rbws" else 0);s.ram[0xc8]=9
add(s);np.save("rdp%d.npy"%job,A);print(job,(A>0).sum(),time.time()-t0)
