"""Asterix -> Rust. Uses the checked analysis in z2c.py; writes the routines of the game as Rust functions."""
import sys,os,re,collections
from z2c import *
import z2c
_nm=z2c.nm
nm=z2c.nm=lambda x:_nm(x).lower()
assert len({nm(x) for x in E_})==len(E_)
OUT=sys.argv[1] if len(sys.argv)>1 else "rs/game/src"
B8=tuple("abcdehl");P16=("bc","de","hl","ix","iy")
TOK=re.compile(r"\s*(0x[0-9a-fA-F]+|\d+|[A-Za-z_]\w*|<<=|>>=|\+\+|--|==|!=|<=|>=|<<|>>|\+=|-=|&=|\|=|\^=|[-+&|^~!()=<>,;{}])")
PREC={"|":1,"^":2,"&":3,"==":4,"!=":4,"<":5,">":5,"<=":5,">=":5,"<<":6,">>":6,"+":7,"-":7}
class P_:
    def __init__(s,t):
        s.t=[];i=0;t=t.strip()
        while i<len(t):
            m=TOK.match(t,i)
            if not m:raise SystemExit("token? "+t[i:]+" in "+t)
            s.t.append(m[1]);i=m.end()
        s.i=0
    def pk(s):return s.t[s.i] if s.i<len(s.t) else None
    def nx(s):s.i+=1;return s.t[s.i-1]
    def expr(s,p=0):
        l_=s.un()
        while s.pk() in PREC and PREC[s.pk()]>p:
            o=s.nx();l_=("bin",o,l_,s.expr(PREC[o]))
        return l_
    def un(s):
        t=s.nx()
        if t in("!","-","~","--"):return ("un",t,s.un())
        if t=="(":
            if s.pk()=="u8" and s.t[s.i+1]==")":s.i+=2;return ("u8",s.un())
            x=s.expr();assert s.nx()==")";return x
        if re.match(r"\d",t):return ("n",int(t,0),t)
        if s.pk()=="(":
            s.nx();A=[]
            while s.pk()!=")":
                A.append(s.expr())
                if s.pk()==",":s.nx()
            s.nx();return ("call",t,A)
        return ("v",t)
def ty(x):
    k=x[0]
    if k=="n":return 0
    if k=="v":return 8 if x[1] in B8 else 16 if x[1] in P16 else 1
    if k=="u8":return 8
    if k=="call":return {"M":8,"R":16,"pop":16,"add_carry16":16,"sub_carry16":16}.get(x[1],8)
    if k=="un":return 1 if x[1]=="!" else ty(x[2])
    if x[1] in("==","!=","<",">","<=",">="):return 1
    return max(ty(x[2]),ty(x[3]))
FIELD={0:"KIND",2:"ANIMATION",5:"PICTURE",8:"DIRECTION",9:"SPRITES",10:"Y_FINE",11:"Y",12:"X_FINE",13:"X",14:"SPEED_Y",16:"SPEED_X",24:"STEP"}
PLACE={0xc060:"GAME_STATE",0xc061:"WAITING",0xc062:"BAR_DRAWN",0xc018:"SCROLL",0xc090:"WORLD",0xc091:"ROUND",0xc092:"ROOM",0xc08c:"KEYS",0xc08f:"LIVES",0xc09a:"ENERGY",0xc09e:"ITEMS",0xc20b:"PLAYER_Y",0xc20d:"PLAYER_X",0xdc04:"PLAY_SOUND"}
OBJ=[False]
def addr(x):
    if x[0]=="n":return PLACE.get(x[1],"0x%04x"%x[1])
    if x[0]=="bin" and x[1]=="+" and x[2]==("v","ix") and x[3][0]=="n":
        o=x[3][1]
        if OBJ[0] and o in FIELD:return "g.ix + "+FIELD[o]
        return "g.ix"if o==0 else "g.ix + 0x%02x"%o
    if x[0]=="bin" and x[3][0]=="n" and x[3][1]==0:return E(x[2],16)
    if x[0]=="n":return "0x%04x"%x[1]
    return E(x,16)
