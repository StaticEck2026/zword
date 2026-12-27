# pictures: the original drawn line by line beside Screen::draw
import os,sys,random,time
os.environ["CMPLIB"]="libcmpr";os.environ["EV"]="4000000000";os.environ["LIM"]="0"
import cmpt,sms,ctypes as C,numpy as np
from collections import Counter
WS=open("whole2.py").read();sys.argv=[sys.argv[0],sys.argv[1]]
exec(WS[:WS.index("for j,J in enumerate(jobs):")])
import subprocess
buf=np.zeros(256*192,"u1");col=np.array([((c&3)*85)<<16|((c>>2&3)*85)<<8|(c>>4&3)*85 for c in range(64)],"u4")
# plain emulator with pictures, not the comparing one
so=sms.SMS.__dict__;e=C.CDLL
import shutil,tempfile
tot=0;why=Counter();same=0;st=Counter();bad=Counter();lines=Counter();T0=time.time()
s.l.runframe.restype=C.c_int
for j,J in enumerate(jobs):
    if j%4!=job:continue
    if time.time()-T0>45:break
    rnd=random.Random(j);s.load(b)
    if J[0]=="r":enter(s,*J[1:])
    elif J[0]=="b":goboss(s,J[1])
    elif J[0]=="w":(witch if J[1]%2 else dragon)(s)
    elif J[0]=="x":restore(s);s.ram[0x60]=J[1]
    else:s.ram[0xc5]=J[2]&1;sc(s,J[1],J[2]*3,0x80 if J[1]==2 else 0,0)
    if J[0]=="s" and J[1]==6:continue
    pad=0
    for f in range(160 if J[0] in "rbw" else 700):
        if f%17==0:pad=rnd.choice([0,RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,DOWN,UP]) if J[0]!="x" else 0
        s.l.pads(0xff&~pad,0xff)
        if f%4==0:
            v0=(s.vram.copy(),s.cram.copy(),s.vr.copy(),s.ram[0x60]);s.l.g_draw(buf.ctypes.data_as(C.c_void_p));s.l.runframe(1);tot+=1;g=int(s.ram[0x60]);st[g]+=1
            d=(col[buf.reshape(192,256)]!=s.rgb).any(1)
            if d.any():
                ch=[]
                if (v0[0]!=s.vram).any():ch.append("tiles/map")
                if (v0[1]!=s.cram).any():ch.append("colours")
                q=[i for i in range(11) if v0[2][i]!=s.vr[i] and i not in(8,10)]
                if q:ch.append("set"+str(q))
                if v0[2][8]!=s.vr[8]:ch.append("scroll")
                why[(g,"+".join(ch) or "NOTHING")]+=1
            if d.any():bad[g]+=1;lines[int(d.argmax())]+=1;last=(J,f,int(d.sum()),int(d.argmax()))
        else:s.l.runframe(0)
print(job,"pictures",tot,"different",sum(bad.values()),dict(bad),"states",dict(st),dict(why))
