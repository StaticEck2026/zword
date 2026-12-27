# turns the traced 68000 program into Rust: one function per connected piece of code
import re,sys,os,collections
from parts import *
OUT=sys.argv[1] if len(sys.argv)>1 else "rs/game/src"
WAIT={0x7956,0x7d08,0x7dc4,0x80c8,0x9fc0,0xa062,0xefaa,0xf8d0,0x10fa8,0x111c8,0x1129c,0x112b2,0x12ba4,0x14846,0x15eca,0x17286,0x17298,0x175f4,0x18530,0xf8312,0xf8994,0xfb2c8,0xff324}
SELF={0x76bc,0x17302,0x787a}
OWN={0x1a370:"pads"}         # routines written by hand (src/own.rs)
SZ={"b":1,"w":2,"l":4}
def split(o):return re.split(r", (?![^(]*\))",o) if o else []
def num(s):
    s=s.strip();neg=s.startswith("-");s=s.lstrip("-");v=int(s[1:],16) if s[0]=="$" else int(s)
    return -v if neg else v
def h(v):return "0x%x"%(v&0xffffffff)
def reg(r):return "m.%s[%s]"%(r[0],r[1])
CC=dict(eq="m.z",ne="!m.z",mi="m.n",pl="!m.n",cs="m.c",cc="!m.c",vs="m.v",vc="!m.v",hi="!m.c&&!m.z",ls="(m.c||m.z)",ge="m.n==m.v",lt="m.n!=m.v",gt="(!m.z&&m.n==m.v)",le="(m.z||m.n!=m.v)",t="true",f="false",ra="false")
MASK={1:"0xff",2:"0xffff",4:"0xffffffff"}
def addr(o,sz,L,pc):
    """Rust expression for the address of a memory operand; steps the register if asked"""
    m=re.fullmatch(r"-\((a\d)\)",o)
    if m:
        r=reg(m[1]);n=2 if sz==1 and m[1]=="a7" else sz
        L.append("%s=%s.wrapping_sub(%d);"%(r,r,n));return r
    m=re.fullmatch(r"\((a\d)\)\+",o)
    if m:
        r=reg(m[1]);n=2 if sz==1 and m[1]=="a7" else sz
        t="t%d"%len(L);L.append("let %s=%s;%s=%s.wrapping_add(%d);"%(t,r,r,r,n));return t
    m=re.fullmatch(r"(-?\$[0-9a-f]+)?\((a\d)\)",o)
    if m:
        d=num(m[1]) if m[1] else 0
        return reg(m[2])+(".wrapping_add(%s)"%h(d) if d else "")
    m=re.fullmatch(r"(-?\$[0-9a-f]+)?\((a\d), ([da]\d)\.([wl])\)",o)
    if m:
        d=num(m[1]) if m[1] else 0;x=reg(m[3])
        if m[4]=="w":x="(%s as i16 as u32)"%x
        return reg(m[2])+".wrapping_add(%s)"%x+(".wrapping_add(%s)"%h(d) if d else "")
    m=re.fullmatch(r"(\$[0-9a-f]+)\(pc\)",o)
    if m:return h(num(m[1]))
    m=re.fullmatch(r"(\$[0-9a-f]+)\.([wl])",o)
    if m:
        v=num(m[1])
        if m[2]=="w" and v>=0x8000:v|=0xffff0000
        return h(v)
    raise Exception("ea %s at %x"%(o,pc))
def val(o,sz,L,pc):
    if o[0]=="#":return h(num(o[1:])&(1<<8*sz)-1)
    if re.fullmatch(r"[da]\d",o):return reg(o)+("&"+MASK[sz] if sz<4 else "")
    if o=="sr":return "m.sr()"
    return "m.r%d(%s)"%(sz*8,addr(o,sz,L,pc))
def put(o,sz,v,L,pc,at=None):
    if re.fullmatch(r"d\d",o):
        r=reg(o);L.append("%s=%s;"%(r,v) if sz==4 else "%s=(%s&!%s)|(%s);"%(r,r,MASK[sz],v));return
    if re.fullmatch(r"a\d",o):raise Exception("put a")
    L.append("m.w%d(%s,%s);"%(sz*8,at or addr(o,sz,L,pc),v))
def bits(l):
    out=[]
    for p in l.split("/"):
        if "-" in p:a,b=p.split("-");out+=["%s%d"%(a[0],i) for i in range(int(a[1]),int(b[1])+1)]
        else:out.append(p)
    return out