def num(v):return str(v) if v<10 else "0x%02x"%v if v<256 else "0x%04x"%v
def E(x,w,p=0):
    """expression of type w (8, 16, 32)"""
    k=x[0]
    def cv(s,t):
        if t==w or t==0:return s
        if t==1:return "%s as u%d"%(s,w)
        return ("%s as u%d"%(s,w))
    if k=="n":return num(x[1])
    if k=="v":
        r=x[1]
        if r=="skip_caller":return "g.stop_callers"
        s="g."+r if r=="a" or r in P16 else "g.%s()"%r
        if r in("zf","cf","sf","pf"):s="g."+{"zf":"zero","cf":"carry","sf":"minus","pf":"overflow"}[r]
        t=cv(s,ty(x));return "(%s)"%t if t!=s and p else t
    if k=="call":
        f,A=x[1],x[2]
        if f=="M":s="g.get(%s)"%addr(A[0])
        elif f=="R":s="g.get16(%s)"%addr(A[0])
        elif f=="pop":s="g.unsave()"
        elif f=="refresh_counter":s="g.dice()"
        elif f=="in":
            if A[0][1]==0xbe:s="g.screen.get()"
            elif A[0][1]==0xdc:s="g.buttons_1()"
            elif A[0][1]==0xdd:s="g.buttons_2()"
            else:raise SystemExit("in %x"%A[0][1])
        elif f in("add_carry","sub_carry","add_carry16","sub_carry16","rotate_left_carry","rotate_right_carry"):
            q=16 if f.endswith("16") else 8;s="g.%s(%s)"%(f,", ".join(E(y,q) for y in A))
        elif f in("add_decimal","sub_decimal"):s="g.%s(%s, %s, %s)"%(f,E(A[0],8),E(A[1],8),{"0":"false","cf":"g.carry"}[A[2][-1] if A[2][0]=="v" else A[2][2]])
        else:raise SystemExit("call "+f)
        t=cv(s,ty(x));return "(%s)"%t if t!=s and p else t
    if k=="u8":return E(x[1],8,p)
    if k=="un":
        if x[1]=="~":return "!"+E(x[2],w,9)
        if x[1]=="-":return E(x[2],w,9)+".wrapping_neg()"
        if x[1]=="--":return "g.dec_%s()"%x[2][1]
        raise SystemExit("un")
    o=x[1];q=PREC[o]
    if o=="|" and x[2][0]=="bin" and x[2][1]=="<<" and x[3][0]=="bin" and x[3][1]==">>" and x[2][2]==x[3][2]:return "%s.rotate_left(%d)"%(E(x[2][2],w,9),x[2][3][1])
    if o=="|" and x[2][0]=="bin" and x[2][1]==">>" and x[3][0]=="bin" and x[3][1]=="<<" and x[2][2]==x[3][2]:return "%s.rotate_right(%d)"%(E(x[2][2],w,9),x[2][3][1])
    s="%s %s %s"%(E(x[2],w,q),o,E(x[3],w,q+1));return "(%s)"%s if q<p else s
def Cn(x,neg=False):
    """condition"""
    k=x[0]
    if k=="un" and x[1]=="!":return Cn(x[2],not neg)
    if k=="v":
        if x[1]=="skip_caller":return "g.stop_callers == 0" if neg else "g.stop_callers > 0"
        if x[1] in("zf","cf","sf","pf"):return ("!" if neg else "")+"g."+{"zf":"zero","cf":"carry","sf":"minus","pf":"overflow"}[x[1]]
        return E(x,ty(x))+(" == 0" if neg else " != 0")
    if k=="un" and x[1]=="--":return E(x,8)+(" == 0" if neg else " != 0")
    if k=="n":return "true" if bool(x[1])!=neg else "false"
    o=x[1]
    if k=="bin" and o in("==","!=","<",">","<=",">="):
        if neg:o={"==":"!=","!=":"==","<":">=",">":"<=","<=":">",">=":"<"}[o]
        w=max(ty(x[2]),ty(x[3]))
        if x[3][0]=="n" and x[3][1]==(1<<w)-1 and x[2][0]=="bin":w*=2
        L=E(x[2],w,5);R=E(x[3],w,5)
        if o=="<" and re.search(r"as u\d+$",L):L="(%s)"%L
        return "%s %s %s"%(L,o,R)
    if k=="bin" and o=="&":return "%s & %s %s 0"%(E(x[2],ty(x[2]),3),E(x[3],ty(x[2]),4),"==" if neg else "!=")
    if k=="bin" and o==">>":
        w=ty(x)
        if x[3][1]==w-1 or True:
            y=x[2]
            if y[0]=="bin" and y[1]=="&" and y[3][0]=="n" and y[3][1]&((1<<w)-(1<<x[3][1]))==0:return "true" if neg else "false"
            if y[0]=="bin" and y[1]=="&":return "%s & %s %s 0"%(E(y[2],w,3),E(y[3],w,4),"==" if neg else "!=")
            return "%s & 0x%x %s 0"%(E(y,w,3),(1<<w)-(1<<x[3][1]),"==" if neg else "!=")
    if k=="u8":return Cn(x[1],neg)
    raise SystemExit("cond %r"%(x,))
