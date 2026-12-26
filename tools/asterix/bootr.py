# the native game from switching on, beside the original: bootr.py JOB SECONDS
import os,sys,random,time,ctypes
os.environ["CMPLIB"]="libcmpr";os.environ["EV"]="4000000000";os.environ["LIM"]="0";os.environ["WHOLE"]="1"
import cmpt;from jobs import *;from collections import Counter
job=int(sys.argv[1]);TT=float(sys.argv[2]);tot=0;bad=Counter();st=Counter();ex=[];t=time.time();lv=set()
s=SMS();HI=ctypes.c_int.in_dll(s.l,"hiw");k=0
while time.time()-t<TT:
    k+=1;s.l.pads(0xff,0xff);assert s.l.g_boot()
    HI.value=0;rnd=random.Random(job*1000+k);pad=0;q=k%4;calm=rnd.choice([0,0,1])
    for f in range(6000 if q else 12000):
        if q==0:pad=0                                   # leave it alone: intro, demo
        elif calm or f<1500:pad=rnd.choice([B1,B1,B2,RIGHT,LEFT,UP,DOWN]) if f%50<4 and f%50==0 else pad if f%50<4 else 0
        elif f%rnd.choice([9,17,25])==0:pad=rnd.choice([0,RIGHT,RIGHT,RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,B2,B2|RIGHT,DOWN|B1,UP,UP])
        pause=1 if q and f>1500 and rnd.random()<.004 else 0
        r=s.l.g_frame(0xff&~pad,pause);tot+=1;st[int(s.ram[0x60])]+=1;lv.add((int(s.ram[0x90]),int(s.ram[0x92])))
        if f==0 and r in(0x80000,0x40001):r=0   # the original made its first sounds before the comparison began
        if r and HI.value:bad["reads its stack"]+=1;break
        if r:bad[hex(r&0xffffffff)]+=1;ex.append((k,f,hex(r&0xffffffff),int(s.ram[0x60])));break
print(job,"from switching on:",k,"games",tot,"pictures, different",dict(bad),ex[:4],"states",dict(st),"rooms",lv)
