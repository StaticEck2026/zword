"""6502 -> Rust, one function per routine. Reads the trace (trace.pkl)."""
import pickle,collections,re,sys,os,copy
from flow import *
from names import NAME,PLACE,HEAD
d=pickle.load(open("trace.pkl","rb"));I=d["ins"];OUT="rs/game/src"
SPIN={(0,0x806d),(0,0x8072),(0,0xc7e8)}
MARK={(0,0xd21a),(0,0xfeed)}
END={(0,0x8058),(0,0x80c0)}
TR=d["tr"];TAB=d["tabs"]
def tgt(p):
    m,md,v,n,raw=I[p]
    if p in TR:return TR[p]
    return None if md=="ind" else (p[0],v)
NX=lambda p:(p[0],p[1]+I[p][3])
ENDS=("RTS","RTI","JMP")
def succ(p):
    m,md,v,n,raw=I[p];o=[]
    if m=="JMP":
        if md!="ind" and p not in END:o.append(tgt(p))
    elif m not in ENDS:
        o.append(NX(p))
        if md=="rel":o.append(tgt(p))
    return o
POOL={t for v in TAB.values() for t in v[4]}|{(0,x) for x in d["states"]}
ent=set(d["fn"])|{tgt(p) for p in I if I[p][0]=="JSR"}|POOL
for t in list(ent):
    if t not in I:raise SystemExit("no code %s"%(t,))
def body(e):
    S=set();W=[e]
    while W:
        p=W.pop()
        if p in S or p in ent and p!=e:continue
        if p not in I:raise SystemExit("falls out %s from %s"%(p,e))
        S.add(p);W+=succ(p)
    return S
PRE=collections.defaultdict(set)
for p in I:
    for q in succ(p):PRE[q].add(p)
while True:       # code shared by two routines becomes a routine of its own
    B={e:body(e) for e in ent};M=collections.defaultdict(set)
    for e in B:
        for p in B[e]:M[p].add(e)
    sh=[p for p in M if len(M[p])>1]
    if not sh:break
    add={p for p in sh if any(M[q]!=M[p] for q in PRE[p])}
    ent|=add or {min(sh)}
left=[p for p in I if p not in M]
E_=sorted(ent)
def nm(e):return NAME.get(e) or "abcd"[e[0]]+"_%04x"%e[1]
# ---- flags z n c
SETS=lambda p:{"BIT":"znv","ADC":"zncv","SBC":"zncv","CMP":"znc","CPX":"znc","CPY":"znc","ASL":"znc","LSR":"znc","ROL":"znc","ROR":"znc","CLC":"c","SEC":"c"}.get(I[p][0],"zn" if I[p][0] in("LDA","LDX","LDY","AND","ORA","EOR","INC","DEC","INX","DEX","INY","DEY","TAX","TAY","TXA","TYA","PLA") else "")
USES=lambda p:{"BEQ":"z","BNE":"z","BMI":"n","BPL":"n","BCC":"c","BCS":"c","BVC":"v","BVS":"v","ADC":"c","SBC":"c","ROL":"c","ROR":"c"}.get(I[p][0],"")
LIN={e:set() for e in E_};LRET={e:set() for e in E_};PRES={e:set() for e in E_};LV={}
def meth(p):
    """routines a call or jump through a table can reach"""
    if I[p][1]=="ind":return set(TAB[p][4]) if p in TAB else {(0,x) for x in d["states"]}
    return {tgt(p)}
ch=True
while ch:
    ch=False
    for e in E_:
        V={e:set("zncv")};W=[e];out=set()
        while W:
            p=W.pop();o=V[p]-set(SETS(p));m,md=I[p][:2]
            if m=="JSR":o=set().union(*(o&PRES[q] for q in meth(p)))-(set("zn") if p in TR else set())
            if m in("RTS","RTI"):out|=o;continue
            if m=="JMP" and md=="ind":out|=set().union(*(o&PRES[q] for q in meth(p)));continue
            for q in succ(p):
                if q in ent and q!=e:out|=o&PRES[q]
                elif q not in V or not o<=V[q]:V[q]=V.get(q,set())|o;W.append(q)
        if not out<=PRES[e]:PRES[e]|=out;ch=True
