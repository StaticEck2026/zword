# left and right together on a ladder, in the original and in the native version
import sys;sys.argv=["x"]
exec(open("fixcheck.py").read().split("if __name__")[0])
import time;t0=time.time();n=bad=0;ex=[]
for W,A in [(w,a) for w in(1,2,3,4) for a in range(NR[w])]:
    if time.time()-t0>90:break
    for x in range(40,WID[W,A]*16-40,48):
        s.load(b);restore(s);enter(s,W,A,x,0x50,0);v=s.save();hit=0
        for y in(0x50,0x90):
            s.load(v);put(O,x,y)
            for f in range(30):
                s.fast(1,UP)
                if O[0x200] in(0x12,0x13):hit=1;break
            if hit:break
        if not hit:continue
        for f in range(20):s.fast(1,UP if f<10 else 0)
        if O[0x200] not in(0x12,0x13) or not s.l.g_start():continue
        p0=st(RR);far=0;q=p0;jump=0
        for f in range(60):
            alive(RR);frame(LEFT|RIGHT if f<40 else 0);q2=st(RR);
            if q2[0]==q[0]:jump=max(jump,abs(q2[3]-q[3]),min(abs(q2[2]-q[2]),200))
            q=q2
        n+=1
        if jump>12 or q[0]!=p0[0] or abs(q[3]-p0[3])>24:bad+=1;ex.append((W+1,A+1,x,p0,q,jump))
print("ladders",n,"gone wrong",bad,ex[:5])
