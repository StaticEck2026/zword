from parts import *
from parts import _md
def dec(p):return next(_md.disasm(R[p:p+12],p),None)
def meets(a,depth=24):
    """a clean run of code from a that ends in a return or joins known code"""
    p=a;k=0
    for _ in range(depth):
        if p in ins and k:return "joins %x"%p
        i=dec(p)
        if i is None or i.mnemonic.startswith("dc") or not inC(p) or h2(p)==0:return None
        if i.mnemonic in("jsr","jmp") and "(" not in i.op_str:
            t=tgt(i.op_str)
            if not inC(t):return None
        if i.mnemonic in("rts","rte","jmp") or i.mnemonic.startswith("bra"):return "ends %x"%p
        p+=i.size;k+=1
    return "long"
known=set()
for a in ins:
    for k in range(0,ins[a][0],2):known.add(a+k)
c={}
for a in range(0x300,len(R)-3,2):
    if 0x1ad90<=a<0xf600e or a in ins:continue
    t=h4(a)
    if inC(t) and t%2==0 and t not in ins:
        m=meets(t)
        if m:c.setdefault(t,[]).append((hex(a),m,t in known))
for t,v in sorted(c.items()):print(hex(t),len(v),v[:2],[x.mnemonic+" "+x.op_str for x in list(_md.disasm(R[t:t+16],t))[:4]])
