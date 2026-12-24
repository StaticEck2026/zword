# second pass: finds code reached only through tables of addresses
exec(open("find.py").read().split("gaps=[]")[0])
import collections
h=lambda a:struct.unpack(">H",R[a:a+2])[0];L=lambda a:struct.unpack(">I",R[a:a+4])[0]
PRT={0x11a36,0x11b92,0x11de2,0x11d96};LOAD=0x1172c
inC=lambda a:0x76b2<=a<0x1ad90 or 0xf600e<=a<0xffb20
def valid(a,depth=14):
    p=a
    for n in range(depth):
        if p in ins:return True
        i=next(md.disasm(R[p:p+12],p),None)
        if i is None or i.mnemonic.startswith("dc") or not inC(p):return False
        if i.mnemonic.startswith(("ori.b","btst")) and h(p)==0:return False
        m=re.search(r"\$([0-9a-f]+)(?:\.[lw])?$",i.op_str)
        if i.mnemonic in("jsr","jmp") or i.mnemonic[0]=="b" and i.mnemonic[1:3] in("sr","ra"):
            if m:
                t=int(m[1],16)
                if not inC(t) and "(" not in i.op_str:return False
                if i.mnemonic in("jsr","bsr.w","bsr.b"):
                    if t in PRT:p+=i.size;p+=h(p)+(h(p)&1);continue
                    if t==LOAD:p+=i.size+8;continue
        if i.mnemonic in("rts","jmp","bra.w","bra.b","rte"):return True
        p+=i.size
    return True
new={}
def walk(s):
    st=[s]
    while st:
        p=st.pop()
        while p not in ins and inC(p):
            i=next(md.disasm(R[p:p+12],p),None)
            if i is None or i.mnemonic.startswith("dc"):print("  bad at %x from %x"%(p,s));break
            ins[p]=(i.size,i.mnemonic,i.op_str);new[p]=1;m=i.mnemonic
            t=re.search(r"\$([0-9a-f]+)(\.[lw])?$",i.op_str);t=int(t[1],16) if t and "(" not in i.op_str and "#" not in i.op_str.split(",")[-1] else None
            q=p+i.size
            if m in("rts","rte"):break
            if m=="jmp" or m.startswith("bra"):
                if t:p=t;continue
                print("  computed jump %x %s"%(p,i.op_str));break
            if m in("jsr",) or m.startswith("bsr"):
                if t is not None:
                    subs.setdefault(t,[]) if isinstance(subs,dict) else subs.add(t) if isinstance(subs,set) else None
                    st.append(t)
                    if t in PRT:n=h(q);inl[q]=(n+(n&1),"text");q+=n+(n&1)
                    elif t==LOAD:inl[q]=(8,"map");q+=8
                else:print("  computed call %x %s"%(p,i.op_str))
            elif m.startswith(("db","b")) and m.split(".")[0] not in("btst","bset","bclr","bchg") and t is not None:st.append(t)
            p=q
def free(a):
    return a not in ins and not any(a-k in ins and ins[a-k][0]>k for k in(2,4,6,8))
if __name__=="__main__":
    seeds=[int(x,16) for x in open("seeds.txt").read().split()] if __import__("os").path.exists("seeds.txt") else []
    for _ in range(4):
        ins2=bytearray(len(R))
        for a in ins:
            for k in range(ins[a][0]):ins2[a+k]=1
        for a in range(0x300,len(R)-3,2):
            if 0x1ad90<=a<0xf600e or a==0xfe39c or ins2[a] or ins2[a+3]:continue
            t=L(a)
            if inC(t) and t%2==0 and free(t) and valid(t):seeds.append(t);print("table entry %x -> %x"%(a,t))
        for s in seeds:
            if s not in ins:walk(s)
        seeds=[]
    print("new instructions",len(new));[ins.pop(x,0) for x in(0xf7940,0xfa9f6,0xf793c,0xfa9f0,0xfa9f4)];pickle.dump((ins,subs,refs,inl,calls),open("t4.pkl","wb"))
