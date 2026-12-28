import re
N="""BRK ORA . . . ORA ASL . PHP ORA ASL . . ORA ASL .|BPL ORA . . . ORA ASL . CLC ORA . . . ORA ASL .|JSR AND . . BIT AND ROL . PLP AND ROL . BIT AND ROL .|BMI AND . . . AND ROL . SEC AND . . . AND ROL .|RTI EOR . . . EOR LSR . PHA EOR LSR . JMP EOR LSR .|BVC EOR . . . EOR LSR . CLI EOR . . . EOR LSR .|RTS ADC . . . ADC ROR . PLA ADC ROR . JMP ADC ROR .|BVS ADC . . . ADC ROR . SEI ADC . . . ADC ROR .|. STA . . STY STA STX . DEY . TXA . STY STA STX .|BCC STA . . STY STA STX . TYA STA TXS . . STA . .|LDY LDA LDX . LDY LDA LDX . TAY LDA TAX . LDY LDA LDX .|BCS LDA . . LDY LDA LDX . CLV LDA TSX . LDY LDA LDX .|CPY CMP . . CPY CMP DEC . INY CMP DEX . CPY CMP DEC .|BNE CMP . . . CMP DEC . CLD CMP . . . CMP DEC .|CPX SBC . . CPX SBC INC . INX SBC NOP . CPX SBC INC .|BEQ SBC . . . SBC INC . SED SBC . . . SBC INC .""".replace("|"," ").split()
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
def dec(prg,b,a):
    p=b*0x8000+(a&0x7fff);o=prg[p];m=N[o];k=mode(o);n=L[k];v=0 if n==1 else prg[p+1] if n==2 else prg[p+1]|prg[(p+2)%len(prg)]<<8
    if k=="rel":v=(a+2+(v-256 if v>127 else v))&0xffff
    return m,k,v,n,bytes(prg[p:p+n])
