# the whole game in C (or Rust) beside the original, picture by picture: whole2.py JOB OF SEED SECONDS
import numpy as np,sys,random,time,os,pickle
os.environ["EV"]="4000000000";os.environ["LIM"]="0"
import cmpt
from jobs import *
from collections import Counter
job,of,SD,TT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);t0=time.time();FR=int(os.environ.get("FR","1200"))
import ctypes
s=boot();HI=ctypes.c_int.in_dll(s.l,'hiw');b=s.save();J=alljobs(SD);R=s.ram;tot=0;bad=Counter();ex=[];done=0;states=Counter();rooms=set();ty=set()
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-t0>TT:break
    rnd=random.Random(k+1000*SD);s.load(b);restore(s)
    if j[0]=="z":_,W,A,p,z,m=j;enter(s,W,A,z[2],max(0,z[3]-8),p);R[0x8c]=1
    elif j[0]=="o":_,W,A,p,(x,y,t,pr)=j;enter(s,W,A,x+rnd.choice([-60,60]),max(24,min(y-8,150)),p,rnd=rnd.choice(ROUNDS[W]))
    elif j[0]=="r":_,W,A,p,x=j;enter(s,W,A,x,rnd.choice([32,64,96,128]),p)
    elif j[0]=="s":_,k2,q=j;R[0x90]=q;R[0xb6]=q%3;R[0xb8]=q&1;R[0x8f]=[0,1,0x80,0x83,5,2][q];R[0xb7]=[0,1,3,7,0xff,0][q];R[0xd2]=[0,7,1,3,0,0][q];R[0x60]=k2
    else:_,W,p=j;enter(s,W,0,200,64,p&1);R[0xa2]=2 if p<2 else 4;R[0x9d]=p&1
    restore(s);R[0x9b]=5;R[0x9a]=5;R[0x9e]=rnd.choice([0,3,9])
    if not s.l.g_start():bad["nostart"]+=1;ex.append(j);continue
    pad=0;done+=1;HI.value=0;h=rnd.choice([9,17,25])
    for f in range(FR*(3 if j[0]=="s" else 1)):
        if f%h==0:pad=rnd.choice(CH+[RIGHT]*3)
        if j[0]=="s":pad=rnd.choice([0,0,0,B1,B2,RIGHT,LEFT,UP,DOWN]) if f%31<4 and j[2]%3 else 0
        if j[0]=="z" and f<80:pad=[UP,DOWN,RIGHT,LEFT][k%4]
        r=s.l.g_frame(0xff&~pad,0);tot+=1;states[int(R[0x60])]+=1;rooms.add((int(R[0x90]),int(R[0x92])));ty|=set(R[0x340:0x680:32].tolist())
        if r and HI.value:bad['reads its stack']+=1;break
        if r==-2:ex.append(hex(s.l.g_lastbad()))
        if r:bad[hex(r&0xffffffff)]+=1;ex.append((j,f,hex(r&0xffffffff),int(R[0x60])));break
os.makedirs('dcov',exist_ok=True);np.save('dcov/w%d_%d.npy'%(SD,job),np.array(s.cov));pickle.dump((tot,done,dict(bad),ex,rooms,ty,states),open("wh%d_%d.pkl"%(SD,job),"wb"))
print(job,"frames",tot,"starts",done,"of",len(J)//of,"bad",dict(bad),ex[:6],"rooms",len(rooms),"types",len(ty))
