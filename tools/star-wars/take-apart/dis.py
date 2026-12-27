import sys,collections
d=open(sys.argv[1],"rb").read();prg=d[16:16+131072];fx=prg[-0x4000:]
N="""BRK ORA . . . ORA ASL . PHP ORA ASL . . ORA ASL .|BPL ORA . . . ORA ASL . CLC ORA . . . ORA ASL .|JSR AND . . BIT AND ROL . PLP AND ROL . BIT AND ROL .|BMI AND . . . AND ROL . SEC AND . . . AND ROL .|RTI EOR . . . EOR LSR . PHA EOR LSR . JMP EOR LSR .|BVC EOR . . . EOR LSR . CLI EOR . . . EOR LSR .|RTS ADC . . . ADC ROR . PLA ADC ROR . JMP ADC ROR .|BVS ADC . . . ADC ROR . SEI ADC . . . ADC ROR .|. STA . . STY STA STX . DEY . TXA . STY STA STX .|BCC STA . . STY STA STX . TYA STA TXS . . STA . .|LDY LDA LDX . LDY LDA LDX . TAY LDA TAX . LDY LDA LDX .|BCS LDA . . LDY LDA LDX . CLV LDA TSX . LDY LDA LDX .|CPY CMP . . CPY CMP DEC . INY CMP DEX . CPY CMP DEC .|BNE CMP . . . CMP DEC . CLD CMP . . . CMP DEC .|CPX SBC . . CPX SBC INC . INX SBC NOP . CPX SBC INC .|BEQ SBC . . . SBC INC . SED SBC . . . SBC INC .""".replace("|"," ").split()
assert len(N)==256
def mode(o):
    lo=o&31
    if o==0x20:return"abs"
    if o==0x6c:return"ind"
    if o in(0,0x40,0x60):return"imp"
    if lo in(0,2,9):return"imm"
    if lo==1:return"izx"
    if lo==0x11:return"izy"
    if lo==0x10:return"rel"
    if lo in(4,5,6):return"zp"
    if lo in(0x14,0x15,0x16):return"zpy" if o in(0x96,0xb6) else"zpx"
    if lo in(0x0c,0x0d,0x0e):return"abs"
    if lo==0x19:return"aby"
    if lo in(0x1c,0x1d,0x1e):return"aby" if o==0xbe else"abx"
    return"imp"
L=dict(imp=1,imm=2,izx=2,izy=2,rel=2,zp=2,zpx=2,zpy=2,abs=3,abx=3,aby=3,ind=3)
F=dict(imp="",imm="#$%02X",izx="($%02X,X)",izy="($%02X),Y",rel="$%04X",zp="$%02X",zpx="$%02X,X",zpy="$%02X,Y",abs="$%04X",abx="$%04X,X",aby="$%04X,Y",ind="($%04X)")
R={0x2000:"PPUCTRL",0x2001:"PPUMASK",0x2002:"PPUSTATUS",0x2003:"OAMADDR",0x2005:"PPUSCROLL",0x2006:"PPUADDR",0x2007:"PPUDATA",0x4014:"OAMDMA",0x4016:"JOY1",0x4017:"JOY2",0x8000:"MMC3_SELECT",0x8001:"MMC3_DATA",0xA000:"MMC3_MIRROR",0xC000:"MMC3_IRQ_LATCH",0xC001:"MMC3_IRQ_RELOAD",0xE000:"MMC3_IRQ_OFF",0xE001:"MMC3_IRQ_ON"}
ok=lambda a:0x8000<=a<=0x9fff or 0xE000<=a<=0xfff9
b=lambda a:fx[a-0x8000] if a<0xA000 else fx[a-0xC000]
vec={n:b(a)|b(a+1)<<8 for n,a in(("NMI",0xfffa),("RESET",0xfffc),("IRQ",0xfffe))}
ins={};calls=collections.defaultdict(set);bad=set();ind=set();bank=collections.Counter()
w=list(vec.values())+[int(x,16) for x in sys.argv[3:]];fn=set(w)
while w:
    a=w.pop()
    while ok(a) and a not in ins:
        o=b(a);m=N[o]
        if m==".":bad.add(a);break
        k=mode(o);n=L[k]
        v=0 if n==1 else b(a+1) if n==2 else b(a+1)|b(a+2)<<8
        if k=="rel":v=a+2+(v-256 if v>127 else v)
        ins[a]=(m,k,v,n)
        if k=="rel":w.append(v)
        if m=="JSR" or(m=="JMP" and k=="abs"):
            if not ok(v):bank[v]+=1
            else:
                w.append(v)
                if m=="JSR":fn.add(v)
            if m=="JSR":calls[v].add(a)
        if k=="ind":ind.add(a)
        if m in("JMP","RTS","RTI","BRK"):break
        a+=n
with open(sys.argv[2],"w") as f:
    p=None
    for a in sorted(ins):
        m,k,v,n=ins[a]
        if a in fn:f.write("\n%s_%04X:   ; %d callers\n"%(next((q for q in vec if vec[q]==a),"sub"),a,len(calls[a])))
        elif p!=a:f.write("  ---- gap\n")
        s=F[k]%v if n>1 else""
        reg=R.get(v) if n==3 and m not in("JSR","JMP") and(v<0x8000 or m[:2]=="ST") else None
        f.write("%04X  %-9s %s %s%s\n"%(a," ".join("%02X"%b(a+i) for i in range(n)),m,s,"   ; "+reg if reg else""));p=a+n
print("vectors",{q:hex(x) for q,x in vec.items()});print("functions",len(fn),"instructions",len(ins),"bytes",sum(i[3] for i in ins.values()),"of 16384 bad",[hex(x) for x in bad])
print("indirect jumps",[hex(x) for x in sorted(ind)]);print("banked targets",len(bank),[(hex(x),c) for x,c in bank.most_common(12)])
print("top",[(hex(x),len(calls[x])) for x in sorted(calls,key=lambda x:-len(calls[x]))[:10]])