def cnd(s):return Cn(P_(s).expr())
class St:pass
ST=St();ST.low=0;ST.fn=0;ST.calls=set()
SOUNDC=set()
def stm(s):
    """one C statement (no ; at the end) -> Rust lines"""
    s=s.strip()
    if not s or s.startswith("/*"):return ["// "+s[3:-3]] if s else []
    m=re.fullmatch(r"(\w+)\(\)",s)
    if m:
        f=m[1]
        F={"push_af":"g.save_result()","pop_af":"g.unsave_result()","swap_de_hl":"g.swap_de_hl()","swap_af":"g.swap_results()","swap_registers":"g.swap_sets()","copy_byte":"g.copy_byte()","copy_byte_down":"g.copy_byte_down()","copy_bytes":"g.copy_bytes()","copy_bytes_down":"g.copy_bytes_down()","rotate_digits_left":"g.rotate_digits_left()","wait_for_interrupt":"next_picture(g)","swap_hl_with_stack":"g.swap_hl_with_saved()","rotate_digits_right":"g.rotate_digits_right()"}
        if f=="pop":return ["g.unsave();"]
        return [(F[f] if f in F else "%s(g)"%f)+";"]
    m=re.fullmatch(r"interrupts\(\d\)",s)
    if m:return []
    m=re.fullmatch(r"send_bytes\((\d+)\)",s)
    if m:return ["g.send_bytes(%s);"%m[1]]
    p=P_(s);t0=p.pk()
    if t0=="push":x=p.expr();return ["g.save(%s);"%E(x[2][0],16)]
    if t0=="W":x=p.expr();return ["g.set16(%s, %s);"%(addr(x[2][0]),E(x[2][1],16))]
    if t0=="call_address":x=p.expr();return ["call_address(g, %s);"%E(x[2][0],16)] if x[2][0][0]=="v" else ["let place = %s;"%E(x[2][0],16),"call_address(g, place);"]
    if t0=="select_bank":x=p.expr();return ["g.select_bank(%s);"%E(x[2][0],8)]
    if t0=="out":
        x=p.expr();port,v=x[2];q=port[1] if port[0]=="n" else 0x7f if nm(ST.fn)=="sub_08432" else 0x7f if ST.fn in SOUNDC else 0xbf if ST.fn==0x1f80 else 0xbe
        V=E(v,8)
        if q==0x7f:return ["g.sound.send(%s);"%V]
        if q==0xbe:
            assert ST.low==0;return ["g.screen.put(%s);"%V]
        ST.low^=1
        return ["let low = %s;"%V] if ST.low else ["g.screen.go_to(low, %s);"%V]
    l_=p.un();o=p.nx()
    if o in("++","--"):
        d_="+" if o=="++" else "-"
        if l_[0]=="call":return ["g.set(%s, g.get(%s) %s 1);"%((addr(l_[2][0]),)*2+(d_,))] if False else ["*g.at(%s) %s= 1;"%(addr(l_[2][0]),d_)]
        r=l_[1]
        if r=="skip_caller":return ["g.stop_callers %s= 1;"%d_]
        if r=="a" or r in P16:return ["g.%s %s= 1;"%(r,d_)]
        return ["g.set_%s(g.%s() %s 1);"%(r,r,d_)]
    x=p.expr();assert p.pk() is None,s
    if l_==x and o=="=":return []
    if l_[0]=="call":
        if o=="=":return ["g.set(%s, %s);"%(addr(l_[2][0]),E(x,8))]
        return ["*g.at(%s) %s %s;"%(addr(l_[2][0]),o,E(x,8))]
    r=l_[1]
    if r=="skip_caller":return ["g.stop_callers %s %s;"%(o,E(x,8))]
    if r=="sp":return ["g.saved.clear();"]
    if r in("zf","cf","sf"):
        assert o=="=";return ["g.%s = %s;"%({"zf":"zero","cf":"carry","sf":"minus"}[r],Cn(x))]
    w=16 if r in P16 else 8
    if x==("call","in",[("n",0xbf,"0xbf")]):return []
    if r=="a" or r in P16:return ["g.%s %s %s;"%(r,o,E(x,w))]
    if o=="=":return ["g.set_%s(%s);"%(r,E(x,8))]
    return ["g.set_%s(g.%s() %s %s);"%(r,r,o[:-1],E(x,8,PREC[o[:-1]]+1))]