ch=True
while ch:
    ch=False
    for e in E_:
        for p in sorted(B[e],reverse=True):
            m,md=I[p][:2];o=set()
            if m in("RTS","RTI"):o|=LRET[e]
            if m=="JMP" and md=="ind":
                for q in meth(p):
                    o|=LIN[q]|LRET[e]&PRES[q]
                    if not LRET[e]<=LRET[q]:LRET[q]|=LRET[e];ch=True
            for q in succ(p):
                if q in ent and q!=e:
                    o|=LIN[q]|LRET[e]&PRES[q]
                    if not LRET[e]<=LRET[q]:LRET[q]|=LRET[e];ch=True
                else:o|=LV.get(q,set())
            i=(o-set(SETS(p)))|set(USES(p))
            if m=="JSR":
                if p in TR:
                    if o&set("zn"):raise SystemExit("flags after visit %s"%(p,))
                i=set()
                for q in meth(p):
                    i|=LIN[q]|o&PRES[q]
                    if not o<=LRET[q]:LRET[q]|=o;ch=True
            LO=LV.setdefault(("o",p),set())
            if o!=LO:LV[("o",p)]=o;ch=True
            if i!=LV.get(p):LV[p]=i;ch=True
        if LV.get(e,set())!=LIN[e]:LIN[e]=set(LV[e]);ch=True
# ---- routines that can end the round from inside another one: the caller must stop too
LEAVES={(0,0x804e)};ch=True
while ch:
    ch=False
    for e in E_:
        if e in LEAVES:continue
        for p in B[e]:
            if I[p][0]=="JSR" and tgt(p) in LEAVES or I[p][1]=="ind" and p in TAB and meth(p)&LEAVES or any(q in LEAVES and q!=e for q in succ(p)):LEAVES.add(e);ch=True;break
NESTED={p for p in I if I[p][0]=="JSR" and tgt(p) in LEAVES}
# ---- one instruction
PORT=(0x2002,0x2007,0x4015,0x4016,0x4017)
def pl(v):return PLACE.get(v) or ("0x%02x"%v if v<256 else "0x%04x"%v)
num=lambda v:str(v) if v<10 else "0x%02x"%v
def addr(md,v):
    if md in("zp","abs"):return pl(v)
    if md in("abx","aby"):return "%s + g.%s as u16"%(pl(v),md[2])
    if md in("zpx","zpy"):return "(0x%02x + g.%s) as u16"%(v,md[2])
    if md=="izy":return "g.get16(0x%02x) + g.y as u16"%v
    raise SystemExit(md)
def val(md,v):
    if md=="imm":return num(v)
    if md=="abs" and v in PORT:return "g.read(0x%04x)"%v
    return "g.get(%s)"%addr(md,v)
