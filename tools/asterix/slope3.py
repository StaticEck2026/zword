# find moments where the slope is not written down, go back a few pictures and play on in the native version
import sys,time;job=int(sys.argv[1]);sys.argv=["x"]
exec(open("fixcheck.py").read().split("if __name__")[0])
J=[j for j in alljobs(51) if j[0] in "zor"];t0=time.time();ev=[];BP=(C.c_uint32*2)(0xff2d8b,0xff3950);s.l.setbp(BP,2)
o=s.fast;R=O;last=[];pads=[]
def fast(m=1,pad=0):
    for i in range(m):
        if len(ev)>=60:return s
        last.append((s.save(),pad));del last[:-7]
        s.bps();y0=int(R[0x20b]);rm=int(R[0x92]);o(1,pad);e=s.bps()
        if len(e) and (e['pc']==0x2d8b).sum()>(e['pc']==0x3950).sum() and abs(int(R[0x20b])-y0)>20 and rm==R[0x92] and R[0x60]==3 and len(last)==7:ev.append((list(last),y0,int(R[0x20b]),int(R[0x90])+1,int(R[0x92])+1,int(R[0x20d])));last.clear()
    return s
s.fast=fast
for k,j in enumerate(J):
    if k%40!=job or time.time()-t0>35 or len(ev)>=60:continue
    last.clear();s.load(b);restore(s);play(s,j,random.Random(k))
s.l.setbp(BP,0);c=Counter();ex=[]
for L_,y0,y1,W,A,x in ev:
    s.load(L_[0][0])
    if not s.l.g_start():c["nostart"]+=1;continue
    q=None;t=0
    for f in range(12):
        if frame(L_[min(f,6)][1])<0:break
        n=int(RR[0x20b])
        if q is not None and abs(n-q)>20 and max(n,q)<186 and RR[0x60]==3 and int(RR[0x92])==A-1:t=1;ex.append((W,A,x,q,n));break
        q=n
    c["thrown" if t else "not thrown"]+=1
print("fixed" if "FIXES" in os.environ else "original",job,"moments",len(ev),dict(c),ex[:6])
