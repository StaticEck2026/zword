# disassembly: follows code from the entries, jump tables (ld hl,TABLE ; rst 8) and what was seen running; writes all.txt
from zdis import *;import numpy as np,pickle,os,glob
rom=open("ast.sms","rb").read();d=Dis(rom);w=lambda p:rom[p]|rom[p+1]<<8
cov=np.load("covall.npy");cov[0x384c0:0x3c000]&=6;cov[0x34ba:0x38be]&=6;d.cov=cov;ED=pickle.load(open("edges.pkl","rb"))   # from -> set of targets
CODEBANKS=[b for b in range(2,32) if (cov[b*0x4000:b*0x4000+0x4000]&1).any()]
CTX={}     # fixed code: bank in slot 2, where known
def guess(p,v):
    t=[q for q in ED.get(p,()) if q>=0x8000 and (q&0x3fff)==(v&0x3fff)]
    if t:return t[0]
    c=[b for b in CODEBANKS if cov[b*0x4000+(v&0x3fff)]&1]
    if len(c)==1:return d.ph(v,c[0])
    if (p,v) in FIX:return FIX[p,v]
    AMB.add((p,v));return None
TLEN={0x3d70f:8,0x3f6d5:3,0x3c7b4:4}
FIX={(0x4236,0x9907):0x3d907,(0x43e9,0x9907):0x3d907};AMB=set();d.guess=guess
def lst(a,b):
    p=a;o=[]
    while p<b:
        if p in d.ins:
            n,t,k,v=d.ins[p]
            if p in d.xref:o.append("L%05x:   ; <- %s"%(p," ".join("%05x"%x for x in sorted(d.xref[p])[:8])))
            o.append("%05x  %-9s %s"%(p,rom[p:p+n].hex(),t.replace("{t}","$%04x"%v if v is not None else "")));p+=n
        else:
            q=p
            while q<b and q not in d.ins and q-p<16 and (q==p or q not in d.tables):q+=1
            o.append("%05x  db %s%s"%(p,rom[p:q].hex(" "),"   ; TABLE" if p in d.tables else ""));p=q
    return "\n".join(o)
RST={8:1,0x18:0}
def tables():
    ch=0
    for p in list(d.ins):
        n,t,k,v=d.ins[p]
        if not t.startswith("ld hl,{t}"):continue
        q=p+n;ok=0;x=0
        while q in d.ins and x<6:
            n2,t2,k2,v2=d.ins[q]
            if k2 in("rst","jp","call") and v2==8:ok=1;break
            if k2 in("jp","jr","ret","jpi","call","rst") or t2.startswith("ld hl,"):break
            q+=n2;x+=1
        if not ok:continue
        bank=p>>14 if p>=0x8000 else 0;tab=d.ph(v,bank)
        if tab is None:tab=guess(p,v)
        if tab is None or tab in d.tables:continue
        e=[];q=tab;lo=1<<20
        if not 0x40<=w(tab)<0xc000 or tab in(0x5c94,0x2e7d5,0x2ddb5):q+=2   # state 0 is never used: the table starts one entry early
        while q<lo and q not in d.ins and not(cov[q]&1) and len(e)<TLEN.get(tab,99):
            a=w(q)
            if a<0x40 or a>=0xc000:break
            f=d.ph(a,tab>>14 if tab>=0x8000 else 0)
            if f is None:f=guess(p,a)
            e.append((a,f));q+=2
            if f is not None and f>tab:lo=min(lo,f)
        d.tables[tab]=e;ch+=1
        for a,f in e:
            if f is not None:d.xref[f].add(p);d.trace(f)
    return ch
ORPH=[]
def seed2():
    n=len(ORPH)
    for p in np.nonzero(cov&1)[0]:
        if int(p) not in d.own and int(p) not in ORPH:ORPH.append(int(p));d.trace(int(p))
    return len(ORPH)-n
if os.path.exists("seeds.py"):exec(open("seeds.py").read())
for a in(0,0x38,0x66):d.trace(a)
while tables() or seed2():pass
if __name__=="__main__":
    print("only found by running:",[hex(p) for p in ORPH])
    print("not clear:",[(hex(a),hex(b)) for a,b in sorted(AMB)])
    print(len(d.ins),sum(v[0] for v in d.ins.values()),"bad",[hex(b) for b in sorted(d.bad)],{hex(k):len(v) for k,v in sorted(d.tables.items())})
    open("all.txt","w").write("\n".join(lst(b*0x4000,b*0x4000+0x4000) for b in [0,1]+CODEBANKS))
    for b in range(32):
        n=sum(v[0] for p,v in d.ins.items() if p>>14==b)
        if n:print(b,n,end="; ")