def ins(p,need,cin):
    """-> statements, tests. need: flags somebody wants as variables; cin: carry if known ('false'/'true')"""
    m,md,v,n,raw=I[p];L=[];T={}
    def zn(r):
        T.update(z="%s == 0"%r,n="%s & 0x80 != 0"%r)
        if "z" in need:L.append("g.zero = %s;"%T["z"])
        if "n" in need:L.append("g.minus = %s;"%T["n"])
    R={"A":"g.a","X":"g.x","Y":"g.y"}
    if m in("LDA","LDX","LDY"):
        r=R[m[2]];L.append("%s = %s;"%(r,val(md,v)));zn(r)
    elif m in("STA","STX","STY"):L.append("g.set(%s, %s);"%(addr(md,v),R[m[2]]))
    elif m in("TAX","TAY","TXA","TYA"):L.append("%s = %s;"%(R[m[2]],R[m[1]]));zn(R[m[2]])
    elif m in("INX","INY","DEX","DEY"):L.append("%s %s= 1;"%(R[m[2]],"+" if m[0]=="I" else "-"));zn(R[m[2]])
    elif m in("INC","DEC"):a=addr(md,v);L.append("*g.at(%s) %s= 1;"%(a,"+" if m=="INC" else "-"));zn("g.get(%s)"%a)
    elif m in("AND","ORA","EOR"):L.append("g.a %s= %s;"%({"AND":"&","ORA":"|","EOR":"^"}[m],val(md,v)));zn("g.a")
    elif m in("CMP","CPX","CPY"):
        r={"CMP":"g.a","CPX":"g.x","CPY":"g.y"}[m];w_=val(md,v);T.update(z="%s == %s"%(r,w_),c="%s >= %s"%(r,w_),n="(%s - %s) & 0x80 != 0"%(r,w_))
        if "z" in need:L.append("g.zero = %s;"%T["z"])
        if "n" in need:L.append("g.minus = %s;"%T["n"])
        if "c" in need:L.append("g.carry = %s;"%T["c"])
    elif m=="ADC":
        w_=val(md,v)
        if cin=="false":
            if "c" in need:L.append("g.carry = g.a as u16 + %s as u16 > 0xff;"%w_ if md!="imm" else "g.carry = g.a as u16 + %s > 0xff;"%w_)
            L.append("g.a += %s;"%w_)
        else:L.append("g.a = g.add(%s);"%w_)
        T["c"]="g.carry";zn("g.a")
    elif m=="SBC":
        w_=val(md,v)
        if cin=="true":
            if "c" in need:L.append("g.carry = g.a >= %s;"%w_)
            L.append("g.a -= %s;"%w_)
        else:L.append("g.a = g.sub(%s);"%w_)
        T["c"]="g.carry";zn("g.a")
    elif m in("ASL","LSR"):
        r="g.a" if md=="imp" else "g.get(%s)"%addr(md,v)
        if "c" in need:L.append("g.carry = %s & %s != 0;"%(r,"0x80" if m=="ASL" else "1"))
        L.append("%s %s= 1;"%("g.a" if md=="imp" else "*g.at(%s)"%addr(md,v),"<<" if m=="ASL" else ">>"));T["c"]="g.carry";zn(r)
    elif m in("ROL","ROR"):
        f="g.roll_%s"%("left" if m=="ROL" else "right")
        if md=="imp":L.append("g.a = %s(g.a);"%f);r="g.a"
        else:r="g.get(%s)"%addr(md,v);L+=["let v = %s(%s);"%(f,r),"g.set(%s, v);"%addr(md,v)]
        T["c"]="g.carry";zn(r)
    elif m in("CLC","SEC"):
        T["c"]="false" if m=="CLC" else "true"
        if "c" in need:L.append("g.carry = %s;"%T["c"])
    elif m=="PHA":L.append("g.save(g.a);")
    elif m=="PLA":L.append("g.a = g.unsave();");zn("g.a")
    elif m=="BIT":
        w_=val(md,v);T.update(z="g.a & %s == 0"%w_,n="%s & 0x80 != 0"%w_,v="%s & 0x40 != 0"%w_)
        for f_,nm_ in(("z","zero"),("n","minus"),("v","second")):
            if f_ in need:L.append("g.%s = %s;"%(nm_,T[f_]))
    elif m in("NOP","CLD","TXS","SEI","CLI"):pass
    else:raise SystemExit("ins "+m)
    return L,T
def hits(expr,p):
    """does instruction p change something the test looks at?"""
    m,md=I[p][:2]
    if m=="JSR":return True
    w={"LDA":"g.a","PLA":"g.a","TXA":"g.a","TYA":"g.a","AND":"g.a","ORA":"g.a","EOR":"g.a","ADC":"g.a","SBC":"g.a","LDX":"g.x","TAX":"g.x","INX":"g.x","DEX":"g.x","LDY":"g.y","TAY":"g.y","INY":"g.y","DEY":"g.y"}.get(m)
    if m in("ASL","LSR","ROL","ROR") and md=="imp":w="g.a"
    if w and w in expr:return True
    if (m[:2]=="ST" or m in("INC","DEC") or m in("ASL","LSR","ROL","ROR") and md!="imp") and "get" in expr:return True
    return "read(" in expr
def lost(p,e):
    """flags wanted where p leads outside the routine"""
    m,md=I[p][:2];o=set()
    if m in("RTS","RTI"):o|=LRET[e]
    if m=="JMP" and md=="ind":o|=LV[("o",p)]
    for q in succ(p):
        if q in ent and q!=e:o|=LIN[q]|LRET[e]&PRES[q]
        else:o|=LV.get(q,set())
    return o