SETS={"move","moveq","add","addi","addq","sub","subi","subq","cmp","cmpi","cmpa","clr","tst","and","andi","or","ori","eor","eori","neg","not","asl","asr","lsl","lsr","rol","ror","roxl","roxr","ext","swap","mulu","muls","divu","divs"}
def usesflags(m,o):
    b=m.split(".")[0]
    if b in("rts","rte","bsr","jsr","jmp"):return True
    if "sr" in o or "ccr" in o:return True
    if b in("roxl","roxr"):return False
    if b[0]=="b" and b not in("bra","btst","bset","bclr","bchg"):return True
    if b[:2]=="db":return b not in("dbra","dbf")
    return b in("seq","sne","slt","sgt","sle","sge","smi","spl","scc","scs","shi","sls")
def setsflags(m,o):
    b=m.split(".")[0]
    if b not in SETS:return False
    if b in("divu","divs","asl","asr","lsl","lsr","rol","ror"):return True
    if b in("addq","subq") and re.search(r", a\d$",o):return False
    return not o.endswith("sr")
def tail(a,k):
    """text for going on at address a from piece k"""
    if a not in reach:return "return m.lost(%s);"%h(a)
    if rts(a):return "return m.rts();"
    if f(a)==k:return "pc=%s;continue 'l;"%h(a)
    return "return %s(m,%s);"%(name(f(a)),h(a))
