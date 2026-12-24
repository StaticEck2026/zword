# For machines with fast memory: which addresses change when the program runs from a copy there.
# Three lists: longwords to raise in the copy, longwords to raise in chip memory, routines in chip memory that only lead on to the copy.
import subprocess,struct,re,reloc
def lists(img,elf,href,ins,subs):
    L=lambda a:struct.unpack(">I",img[a:a+4])[0]
    copy=set(href);chip=set()
    for l in subprocess.check_output(["m68k-linux-gnu-readelf","-rW",elf],text=True).splitlines():
        q=l.split()
        if len(q)>2 and q[2].startswith("R_68K"):
            if q[2]=="R_68K_32":copy.add(int(q[0],16))
            else:assert q[2] in("R_68K_PC32","R_68K_PC16","R_68K_PC8"),l
    chip|=set(href)
    good=sorted(ins);bad=set();on=0;S=set(subs)              # tables that the tracer took for code: they start with a small number
    for a in good:
        if a in S:on=img[a]==0 or ins[a][1] in("andi.b","ori.b")
        if on:bad.add(a)
    n=0;ptr=set(subs);targets=set()
    code=lambda x:x in ins
    for a,(size,op,arg) in ins.items():
        if a<0x306 or a in bad:continue
        m=re.search(r"\$([0-9a-f]+)$",arg)
        if m and op.split(".")[0][0]=="b" or op.startswith("db"):targets.add(int(m[1],16) if m else 0)
        try:lay=reloc.layout(a)
        except ValueError:continue
        for k,p,z,v in lay:
            if z!=4 or a+p in copy:continue
            x=L(a+p)
            if k=="absl":
                if op.split(".")[0] in("lea","pea"):continue  # an address that is passed on stays what it was
                if 0x76b2<=x<0x23000 or 0x4b5c0<=x<0x100000:copy.add(a+p);n+=1
            elif k=="imm" and code(x) and x>=0x76b2 and (op=="move.l" or x in S):ptr.add(x)
    for a in list(range(0x300,0x23000,2))+list(range(0x4b5c0,0x5b000,2))+list(range(0xf600e,0xffb20,2)):   # tables of routines
        if a not in ins and L(a) in ins and 0x76b2<=L(a)<0x1000000:ptr.add(L(a))
    stub=[];last=-9
    for e in sorted(ptr):
        if e not in ins or e in bad or e<0x76b2:continue
        a=e;ok=1
        while a<e+6:
            if a not in ins or (a>e and (a in ptr or a in targets)):ok=0;break
            a+=ins[a][0]
        if ok:stub.append(e)
    print("left alone",len(bad),"fast memory: %d addresses in the copy (%d in the game), %d routines, %d cannot lead on"%(len(copy),n,len(stub),len(ptr)-len(stub)))
    f=lambda s:struct.pack(">%dI"%(len(s)+1),len(s),*sorted(s))
    return f(copy)+f(chip)+f(stub)