def gen(e):
    P=sorted(B[e],key=lambda p:p[1]);P=[p for p in P if p[1]>=e[1]]+[p for p in P if p[1]<e[1]];S=set(P);lab=set()
    inside=lambda q:q in S and(q not in ent or q==e)
    for i,p in enumerate(P):
        m,md=I[p][:2]
        if md=="rel" or m=="JMP" and md!="ind":
            if inside(tgt(p)):lab.add(tgt(p))
            if md=="rel" and tgt(p) in SPIN and inside(NX(p)):lab.add(NX(p))
        if m not in ENDS and inside(NX(p)) and (i+1>=len(P) or P[i+1]!=NX(p)):lab.add(NX(p))
    out=[];T={}
    def leave(q):return ["%s(g);"%nm(q)]
    for i,p in enumerate(P):
        m,md,v,n,raw=I[p]
        if p in lab:out.append(("L",p));T={}
        if p in HOOK:out.append(("S",HOOK[p]))
        if p in MARK:out.append(("S","wait_for_marked_line(g);"));T={};continue
        if p[1]>2 and (p[0],p[1]-3) in MARK:
            if i+1>=len(P) or P[i+1]!=NX(p):raise SystemExit("mark")
            continue
        if p in END:out.append(("R",[]));continue
        if md=="rel":
            f,pos={"BEQ":"z+","BNE":"z-","BMI":"n+","BPL":"n-","BCC":"c-","BCS":"c+","BVC":"v-","BVS":"v+"}[m]
            c=T.get(f) or {"z":"g.zero","n":"g.minus","c":"g.carry","v":"g.second"}[f];c=c if pos=="+" else neg(c);q=tgt(p)
            if c in("true","false") :
                if c=="true":out.append(("G",q) if inside(q) else ("R",leave(q)));T={};continue
            elif q in SPIN and q[1]<=p[1]:
                nq=NX(p)
                if inside(nq):out+=[("IF",neg(c),nq)]
                else:out+=[("X",neg(c),leave(nq))]
                out+=[("S","next_picture(g);"),("G",q)];continue
            elif inside(q):out.append(("IF",c,q))
            else:out.append(("X",c,leave(q)))
        elif m=="JMP":
            if md=="ind":out.append(("R",["let place = g.get16(%s);"%pl(v),"jump_to(g, place);"]))
            elif inside(tgt(p)):out.append(("G",tgt(p)))
            else:out.append(("R",leave(tgt(p))))
        elif m in("RTS","RTI"):out.append(("R",[]))
        elif m=="JSR":
            q=tgt(p);out.append(("S","visit(g, %d, %s);"%(q[0],nm(q)) if p in TR else "%s(g);"%nm(q)));T={}
            if p in NESTED:out.append(("X","g.round_over",[]))
        else:
            need=set()
            for f in set(SETS(p))&LV[("o",p)]:
                ex=ins(p,set(),T.get("c") if T.get("c") in("true","false") else None)[1].get(f)
                if ex=="g.carry":need.add(f);continue
                q=p
                while True:
                    if I[q][0] in ENDS or not inside(NX(q)) or NX(q) in lab:
                        if f in lost(q,e):need.add(f)
                        break
                    q=NX(q);mq=I[q][0]
                    if f in USES(q):
                        if I[q][1]=="rel":
                            if ex is None:need.add(f);break
                        elif not(mq=="ADC" and ex=="false" or mq=="SBC" and ex=="true"):need.add(f);break
                    if I[q][1]=="rel":
                        g_=tgt(q)
                        if f in ((LIN[g_]|LRET[e]&PRES[g_]) if g_ in ent and g_!=e else LV.get(g_,set())):need.add(f);break
                    if mq=="JSR":
                        if f in LV[q]:need.add(f)
                        break
                    if f in SETS(q):break
                    if ex and ex not in("true","false") and hits(ex,q):ex=None
            L,T2=ins(p,need,T.get("c") if T.get("c") in("true","false") else None)
            for f in list(T):
                if f in SETS(p) or T[f] not in("true","false") and hits(T[f],p):T.pop(f)
            for f in SETS(p):
                if f in need and f!="c" or f=="c" and T2.get(f) is None:T[f]={"z":"g.zero","n":"g.minus","c":"g.carry","v":"g.second"}[f] if hits_self(T2.get(f),p) else T2[f]
                elif f in T2:T[f]=T2[f]
            out+=[("S",x) for x in L]
        if m not in ENDS:
            q=NX(p)
            if not inside(q):out.append(("R",leave(q)))
            elif i+1>=len(P) or P[i+1]!=q:out.append(("G",q))
    return out