def sts(s):
    o=[]
    for y in sts0(s):
        m=re.match(r"(g\.(?:set\w*|save|at)\((?:.*?, )?)(g\.(?:rotate_\w+|unsave|dice|add_carry\w*|sub_carry\w*|add_decimal|sub_decimal)\(.*\))\);$",y)
        if m:o+=["let v = %s;"%m[2],m[1]+"v);"]
        else:o.append(y)
    return o
def sts0(s):
    m=re.fullmatch(r"do \{ (.*?) \} while \((.*)\);",s)
    if m:
        return ["loop {"]+["    "+y for y in sts(m[1])]+["    if %s { break; }"%cnd("!(%s)"%m[2]),"}"]
    if s.startswith("/*"):return ["// "+s[3:-3]]
    o=[]
    for q in s.split(";"):o+=stm(q)
    return o
def collapse(it):
    o=[];n=0;K="out(c, M(hl)); hl++; b--;"
    for x in it+[None]:
        if x==("S",K):n+=1;continue
        if n:o.append(("S",K if n==1 else "send_bytes(%d);"%n));n=0
        if x is not None:o.append(x)
    return o
def show_rs(it,ind,o,last=False):
    T="    "*ind
    for i,x in enumerate(it):
        k=x[0]
        if k=="S":o+=[T+y for y in sts(x[1])]
        elif k=="X":
            o.append(T+"if %s {"%cnd(x[1]))
            for y in x[2]:o+=[T+"    "+z for z in sts(y)]
            o+=[T+"    return;",T+"}"]
        elif k=="R":
            for y in x[1]:o+=[T+z for z in sts(y)]
            o.append(T+"return;")
        elif k=="B":o.append(T+"if %s {"%cnd(x[1]));show_rs(x[2],ind+1,o);o.append(T+"}")
        elif k=="DO":
            o.append(T+"loop {");show_rs(x[2],ind+1,o)
            if x[1]!="1":o+=[T+"    if %s {"%cnd("!(%s)"%x[1]),T+"        break;",T+"    }"]
            o.append(T+"}")
        elif k=="IE":o.append(T+"if %s {"%cnd(x[1]));show_rs(x[2],ind+1,o);o.append(T+"} else {");show_rs(x[3],ind+1,o);o.append(T+"}")
        else:raise SystemExit("show "+repr(x))
    return o
# ---- routines whose jumps do not fit if/loop: labelled blocks (after N. Ramsey, "Beyond Relooper")
def blocks(it):
    B={};cur=("b",0);order=[cur];B[cur]=[[],None];n=1
    for x in it:
        k=x[0]
        if k=="L":
            nb=("l",x[1])
            if B[cur][1] is None:B[cur][1]=("G",nb)
            cur=nb;B[cur]=[[],None];order.append(cur);continue
        if B[cur][1] is not None:continue
        if k=="G":B[cur][1]=("G",("l",x[1]))
        elif k=="IF":nb=("b",n);n+=1;B[cur][1]=("I",x[1],("l",x[2]),nb);cur=nb;B[cur]=[[],None];order.append(cur)
        elif k=="R":B[cur][1]=("R",x[1])
        else:B[cur][0].append(x)
    if B[cur][1] is None:B[cur][1]=("R",[])
    return B,order[0]
