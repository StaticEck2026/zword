import os,sys
from reach import *
from natives import N
import taint
ENT,RET=taint.run()
BIG={k for k,v in taint.WIDE.items() if v}|{k for k,v in RET.items() if v}  # these look at more than 32 bits of a product
HK={n:i for i,n in enumerate(sorted(set(N.values())))}
sg=lambda s,a:"%s_%08x"%(s,a)
def R(n):return "0" if n==0 else "c.r[%d]"%n
def longlo(s,q):
    "does this mflo fetch a long product?"
    w=W[s]
    for z in range(q-1,q-60,-1):
        if w[z]>>26==0 and 24<=w[z]&63<=31:return w[z]&63==29
    return False
# JUMPS: Quickstart and the demonstration leave the menus with a long jump back into the main loop. It happens in one
# place and always through the same two callers, so they hand it on: each returns at once, the main loop goes on where the mark was set.
LEAP={("a",0x800ab030):("m_80019760(c);p=0x800ab13c;continue;","m_80019760(c);unsafe{cpu::LEAP=true}return;"),
      ("a",0x800bdc30):("a_800ab030(c);","a_800ab030(c);if unsafe{cpu::LEAP}{return;}"),
      ("m",0x800164d8):("p=0x80016764;continue;}\n0x80016764=>{","if unsafe{std::mem::replace(&mut *(&raw mut cpu::LEAP),false)}{c.r[2]=1;p=0x80016518;continue;}p=0x80016764;continue;}\n0x80016764=>{")}
LEAP[("a",0x800a765c)]=("0x800a7860=>{","0x800a7860=>{start_side(c);")  # the teams are only known at the end of the page's preparation
# the match counts time in whole ticks, a few more in one step than in the next, and everybody moves in uneven jumps; the
# same time handed out evenly (two hundredths of a tick for every hundredth of a second, by the beats that really went by)
LEAP[("b",0x800d1608)]=("c.sw(c.r[1].wrapping_add(904),c.r[2]);p=0x800d16b0;","c.r[2]=even(c,c.r[2]);c.sw(c.r[1].wrapping_add(904),c.r[2]);p=0x800d16b0;")
EVEN="""
fn even(c:&mut C,v:u32)->u32{unsafe{let n=(cpu::BEATS-LAST).clamp(1,6);LAST=cpu::BEATS;if !cpu::EVEN||c.lbu(0x80094138)&1!=0{return v}c.sw(0x8004efd0,0);(c.lhu(0x800907ea) as u64*n*100*256/(60*3)).min(0x1aa9f) as u32}}
static mut LAST:u64=0;
"""
# player one starts on his own team, in an exhibition on the home team - not in the middle, where nobody plays and the computer does it all
SIDE="""
fn start_side(c:&mut C){let how=c.lw(0x80089a30);let mine=|c:&mut C,t:u32|{let t=c.lh(t);match how{1=>t<32&&c.lbu(0x800e7838+21*t)==1,2|3=>(0..16).any(|k|c.lbu(0x800e7818+k)==t&&c.lbu(0x800e7838+21*k)==1),_=>false}};
let side=!mine(c,0x80089a56)&&mine(c,0x80089a58);let keep=(c.r[2],c.r[4],c.r[5]);c.r[4]=0;c.r[5]=side as u32;a_800a656c(c);(c.r[2],c.r[4],c.r[5])=keep;}
"""
def leap(k,t):
    k=(k[0],k[1])
    if k in LEAP:
        a,b=LEAP[k]; assert t.count(a)==1,(k,t.count(a)); t=t.replace(a,b)
        if k[1]==0x800a765c:t+=SIDE
        if k==("b",0x800d1608):t+=EVEN
    return t
