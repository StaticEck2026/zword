import pickle,sys
from t11 import *
from boss2 import goboss
s=boot();b=s.save();G={}
BP=[0x16c]+[0x1e9,0x741]
def grab(ctx):
    for z in s.bps():
        pc=int(z["pc"])
        if pc==0x16c:
            k=(int(z["hl"]),int(z["de"])&0x3fff,int(z["bank"]) if z["hl"]>=0x8000 else 0);G.setdefault(k,[ctx,None])
            if G[k][1] is None:new.append(k)
def fin():
    c=bytes(s.cram)
    for k in new:
        if G[k][1] is None:G[k][1]=c
    new.clear()
new=[]
print("X",bp_t.names,bp_t)
def go_(ctx,fn,n=90):
    s.load(b);s.bp(BP);s.bps();fn()
    for i in range(n):s.run(1);grab(ctx)
    fin()
import sms
for L in range(9):
    for A in range(NRR[L]) if 0 else range(fmt.NR[L]):go_("level %d room %d"%(L+1,A+1),lambda:enter(s,L,A,140))
for L in range(5):go_("boss of level %d"%(L+1),lambda:goboss(s,L))
go_("dragon",lambda:dragon(s));go_("Mizrabel",lambda:witch(s))
for k in range(7):go_("castle room %d"%(k+1),lambda:sc(s,k,0,0,0),300)
for st,n in((18,900),(24,300)):
    def f():restore(s);s.ram[0x60]=st
    go_("state %d"%st,f,n)
s=SMS();s.bp(BP)
for f in range(5200):
    s.run(1,B1 if f in(4500,4501,4502) else 0);grab("start of the game, story, title, menu")
    if f%200==199:fin()
pickle.dump(G,open("tset.pkl","wb"));print("X",len(G))
for k,v in sorted(G.items(),key=lambda q:(q[0][2],q[0][0])):print("X",hex(k[0]),hex(k[1]),k[2],v[0],v[1] is not None)