def ramsey(it):
    B,ent_=blocks(it);suc=lambda n:list(B[n][1][1:2]) if B[n][1][0]=="G" else list(dict.fromkeys(B[n][1][2:4])) if B[n][1][0]=="I" else []
    seen=set();po=[]
    st=[(ent_,iter(suc(ent_)))];seen.add(ent_)
    while st:
        n,i=st[-1]
        for q in i:
            if q not in seen:seen.add(q);st.append((q,iter(suc(q))));break
        else:po.append(n);st.pop()
    rpo=po[::-1];num={n:i for i,n in enumerate(rpo)};pre=collections.defaultdict(list)
    for n in rpo:
        for q in suc(n):pre[q].append(n)
    dom={ent_:ent_};ch=True
    while ch:
        ch=False
        for n in rpo[1:]:
            nd=None
            for p in pre[n]:
                if p not in dom:continue
                if nd is None:nd=p
                else:
                    a_,b_=p,nd
                    while a_!=b_:
                        while num[a_]>num[b_]:a_=dom[a_]
                        while num[b_]>num[a_]:b_=dom[b_]
                    nd=a_
            if dom.get(n)!=nd:dom[n]=nd;ch=True
    def dominates(x,n):
        while True:
            if x==n:return True
            if n==ent_:return False
            n=dom[n]
    for n in rpo:
        for q in suc(n):
            if num[q]<=num[n]:assert dominates(q,n),"irreducible"
    loop={q for n in rpo for q in suc(n) if num[q]<=num[n]}
    merge={n for n in rpo if sum(1 for p in pre[n] if num[p]<num[n])>=2 or any(B[p][1][0]=="I" and B[p][1][2]==B[p][1][3]==n for p in pre[n])}
    kids=collections.defaultdict(list)
    for n in rpo[1:]:kids[dom[n]].append(n)
    lb=lambda n:"'at_%04x"%lg(n[1]) if n[0]=="l" else "'part_%d"%n[1]
    used=set()
    def tree(n,ind,nxt,o):
        ms=sorted([k_ for k_ in kids[n] if k_ in merge],key=lambda k_:-num[k_])
        if n in loop:
            T="    "*ind;i=len(o);o.append(None);within(n,ms,ind+1,("again",n),o);o.append(T+"}")
            o[i]=T+("%s: loop {"%lb(n) if n in used else "loop {")
        else:within(n,ms,ind,nxt,o)
    def within(n,ms,ind,nxt,o):
        T="    "*ind
        if ms:
            y=ms[0];i=len(o);o.append(None);within(n,ms[1:],ind+1,("next",y),o)
            if y in used:o[i]=T+"%s: {"%lb(y);o.append(T+"}")
            else:
                o.pop(i)
                for j in range(i,len(o)):o[j]=o[j][4:]
            tree(y,ind,nxt,o);return
        show_rs(B[n][0],ind,o);t=B[n][1]
        if t[0]=="R":
            for y in t[1]:o+=[T+z for z in sts(y)]
            o.append(T+"return;")
        elif t[0]=="G":go(n,t[1],ind,nxt,o)
        else:
            A=[];go(n,t[2],ind+1,nxt,A);C=[];go(n,t[3],ind+1,nxt,C)
            if not A and not C:
                if "--" in t[1]:o.append(T+"g.dec_b();")
            elif A and not C:o+=[T+"if %s {"%cnd(t[1])]+A+[T+"}"]
            elif C and not A:o+=[T+"if %s {"%cnd("!(%s)"%t[1])]+C+[T+"}"]
            elif len(A)<=len(C):
                o+=[T+"if %s {"%cnd(t[1])]+A
                o+=[T+"}"]+[z[4:] for z in C] if re.match(r"\s*(break|continue|return)",A[-1]) else [T+"} else {"]+C+[T+"}"]
            else:
                o+=[T+"if %s {"%cnd("!(%s)"%t[1])]+C
                o+=[T+"}"]+[z[4:] for z in A] if re.match(r"\s*(break|continue|return)",C[-1]) else [T+"} else {"]+A+[T+"}"]
    def go(n,q,ind,nxt,o):
        T="    "*ind
        if num[q]<=num[n]:
            if nxt!=("again",q):used.add(q);o.append(T+"continue %s;"%lb(q))
        elif q in merge:
            if nxt!=("next",q):used.add(q);o.append(T+"break %s;"%lb(q))
        else:tree(q,ind,nxt,o)
    o=[];tree(ent_,1,("end",None),o);return o
