import os,sys,random,time
os.environ["CMPLIB"]="libcmpr";os.environ["EV"]="4000000000";os.environ["LIM"]="0"
import cmpt,sms;from sms import *;from collections import Counter
job=int(sys.argv[1]);tot=0;bad=Counter();st=Counter();ex=[];t=time.time();lv=set()
for k in range(40):
    if time.time()-t>40:break
    s=SMS();assert s.l.g_boot()
    rnd=random.Random(job*100+k);pad=0
    for f in range(9000):
        if f<2200:pad=B1 if f%50<3 and k%3 else 0
        elif f%rnd.choice([9,17,25])==0:pad=rnd.choice([0,RIGHT,RIGHT,RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,B2,B2|RIGHT,DOWN|B1,UP,UP])
        pause=1 if f>2300 and rnd.random()<.004 else 0
        r=s.l.g_frame(0xff&~pad,pause);tot+=1;st[int(s.ram[0x60])]+=1;lv.add(int(s.ram[0x6d]))
        if f==0 and r in(0x40000,0x40001):r=0
        if r:bad[hex(r)]+=1;ex.append((k,f,hex(r)));break
print(job,"from switching on:",k,"games",tot,"pictures, different",dict(bad),ex[:3],"states",dict(st),"levels",lv)
