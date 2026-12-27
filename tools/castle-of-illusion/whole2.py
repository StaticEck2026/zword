import numpy as np,sys,random,time,os
os.environ["EV"]="4000000000";os.environ["LIM"]="0"
import cmpt,sms
from collections import Counter
src=open("harvest.py").read();h,m=src.split('if __name__=="__main__":\n');ns={"__name__":"h"};exec(h,ns);globals().update(ns)
job=int(sys.argv[1]);TT=float(os.environ.get("T","45"));SD=int(os.environ.get("SD","0"));t0=time.time();FR=int(os.environ.get("FR","1500"))
s=boot();b=s.save()
jobs=[("r",L,A,x) for L in range(9) for A in range(NR[L]) for x in range(128,WID[L,A]*16-100,176)]+[("b",L,j) for L in range(6) for j in range(8)]+[("w",q) for q in range(8)]+[("x",q) for q in range(18,26)]+[("s",q,z) for q in range(7) for z in range(4)]
tot=0;bad=Counter();ex=[];done=0;states=Counter();rooms=set();ty=set()
for j,J in enumerate(jobs):
    if j%4!=job:continue
    if time.time()-t0>TT:break
    rnd=random.Random(j+1000*SD);s.load(b)
    if J[0]=="r":
        enter(s,*J[1:])
    elif J[0]=="b":goboss(s,J[1])
    elif J[0]=="w":(witch if J[1]%2 else dragon)(s)
    elif J[0]=="x":restore(s);s.ram[0x60]=J[1]
    else:s.ram[0xc5]=J[2]&1;sc(s,J[1],J[2]*3,0x80 if J[1]==2 else 0,0)
    restore(s);s.ram[0xc8]=9;s.ram[0xc7]=5
    if not s.l.g_start():bad["nostart"]+=1;ex.append(J);continue
    pad=0;done+=1
    for f in range(FR*(4 if J[0] in "xs" else 1)):
        if f%rnd.choice([9,17,25])==0:pad=rnd.choice([0,RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,DOWN,B2,B2|RIGHT,B2|LEFT,DOWN|B1,UP,UP|B1])
        if J[0]=="x" and J[1]!=18:pad=B1 if f%60<3 else 0
        if J[0]=="x" and J[1]==18:pad=0
        r=s.l.g_frame(0xff&~pad,0);tot+=1;states[int(s.ram[0x60])]+=1;rooms.add((int(s.ram[0x6d]),int(s.ram[0x90]),int(s.ram[0xab])))
        ty|=set(int(v) for v in s.ram[0x300:0x580:32])
        if r==-2:ex.append(hex(s.l.g_lastbad()))
        if r:bad[hex(r&0xffffffff)]+=1;ex.append((J,f,hex(r&0xffffffff),int(s.ram[0x60])));break
os.makedirs('dcov',exist_ok=True);np.save('dcov/w%d_%d.npy'%(SD,job),np.array(s.cov));import pickle;pickle.dump((tot,done,dict(bad),ex,rooms,ty,states),open("wh%d_%d.pkl"%(SD,job),"wb"))
print(job,"frames",tot,"starts",done,"of",len(jobs)//4,"bad",dict(bad),ex[:6],"rooms",len(rooms),"types",len(ty))