def ins(s,p,x):
    "one ordinary instruction as rust"
    op=x>>26;rs=x>>21&31;rt=x>>16&31;rd=x>>11&31;sh=x>>6&31;fn=x&63;im=sx(x);ui=x&0xffff
    S,T=R(rs),R(rt)
    def w(d,e):return "" if d==0 else "c.r[%d]=%s;"%(d,e)
    def add(e,k):return e if k==0 else ("%du32"%(k&0xffffffff) if e=="0" else "%s.wrapping_add(%d)"%(e,k&0xffffffff))
    if x==0:return ""
    if op==0:
        if fn==0:return w(rd,"%s<<%d"%(T,sh) if rt else "0")
        if fn==2:return w(rd,"%s>>%d"%(T,sh) if rt else "0")
        if fn==3:return w(rd,"((%s as i32)>>%d) as u32"%(T,sh) if rt else "0")
        if fn==4:return w(rd,"%s<<(%s&31)"%(T+("u32" if not rt else ""),S))
        if fn==6:return w(rd,"%s>>(%s&31)"%(T+("u32" if not rt else ""),S))
        if fn==7:return w(rd,"((%s as i32)>>(%s&31)) as u32"%(T,S))
        if fn in(10,11):return "if %s%s0{%s}"%(T,"==" if fn==10 else "!=",w(rd,S))
        if fn==13:return "c.brk(0x%x,%d);"%(p,x>>16&0x3ff)
        if fn==15:return ""
        if fn==16:return w(rd,"c.hi")
        if fn==17:return "c.hi=%s;"%S
        if fn==18:return w(rd,"c.lo")+("c.h[%d]=(c.l6>>32) as u32;"%rd if longlo(s,(p-SEG[s][0])//4) else "")
        if fn==19:return "c.lo=%s;"%S
        if fn in(24,25,26,27):return "c.%s(%s,%s);"%({24:"mult",25:"multu",26:"div",27:"divu"}[fn],S,T)
        if fn==29:return "c.multd(%s,%s);"%(S,T)
        if fn==58:
            # the product's own register pair still holds it
            w_=W[s];b_=SEG[s][0];q=(p-b_)//4-1
            while not(w_[q]>>26==0 and w_[q]&63==18 and w_[q]>>11&31==rt):
                assert w_[q]>>26!=3 and not(w_[q]>>26==0 and w_[q]&63==9),hex(p)
                q-=1
            assert longlo(s,q) and sh==16,hex(p)
            return w(rd,"(c.h[%d]<<16)|(%s>>16)"%(rt,T))
        if fn in(32,33):
            return w(rd,S if rt==0 else T if rs==0 else "%s.wrapping_add(%s)"%(S,T))
        if fn in(34,35):return w(rd,S if rt==0 else ("%s.wrapping_neg()"%T if rs==0 else "%s.wrapping_sub(%s)"%(S,T)))
        if fn==36:return w(rd,"%s&%s"%(S,T))
        if fn==37:return w(rd,S if rt==0 else T if rs==0 else "%s|%s"%(S,T))
        if fn==38:return w(rd,"%s^%s"%(S,T))
        if fn==39:return w(rd,"!(%s|%s)"%(S,T) if rs or rt else "!0")
        if fn==42:return w(rd,"((%s as i32)<(%s as i32)) as u32"%(S,T))
        if fn==43:return w(rd,"(%s<%s) as u32"%(S,T))
    if op in(8,9):return w(rt,add(S,im))
    if op==10:return w(rt,"((%s as i32)< %d) as u32"%(S,im))
    if op==11:return w(rt,"(%s<%d) as u32"%(S,im&0xffffffff))
    if op==12:return w(rt,"%s&%d"%(S,ui))
    if op==13:return w(rt,"%d"%ui if rs==0 else "%s|%d"%(S,ui))
    if op==14:return w(rt,"%s^%d"%(S,ui))
    if op==15:return w(rt,"0x%x"%(ui<<16))
    A=add(S,im) if rs else "%du32"%(im&0xffffffff)
    if op in(32,33,34,35,36,37,38):
        if op==34:return w(rt,"c.lwl(%s,%s)"%(A,T))
        if op==38:return w(rt,"c.lwr(%s,%s)"%(A,T))
        return "let _v=c.%s(%s);"%({32:"lb",33:"lh",35:"lw",36:"lbu",37:"lhu"}[op],A)+w(rt,"_v") if rt==0 else w(rt,"c.%s(%s)"%({32:"lb",33:"lh",35:"lw",36:"lbu",37:"lhu"}[op],A))
    if op in(40,41,42,43,46):return "c.%s(%s,%s);"%({40:"sb",41:"sh",42:"swl",43:"sw",46:"swr"}[op],A,T)
    if op==47:return ""
    if op==49:return "c.f[%d]=c.lw(%s);"%(rt,A)
    if op==57:return "c.sw(%s,c.f[%d]);"%(A,rt)
    if op==53:return "c.ldc1(%s,%d);"%(A,rt)
    if op==61:return "c.sdc1(%s,%d);"%(A,rt)
    if op==17:
        f=rs;ft=rt;fs=rd;fd=sh
        if f==0:return w(rt,"c.f[%d]"%fs)
        if f==4:return "c.f[%d]=%s;"%(fs,T)
        if f==2:return w(rt,"c.fcr") if fs==31 else w(rt,"0xb00")
        if f==6:return "c.fcr=%s;"%T if fs==31 else ""
        k={16:"s",17:"d",20:"w"}.get(f)
        if k in("s","d"):
            g=lambda n:"c.%s(%d)"%(k,n);o=lambda e:"c.set_%s(%d,%s);"%(k,fd,e)
            if fn<4:return o("%s%s%s"%(g(fs),"+-*/"[fn],g(ft)))
            if fn==4:return o(g(fs)+".sqrt()")
            if fn==5:return o(g(fs)+".abs()")
            if fn==6:return "c.f[%d]=c.f[%d];"%(fd,fs)+("c.f[%d]=c.f[%d];"%(fd+1,fs+1) if k=="d" else "")
            if fn==7:return o("-"+g(fs))
            if fn in(12,13,14,15):return "c.f[%d]=C::to_w(%s as f64,%d);"%(fd,g(fs),fn-12)
            if fn==36:return "c.f[%d]=C::to_w(%s as f64,c.fcr&3);"%(fd,g(fs))
            if fn==32:return "c.set_s(%d,%s as f32);"%(fd,g(fs))
            if fn==33:return "c.set_d(%d,%s as f64);"%(fd,g(fs))
            if fn>=48:
                q=fn&15;e=[]
                a,b=g(fs),g(ft)
                if q&1:e.append("(%s.is_nan()||%s.is_nan())"%(a,b))
                if q&2:e.append("%s==%s"%(a,b))
                if q&4:e.append("%s<%s"%(a,b))
                return "c.cc=%s;"%("||".join(e) or "false")
        if k=="w":
            if fn==32:return "c.set_s(%d,c.f[%d] as i32 as f32);"%(fd,fs)
            if fn==33:return "c.set_d(%d,c.f[%d] as i32 as f64);"%(fd,fs)
    if op==0 and fn in(48,49,50,51,52,54):return "c.brk(0x%x,99);"%p
    raise Exception("no rule for %08x at %x"%(x,p))
# small ones with 64-bit sums, written out
I64='((%s as i32 as i64)<<32|%s as i64)'
BYHAND={
0x8001fae0:"let a=(c.r[4] as i32 as i64)<<16;let b=c.r[5] as i32 as i64;let q=if b==0{if a<0{1}else{-1}}else{a/b};c.r[2]=q as u32;c.x2=(q>>32) as u32;",
0x8001faf0:"let q=((c.r[4] as i32 as i64).wrapping_mul(c.r[5] as i32 as i64) as u64).wrapping_add(0x8000)>>16;c.r[2]=q as u32;c.x2=(q>>32) as u32;",
0x800229d8:"let a=(c.r[5] as u64)<<32|c.r[4] as u64;let b=c.r[6] as i32 as i64 as u64;c.r[2]=if b==0{!0}else{a/b} as u32;",
0x800229f4:"let a=((c.r[5] as u64)<<32|c.r[4] as u64) as i64;let b=c.r[6] as i32 as i64;c.r[2]=if b==0{if a<0{1}else{-1}}else{a.wrapping_div(b)} as u32;",
0x80022a10:"let a=(c.r[5] as u64)<<32|c.r[4] as u64;let b=c.r[6] as i32 as i64 as u64;c.r[2]=if b==0{a}else{a%b} as u32;",
0x80022a2c:"let a=((c.r[5] as u64)<<32|c.r[4] as u64) as i64;let b=c.r[6] as i32 as i64;c.r[2]=if b==0{a}else{a.wrapping_rem(b)} as u32;",
0x80022a48:"let a=(c.r[6] as u64)<<32|c.r[5] as u64;let b=(c.lw(c.r[29]+16) as u64)<<32|c.r[7] as u64;let v=a.wrapping_add(b);",
0x80022a80:"let a=(c.r[6] as u64)<<32|c.r[5] as u64;let v=a<<(c.r[7]&63);",
0x80022aa8:"let a=(c.r[6] as u64)<<32|c.r[5] as u64;let v=a>>(c.r[7]&63);",
0x80022ad0:"let a=(c.r[6] as u64)<<32|c.r[5] as u64;let v=(a as i64>>(c.r[7]&63)) as u64;",
0x80022af8:"let a=(c.r[6] as u64)<<32|c.r[5] as u64;let v=a.wrapping_neg();",
0x80022b20:"let v=((c.r[5] as i32 as i64)<<(c.r[6]&63)) as u64;",
0x80022b38:"let a=(c.r[4] as i32 as i64)<<16;let b=c.r[5] as i32 as i64;let (q,m)=if b==0{(if a<0{1}else{-1},a)}else{(a/b,a%b)};c.sw(c.r[6],m as u32);c.r[2]=q as u32;"}
for _a in(0x80022a48,0x80022a80,0x80022aa8,0x80022ad0,0x80022af8,0x80022b20):BYHAND[_a]+="c.sw(c.r[4],v as u32);c.sw(c.r[4]+4,(v>>32) as u32);"
def wideins(s,p,x):
    "an instruction in a routine where the upper halves matter (x[] holds them)"
    op=x>>26;fn=x&63;rs,rt,rd=x>>21&31,x>>16&31,x>>11&31;T=taint.AT.get((s,p),frozenset())
    V=lambda n:"0i64" if n==0 else "((x[%d] as u64)<<32|c.r[%d] as u64) as i64"%(n,n) if n in T else "(c.r[%d] as i32 as i64)"%n
    sg="x[%d]=((c.r[%d] as i32)>>31) as u32;"
    if p in taint.WIDE[(s,CUR)]:
        if op==0 and fn==42:return "c.r[%d]=((%s)<(%s)) as u32;x[%d]=0;"%(rd,V(rs),V(rt),rd)
        if op==0 and fn==43:return "c.r[%d]=((%s) as u64<(%s) as u64) as u32;x[%d]=0;"%(rd,V(rs),V(rt),rd)
        if op==10:return "c.r[%d]=((%s)<(%d)) as u32;x[%d]=0;"%(rt,V(rs),sx(x),rt)
        if op==0 and fn==3:return "c.r[%d]=((%s)>>%d) as u32;"%(rd,V(rt),x>>6&31)+sg%(rd,rd)
        if op<8 or op in(20,21,22,23):return ""
        raise Exception("wide %x"%p)
    if taint.dbl(x)=="dsrl":return "x[%d]=c.h[%d]>>16;"%(rd,rt)+ins(s,p,x)
    o=ins(s,p,x);d=taint.defs(x)
    if not d:return o
    if op==0 and fn in(36,37,38,39) and (rs in T or rt in T):
        a="x[%d]"%rs if rs in T else "((%s as i32)>>31) as u32"%R(rs);b="x[%d]"%rt if rt in T else "((%s as i32)>>31) as u32"%R(rt) if rt else "0u32"
        return "let u=%s;"%({36:"%s&%s",37:"%s|%s",38:"%s^%s",39:"!(%s|%s)"}[fn]%(a,b))+o+"x[%d]=u;"%d
    return o+sg%(d,d)
def widecond(s,p,x):
    op=x>>26;rs=x>>21&31;rt=x>>16&31;T=taint.AT.get((s,p),frozenset())
    V=lambda n:"0i64" if n==0 else "((x[%d] as u64)<<32|c.r[%d] as u64) as i64"%(n,n) if n in T else "(c.r[%d] as i32 as i64)"%n
    if op in(4,20):return "(%s)==(%s)"%(V(rs),V(rt))
    if op in(5,21):return "(%s)!=(%s)"%(V(rs),V(rt))
    if op in(6,22):return "(%s)<=0"%V(rs)
    if op in(7,23):return "(%s)>0"%V(rs)
    return "(%s)%s0"%(V(rs),"<" if rt&1==0 else ">=")
def cond(x):
    op=x>>26;rs=x>>21&31;rt=x>>16&31;S,T=R(rs),R(rt)
    if op in(4,20):return "%s==%s"%(S,T) if rs!=rt else "true"
    if op in(5,21):return "%s!=%s"%(S,T)
    if op in(6,22):return "(%s as i32)<=0"%S
    if op in(7,23):return "(%s as i32)>0"%S
    if op==1:return "(%s as i32)%s0"%(S,"<" if rt&1==0 else ">=")
    if op==17:return "c.cc" if rt&1 else "!c.cc"
SPIN={("m",0x80022e58),("m",0x80022e40),("m",0x8002d6d0),("m",0x8002d6c0),("m",0x80041be4),("m",0x80041bf4),("m",0x80041c5c),("m",0x80041c6c),("b",0x800cab84),("b",0x800cac58)}  # waiting for another thread
def emit(s,a,known):
    t=emit_(s,a,known)
    for z,p in SPIN:
        if z==s and "0x%x=>{"%p in t:t=t.replace("0x%x=>{"%p,"0x%x=>{h(c,%d);"%(p,HK["spin"]))
    if (s,a)==("m",0x8001696c):n=sg(s,a);t="pub fn %s(c:&mut C){%s_p(c);h(c,%d)}\n"%(n,n,HK["part"])+t.replace("pub fn %s("%n,"fn %s_p("%n,1)
    if s=="m" and a in(0x8002d770,0x8002efe0,0x80013324):t=t.replace("(c:&mut C){","(c:&mut C){h(c,%d);"%HK["watch"],1)  # looking at the clock or at a button
    return t
def emit_(s,a,known):
    global CUR;CUR=a;big=(s,a) in BIG;I=wideins if big else ins
    if s=="m" and a in BYHAND:return "pub fn %s(c:&mut C){%s}\n"%(sg(s,a),BYHAND[a])
    CO=lambda x,p:widecond(s,p,x) if p in taint.WIDE.get((s,a),()) else cond(x)
    RT="c.x2=x[2];return;" if big else "return;"
    AFT=lambda t:("x[2]=c.x2;" if t and RET.get(("m" if t<0x80096400 else s,t)) else "x[2]=((c.r[2] as i32)>>31) as u32;") if big else ""
    w=W[s];b=SEG[s][0];calls,tails,lead,bad=known[(s,a)]
    X=lambda p:w[(p-b)//4]
    def call(t):
        if s=="m" and t>=0x80096400:return "ovl(c,0x%x);"%t
        z="m" if t<0x80096400 else s
        if t in N and z=="m":return "h(c,%d);"%HK[N[t]]
        if (z,t) not in known:return "c.brk(0x%x,98);"%t
        return sg(z,t)+"(c);"
    L=sorted(lead);out=[]
    def go(t):
        if t!=a and t in tails:return call(t)+"return;"
        return "p=0x%x;continue;"%t if t in lead else call(t)+"return;"
    simple=len(L)==1
    for i,l in enumerate(L):
        o=[];p=l
        while 1:
            if p!=l and p in lead:o.append(go(p));break
            if p!=l and p!=a and p in STARTS[s]:o.append(call(p)+"return;");break
            x=X(p);op=x>>26
            if op==3:
                o.append(I(s,p+4,X(p+4)));t=0x80000000|(x&0x3ffffff)<<2;o.append("c.r[31]=0x%x;"%(p+8)+call(t));p+=8;continue
            if op==0 and x&63==9:
                o.append("let t=%s;"%R(x>>21&31)+I(s,p+4,X(p+4))+"c.r[31]=0x%x;at(c,t);"%(p+8)+AFT(0));p+=8;continue
            if op==0 and x&63==8:
                r=x>>21&31;dl=I(s,p+4,X(p+4))
                if r==31:o.append(dl+RT);break
                T=tb(s,(p-b)//4)
                if not T:o.append("c.brk(0x%x,97);return;"%p);break
                o.append("let t=%s;%s match t{%s,_=>{c.brk(0x%x,96);return;}}continue;"%(R(r),dl,",".join("0x%x=>p=0x%x"%(t,t) for t in sorted(set(T[1]))),p));break
            if op==2:
                t=0x80000000|(x&0x3ffffff)<<2
                o.append(I(s,p+4,X(p+4))+go(t));break
            if isbr(x):
                t=p+4+4*sx(x);d=I(s,p+4,X(p+4));lk=op in(20,21,22,23) or (op==1 and x>>16&2) or (op==17 and x>>16&2)
                if op==1 and x>>16&16:raise Exception("bal")
                if x>>16==0x1000:o.append(d+go(t));break
                if lk:o.append("if %s{%s%s}"%(CO(x,p),d,go(t)))
                elif d:o.append("let t=%s;%sif t{%s}"%(CO(x,p),d,go(t)))
                else:o.append("if %s{%s}"%(CO(x,p),go(t)))
                p+=8;continue
            o.append(I(s,p,x));p+=4
        out.append((l,"".join(o)))
    h="pub fn %s(c:&mut C){"%sg(s,a)
    if simple and "continue;" not in out[0][1]:
        t=("let mut x=[0u32;32];" if big else "")+out[0][1]
        if t.endswith("return;") and not big:t=t[:-7]
        return h+t+"}\n"
    return h+("let mut x=[0u32;32];" if big else "")+"let mut p=0x%xu32;loop{match p{\n"%a+"".join("0x%x=>{%s}\n"%q for q in out)+"_=>unreachable!()}}}\n"
if __name__=="__main__":
    O=sys.argv[1];known={};nat=set()
    todo=[(s,a) for s in "mab" for a in STARTS[s] if s!="m" or game(a)]
    # library routines that are only ever passed on by address
    ptr=set()
    for s in "mab":
        w=W[s];e=(END[s]-SEG[s][0])//4
        ptr|={x for x in w[e:]}
        for i in range(e):
            if w[i]>>26==15:
                r=w[i]>>16&31
                for j in range(i+1,i+8):
                    if w[j]>>26==9 and w[j]>>21&31==r:ptr.add((w[i]<<16)+sx(w[j])&0xffffffff);break
    for a in sorted(ptr):
        if a in STARTS["m"] and not game(a) and not 0x800012c8<=a<0x800053d0:
            if a<0x80001200 or a in(0x80019e60,0x80019e70,0x8001cc60,0x8003bbe0,0x8003bfc0):continue
            if a not in N and ("m",a) not in known:print("by address",hex(a),(STARTS["m"][a][1]-a)//4)
            todo.append(("m",a))
    while todo:
        k=todo.pop()
        if k in known or (k[0]=="m" and k[1] in N) or k[1]>=0x84000000:continue
        e=edges(*k);known[k]=e
        if e[3]:print("bad",k[0],hex(k[1]))
        for t in e[0]|e[1]:
            z="m" if t<0x80096400 else k[0]
            if z=="m" and k[0]=="m" and t>=0x80096400:continue
            todo.append((z,t))
    os.makedirs(O,exist_ok=True)
    for f in os.listdir(O):os.remove(O+"/"+f)
    mods=[]
    for s in "mab":
        ks=sorted(k for k in known if k[0]==s);buf="";n=0
        def flush():
            global buf,n
            if buf:
                m="%s%02d"%(s,n);mods.append(m);open(O+"/%s.rs"%m,"w").write("use super::*;\n"+buf);buf="";n+=1
        for k in ks:
            buf+=leap(k,emit(k[0],k[1],known))
            if len(buf)>700000:flush()
        flush()
    t="".join('#[path="%s.rs"] mod %s;pub use %s::*;'%(m,m,m) for m in mods)+"\n"
    for s in "mab":
        ks=[(a,sg(s,a)) for z,a in sorted(known) if z==s]
        if s=="m":ks=sorted(ks+[(a,"|c|h(c,%d)"%HK[n]) for a,n in N.items() if a<0xfffffff0])
        t+="pub static T%s:[(u32,F);%d]=[%s];\n"%(s,len(ks),",".join("(0x%x,%s)"%k for k in ks))
    open(O+"/list.rs","w").write(t);print(len(known),mods)
    open(O+"/hooks.rs","w").write("&["+",".join("sys::"+n for n in HK)+"]")
