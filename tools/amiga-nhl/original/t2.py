import re,struct,capstone,pickle,collections,bisect,sys
R=open("rom/nhl94.bin","rb").read();N=len(R)
md=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_M68K_000)
W=lambda a:struct.unpack(">H",R[a:a+2])[0];L=lambda a:struct.unpack(">I",R[a:a+4])[0];SW=lambda a:struct.unpack(">h",R[a:a+2])[0]
INL={0x11a36:"s",0x11b92:"s",0x11de2:"s",0x11d96:"s",0x1172c:8}
CC=r"b(cc|cs|eq|ge|gt|hi|le|ls|lt|mi|ne|pl|vc|vs|hs|lo)|db\w+"
class T:
    def __init__(s):
        s.ins={};s.subs=set();s.refs=collections.defaultdict(set);s.bad=[];s.inl={};s.ind=[];s.calls=collections.defaultdict(set)
    def run(s,seeds,sub=True):
        todo=list(seeds)
        if sub:s.subs|=set(seeds)
        while todo:
            a=todo.pop()
            while a not in s.ins and 0x200<=a<N-1:
                i=next(md.disasm(R[a:a+10],a),None)
                if i is None or i.mnemonic.startswith("dc") or W(a)==0 and (W(a+2)==0 or W(a+2)>255):s.bad.append(a);break
                m,o,z=i.mnemonic,i.op_str,i.size
                if W(a)&0xf1ff==0x13c and z==6:o=o.split("#")[0]+"#$%x"%(W(a+2)&255);z=4;m="btst.b"
                s.ins[a]=(z,m,o);nx=a+z;b=m.split(".")[0]
                for t in re.findall(r"\$([0-9a-f]+)",o):
                    t=int(t,16)
                    if 0x200<=t<N:s.refs[t].add(a)
                if b in("jmp","jsr","bsr","bra") or re.fullmatch(CC,b):
                    t=re.search(r"\$([0-9a-f]+)(\.[wl])?$",o)
                    if t and "(" not in o:
                        t=int(t[1],16)
                        if t<N and not t&1:
                            todo.append(t)
                            if b in("jsr","bsr"):
                                s.subs.add(t);s.calls[t].add(a)
                                if t in INL:
                                    n=INL[t] if INL[t]!="s" else W(nx)+(W(nx)&1)
                                    s.inl[nx]=(n,t);nx+=n
                    elif "(" in o:
                        s.ind.append(a)
                        t=re.fullmatch(r"\$([0-9a-f]+)\(pc\)",o)
                        if t:todo.append(int(t[1],16))
                a=nx
                if b in("rts","rte","rtr","jmp","bra","illegal","stop"):break
V=sorted({L(i*4) for i in range(1,64)}&set(range(0x200,N,2)))
def words(t,s,n):  # word table of offsets relative to s
    return [s+SW(s+2*i) for i in range(n)]
if __name__=="__main__":
    t=T();t.run(V)
    print(len(t.ins),len(t.subs),"bad",[hex(x) for x in t.bad],"inline",len(t.inl));
    for a in t.ind:print(hex(a),*t.ins[a][1:])
    cov=bytearray(N)
    for a,v in t.ins.items():cov[a:a+v[0]]=b"\1"*v[0]
    for a,(n,_) in t.inl.items():cov[a:a+n]=b"\1"*n
    # gaps
    for lo,hi in((0x7600,0x1b400),(0xf6000,0x100000)):
        g=[(m.start()+lo,m.end()+lo) for m in re.finditer(rb"\0+",bytes(cov[lo:hi]))]
        print("covered",sum(cov[lo:hi]),"of",hi-lo)
        for x,y in g:
            if y-x>=24:print(hex(x),hex(y),y-x,"refs",len([1 for r in range(x,y) if r in t.refs]),"rts",sum(W(q)==0x4e75 for q in range(x,y,2)),R[x:x+16].hex())
