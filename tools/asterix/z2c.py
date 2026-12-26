"""Z80 -> readable C that compiles. One C function per routine, registers are globals, memory is M(address)."""
import io,contextlib,re,collections,sys,csv,os
with contextlib.redirect_stdout(io.StringIO()):
    from ana import *
from names import N as ON,NOPIC,ST
I=dict(d.ins);NX={p:p+v[0] for p,v in I.items()}
# two places where the original jumps into the middle of an instruction
I[0x2ea90]=(1,"inc b",None,None);NX[0x2ea90]=0x2ea94;I[0x2ea94]=(1,"xor e",None,None);NX[0x2ea94]=0x2ea95   # (a "call c" between them never happens: carry is clear)
I[0x3e2a6]=(1,"and d",None,None);NX[0x3e2a6]=0x3e2a7
# 640 times "outi" and a ret: entered in different places to send so many bytes
for p in range(0x100,0x600,2):I.pop(p,None)
RUN=sorted({v[3] for v in I.values() if v[2] in("jp","call","jr") and v[3] is not None and 0x100<=v[3]<0x600})
for q in RUN:I[q]=(0x600-q,"outi_run %d"%((0x600-q)//2),None,None);NX[q]=0x600
LINEWAIT={0x2a36,0x3e07,0x3e26,0x61c6,0x6b9a};WAIT=0x46;MAIN=0xae
bank=lambda p:p>>14 if p>=0x8000 else 0
def tgt(p):
    n,t,k,v=I[p]
    if v is None:return None
    q=d.ph(v,bank(p)) if k!="rst" else v
    if p<0x8000 and v>=0x8000:q=d.guess(p,v)
    if q not in I:q=None
    return q
END=("jr","jp","ret","jpi")
# ---- routines: start points, and code shared by two routines becomes a routine of its own
ent={0,0x38,0x66,MAIN}
for p,v in I.items():
    if v[2] in("call","callc","rst"):
        q=tgt(p)
        if q is not None:ent.add(q)
TT={}
for t,e in d.tables.items():
    for a,f in e:
        if f is not None and f in I:ent.add(f);TT.setdefault(t,[]).append(f)
SNDL={0x814b,0x841a,0x8171,0x8731,0x86b8}|set()
ent|={a for a in ORPH if a in I and not any(a in(p+v[0],) and v[2] not in('jr','jp','ret','jpi') for p,v in list(I.items()))}|SNDL
SURF=set();DEAD=[]
SW={}   # sound driver lists
ent|={a for a in DEAD if a in I}
def succ(p):
    n,t,k,v=I[p];o=[]
    if k in("jr","jp","jrc","jpc"):
        q=tgt(p)
        o.append(q)
    if k not in END and not(k=="rst" and v==8 and NX[p] not in I):o.append(NX[p])
    return o
def body(e):
    S=set();W=[e]
    while W:
        p=W.pop()
        if p is None or p in S or p not in I or(p in ent and p!=e):continue
        S.add(p);W+=succ(p)
    return S
INLB=set()
INL={0x90c,0xe01}   # a common ending (it takes a value off the stack), written out in each routine that uses it
INLB|=set(range(0x90c,0x931))|set(range(0xe01,0xe0b))
while True:
    own={};new=set();ent-=INL
    for e in sorted(ent):
        for p in body(e):
            if p in own and own[p]!=e and p not in INLB:new.add(p)
            own.setdefault(p,e)
    # only the points where the shared code is entered
    add=set()
    for p in new:
        pr=[q for q in PRE[p]] if 'PRE' in globals() else None
    if 'PRE' not in globals():
        PRE=collections.defaultdict(set)
        for p in I:
            for q in succ(p):
                if q is not None:PRE[q].add(p)
    ent-=INL
    B={e:body(e) for e in ent};M_=collections.defaultdict(set)
    for e in B:
        for p in B[e]:M_[p].add(e)
    for p in new:
        if not any(M_[q]==M_[p] for q in PRE[p]) :add.add(p)
    if not add:
        if new:add=set([min(new)])
        else:break
    ent|=add
left=[p for p in I if p not in own]
# ---- names
NAME={0:"reset",MAIN:"main_loop",0x38:"interrupt",0x66:"pause_button",8:"jump_through_table",0x18:"read_table_word",0x20:"read_word",0x28:"set_video_address",0x5b:"set_video_address_only",0x42:"wait_for_next_frame",0x625:"unpack_tiles",0x78b:"unpack_map",0xb8:"read_table_two_words",0xc8:"jump_to_object_routine",0x7dd:"detect_tv_system",0x8000:"sound_every_frame",0x841a:"sound_reset",0x3964:"run_all_objects",0x4d:"negate_de",0x54:"negate_hl"}
for q in RUN:NAME[q]="send_%d_bytes"%((0x600-q)//2)
from fnames import FN
NAME.update(FN)
def nm(p):return NAME.get(p) or "sub_%05X"%p
GS={0:"boot",1:"intro_and_title",2:"start_round",3:"play",4:"load_world_map",5:"world_map",6:"lose_a_life",7:"stage_select",8:"load_player_choice",9:"player_choice",10:"load_game_over",11:"game_over",12:"ending",13:"ending_part_2",14:"start_pause",15:"paused",16:"load_bonus_count",17:"bonus_count"}
for i,(a,f) in enumerate(d.tables[0x601]):
    if f in ent and i in GS:NAME.setdefault(f,"state_%02d_%s"%(i,GS[i]))
for i,(a,f) in enumerate(d.tables[0x3b3e]):
    t=i
    if f in ent and (t in ON):NAME.setdefault(f,"object_%02X_%s"%(t,ON[t][1]))
    elif f in ent and t:NAME.setdefault(f,"object_%02X"%t)
for i,(a,f) in enumerate(d.tables[0x3b14]):
    if f in ent and f is not None:NAME.setdefault(f,"figure_%02X"%i)
for i,(a,f) in enumerate(d.tables[0x2e7d5]):
    if f in ent and f is not None:NAME.setdefault(f,"player_%02d"%(i+1)+("_"+ST[i+1] if i+1 in ST else ""))
for a in SURF:NAME.setdefault(a,"block_reaction_%04X"%a)
# ---- flags: which ones does somebody still need?
FL="zcs"
def uses(p):
    n,t,k,v=I[p]
    m=re.match(r"(?:jp|jr|call|ret) (nz|z|nc|c|po|pe|p|m)\b",t)
    if m and k in("jrc","jpc","callc","retc"):return {"nz":"z","z":"z","nc":"c","c":"c","po":"p","pe":"p","p":"s","m":"s"}[m[1]]
    o=t.split()[0]
    if o in("adc","sbc","rl","rr","rla","rra","ccf"):return "c"
    if o=="daa":return "c"
    if t.startswith("ex af"):return "zcs" if EXF.get(OWN.get(p)) else ""
    if t=="push af":return "zcs" if POF.get(OWN.get(p)) else ""
    return ""
EXF={};POF={};OWN={}
def sets(p):return sets0(p).replace("p","")   # the parity / overflow flag is never tested in this game
def sets0(p):
    t=I[p][1];o=t.split()[0];x=t[len(o)+1:]
    if o in("add","adc","sbc") and x.startswith("a,") or o in("sub","and","xor","or","cp","neg"):return "zcsp"
    if o in("rlc","rrc","rl","rr","sla","sra","sll","srl"):return "zcsp"
    if o in("adc","sbc"):return "zcsp"
    if o=="add":return "c"
    if o in("inc","dec"):return "" if re.fullmatch(r"(bc|de|hl|ix|iy|sp)",x) else "zsp"
    if o=="bit":return "zsp"
    if o in("rlca","rrca","rla","rra","scf","ccf"):return "c"
    if o in("ldi","ldd","ldir","lddr"):return "p"
    if o=="cpi":return "zsp"
    if o in("outi","otir"):return "zs"
    if o=="daa":return "zcsp"
    if o in("rld","rrd"):return "zsp"
    if o=="in" and "(c)" in t:return "zsp"
    if t.startswith("ex af") or t=="pop af":return "zcsp"
    return ""
E_=sorted(ent);BODY={e:body(e) for e in E_}
LRET={e:set() for e in E_};LO={};POOL=({f for v in TT.values() for f in v}|set(ORPH)|SNDL|set(RUN))&ent
for e in E_:
    for p in BODY[e]:OWN[p]=e
# which flags can a routine hand through untouched?
PRES={e:set() for e in E_};PPOOL=set();c2=True
while c2:
    c2=False
    for e in E_:
        V={e:set(FL)};W=[e];out=set()
        while W:
            p=W.pop();n,t,k,v=I[p];o=V[p]-set(sets(p))
            if t.startswith("ex af") or t=="pop af":o=set()
            if k in("call","callc","rst"):
                q=tgt(p);o2=o&PRES.get(q,set());o=o|o2 if k=="callc" else o2
            if k in("ret","retc"):out|=o
            if k=="jpi":out|=o&PPOOL
            if k=="ret" or k=="jpi":continue
            for q in succ(p):
                if q is None or q not in I:continue
                if q in ent and q!=e:out|=o&PRES[q]
                elif q not in V or not o<=V[q]:V[q]=V.get(q,set())|o;W.append(q)
        if not out<=PRES[e]:PRES[e]|=out;c2=True
        if e in POOL and not out<=PPOOL:PPOOL|=out;c2=True

SKIPS={0x8720}   # the end-of-tune command leaves three routines at once
def site_table(p):
    """the table used by a jump through a table"""
    near={d.ph(I[q][3],bank(p)) for q in range(p-39,p) if q in I and I[q][3] is not None and I[q][1].startswith("ld hl")}
    c=[t for t in d.tables if t in near]
    return c
SITE={}
def skips(p,q):
    if q!=8:return q in SKIPS
    if p not in SITE:SITE[p]=site_table(p)
    return any(f in SKIPS for t in SITE[p] for f in TT.get(t,[])) if SITE[p] else False
def name_steps():
    """routines in an object's own table: object_xx_step_n"""
    used=set(NAME.values())
    for r in range(3):
        for t,e in sorted(d.tables.items()):
            w_={OWN[p] for p in I if I[p][3] is not None and I[p][1].startswith("ld hl") and d.ph(I[p][3],bank(p))==t and p in OWN}
            w_={x for x in w_ if x in NAME}
            if len(w_)!=1:continue
            o=NAME[next(iter(w_))]
            if not re.match(r"object_|state_|figure_|player_",o):continue
            for i,(a_,f) in enumerate(e):
                if f in ent and f not in NAME and f is not None:
                    n=o+"_step_%d"%i
                    if n in used:n+="_%05X"%f
                    NAME[f]=n;used.add(n)
    # a routine used by only one object or state
    cb=collections.defaultdict(set)
    for p in I:
        if I[p][2] in("call","callc","jp","jpc","jr","jrc") and tgt(p) in ent and OWN.get(p)!=tgt(p):cb[tgt(p)].add(OWN.get(p))
    for p in I:
        if I[p][2] not in END and NX[p] in ent and OWN.get(p)!=NX[p]:cb[NX[p]].add(OWN.get(p))
    for r in range(4):
        for f in sorted(ent):
            if f in NAME or not cb[f]:continue
            r_={re.match(r"((?:object_[0-9A-F]+_|state_\d+_|figure_[0-9A-F]+_|player_\d+_).*?)(?:_step_\d+.*|_part_.*)?$",NAME.get(x,"")) for x in cb[f]}
            if None in r_ or len({m[1] for m in r_})!=1:continue
            NAME[f]="%s_part_%05X"%(next(iter(r_))[1],f)
def finds():
    """routines after which the caller may have to stop too"""
    ch=True;DP={}
    while ch:
        ch=False
        for e in E_:
            if e in SKIPS and e!=0x8720:continue
            dep={e:0};Wk=[e];y=False
            while Wk:
                p=Wk.pop();n,t,k,v=I[p];x=dep[p]+(t.startswith("push "))-(t.startswith("pop "))
                if x<0 and k in(None,"imm","mem","ret","jp","jr"):y=True
                if k in("ret","jpi"):continue
                for q in succ(p):
                    if q in ent and q!=e:y=y or skips(p,q)
                    elif q in I and q not in dep:dep[q]=x;Wk.append(q)
            if y:SKIPS.add(e);ch=True
finds()
name_steps()
def flow(LIN,ret):
    """live flags, backwards, until nothing changes. ret=False: only what a routine itself needs from its caller"""
    LV={};PL=set();ch=True
    while ch:
        ch=False
        for f in POOL:
            if not LIN[f]<=PL:PL|=LIN[f];ch=True
            if ret and not LRET["pool"]<=LRET[f]:LRET[f]|=LRET["pool"];ch=True
        for e in E_:
            for p in sorted(BODY[e],reverse=True):
                n,t,k,v=I[p];o=set()
                if k in("ret","retc") and ret:o|=LRET[e]
                if k=="jpi":
                    o|=PL|(LRET[e]&PPOOL if ret else set())
                    if ret and not LRET[e]<=LRET["pool"]:LRET["pool"]|=LRET[e];ch=True
                if k not in("ret","jpi"):
                    for q in succ(p):
                        if q is None or q not in I:continue
                        if q in ent and q!=e:
                            o|=LIN[q]|(LRET[e]&PRES[q] if ret else set())
                            if ret and not LRET[e]<=LRET[q]:LRET[q]|=LRET[e];ch=True
                        else:o|=LV.get(q,set())
                LO[p]=o
                if o and t.startswith("ex af") and not EXF.get(e):EXF[e]=1;ch=True
                if o and t=="pop af" and not POF.get(e):POF[e]=1;ch=True
                i=(o-set(sets(p)))|set(uses(p))
                if k in("call","callc","rst"):
                    q=tgt(p)
                    if q in LIN:
                        i=(o if k=="callc" else o&PRES[q])|set(uses(p))|LIN[q]
                        if ret and not o<=LRET[q]:LRET[q]|=o;ch=True
                        if ret and skips(p,q) and not LRET[e]<=LRET[q]:LRET[q]|=LRET[e];ch=True
                if i!=LV.get(p,set()):LV[p]=i;ch=True
            if not ret and LV.get(e,set())!=LIN[e]:LIN[e]=set(LV[e]);ch=True
    LVX.update(LV);return LIN
LVX={}
LRET["pool"]=set()
LIN=flow({e:set() for e in E_},False);EXF.clear();POF.clear()
flow(LIN,True)
# ---- one instruction -> C
def h(v):return "0x%02x"%v if v<256 else "0x%04x"%v
def op(x,v=None):
    """operand text -> C"""
    x=x.replace("{t}",h(v) if v is not None else "")
    m=re.fullmatch(r"\((ix|iy)([+-])\$(\w+)\)",x)
    if m:return "M(%s %s 0x%s)"%(m[1],m[2],m[3])
    m=re.fullmatch(r"\((\w+)\)",x)
    if m:return "M(%s)"%m[1]
    if x.startswith("$"):return "0x"+x[1:]
    return x
R16=("bc","de","hl","ix","iy","sp")
class Cond:  # how the last result can be tested directly
    def __init__(s):s.c={}
def ins(p,live,e):
    """-> (lines, conditions)"""
    n,t,k,v=I[p];o,_,x=t.partition(" ");L=[];c={}
    ar=[a for a in x.split(",")] if x else []
    def setf(z=None,cy=None,s=None,pv=None):
        for f,ex in(("z",z),("c",cy),("s",s),("p",pv)):
            if f in live and ex is not None:L.append("%sf = %s;"%(f,ex))
    def after(r,**kw):
        c.update({"z":"%s == 0"%r,"nz":"%s != 0"%r,"m":"%s & 0x80"%r,"p":"!(%s & 0x80)"%r});c.update(kw)
    if o=="ld":
        a,b=x.split(",",1);w16=b in R16 or a in R16
        if b=="r":return ["a = refresh_counter();"],None
        A=op(a,v);Bb=op(b,v)
        if a=="({t})" and v==0xffff:return ["select_bank(%s);"%Bb],None
        if w16 and a.startswith("("):return ["W(%s, %s);"%(A[2:-1],Bb)],None
        if w16 and b.startswith("("):return ["%s = R(%s);"%(A,Bb[2:-1])],None
        return ["%s = %s;"%(A,Bb)],None
    if o in("add","adc","sbc") and ar[0]!="a":
        a,b=ar
        if o=="add":
            if "c" in live:L.append("cf = %s + %s > 0xffff;"%(a,b) if a!=b else "cf = %s >> 15;"%a)
            L.append("%s += %s;"%(a,b));return L,({"c":"cf","nc":"!cf"} if "c" in live else {})
        f="add_carry16" if o=="adc" else "sub_carry16"
        L.append("%s = %s(%s, %s);"%(a,f,a,b));return L,{"z":"hl == 0","nz":"hl != 0","c":"cf","nc":"!cf","m":"hl & 0x8000","p":"!(hl & 0x8000)"}|{"_f":1}
    if o in("add","adc","sub","sbc","and","xor","or","cp"):
        b=op(ar[-1],v)
        nxt=I.get(NX[p],(0,"",0,0))[1]
        if nxt=="daa":
            return ["a = %s(a, %s, %s);"%("add_decimal" if o in("add","adc") else "sub_decimal",b,"cf" if o in("adc","sbc") else "0")],{"z":"a == 0","nz":"a != 0","c":"cf","nc":"!cf"}
        if o=="cp":
            setf("a == %s"%b,"a < %s"%b,"(u8)(a - %s) >> 7"%b,"0")
            return L,{"z":"a == %s"%b,"nz":"a != %s"%b,"c":"a < %s"%b,"nc":"a >= %s"%b,"m":"(a - %s) & 0x80"%b,"p":"!((a - %s) & 0x80)"%b}
        if o in("and","or") and b=="a":pass
        elif o=="xor" and b=="a":L.append("a = 0;")
        elif o in("and","or","xor"):L.append("a %s= %s;"%({"and":"&","or":"|","xor":"^"}[o],b))
        elif o=="add":
            if "c" in live:L.append("cf = a + %s > 0xff;"%b if b!="a" else "cf = a >> 7;")
            L.append("a += %s;"%b)
        elif o=="sub":
            if "c" in live:L.append("cf = a < %s;"%b)
            L.append("a -= %s;"%b)
        else:L.append("a = %s(a, %s);"%("add_carry" if o=="adc" else "sub_carry",b))
        if o in("and","or","xor"):
            setf("a == 0","0","a >> 7","parity(a)");after("a",c="0",nc="1")
        else:
            setf("a == 0",None,"a >> 7","0");after("a")
            if "c" in live or o in("adc","sbc"):c.update({"c":"cf","nc":"!cf"})
        return L,c
    if o in("inc","dec"):
        a=op(x);L.append("%s%s;"%(a,"++" if o=="inc" else "--"))
        if x in R16:return L,None
        setf("%s == 0"%a,None,"%s >> 7"%a,"%s == %s"%(a,"0x80" if o=="inc" else "0x7f"));after(a);c["_keepc"]=1;return L,c
    if o in("rlca","rrca","rla","rra"):
        if o=="rlca":L+=["a = a << 1 | a >> 7;"];cc="a & 1"
        elif o=="rrca":L+=["a = a >> 1 | a << 7;"];cc="a >> 7"
        elif o=="rla":L+=["a = rotate_left_carry(a);"];cc="cf"
        else:L+=["a = rotate_right_carry(a);"];cc="cf"
        if o[1]!="l" and len(o)==4 or o=="rlca":
            if "c" in live:L.append("cf = %s;"%cc)
        return L,{"c":cc,"nc":"!(%s)"%cc,"_keepz":1}
    if o in("rlc","rrc","rl","rr","sla","sra","srl"):
        a=op(x);F={"sla":"<<= 1","srl":">>= 1"}
        if o in F:
            if "c" in live:L.append("cf = %s;"%("%s >> 7"%a if o=="sla" else "%s & 1"%a))
            L.append("%s %s;"%(a,F[o]))
        elif o=="sra":
            if "c" in live:L.append("cf = %s & 1;"%a)
            L.append("%s = %s >> 1 | (%s & 0x80);"%(a,a,a))
        elif o in("rlc","rrc"):
            L.append("%s = %s << 1 | %s >> 7;"%(a,a,a) if o=="rlc" else "%s = %s >> 1 | %s << 7;"%(a,a,a))
            if "c" in live:L.append("cf = %s;"%("%s & 1"%a if o=="rlc" else "%s >> 7"%a))
        elif o in("rl","rr"):L.append("%s = %s(%s);"%(a,"rotate_left_carry" if o=="rl" else "rotate_right_carry",a))
        else:raise SystemExit("op "+t)
        setf("%s == 0"%a,None,"%s >> 7"%a,"parity(%s)"%a);after(a)
        if "c" in live or o in("rl","rr"):c.update({"c":"cf","nc":"!cf"})
        return L,c
    if o=="bit":
        b,r=ar;r=op(r);m=1<<int(b);E="%s & 0x%02x"%(r,m);setf("!(%s)"%E,None,"%s & 0x80 & 0x%02x"%(r,m) and "(%s) >> 7"%E,"!(%s)"%E);return L,{"z":"!(%s)"%E,"nz":E,"_keepc":1}
    if o in("set","res"):
        b,r=ar;r=op(r);return ["%s %s 0x%02x;"%(r,"|=" if o=="set" else "&=",(1<<int(b)) if o=="set" else 255^(1<<int(b)))],None
    if o=="daa":return [],{"z":"a == 0","nz":"a != 0","c":"cf","nc":"!cf"}
    if o=="neg":
        if "c" in live:L.append("cf = a != 0;")
        L.append("a = -a;");setf("a == 0",None,"a >> 7","a == 0x80");after("a");return L,c
    if o=="cpl":return ["a = ~a;"],None
    if o=="scf":return ["cf = 1;"] if "c" in live else [],{"c":"1","nc":"0","_keepz":1}
    if o=="ccf":return ["cf = !cf;"],{"c":"cf","nc":"!cf","_keepz":1}
    if o=="push":return ["push_af();" if x=="af" else "push(%s);"%x],None
    if o=="pop":return ["pop_af();" if x=="af" else "%s = pop();"%x],None
    if o=="ex":
        if x=="de,hl":return ["swap_de_hl();"],None
        if x.startswith("af"):return ["swap_af();"],None
    if t=="ex (sp),hl":return ["swap_hl_with_stack();"],None
    if o=="outi_run":return ["send_bytes(%s);"%x],None
    if o=="cpi":return ["zf = a == M(hl); hl++; bc--;"],{"po":"bc == 0","pe":"bc != 0"}
    if o=="rrd":return ["rotate_digits_right();"],None
    if o=="exx":return ["swap_registers();"],None
    if o in("ldi","ldd"):
        L=["copy_byte();" if o=="ldi" else "copy_byte_down();"];setf(None,None,None,"bc != 0");return L,{"pe":"bc != 0","po":"bc == 0"}
    if o in("ldir","lddr"):return ["copy_bytes();" if o=="ldir" else "copy_bytes_down();"],None
    if o=="outi":
        L=["out(c, M(hl)); hl++; b--;"];setf("b == 0",None,"b >> 7");return L,{"z":"b == 0","nz":"b != 0"}
    if o=="otir":return ["do { out(c, M(hl)); hl++; } while (--b);"],None
    if o=="out":
        a,b=ar;return ["out(%s, %s);"%(op(a)[2:-1] if a=="(c)" else "0x"+a[2:-1],b)],None
    if o=="in":return ["a = in(0x%s);"%ar[1][2:-1]],None
    if o=="rld":return ["rotate_digits_left();"],None
    if o=="di":return ["interrupts(0);"],None
    if o=="ei":return ["interrupts(1);"],None
    if o=="im" or o=="nop":return [],None
    raise SystemExit("unknown %05x %s"%(p,t))

CN={"nz":"z","z":"z","nc":"c","c":"c","po":"p","pe":"p","p":"s","m":"s"}
VAR={"z":"zf","nz":"!zf","c":"cf","nc":"!cf","m":"sf","p":"!sf","pe":"pf","po":"!pf"}
REG=re.compile(r"\b(a|b|c|d|e|h|l|bc|de|hl|ix|iy|ixl|ixh|iyl|iyh)\b")
PART={"bc":"bc","b":"bc","c":"bc","de":"de","d":"de","e":"de","hl":"hl","h":"hl","l":"hl"}
def regs(x):return {PART.get(r,r[:2] if r[:1]=="i" else r) for r in REG.findall(x)}
def written(L):
    w_=set()
    for s_ in L:
        for q in s_.split(";"):
            m=re.match(r"\s*(?:do \{ )?([A-Za-z]\w*)\s*(?:=|\+=|-=|&=|\|=|\^=|<<=|>>=|\+\+|--)",q)
            if m:w_|=regs(m[1]) or {m[1]}
            elif re.match(r"\s*(M|W|MM)\(",q):w_.add("mem")
        if re.search(r"swap_|copy_|rotate_digits|swap_hl|pop_af|select_bank",s_):w_|={"a","bc","de","hl","mem"}
    return w_
def cond_of(t,k):
    if k not in("jrc","jpc","callc","retc") or t.startswith("djnz"):return None
    return re.match(r"\w+ (nz|z|nc|c|po|pe|p|m)\b",t)[1]
def tail_live(p,e):
    """flags needed where p leads to"""
    o=set()
    if I[p][2] in("ret","retc"):o|=LRET[e]
    if I[p][2]=="jpi":o|=set(LO[p])
    for q in succ(p):
        if q is None or q not in I:continue
        if q in ent and q!=e:o|=LIN[q]|(LRET[e]&PRES[q])
        else:o|=LVX.get(q,set())
    return o
def gen(e):
    """-> list of items"""
    P=sorted(BODY[e]);P=[p for p in P if p>=e]+[p for p in P if p<e];S=set(P)
    depth={e:0};Wk=[e]
    while Wk:
        p=Wk.pop();n,t,k,v=I[p];x=depth[p]+(t.startswith("push "))-(t.startswith("pop "))
        if k in("ret","jpi"):continue
        for q in succ(p):
            if q in S and q not in depth and not(q in ent and q!=e):depth[q]=x;Wk.append(q)
    lab=set()
    for p in P:
        n,t,k,v=I[p]
        if k in("jr","jp","jrc","jpc"):
            q=tgt(p)
            if q in S and (q not in ent or q==e):lab.add(q)
    for i,p in enumerate(P):
        if I[p][2] not in END and NX[p] in S and (i+1>=len(P) or P[i+1]!=NX[p]):lab.add(NX[p])
    def leave(q,dep):
        o=["%s();"%nm(q)] if q in I else ["/* jumps to %04X */"%(q or 0)]
        if dep<0:o.append("skip_caller += %d;"%-dep)
        return o
    out=[];C_={}
    for i,p in enumerate(P):
        n,t,k,v=I[p];dep=depth.get(p,0)
        if p in lab:out.append(("L",p));C_={}
        if p==WAIT:out.append(("S","wait_for_interrupt();"))
        if p in LINEWAIT:out.append(("S","wait_for_line();"))
        cc=cond_of(t,k)
        if cc:
            f=CN[cc];c=C_[f][cc] if f in C_ and cc in C_[f] else VAR[cc]
        dafter=dep+(t.startswith("push "))-(t.startswith("pop "))
        if k in("jrc","jpc"):
            if t.startswith("djnz"):c="--b";C_={k_:x for k_,x in C_.items() if not any(regs(y)&{"bc"} for y in x.values())}
            q=tgt(p)
            if q in S and(q not in ent or q==e):out.append(("IF",c,q))
            else:out.append(("X",c,leave(q,dep)))
        elif k in("jr","jp"):
            q=tgt(p)
            if q in S and(q not in ent or q==e):out.append(("G",q))
            else:out.append(("R",leave(q,dep)))
        elif k=="ret" and dep>0:out.append(("R",["call_address(pop());"]))
        elif k=="ret":out.append(("R",["skip_caller += %d;"%-dep] if dep<0 else []))
        elif k=="retc":out.append(("X",c,["skip_caller += %d;"%-dep] if dep<0 else []))
        elif k=="jpi":
            if dep>0:out.append(("S","call_address(hl);"));out.append(("X","skip_caller",["skip_caller--;","pop();"]));out.append(("R",["call_address(pop());"]))
            else:out.append(("R",["call_address(hl);"]))
        elif k in("call","callc","rst"):
            q=tgt(p);L=["%s();"%nm(q)] if q in I else ["/* calls %04X */"%v]
            if q is not None and skips(p,q):
                body_=[("S",x) for x in L]+[("X","skip_caller",["skip_caller--;"]+(["pop();"]*dep))]
            else:body_=[("S",x) for x in L]
            if k=="callc":out.append(("B",c,body_))
            else:out+=body_
            C_={}
            if k!="callc" and False:pass
        else:
            if t.startswith("pop ") and dep<=0:
                r=t[4:];out.append(("S","/* leaves out the routine that called this one */"));C_={};
            elif t.startswith("push ") and i+1<len(P) and P[i+1]==NX[p] and P[i+1] not in lab and I[P[i+1]][1].startswith("pop ") and "af" not in t+I[P[i+1]][1]:
                out.append(("S","%s = %s;"%(I[P[i+1]][1][4:],t[5:])));FOLD.add((e,P[i+1]));C_={}
            elif (e,p) in FOLD:pass
            else:
                fl=set(sets(p));full,cd=ins(p,set(FL),e);cd=cd or {}
                # does anybody need the flag as a variable?
                need=set()
                if fl:
                    F=fl&LO[p] ;act={x:cd for x in fl}
                    j=i;ok={x:{c1:y for c1,y in cd.items() if CN.get(c1)==x} for x in fl}
                    # expressions that already are the variable count as needed
                    q=p
                    while F:
                        nq=NX[q]
                        if I[q][2] in END or nq not in S or nq in lab or (nq in ent and nq!=e):
                            need|=F&tail_live(q,e);break
                        q=nq;tn,kn=I[q][1],I[q][2];c1=cond_of(tn,kn)
                        if c1 and CN[c1] in F:
                            y=ok[CN[c1]].get(c1)
                            if y is None or y in VAR.values():need.add(CN[c1])
                        u=set(uses(q))&F
                        if not c1:need|=u
                        if kn in("jrc","jpc","retc"):
                            tl=set()
                            if kn=="retc":tl=LRET[e]
                            else:
                                g=tgt(q)
                                if g in I:tl=(LIN[g]|(LRET[e]&PRES[g])) if g in ent and g!=e else LVX.get(g,set())
                            need|=F&tl
                        if kn in("call","callc","rst"):
                            g=tgt(q)
                            need|=F&(LIN.get(g,set())|(LO[q] if kn=="callc" else LO[q]&PRES.get(g,set())))
                            break
                        if kn is None or kn in("imm","mem"):
                            F-=set(sets(q))
                            L2,_=ins(q,set(),e);w_=written(L2)
                            for x in list(ok):
                                if any(regs(y)&w_ or("M(" in y and("mem" in w_)) for y in ok[x].values()):ok[x]={}
                        if tn.startswith("djnz"):
                            for x in list(ok):
                                if any("bc" in regs(y) for y in ok[x].values()):ok[x]={}
                L,cd=ins(p,need,e);cd=cd or {};w_=written(L)
                for x in list(C_):
                    if x in fl or any(regs(y)&w_ or("M(" in y and "mem" in w_) for y in C_[x].values()):C_.pop(x)
                if "pe" in cd:C_["p"]={"pe":cd["pe"],"po":cd["po"]}
                for x in fl:
                    C_[x]={c1:y for c1,y in cd.items() if CN.get(c1)==x}
                    if x in need and x!="c" and False:pass
                out+=[("S",x) for x in L]
        if k not in END:
            q=NX[p]
            if k=="rst" and v==8 and q not in I:out.append(("R",[]))
            elif q in ent and q!=e or q not in S:out.append(("R",leave(q,dafter)))
            elif i+1>=len(P) or P[i+1]!=q:out.append(("G",q))
    return out
FOLD=set()
def neg(c):
    if re.fullmatch(r"!\(([^()]|\([^()]*\))*\)",c):return c[2:-1]
    if re.fullmatch(r"!\w+",c):return c[1:]
    if re.fullmatch(r"\w+",c):return "!"+c
    for a_,b_ in((" == "," != "),(" != "," == "),(" >= "," < "),(" < "," >= ")):
        if a_ in c and "&" not in c and "|" not in c:return c.replace(a_,b_)
    return "!(%s)"%c
def refs(it,o):
    for x in it:
        if x[0]=="IF":o.append(x[2])
        elif x[0]=="G":o.append(x[1])
        elif x[0] in("B","DO"):refs(x[2],o)
        elif x[0]=="IE":refs(x[2],o);refs(x[3],o)
    return o
def labs(it):
    o=[]
    for x in it:
        if x[0]=="L":o.append(x[1])
        elif x[0] in("B","DO"):o+=labs(x[2])
        elif x[0]=="IE":o+=labs(x[2])+labs(x[3])
    return o
def struct(it):
    """turn gotos into if / else / do-while where nothing else jumps in"""
    ch=True
    while ch:
        ch=False;al=collections.Counter(refs(it,[]))
        def closed(seg,extra=()):
            ls=set(labs(seg));rs=collections.Counter(refs(seg,[]))
            return all(al[x]==rs[x] for x in ls if x not in extra)
        i=0
        while i<len(it):
            x=it[i]
            if x[0]=="L" and al[x[1]]==0:it.pop(i);ch=True;continue
            if x[0]=="IF":
                j=next((j for j in range(i+1,len(it)) if it[j][0]=="L" and it[j][1]==x[2]),None)
                if j is not None and closed(it[i+1:j]):
                    seg=it[i+1:j]
                    # if/else
                    if seg and seg[-1][0]=="G":
                        g=seg[-1][1];m=next((m for m in range(j,len(it)) if it[m][0]=="L" and it[m][1]==g),None)
                        if m is not None and m>j and closed(it[j:m],(x[2],)) and al[x[2]]==1:
                            it[i:m]=[("IE",neg(x[1]),seg[:-1],it[j+1:m])];ch=True;break
                    if len(seg)<120:
                        it[i:j]=[("B",neg(x[1]),seg)] if seg else [];ch=True;break
                j=next((j for j in range(i) if it[j][0]=="L" and it[j][1]==x[2]),None)
                if j is not None and closed(it[j+1:i]):
                    it[j+1:i+1]=[("DO",x[1],it[j+1:i])];ch=True;break
            if x[0]=="G":
                if i+1<len(it) and it[i+1][0]=="L" and it[i+1][1]==x[1]:it.pop(i);ch=True;continue
                j=next((j for j in range(i) if it[j][0]=="L" and it[j][1]==x[1]),None)
                if j is not None and closed(it[j+1:i]):
                    it[j+1:i+1]=[("DO","1",it[j+1:i])];ch=True;break
            i+=1
        for x in it:
            if x[0] in("B","DO","IE"):
                for s_ in x[2:]:
                    n0=len(s_);struct(s_)
    return it
def show(it,ind,o):
    T="    "*ind
    for x in it:
        if x[0]=="L":o.append("L_%04X:;"%lg(x[1]))
        elif x[0]=="S":o.append(T+x[1])
        elif x[0]=="G":o.append(T+"goto L_%04X;"%lg(x[1]))
        elif x[0]=="IF":o.append(T+"if (%s) goto L_%04X;"%(x[1],lg(x[2])))
        elif x[0]=="X":o.append(T+"if (%s) %s"%(x[1],"return;" if not x[2] else "{ %s return; }"%" ".join(x[2])))
        elif x[0]=="R":o+= [T+y for y in x[1]]+[T+"return;"]
        elif x[0]=="B":
            if len(x[2])==1 and x[2][0][0]=="S":o.append(T+"if (%s) %s"%(x[1],x[2][0][1]))
            else:o.append(T+"if (%s) {"%x[1]);show(x[2],ind+1,o);o.append(T+"}")
        elif x[0]=="DO":
            o.append(T+("for (;;) {" if x[1]=="1" else "do {"));show(x[2],ind+1,o);o.append(T+("}" if x[1]=="1" else "} while (%s);"%x[1]))
        elif x[0]=="IE":o.append(T+"if (%s) {"%x[1]);show(x[2],ind+1,o);o.append(T+"} else {");show(x[3],ind+1,o);o.append(T+"}")
    return o
lg=lambda p:p if p<0x8000 else 0x8000|p&0x3fff
def func(e):
    it=struct(gen(e));o_=show(it,1,[]);o=[];n=0
    for x in o_+[None]:
        if x and x.strip()=="out(c, M(hl)); hl++; b--;":n+=1;last=x;continue
        if n:o.append(last if n==1 else last[:len(last)-len(last.lstrip())]+"send_bytes(%d);"%n);n=0
        if x is not None:o.append(x)
    if o and o[-1]=="    return;":o.pop()
    # no fallthrough of a label at the very end
    return ["void %s(void) {"%nm(e)]+o+["}"]
if __name__=="__main__":
    n=0;g=0
    for e in E_:
        F_=func(e);n+=len(F_);g+=sum("goto" in x for x in F_)
        if len(sys.argv)>1 and nm(e) in sys.argv[1:] or "%x"%e in sys.argv[1:]:print("\n".join(F_)+"\n")
    print("routines",len(E_),"lines",n,"gotos",g,"skips",len(SKIPS))