def hits_self(x,p):return x is None
WAITPAD=["if g.pads_read >= 2 {","    next_picture(g);","}","g.pads_read += 1;"]
# where figures are put on the screen: the new picture wants to know which and where
HOOK={(0,0x922d):"g.keep_moment();",(3,0xc67e):"g.note_figure(1);",(3,0xc117):"g.note_figure(2);",(3,0xeaee):"g.note_figure(3);",(3,0xc212):"g.note_figure(4);",(3,0xe49c):"g.note_figure(5);",(3,0x8250):"g.note_figure(0);"}
STAT=[0,0]
def rust(e):
    raw=gen(e);it=struct(copy.deepcopy(raw))
    if refs(it,[]) or labs(it):STAT[0]+=1;b=ramsey(raw)
    else:b=show(it,1,[])
    while b and b[-1]=="    return;":b.pop()
    if e==(0,0x804e):b=["    g.round_over = true;"]+b
    if e==(0,0xd356):b=["    (g.x, g.y) = (0, 0);"]
    return ["pub fn %s(g: &mut Game) {"%nm(e)]+HEAD.get(e,[])+b+["}"]
SEC=[(0,"cave","Course of the game, Digger, the cave and its picture."),(1,"scenes","Title, scores, status panel, music."),(2,"creatures","Creatures and thrown things."),(3,"things","Things to collect, story scenes, figures on the screen.")]
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True);cal=collections.defaultdict(set);mods=[]
    for e in E_:
        for p in B[e]:
            for q in ([tgt(p)] if I[p][0]=="JSR" else succ(p)):
                if q in ent and q!=e and q[0]!="?":cal[q].add(e)
    nl=0
    for b,f,what in SEC:
        es=[e for e in E_ if e[0]==b]
        if not es:continue
        mods.append(f);o=["//! "+(what or "More of the game."),"use crate::code::*;",""]
        for e in es:
            by=sorted(nm(x) for x in cal[e])
            if by:o.append("/// Used by "+", ".join(by[:4])+(" and %d more"%(len(by)-4) if len(by)>4 else "")+".")
            o+=rust(e)+[""]
        nl+=len(o);open(OUT+"/%s.rs"%f,"w").write("\n".join(o))
    o=["//! Tables in the game's data name routines by number; this finds the routine.","use crate::code::*;","","pub fn jump_to(g: &mut Game, address: u16) {","    match (g.bank, address) {"]+["        (%d, 0x%04x) => %s(g),"%(e+(nm(e),)) for e in E_ if e in POOL ]+["        _ => g.unknown_place(address),","    }","}"]
    open(OUT+"/table_jumps.rs","w").write("\n".join(o)+"\n")
    open(OUT+"/code.rs","w").write("//! What every file with game routines uses.\n#![allow(unused_imports)]\n"+"".join("pub use crate::%s::*;\n"%m for m in mods+["names","table_jumps","state","clock"]))
    open(OUT+"/names.rs","w").write("//! Names for places in the game's memory, as far as I worked them out.\n"+"".join("pub const %s: u16 = 0x%04x;\n"%(v,k) for k,v in sorted(PLACE.items())))
    open("mods.txt","w").write("\n".join("mod %s;"%m for m in mods))
    print("rounds ended from inside",[(p[0],hex(p[1])) for p in sorted(NESTED)],"tables",[t for t in POOL if t in LEAVES and t[1] not in d["states"]])
    print("routines",len(E_),"lines",nl,"with labelled blocks",STAT[0],"left",len(left),"loose calls",[])
