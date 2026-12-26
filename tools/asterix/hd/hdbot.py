# finds buttons that take the player through room 2 of the forest: hdbot.py SEED PLAYER SECONDS
import sys,time,pickle
from hdcommon import *
sd,pl,TT=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]);rnd=random.Random(sd);t0=time.time()
s=boot();restore(s);enter(s,0,1,0x30,0x80,pl);R=s.ram;s.fast(30,0);S0=s.save()
AC=[RIGHT]*4+[RIGHT|B2]*4+[RIGHT|B1]*3+[B1,B2|RIGHT,0,DOWN|B1,LEFT|B2,RIGHT|DOWN]
def X():return (int(R[0x71])|int(R[0x72])<<8)+int(R[0x20d])
def sc():return int.from_bytes(bytes(R[0x94:0x98]),"little")
en=int(R[0x9a]);print("start",X(),"energy",en,"room",R[0x92],flush=True)
beam=[(X(),S0,[],0)];best=beam[0]
while time.time()-t0<TT:
    new=[]
    for x,st,h,q in beam:
        for k in range(5):
            s.load(st);a=rnd.choice(AC);n=rnd.choice([8,12,16,24]);e0=int(R[0x9a]);l0=int(R[0x8f])
            pad2=a&~B2
            for f in range(n):s.fast(1,a if f<n-3 else pad2)
            if R[0x60]!=3 or R[0x8f]<l0 or R[0x92]!=1 or R[0x200] in(14,15):continue
            loss=e0-int(R[0x9a]);x2=X();new.append((x2-(150 if loss>0 else 0)-len(h)*0,s.save(),h+[(a,n)],q))
    if not new:break
    seen={};new.sort(key=lambda t:-t[0]+rnd.random()*24+sum(n for a,n in t[2])*0.9)
    beam=new[:16]
    m=max(new,key=lambda t:t[0])
    if m[0]>best[0]:best=m
    if best[0]>2150:break
fr=sum(n for a,n in best[2]);print(sd,pl,"best",best[0],"pictures",fr,"secs",round(time.time()-t0));pickle.dump((pl,best[2],best[0]),open("../hd/run%d_%d.pkl"%(pl,sd),"wb"))
