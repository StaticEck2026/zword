# goes to every object and every door: harvest2.py PART OF SEED SECONDS [all]
from rooms import *
import sys,pickle,time
job,of,seed,LIM=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
s=boot();b=s.save();T0=time.time();R=s.ram
J=[]
for W in range(9):
    for A in range(NR[W]):
        for p in(0,1):
            for z in zones(W,A):J+=[("z",W,A,p,z,m) for m in range(2)]
            for o in objs(W,A):J+=[("o",W,A,p,o[1:5])]
R0=random.Random(seed);R0.shuffle(J)
CH=[RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,B2,B2,B2|LEFT,B2|RIGHT,DOWN,UP,DOWN|B1,B1|B2,0,UP|B2,DOWN|B2]
def alive():
    if R[0x9a]<3:R[0x9a]=3
    if R[0xa3]==0:R[0xa3]=4
done=0
import ctypes
ED=np.frombuffer((ctypes.c_char*(12<<20)).from_address(s.l.p_ed()),"u1");CR=[]
def crashed():return bool((s.cov[0x9000:0xc000]&1).any() or (s.cov[0x7b00:0x7ff0]&1).any() or (s.cov[0xc000:0x24000]&1).any() or (s.cov[0x3c000+0x3f00:]&1).any())
def put(x,y):
    sx=int(R[0x71])|int(R[0x72])<<8;v=x-sx;y=max(0,y)
    if 8<=v<248:R[0x20d]=v;R[0x20b]=max(16,min(y,184));R[0x212]=0;R[0x20e]=R[0x20f]=0
for k,j in enumerate(J):
    if k%of!=job:continue
    if time.time()-T0>LIM:break
    if done:
        if crashed():CR.append(last);s.cov[:]=c0;ED[:]=e0
    c0=s.cov.copy();e0=ED.copy();last=j;done+=1;rnd=random.Random(seed*7+k);s.load(b);restore(s)
    if j[0]=="z":
        _,W,A,p,z,m=j;enter(s,W,A,z[2],max(0,z[3]-8),p,rnd=rnd.choice([None,0,1,2,3]) if m else None)
        if m==0:R[0x8c]=1;R[0x9e]=5
        v=s.save()
        for pads in([UP],[DOWN],[RIGHT],[LEFT],[UP|B1,B1,RIGHT,LEFT,DOWN]):
            s.load(v);put(z[2],z[3]-8)
            for f in range(150):
                alive();s.fast(1,pads[f//12%len(pads)])
                if f==40:put(z[2],z[3])
            if R[0x60]!=3 or R[0x92]!=A or pads[0]&1:
                for f in range(700):s.fast(1,rnd.choice(CH) if f%20<10 else 0)
    else:
        _,W,A,p,(x,y,t,pr)=j;r=rnd.choice([None,None,0,1,2,3]);enter(s,W,A,x+rnd.choice([-60,60]),max(24,min(y-8,150)),p,rnd=r);v=s.save()
        for q in range(5):
            s.load(v);R[0x9e]=rnd.choice([0,3,9]);R[0x8c]=q&1
            if q==1:put(x,y-24)
            if q==2:put(x-20,y)
            if q==3:put(x+20,y)
            for f in range(170):
                if f%12==0:pad=rnd.choice(CH)
                if q==4 and f%60==0:put(x,y-40)
                alive();s.fast(1,pad)
if crashed():CR.append(last);s.cov[:]=c0;ED[:]=e0
E={}
for a,q,c in s.edges().tolist():E.setdefault(a,set()).add(q)
pickle.dump((s.cov.copy(),E,s.slots.copy()),open("hv%d_%d.pkl"%(seed,job),"wb"));print('crashed',CR);print(job,done,sum(k%of==job for k in range(len(J))),int((s.cov&1).sum()),round(time.time()-T0))
