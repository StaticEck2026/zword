import re,collections,sys
sys.setrecursionlimit(100000)
exec(open("l.py").read().split("if __name__")[0])
RESTART=(0x76c0,0x17306,0x787e)
E=set(subs)|set(RESTART)|{0x76b8}
# code that is only reached through tables of addresses
import capstone
R=open("rom.bin","rb").read();h2=lambda a:int.from_bytes(R[a:a+2],"big");h4=lambda a:int.from_bytes(R[a:a+4],"big")
_md=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_M68K_000)
for x in list(_md.disasm(R[0x117d2:0x117ee],0x117d2))+list(_md.disasm(R[0x1acc0:0x1acc2],0x1acc0)):ins[x.address]=(x.size,x.mnemonic,x.op_str)
ins.pop(0xfa07c,None);ins[0xfa07e]=(4,"tst.w","$d458.w");subs.discard(0xfa07c);ins.pop(0xfa080,None);E.discard(0xfa07c);E.add(0xfa07e)
inC=lambda a:0x76b2<=a<0x1ad90 or 0xf600e<=a<0xffb20
E|={0x117b2+h2(0x117b2+2*i) for i in range(16)}|{0x1a60a+h2(0x1a60a+2*i) for i in range(8)}|{0x8d88+h2(0x8d88+2*i) for i in range(6)}
GREW=[]
def grow(t):
    """follows code that the first tracing never reached"""
    todo=[t]
    while todo:
        a=todo.pop()
        if a in ins or not inC(a):continue
        x=next(_md.disasm(R[a:a+12],a,1),None)
        if x is None:raise SystemExit("no instruction at %x (from %x)"%(a,t))
        ins[a]=(x.size,x.mnemonic,x.op_str);GREW.append(a);b=x.mnemonic.split(".")[0];n=a+x.size;o=x.op_str
        if b in("rts","rte"):continue
        if b in("bra","jmp","bsr","jsr") or b[:2]=="db" or b[0]=="b" and b not in("btst","bset","bclr","bchg"):
            m=re.search(r"\$([0-9a-f]+)(\.l|\.w)?$",o)
            if m:todo.append(int(m[1],16)); (E.add(int(m[1],16)) if b in("bsr","jsr") or b=="jmp" else None)
            else:print("computed %x %s %s"%(a,b,o))
            if b in("bra","jmp"):continue
            if b in("bsr","jsr") and m:
                q=int(m[1],16)
                if q in(0x11b92,0x11a36,0x11de2,0x11d96):inl[n]=(h2(n)+1&~1,q)   # text between the instructions, its length first
                if q==0x1172c:raise SystemExit("inline list at %x"%n)
                n+=inl.get(n,(0,))[0]
        todo.append(n)
for t in sorted(E):
    if t not in ins:print("new entry %x"%t);grow(t)
for a in range(0x300,len(R)-3,2):
    if 0x1ad90<=a<0xf600e or a in ins or any(a-k in ins and ins[a-k][0]>k for k in(2,4,6,8)):continue
    t=h4(a)
    if inC(t) and t%2==0 and t in ins:E.add(t)
for a in ins:
    for t in re.findall(r"#\$([0-9a-f]+)|\$([0-9a-f]+)\(pc\)",ins[a][2]):
        t=int(t[0] or t[1],16)
        if inC(t) and t in ins and (t>0xffff or "(pc)" in ins[a][2]):E.add(t)
def tgt(o):return int(re.search(r"\$([0-9a-f]+)(\.l|\.w)?$",o)[1],16)
def flow(a):
    s,m,o=ins[a];b=m.split(".")[0];n=a+s
    if b in("rts","rte"):return []
    if b in("bra","jmp"):return [] if "(" in o else [tgt(o)]
    if b in("bsr","jsr"):n+=inl.get(n,(0,))[0]
    if b[0]=="b" and b not in("btst","bset","bclr","bchg","bsr") or b[:2]=="db":return [tgt(o),n]
    return [n]
def rts(a):return a in ins and ins[a][1]=="rts"
order=sorted(ins)
reach=set();todo=[e for e in E if e in ins]
while todo:
    a=todo.pop()
    if a in reach or a not in ins:continue
    reach.add(a);todo+=flow(a)
par={a:a for a in reach}
def f(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
cut=[]
for a in reach:
    if a in(0x76bc,0x17302,0x787a):continue
    for t in flow(a):
        if t not in reach:print("missing %x>%x"%(a,t));continue
        if rts(t):continue
        if t in E:cut.append((a,t));continue
        par[f(a)]=f(t)
PEA=set()
for a in list(reach):
    if ins[a][1]=="pea.l":
        t=int(re.search(r"\$([0-9a-f]+)",ins[a][2])[1],16);PEA.add(t);par[f(a)]=f(t)
g=collections.defaultdict(set)
for a,t in cut:
    if f(a)!=f(t):g[f(a)].add(f(t))
# strongly connected groups are merged
idx={};low={};st=[];on=set();n=[0]
def sc(v):
    idx[v]=low[v]=n[0];n[0]+=1;st.append(v);on.add(v)
    for w in g[v]:
        if w not in idx:sc(w);low[v]=min(low[v],low[w])
        elif w in on:low[v]=min(low[v],idx[w])
    if low[v]==idx[v]:
        c=[]
        while 1:
            w=st.pop();on.discard(w);c.append(w)
            if w==v:break
        for w in c[1:]:par[f(w)]=f(c[0])
for v in {f(a) for a in reach}:
    if v not in idx:sc(v)
comp=collections.defaultdict(list)
for a in sorted(reach):comp[f(a)].append(a)
if __name__=="__main__":
    z=sorted(((len(v),hex(v[0]),hex(v[-1])) for v in comp.values()),reverse=True)
    print(len(reach),len(ins),len(comp),z[:25])