RAW={}
HAND={}
def has_goto(it):return bool(refs(it,[]))or bool(labs(it))
GOTO=0
def tail(o):
    while o and o[-1].strip()=="return;" and o[-1].startswith("    r"):o.pop()
    return o
def rust(e):
    global GOTO
    ST.fn=e;ST.low=0;ST.calls=set();OBJ[0]=e>=0x3c000 or 0x24000<=e<0x28000 or bool(re.match("object_",nm(e)))
    if e in HAND:return HAND[e].strip("\n").split("\n")
    raw=collapse(gen(e));FOLD.clear();import copy
    it=struct(copy.deepcopy(raw))
    if has_goto(it):GOTO+=1;b_=ramsey(raw)
    else:b_=show_rs(it,1,[])
    assert ST.low==0,nm(e)
    return ["pub fn %s(g: &mut Game) {"%nm(e)]+tail(b_)+["}"]
HAND[0x38]="""
/// Everything that has to happen once per picture while the game is waiting for it.
pub fn interrupt(g: &mut Game) {
    g.save_result();
    g.a = g.get(WAITING);
    if g.a != 0 {
        g.hl = 0x09d2;
        jump_through_table(g);
    }
    g.a = g.get(0xc16d);
    if g.a == 0 {
        g.a = 2;
        g.select_bank(g.a);
        sound_every_frame(g);
    }
    g.a = 0;
    g.set(WAITING, g.a);
    g.unsave_result();
}
/// The status bar at the top stands still; what comes below it moves with the level.
pub fn below_status_bar(g: &mut Game) {
    let scroll = g.get(SCROLL);
    g.screen.below_bar(scroll);
    let v = g.get(0xc010) & 0xef;
    g.set(BAR_DRAWN, 0x88);
    g.screen.go_to(v, 0x80);
}
/// Shows the finished picture, reads the buttons, then does the once-per-picture work.
pub fn next_picture(g: &mut Game) {
    g.show_picture();
    if g.input.pause {
        pause_button(g);
    }
    interrupt(g);
    g.screen.start_picture();
    if g.screen.has_bar() {
        below_status_bar(g);
    }
}
/// Some work has to wait until the status bar is drawn. Here the bar always is by then.
pub fn wait_for_line(g: &mut Game) {
    if g.get(BAR_DRAWN) == 0 {
        if !g.screen.has_bar() {
            interrupt(g);
        }
        if g.screen.has_bar() {
            below_status_bar(g);
        }
    }
}
"""
HANDN={"wait_for_next_frame":"""
/// Waits until the picture has been shown (not at all if a is 0).
pub fn wait_for_next_frame(g: &mut Game) {
    g.set(WAITING, g.a);
    loop {
        g.a = g.get(WAITING);
        if g.a == 0 {
            return;
        }
        next_picture(g);
    }
}
"""}
HAND[0x7dd]="""
/// 1 = 60 pictures per second (American and Japanese televisions), 0 = 50.
pub fn detect_tv_system(g: &mut Game) {
    g.a = 0;
    g.set(0xc002, g.a);
}
"""
# where rust/game/src/fixes.rs steps in: routine -> (line before, lines)
FIX={"player_on_slope":[(None,["let before = g.get(PLAYER_Y);"]),("    g.set(PLAYER_Y, g.a);",["if g.fixes && fixes::thrown_by_no_slope(g, before) {","    return;","}"])],
 "draw_object":("    g.a = g.get(g.ix + 0x13);",["if g.fixes && g.a != 0 {","    fixes::draw_half(g);","    return;","}"]),
 "sub_020e1":("    *g.at(g.hl) &= 0xfe;",["if g.fixes {","    fixes::arrive_in_the_air(g);","}"]),
 "object_a9_chariot_horse_step_2":("    object_a9_chariot_horse_part_26b38(g);",["if g.fixes {","    fixes::take_the_seat(g);","}"]),
 "sub_05483":("        g.a = g.a.rotate_right(1);",["    if g.fixes {","        g.a = 0x80; // always the same order, so nothing flickers","    }"])}