names={}
def name(k):return "g%x"%comp[k][0]
def one(a,k,live):
    s,m,o=ins[a];b,_,x=m.partition(".");sz=SZ.get(x,2);p=split(o);n=a+s;L=[]
    F=live
    if b=="nop":return L
    if b=="rts":return ["return m.rts();"]
    if b=="rte":return ["return m.rte();"]
    if a in SELF:return ["m.a[7]=0xfffffffe;","m.ret=%s;"%h(n),"return;"]
    if b in("bsr","jsr"):
        r=n+inl.get(n,(0,))[0]
        if "(" in o:L.append("let t=%s;"%addr(o,4,L,a));c="call(m,t)"
        else:
            t=tgt(o);c="own::%s(m)"%OWN[t] if t in OWN else "m.rts()" if rts(t) else "%s(m,%s)"%(name(f(t)),h(t))
            if t==n:raise Exception("pc push")
        L.append("m.push(%s);%s;if m.ret!=%s{return;}"%(h(n),c,h(r)));return L
    if b=="jmp" and "(" in o:
        if o=="(a1)":return ["m.ret=m.a[1];return;"]
        return ["return call(m,%s);"%addr(o,4,L,a)]
    if b in("bra","jmp"):return [tail(tgt(o),k)]
    if b[0]=="b" and b not in("btst","bset","bclr","bchg"):
        return ["if %s{%s%s}"%(CC[b[1:]],"m.frame();if m.stop{m.ret=1;return;}" if a in WAIT else "",tail(tgt(o),k))]
    if b[:2]=="db":
        r=reg(p[0]);c=CC[b[2:]];w="{let t=(%s as u16).wrapping_sub(1);%s=(%s&!0xffff)|t as u32;if t!=0xffff{%s}}"%(r,r,r,tail(tgt(o),k))
        return [w if c=="false" else "if !(%s)%s"%(c,w)]
    if b=="movem":
        if re.match(r"[da]\d([-/]|$)",p[0]):
            l=bits(p[0]);L.append("let mut t=%s;"%(reg(p[1][2:4])+".wrapping_sub(%d)"%(sz*len(l)) if p[1][0]=="-" else addr(p[1],sz,L,a)))
            for r in l:L.append("m.w%d(t,%s);t=t.wrapping_add(%d);"%(sz*8,reg(r)+("&0xffff" if sz==2 else ""),sz))
            if p[1][0]=="-":L.append("%s=t.wrapping_sub(%d);"%(reg(p[1][2:4]),sz*len(l)))
            else:L.append("let _=t;")
        else:
            l=bits(p[1]);inc=p[0].endswith("+")
            L.append("let mut t=%s;"%(reg(p[0][1:3]) if inc else addr(p[0],sz,L,a)))
            for r in l:L.append("%s=m.r%d(t)%s;t=t.wrapping_add(%d);"%(reg(r),sz*8," as i16 as u32" if sz==2 else "",sz))
            L.append("%s=t;"%reg(p[0][1:3]) if inc else "let _=t;")
        return L
    if b=="lea":L.append("%s=%s;"%(reg(p[1]),addr(p[0],4,L,a)));return L
    if b=="pea":L.append("let v=%s;m.push(v);"%addr(p[0],4,L,a));return L
    if b=="exg":return ["let v=%s;%s=%s;%s=v;"%(reg(p[0]),reg(p[0]),reg(p[1]),reg(p[1]))]
    if b=="swap":
        r=reg(p[0]);L.append("%s=%s.rotate_left(16);"%(r,r))
        if F:L.append("m.nz4(%s);"%r)
        return L
    if b=="ext":
        r=reg(p[0]);L.append("%s=(%s&!0xffff)|(%s as i8 as u16 as u32);"%(r,r,r) if sz==2 else "%s=%s as i16 as u32;"%(r,r))
        if F:L.append("m.nz%d(%s);"%(sz,r+("&0xffff" if sz==2 else "")))
        return L
    if b in("movea","adda","suba","cmpa"):
        v=val(p[0],sz,L,a);r=reg(p[1])
        if sz==2:v="(%s) as i16 as u32"%v if v[:2]!="0x" else h(int(v,16)|(0xffff0000 if int(v,16)&0x8000 else 0))
        if b=="movea":L.append("%s=%s;"%(r,v))
        elif b=="cmpa":L.append("let v=%s;m.cmp4(v,%s);"%(v,r))
        else:L.append("let v=%s;%s=%s.wrapping_%s(v);"%(v,r,r,b[:3]))
        return L
    if b=="move" and x=="":return []
    if b=="move" and p[1]=="sr":L.append("let v=%s;m.set_sr(v);"%val(p[0],2,L,a));return L
    if p and p[-1]=="ccr" and b=="move":L.append("let v=%s;m.set_sr(m.sr()&0xff00|v&0xff);"%val(p[0],2,L,a));return L
    if p and p[-1]=="ccr":L.append("m.set_sr(m.sr()%s%s);"%({"eori":"^","ori":"|"}[b],val(p[0],1,L,a)));return L
    if b=="moveq":
        v=num(p[0][1:])&255;v=v|0xffffff00 if v&128 else v
        L.append("%s=%s;"%(reg(p[1]),h(v)))
        if F:L.append("m.nz4(%s);"%h(v))
        return L
    if b=="move":
        L.append("let v=%s;"%val(p[0],sz,L,a));put(p[1],sz,"v",L,a)
        if F:L.append("m.nz%d(v);"%sz)
        return L
    if b=="clr":
        put(p[0],sz,"0",L,a)
        if F:L.append("m.nz4(0);")
        return L
    if b=="tst":
        L.append("let v=%s;"%val(p[0],sz,L,a))
        if F:L.append("m.nz%d(v);"%sz)
        return L if F or "(" in o else []
    if b[0]=="s" and b[1:] in CC:
        put(p[0],1,"if %s{0xff}else{0}"%CC[b[1:]] if b!="st" else "0xff",L,a);return L
    if b in("btst","bset","bclr","bchg"):
        L.append("let b=%s;"%(val(p[0],4,L,a) if p[0][0]!="#" else h(num(p[0][1:]))))
        dr=re.fullmatch(r"d\d",p[1]);
        L.append("let b=1u32<<(b&%d);"%(31 if dr else 7))
        if dr:L.append("let v=%s;"%reg(p[1]));at=None
        elif p[1][0]=="#":L.append("let v=%s;"%h(num(p[1][1:])))
        else:L.append("let at=%s;let v=m.r8(at);"%addr(p[1],1,L,a));at="at"
        L.append("m.z=v&b==0;")
        if b!="btst":put(p[1],4 if dr else 1,{"bset":"v|b","bclr":"v&!b","bchg":"v^b"}[b],L,a,at)
        return L
    if b in("mulu","muls"):
        L.append("let v=%s;"%val(p[0],2,L,a));r=reg(p[1])
        L.append("%s=(v&0xffff)*(%s&0xffff);"%(r,r) if b=="mulu" else "%s=((v as i16 as i32)*(%s as i16 as i32)) as u32;"%(r,r))
        if F:L.append("m.nz4(%s);"%r)
        return L
    if b in("divu","divs"):
        L.append("let v=%s;let q=m.%s(v&0xffff,%s);%s=q;"%(val(p[0],2,L,a),b,reg(p[1]),reg(p[1])));return L
    if b in("asl","asr","lsl","lsr","rol","ror","roxl","roxr"):
        if len(p)==1:p=["#1"]+p
        L.append("let s=%s;"%(h(num(p[0][1:])) if p[0][0]=="#" else reg(p[0])+"&63"))
        if re.fullmatch(r"d\d",p[1]):L.append("let v=%s;"%val(p[1],sz,L,a));at=None
        else:L.append("let at=%s;let v=m.r%d(at);"%(addr(p[1],sz,L,a),sz*8));at="at"
        L.append("let r=m.%s(v,s,%d);"%(b,sz*8));put(p[1],sz,"r",L,a,at);return L
    q={"addi":"add","addq":"add","subi":"sub","subq":"sub","cmpi":"cmp","andi":"and","ori":"or","eori":"eor"}.get(b,b)
    if b in("neg","not"):
        if re.fullmatch(r"d\d",p[0]):L.append("let v=%s;"%val(p[0],sz,L,a));at=None
        else:L.append("let at=%s;let v=m.r%d(at);"%(addr(p[0],sz,L,a),sz*8));at="at"
        if b=="not":
            L.append("let r=!v&%s;"%MASK[sz])
            if F:L.append("m.nz%d(r);"%sz)
        else:L.append("let r=m.sub%d(v,0);"%sz)
        put(p[0],sz,"r",L,a,at);return L
    if q in("add","sub") and re.fullmatch(r"a\d",p[1]):
        r=reg(p[1]);L.append("%s=%s.wrapping_%s(%s);"%(r,r,q,val(p[0],4,L,a)));return L
    if q in("add","sub","cmp","and","or","eor"):
        L.append("let v=%s;"%val(p[0],sz,L,a))
        if re.fullmatch(r"[da]\d",p[1]):L.append("let w=%s;"%val(p[1],sz,L,a));at=None
        else:L.append("let at=%s;let w=m.r%d(at);"%(addr(p[1],sz,L,a),sz*8));at="at"
        if q=="cmp":L.append("m.cmp%d(v,w);"%sz);return L
        if q in("add","sub"):L.append("let r=m.%s%d(v,w);"%(q,sz))
        else:
            L.append("let r=w%sv;"%{"and":"&","or":"|","eor":"^"}[q])
            if F:L.append("m.nz%d(r);"%sz)
        put(p[1],sz,"r",L,a,at);return L
    raise Exception("%x %s %s"%(a,m,o))
