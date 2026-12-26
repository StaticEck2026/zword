# pictures: the original drawn line by line beside Screen::draw: pic.py JOB OF SEED SECONDS
import os,sys,random,time
os.environ["CMPLIB"]="libcmpr";os.environ["EV"]="4000000000";os.environ["LIM"]="0"
import cmpt,sms,ctypes as C,numpy as np
from jobs import *;from collections import Counter
job,of,SD,TT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
buf=np.zeros(256*192,"u1");col=np.array([((c&3)*85)<<16|((c>>2&3)*85)<<8|(c>>4&3)*85 for c in range(64)],"u4")
s=boot();b=s.save();R=s.ram;J=alljobs(SD);tot=0;why=Counter();st=Counter();bad=Counter();T0=time.time();n=[0]
def fast(s_,m=1,pad=0):
    global tot
    for i in range(m):
        s.l.pads(0xff&~pad&~((pad&3)<<6),0xff&~(pad>>2&15));n[0]+=1
        if n[0]%int(os.environ.get("EACH","9")) or not ON[0]:s.l.runframe(0);continue
        v0=(s.vram.copy(),s.cram.copy(),s.vr.copy());s.l.g_draw(buf.ctypes.data_as(C.c_void_p));s.l.runframe(1);tot+=1;g=int(R[0x60]);st[g]+=1
        d=(col[buf.reshape(192,256)]!=s.rgb).any(1)
        if d.any():
            ch=[]
            if (v0[0]!=s.vram).any():ch.append("tiles/map")
            if (v0[1]!=s.cram).any():ch.append("colours")
            q=[i for i in range(11) if v0[2][i]!=s.vr[i] and i not in(0,8,10)]
            if q:ch.append("set"+str(q))
            bad[g]+=1;why[(g,"+".join(ch) or "NOTHING",int(d.argmax()) if not ch else 0)]+=1
ON=[0];sms.SMS.fast=fast
for k,j in enumerate(J):
    if k%of!=job or time.time()-T0>TT:continue
    ON[0]=0;s.load(b);restore(s);ON[0]=1;play(s,j,random.Random(k))
print(job,"pictures",tot,"different",sum(bad.values()),"states",dict(st),dict(why))