def fixed(e,o):
    if nm(e) not in FIX:return o
    f=FIX.pop(nm(e))
    for after,new in f if type(f) is list else [f]:
        k=1 if after is None else o.index(after)+1
        o=o[:k]+["    "+x for x in new]+o[k:]
    return o
NUM=[]
SEC=[(0,0x4000,"main_code","Starting up, game states, title and story scenes, world map, levels, player and ground."),(0x4000,0x8000,"game_code","Blocks, objects, doors, collisions, scenes between rounds."),(0x8000,0xc000,"music","Music and sound effects: which note when."),(0x24000,0x28000,"enemies_later","Enemies and objects of the later worlds."),(0x2c000,0x30000,"player","How Asterix and Obelix move."),(0x38000,0x3c000,"figures","Helper for digits."),(0x3c000,0x40000,"enemies","Enemies, bosses and other objects.")]
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True);dt=[x for x in E_ if nm(x)=="detect_tv_system"][0]
    HAND[dt]=HAND.pop(0x7dd)
    for x in E_:
        if nm(x) in HANDN:HAND[x]=HANDN[nm(x)]
    cal=collections.defaultdict(set)
    for p in I:
        if I[p][2] in("call","callc","rst","jp","jpc","jr","jrc") and tgt(p) in ent and OWN.get(p)!=tgt(p):cal[tgt(p)].add(OWN[p])
    for lo,hi,fn,what in SEC:
        o=["//! "+what,"use crate::code::*;",""]
        for e in E_:
            if lo<=e<hi:
                NUM.append(e)
                by=sorted(nm(x) for x in cal[e]);R_=fixed(e,rust(e))
                if by:o.append("/// Used by "+", ".join(by[:4])+(" and %d more"%(len(by)-4) if len(by)>4 else "")+".")
                if e in DEAD:o.append("/// Nothing in the game uses this.")
                o+=R_+[""]
        open(OUT+"/%s.rs"%fn,"w").write("\n".join(o))
    o=["//! Tables in the game's data name routines by number; this finds the routine.","use crate::code::*;","","pub fn call_address(g: &mut Game, address: u16) {","    let place = if address < 0x8000 { address as u32 } else { g.bank as u32 * 0x4000 + (address & 0x3fff) as u32 };","    if (0x100..0x600).contains(&place) {","        // so many bytes to the screen; the original jumps into a long row of equal instructions","        return g.send_bytes(((0x600 - place) / 2) as u16);","    }","    match place {"]
    for e in E_:
        if e in POOL or e>=0x8000 or e<0x8000 and e in ent:o.append("        0x%05x => %s(g),"%(e,nm(e)))
    o+=["        _ => g.unknown_place(place),","    }","}"]
    open(OUT+"/table_jumps.rs","w").write("\n".join(o)+"\n")
    open(OUT+"/names.rs","w").write("//! Names for places in the game's memory, as far as I worked them out.\n\n// in an object (32 bytes each, from 0xc340 and 0xc240; the player is at 0xc200)\n"+"".join("pub const %s: u16 = 0x%02x;\n"%(v,k) for k,v in FIELD.items())+"\n// fixed places\n"+"".join("pub const %s: u16 = 0x%04x;\n"%(v,k) for k,v in PLACE.items()))
    assert not FIX,FIX
    print("routines",len(E_),"with labelled blocks",GOTO)
    if os.path.isdir("rs/check/src"):
        open("rs/check/src/list.rs","w").write("pub static LIST: [fn(&mut Game); %d] = [%s];\n"%(len(E_),", ".join(nm(e) for e in E_)))
