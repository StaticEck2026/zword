# recursive Z80 disassembler for a banked Master System ROM. Physical addresses are the keys; banks 2..15 appear at 8000.
import sys,re,collections
R8="b c d e h l (hl) a".split();RP="bc de hl sp".split();RQ="bc de hl af".split();CC="nz z nc c po pe p m".split();AL=["add a,","adc a,","sub ","sbc a,","and ","xor ","or ","cp "];RO="rlc rrc rl rr sla sra sll srl".split()
def h8(v):return "$%02x"%v
def h16(v):return "$%04x"%v
def decode(rd,pc):
    """rd(addr)->byte. returns (len,text,kind,target) kind: None,'jp','jr','call','ret','jpi','rst','cc..' ; text uses {t} for 16-bit operand"""
    a=pc;b=rd(a);a+=1;ix=None
    if b in(0xdd,0xfd):
        ix="ix" if b==0xdd else "iy"
        while rd(a) in(0xdd,0xfd):a+=1
        b=rd(a);a+=1
    def w():
        nonlocal a
        v=rd(a)|rd(a+1)<<8;a+=2;return v
    def n():
        nonlocal a
        v=rd(a);a+=1;return v
    dtxt=[None]
    def ind():
        if dtxt[0] is None:
            d=n();d-=256*(d>127);dtxt[0]="(%s%s$%02x)"%(ix,"-" if d<0 else "+",abs(d))
        return dtxt[0]
    def r(k,other=None):
        if k==6:return ind() if ix else "(hl)"
        if ix and k in(4,5) and other!=6:return ix+("h" if k==4 else "l")
        return R8[k]
    def rp(p,t=RP):return ix if ix and p==2 else t[p]
    if b==0xcb:
        if ix:ind()
        o=n();x,y,z=o>>6,o>>3&7,o&7;m=dtxt[0] if ix else R8[z]
        t=(RO[y]+" "+m) if x==0 else ("bit","res","set")[x-1]+" %d,%s"%(y,m)
        if ix and z!=6 and x!=1:t+=","+R8[z]
        return a-pc,t,None,None
    if b==0xed:
        o=n();x,y,z=o>>6,o>>3&7,o&7;p=y>>1;q=y&1
        if x==1:
            if z==0:return a-pc,"in %s,(c)"%(R8[y] if y!=6 else "f"),None,None
            if z==1:return a-pc,"out (c),%s"%(R8[y] if y!=6 else "0"),None,None
            if z==2:return a-pc,("adc" if q else "sbc")+" hl,"+RP[p],None,None
            if z==3:v=w();return a-pc,("ld %s,({t})"%RP[p] if q else "ld ({t}),%s"%RP[p]),"mem",v
            if z==4:return a-pc,"neg",None,None
            if z==5:return a-pc,"reti" if y==1 else "retn","ret",None
            if z==6:return a-pc,"im %d"%[0,0,1,2,0,0,1,2][y],None,None
            return a-pc,["ld i,a","ld r,a","ld a,i","ld a,r","rrd","rld","nop","nop"][y],None,None
        if x==2 and z<4 and y>3:return a-pc,[["ldi","cpi","ini","outi"],["ldd","cpd","ind","outd"],["ldir","cpir","inir","otir"],["lddr","cpdr","indr","otdr"]][y-4][z],None,None
        return a-pc,"db $ed,%s"%h8(o),"bad",None
    x,y,z=b>>6,b>>3&7,b&7;p=y>>1;q=y&1
    if x==1:
        if b==0x76:return a-pc,"halt",None,None
        d=r(y,z);s=r(z,y);return a-pc,"ld %s,%s"%(d,s),None,None
    if x==2:t=AL[y]+r(z);return a-pc,t,None,None
    if x==0:
        if z==0:
            if y==0:return a-pc,"nop",None,None
            if y==1:return a-pc,"ex af,af'",None,None
            d=n();d-=256*(d>127);t=(a+d)&0xffff
            return a-pc,["djnz {t}","jr {t}","jr nz,{t}","jr z,{t}","jr nc,{t}","jr c,{t}"][y-2],"jr" if y==3 else "jrc",t
        if z==1:
            if q:return a-pc,"add %s,%s"%(rp(2),rp(p)),None,None
            v=w();return a-pc,"ld %s,{t}"%rp(p),"imm",v
        if z==2:
            if p<2:return a-pc,("ld a,(%s)" if q else "ld (%s),a")%RP[p],None,None
            v=w();return a-pc,(("ld %s,({t})"%rp(2) if q else "ld ({t}),%s"%rp(2)) if p==2 else ("ld a,({t})" if q else "ld ({t}),a")),"mem",v
        if z==3:return a-pc,("dec " if q else "inc ")+rp(p),None,None
        if z in(4,5):t=("inc " if z==4 else "dec ")+r(y);return a-pc,t,None,None
        if z==6:d=r(y);v=n();return a-pc,"ld %s,%s"%(d,h8(v)),None,None
        return a-pc,["rlca","rrca","rla","rra","daa","cpl","scf","ccf"][y],None,None
    if z==0:return a-pc,"ret "+CC[y],"retc",None
    if z==1:
        if not q:return a-pc,"pop "+rp(p,RQ),None,None
        return a-pc,["ret","exx","jp (%s)"%rp(2),"ld sp,%s"%rp(2)][p],["ret",None,"jpi",None][p],None
    if z==2:v=w();return a-pc,"jp %s,{t}"%CC[y],"jpc",v
    if z==3:
        if y==0:v=w();return a-pc,"jp {t}","jp",v
        if y==2:v=n();return a-pc,"out (%s),a"%h8(v),None,None
        if y==3:v=n();return a-pc,"in a,(%s)"%h8(v),None,None
        return a-pc,[0,0,0,0,"ex (sp),%s"%rp(2),"ex de,hl","di","ei"][y],None,None
    if z==4:v=w();return a-pc,"call %s,{t}"%CC[y],"callc",v
    if z==5:
        if not q:return a-pc,"push "+rp(p,RQ),None,None
        v=w();return a-pc,"call {t}","call",v
    if z==6:v=n();return a-pc,AL[y]+h8(v),None,None
    return a-pc,"rst $%02x"%(y*8),"rst",y*8
