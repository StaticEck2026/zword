# finds the code in SWOS: follows it from the start, then grows through pointers. Every address in an instruction must be in the relocation list and every relocation inside code must be such an address
import re,struct,capstone,pickle,collections,sys
B=0x100000
class Prog:
    def __init__(s,n):
        s.n=n;s.p=open("un/"+n,"rb").read();r=open("un/"+n+".REL","rb").read();s.end=B+len(s.p)
        s.rel={B+x-1 for x in struct.unpack(">%dI"%(len(r)//4),r) if x+2<len(s.p) and B<=struct.unpack(">I",s.p[x-1:x+3])[0]<B+0x80000}
        s.ins={};s.own={};s.subs=set();s.calls=collections.defaultdict(set);s.refs=collections.defaultdict(set);s.why={}
        s.md=capstone.Cs(capstone.CS_ARCH_M68K,capstone.CS_MODE_M68K_020);s.memo={};s.todo=[];s.fail=set()
        c=collections.Counter(m[1] for m in re.finditer(rb'\x33\xfc..\x00\x00..\x4e\xb9(....)',s.p,re.S));s.stop=int.from_bytes(c.most_common(1)[0][0],'big');print('error stop',hex(s.stop),c.most_common(2))
    def W(s,a):return struct.unpack(">H",s.p[a-B:a-B+2])[0]
    def SW(s,a):return struct.unpack(">h",s.p[a-B:a-B+2])[0]
    def L(s,a):return struct.unpack(">I",s.p[a-B:a-B+4])[0]
    def dis(s,a):
        if a in s.memo:return s.memo[a]
        r=None
        if a+10<=s.end:
            i=next(s.md.disasm(s.p[a-B:a-B+10],a),None)
            if i is not None and not i.mnemonic.startswith("dc") and i.mnemonic!="illegal":
                w=s.W(a);r=(i.size,i.mnemonic,i.op_str)
                if w&0xffc0 in(0x0000,) and i.mnemonic=="ori.b" and s.W(a+2)&0xff00:r=None
                if r:
                    # relocations inside must be long operands, and long operands that look like addresses must be relocated
                    rl=[x for x in range(a,a+i.size) if x in s.rel]
                    vals=[int(t,16) for t in re.findall(r"\$([0-9a-f]+)",i.op_str)]
                    for x in rl:
                        if x<a+2 or x&1 or s.L(x) not in vals:r=None
                    if r:
                        for t in re.findall(r"\$([0-9a-f]+)\.l",i.op_str):
                            t=int(t,16)
                            if t in range(B,B+0x80000) and not any(s.L(x)==t for x in rl):r=None
                            elif not(t<0x100000 or B<=t<B+0x80000 or 0xbf0000<=t<0xe00000 or 0xf80000<=t<0x1000000):r=None
        s.memo[a]=r;return r
    def flow(s,a0,strict=False):
        """follow code from a0; returns (instructions, calls) or None when something is wrong"""
        I={};todo=[a0];C=collections.defaultdict(set)
        while todo:
            a=todo.pop()
            while a not in I and s.own.get(a)!=a:
                if a in s.own or a&1 or not B<=a<s.end:
                    if strict:return None
                    break
                d=s.dis(a)
                if d is None:
                    if strict:return None
                    s.bad.append((a,a0));break
                z,m,o=d;I[a]=d;b=m.split(".")[0];nx=a+z
                if b in("jsr","bsr","jmp","bra") or re.fullmatch(r"b(cc|cs|eq|ge|gt|hi|le|ls|lt|mi|ne|pl|vc|vs|hs|lo)|db\w+",b):
                    t=re.search(r"\$([0-9a-f]+)(\.[wl])?$",o)
                    if t and "(" not in o:
                        t=int(t[1],16)
                        if B<=t<s.end:
                            if b in("jsr","bsr"):C[t].add(a)
                            else:todo.append(t)
                        elif strict and t>=0x180000 and not 0xf80000<=t<0x1000000:return None
                    else:
                        t=re.fullmatch(r"\$([0-9a-f]+)\(pc\)",o)
                        if t:todo.append(int(t[1],16))
                if b in("rts","rte","rtr","jmp","bra") or b=="jsr" and s.L(a+2)==s.stop:break
                a=nx
        return I,C
    def add(s,a,why,strict=True,sub=True):
        if s.own.get(a)==a:
            if sub:s.subs.add(a)
            return True
        s.bad=[];f=s.flow(a,strict)
        if not f:return False
        I,C=f
        if strict and why not in("ptr","call") and len(I)<3 and not(why=="after" and s.W(a)==0x4e75):return False
        for x,d in I.items():
            s.ins[x]=d
            for k in range(x,x+d[0]):s.own[k]=x
            for t in re.findall(r"\$([0-9a-f]{5,6})",d[2]):s.refs[int(t,16)].add(x)
        if sub:s.subs.add(a);s.why[a]=why
        for t,c in C.items():s.calls[t]|=c;s.todo.append(t)
        return True
    def grow(s):
        print(s.n,"entry",s.add(B+0xc4,"start",False),"bad",[(hex(x),hex(y)) for x,y in s.bad][:10])
        while 1:
            n=len(s.ins)
            while s.todo:
                t=s.todo.pop()
                if not s.add(t,"call"):s.fail.add(t)
            for r in sorted(s.rel):                     # pointers in tables and in instructions
                t=s.L(r)
                if t in s.own or t&1 or not B+0xc4<=t<s.end:continue
                o=s.own.get(r)
                if o is not None and not s.ins[o][1].startswith(("move.l","jsr","jmp","pea","movea","lea","cmpi.l")):continue
                s.add(t,"ptr" if o is None or s.ins[o][1].startswith("move.l") else "lea")
            for a in list(s.ins):                       # code after the end of other code
                if s.ins[a][1].split(".")[0] in("rts","rte","jmp","bra") or s.ins[a][1]=="jsr" and s.L(a+2)==s.stop:
                    e=a+s.ins[a][0]
                    if e not in s.own and not (s.dis(e) or (0,"ori"))[1].startswith("ori"):s.add(e,"after")
            if len(s.ins)==n:
                k=0
                for t in sorted(s.fail):                # really called, but runs into data somewhere: keep what is sound
                    if t not in s.own and s.add(t,"call",False):s.odd=getattr(s,"odd",[])+[(hex(t),[hex(x) for x,_ in s.bad])];k=1
                if not k:break
if __name__=="__main__":
    for n in("SWOS","SWOS2"):
        s=Prog(n);s.grow();cov=len(s.own);inr=sum(1 for r in s.rel if r in s.own)
        print(len(s.ins),"instructions",len(s.subs),"routines",cov,"bytes of",len(s.p),"relocations in code",inr,"of",len(s.rel))
        g=[];a=B
        while a<s.end:
            if a in s.own:a+=1;continue
            e=a
            while e<s.end and e not in s.own:e+=1
            if e-a>=200:g.append((e-a,hex(a)))
            a=e
        print(len(g),sorted(g,reverse=True)[:45])
        print('failed calls',[(hex(x),[hex(y) for y in list(s.calls[x])[:3]]) for x in sorted(s.fail) if s.own.get(x)!=x]);print('odd',getattr(s,'odd',0));s.md=None;pickle.dump(s,open(n+".pkl","wb"))