# is the result of the comparison flags of an instruction ever looked at?
need={}
def liveness():
    use={a:usesflags(*ins[a][1:]) for a in reach};st={a:setsflags(*ins[a][1:]) for a in reach}
    pred=collections.defaultdict(list)
    for a in reach:
        for t in flow(a):
            if t in reach:pred[t].append(a)
    livein=set(a for a in reach if use[a]);todo=list(livein)
    while todo:
        t=todo.pop()
        for a in pred[t]:
            if a not in livein and not st[a]:livein.add(a);todo.append(a)
    for a in reach:need[a]=any(t in livein for t in flow(a))
liveness()
def fn(k):
    v=comp[k];s=set(v);lab={a for a in v if a in E or a in PEA};back=[a for a in v if a in PEA]
    for a in v:
        fl=flow(a)
        for t in fl:
            if t in s and (t!=a+ins[a][0] or len(fl)>1 and t==fl[0] or ins[a][1][:3] in("bra","jmp")):lab.add(t)
    prev=None
    for a in v:
        if prev is None or prev+ins[prev][0]!=a:lab.add(a)
        prev=a
    # code after inline text goes on at a label of its own
    T=["pub fn %s(m:&mut M,mut pc:u32){'l:loop{match pc{"%name(k)]
    done=set()
    for a in sorted(lab):
        T.append("%s=>{"%h(a));x=a
        while 1:
            for t in one(x,k,need[x]) and ["{"+"".join(one(x,k,need[x]))+"}"] or []:
                T.append(" "+t+" // %x %s %s"%(x,ins[x][1],ins[x][2]))
            fl=flow(x);b=ins[x][1].split(".")[0]
            if b in("rts","rte","jmp","bra") or x in SELF:break
            n=fl[-1]
            if n in lab or n not in s:T.append(" "+tail(n,k));break
            x=n
        T.append("}")
    T.append("_=>return m.lost(pc)}}}")
    if back:
        T[0]=T[0].replace("pub fn g","fn in_g")
        T.append("pub fn %s(m:&mut M,mut pc:u32){loop{in_%s(m,pc);match m.ret{%s=>pc=m.ret,_=>return}}}"%(name(k),name(k),"|".join(map(h,back))))
    return "\n".join(T)
fs=[fn(k) for k in sorted(comp,key=lambda k:comp[k][0])]
N=8;tot=sum(map(len,fs));part=[[] for _ in range(N)];c=0
for t in fs:part[min(N-1,c*N//tot)].append(t);c+=len(t)
for i in range(N):
    open("%s/p%d.rs"%(OUT,i),"w").write("// made by gen.py - do not edit\n#![allow(unused_braces,unused_mut,unused_parens,unused_variables,unused_assignments,unreachable_code,unused_labels)]\nuse crate::*;\n"+"\n".join(part[i])+"\n")
T=["// made by gen.py - do not edit","use crate::*;","pub fn call(m:&mut M,a:u32){match a&0xffffff{"]
for k in comp:
    e=[a for a in comp[k] if a in E]
    if e:T.append("%s=>%s(m,a&0xffffff),"%("|".join(map(h,sorted(e))),name(k)))
T.append("_=>m.lost(a)}}")
open(OUT+"/calls.rs","w").write("\n".join(T)+"\n")