class Dis:
    def __init__(s,rom):s.rom=rom;s.ins={};s.xref=collections.defaultdict(set);s.lab={};s.tables={};s.bad=set();s.own={};s.cov=None
    def ph(s,a,bank):
        if a<0x8000:return a
        if a<0xc000 and bank:return bank*0x4000+(a&0x3fff)
        return None
    def lg(s,p):return p if p<0x8000 else 0x8000|(p&0x3fff)
    def trace(s,p0):
        W=[p0]
        while W:
            p=W.pop();a=None;hl=None
            while True:
                if p in s.ins or p>=len(s.rom):break
                if s.rom[p:p+4]==b'\xff'*4:s.bad.add(p);break   # empty space
                a=s.lg(p);bank=p>>14 if p>=0x8000 else 0;base=p-a
                try:n,t,k,v=decode(lambda x:s.rom[x+base],a)
                except IndexError:break
                if k=="bad":s.bad.add(p);break
                if any(p+q in s.own for q in range(n)) or s.cov is not None and p not in(0x6d,0x443) and (s.cov[p]&6 and not s.cov[p]&1 or any(s.cov[p+q]&1 for q in range(2 if s.rom[p] in(0xdd,0xfd,0xed,0xcb) else 1,n))):s.bad.add(p);break
                for q in range(n):s.own[p+q]=p
                s.ins[p]=(n,t,k,v)
                if k in("jr","jrc","jp","jpc","call","callc"):
                    q=s.ph(v,bank)
                    if bank==0 and v>=0x8000:q=s.guess(p,v)
                    if q is not None:s.xref[q].add(p);s.lab.setdefault(q,"sub_" if "call" in k else "loc_");W.append(q)
                    if "call" in k and q is not None:s.lab[q]="sub_"
                if k=="rst":s.xref[v].add(p);W.append(v)
                if k in("jr","jp","ret","jpi"):break
                if t.startswith("ld hl,"):hl=v
                if k=="rst" and v==8 and (hl is None or s.ph(hl,bank)==p+n):break  # the routine returns here, unless the table itself follows
                p+=n
    gb={}
    def guess(s,p,v):return s.gb.get(p)
