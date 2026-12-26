from zdis import *;import numpy as np,pickle,re,os
rom=open("coi.sms","rb").read();d=Dis(rom)
w=lambda p:rom[p]|rom[p+1]<<8
d.gb={}
cov=np.load("covall.npy") if os.path.exists("covall.npy") else np.load("cov.npy")
cov[0x770b:0x8000]&=6   # a forced scene once ran away through this empty area
xb=pickle.load(open("xbank.pkl","rb")) if os.path.exists("xbank.pkl") else {}   # observed bank for calls from fixed code
d.gb.update(xb)
d.cov=cov
def guess(p,v):
    # which bank does a call from fixed code reach? the one that really ran there; else the usual one for that part of the code
    c=[b for b in range(2,16) if cov[b*0x4000+(v&0x3fff)]&1]
    if len(c)==1:return d.ph(v,c[0])
    if 0x4700<=p<0x6287 or 0x7000<=p<0x8000:return d.ph(v,14)
    return d.ph(v,2) if v<0x8400 and (not c or 2 in c) else d.ph(v,c[0]) if c else None
d.guess=guess
def seed():
    d.own.clear()
    c0=d.cov;d.cov=None;n,t,k,v=2,'jr nc,{t}','jrc',0x5cd5;d.ins[0x5cd1]=(n,t,k,v);d.own[0x5cd1]=d.own[0x5cd2]=0x5cd1;d.xref[0x5cd5].add(0x5cd1);d.cov=c0;d.trace(0x5cd3)   # the jr z before it jumps into the middle of this one
    d.trace(0);d.trace(0x38);d.trace(0x66)
ORPH=[]
def seed2():
    for p in np.nonzero(cov&1)[0]:
        if int(p) not in d.own:ORPH.append(int(p));d.trace(int(p))
def lst(a,b):
    p=a;o=[]
    while p<b:
        if p in d.ins:
            n,t,k,v=d.ins[p]
            if p in d.xref:o.append("L%05x:   ; <- %s"%(p," ".join("%05x"%x for x in sorted(d.xref[p])[:8])))
            o.append("%05x  %-9s %s"%(p,rom[p:p+n].hex(),t.replace("{t}","$%04x"%v if v is not None else "")));p+=n
        else:
            q=p
            while q<b and q not in d.ins and q-p<16:q+=1
            o.append("%05x  db %s"%(p,rom[p:q].hex(" ")));p=q
    return "\n".join(o)
# jump tables: ld hl,TAB ; rst 8  (TAB ends where the first target or other code starts)
def bk(p):return p>>14 if p>=0x8000 else 14 if p>=0x4700 and p<0x6287 or 0x7000<=p<0x8000 else 0
def tables():
    ch=0
    for p in list(d.ins):
        n,t,k,v=d.ins[p]
        if t.startswith("ld hl,{t}") and p+n in d.ins and (d.ins[p+n][2] in("rst","jp","call") and d.ins[p+n][3]==8 or d.ins[p+n][1][:6]=="ld a,(" and p+n+3 in d.ins and d.ins[p+n+3][3]==8):
            tab=d.ph(v,bk(p))
            if tab is None:tab=v
            if tab in d.tables:continue
            e=[];q=tab;lo=1<<20
            if tab in d.ins or not 0x40<=w(tab)<0xc000 or d.own.get(tab,tab)!=tab:q+=2   # state 0 is never used: the table starts one entry early
            while q<lo and q not in d.ins:
                a=w(q)
                if a<0x40 or a>=0xc000:break
                f=d.ph(a,bk(p))
                if f is None:f=None
                e.append((a,f));q+=2
                if f is not None and f>tab:lo=min(lo,f)
            d.tables[tab]=e;ch+=1
            for a,f in e:
                if f is not None:d.xref[f].add(p);d.trace(f)
    return ch
seed()
NT=0
ot=[]
q=0x50df
while q<min([x for x,f in ot if f]+[1<<20]) or not ot:
    a=w(q)
    if a<0x4700 or a>=0xc000:break
    ot.append((a,d.ph(a,14)));q+=2
    if q>0x50df+2*0x90:break
for a,f in ot:d.xref[f].add(0x4f3d);d.trace(f)
d.tables[0x50df]=ot
st=[]
for i in range(67):a=w(0x34dd+2*i);st.append((a,a));d.trace(a);d.xref[a].add(0x288d)
d.tables[0x34dd]=st
d.trace(0x85fa);d.xref[0x85fa].add(0x85f4);d.trace(0x8675);d.xref[0x8675].add(0x8661)
while tables():pass
# what happens at the exits: per level a list of routines (table 0x2306)
for L in range(11):
    t=w(0x2306+2*L);e=[];q=t
    while q<min([a for a,_ in e]+[1<<20]) and 0x231c<=w(q)<0x2600:e.append((w(q),w(q)));q+=2
    d.tables[t]=e
    for a,_ in e:d.xref[a].add(0x2301);d.trace(a)
DEAD=[0x1ff,0x347,0x443,0x49c,0x502c,0x72ce,0x734d]   # complete routines that nothing calls
for a in DEAD+[0x27c9]:d.trace(a)
for a in(0x8110,0x8120):d.trace(a)
for t in(0x3b40e,0x3b4e4):
    e=[];q=t
    while q<min([f for a,f in e]+[1<<20]) and 0x8000<=w(q)<0xc000 and q not in d.ins:a=w(q);e.append((a,d.ph(a,14)));q+=2
    d.tables[t]=e
    for a,f in e:d.xref[f].add(0x3b40b);d.trace(f)
e=[]
for q in range(0x466f,0x49ef,2):      # what each kind of block does to Mickey, per level
    if 0x419c<=w(q)<0x44ae or w(q)==0x4141:e.append((q,w(q)))
SURF=sorted({a for q,a in e})
for q,a in e:d.xref[a].add(q);d.trace(a)
while tables():pass
sq=[]
while len(sq)<33:a=w(0x8679+2*len(sq));sq.append((a,a))
for a,_ in sq:d.xref[a].add(0x8674);d.trace(a)
d.tables[0x8679]=sq   # commands E0.. in the music data
d.tables[0x2306]=[(w(0x2306+2*L),None) for L in range(11)]
while tables():pass
seed2()
while tables():pass
if __name__=="__main__":
    print("only found by running:",[hex(p) for p in ORPH])
    print(len(d.ins),sum(v[0] for v in d.ins.values()),[hex(b) for b in d.bad],{hex(k):len(v) for k,v in d.tables.items()})
    open("all.txt","w").write(lst(0,0x40000))
    for b in range(16):print(b,sum(v[0] for p,v in d.ins.items() if p>>14==b),end="; ")
