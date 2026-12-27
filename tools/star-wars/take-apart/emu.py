# Run the game's own unpacker: bank 2 $A36B up to $A384 (R7=2).
S="./nes/"
exec(open(S+"../nestool/dis.py").read().split("ok=lambda")[0].split("fx=prg")[1].split("\n",1)[1]) if 0 else None
src=open(S+"../nestool/dis.py").read();q=chr(34)*3
exec(src[src.index("N="+q):src.index("ok=lambda")])
prg=open(S+"sw.nes","rb").read()[16:16+131072]
m=bytearray(65536);r7,r6=2,9;bank=lambda a:{4:14,5:r7,6:r6,7:15}[a>>13]
wr=set();ppu=[]
def rd(a): return prg[bank(a)*8192+(a&8191)] if a>=0x8000 else m[a]
def st(a,v):
    if a>=0x8000: raise Exception("bank write %x"%a)
    if 0x2000<=a<0x4020: ppu.append((a,v));return
    m[a]=v
    if a>=0x6000:wr.add(a)
A=X=Y=0;SP=0xff;C=Z=V=Ng=0;pc=0xa36b;steps=0
def nz(v):
    global Z,Ng
    Z=v==0;Ng=v>>7
def push(v):
    global SP
    m[0x100+SP]=v;SP=SP-1&255
def pull():
    global SP
    SP=SP+1&255;return m[0x100+SP]
while pc!=0xa384:
    steps+=1
    assert steps<20_000_000,hex(pc)
    o=rd(pc);n=N[o];k=mode(o);l=L[k];v=0 if l==1 else rd(pc+1) if l==2 else rd(pc+1)|rd(pc+2)<<8;at=pc;pc+=l
    if k=="rel":
        t=pc+(v-256 if v>127 else v)
        if {"BPL":not Ng,"BMI":Ng,"BVC":not V,"BVS":V,"BCC":not C,"BCS":C,"BNE":not Z,"BEQ":Z}[n]:pc=t
        continue
    e={"zp":v,"zpx":v+X&255,"zpy":v+Y&255,"abs":v,"abx":v+X&65535,"aby":v+Y&65535,"izx":m[v+X&255]|m[v+X+1&255]<<8,"izy":(m[v]|m[v+1&255]<<8)+Y&65535}.get(k)
    if n=="JSR":push(pc-1>>8);push(pc-1&255);pc=v;continue
    if n=="JMP":pc=v if k=="abs" else m[v]|m[v+1]<<8;continue
    if n=="RTS":pc=(pull()|pull()<<8)+1;continue
    val=lambda:v if k=="imm" else rd(e)
    if n in("LDA","LDX","LDY"):
        z=val();nz(z)
        if n=="LDA":A=z
        elif n=="LDX":X=z
        else:Y=z
    elif n=="STA":st(e,A)
    elif n=="STX":st(e,X)
    elif n=="STY":st(e,Y)
    elif n in("AND","ORA","EOR"):
        z=val();A={"AND":A&z,"ORA":A|z,"EOR":A^z}[n];nz(A)
    elif n in("ADC","SBC"):
        z=val()^(255 if n=="SBC" else 0);t=A+z+C;V=(~(A^z)&(A^t))>>7&1;C=t>>8;A=t&255;nz(A)
    elif n in("CMP","CPX","CPY"):
        t={"CMP":A,"CPX":X,"CPY":Y}[n]-val();C=int(t>=0);nz(t&255)
    elif n=="BIT":z=val();Z=(A&z)==0;Ng=z>>7;V=z>>6&1
    elif n in("INC","DEC"):z=rd(e)+(1 if n=="INC" else -1)&255;st(e,z);nz(z)
    elif n in("INX","DEX"):X=X+(1 if n=="INX" else -1)&255;nz(X)
    elif n in("INY","DEY"):Y=Y+(1 if n=="INY" else -1)&255;nz(Y)
    elif n in("ASL","LSR","ROL","ROR"):
        z=A if k=="imp" else rd(e)
        if n in("ASL","ROL"):t=z<<1|(C if n=="ROL" else 0);C=t>>8;t&=255
        else:t=z>>1|(C<<7 if n=="ROR" else 0);C=z&1
        nz(t)
        if k=="imp":A=t
        else:st(e,t)
    elif n=="TAX":X=A;nz(X)
    elif n=="TAY":Y=A;nz(Y)
    elif n=="TXA":A=X;nz(A)
    elif n=="TYA":A=Y;nz(A)
    elif n=="PHA":push(A)
    elif n=="PLA":A=pull();nz(A)
    elif n=="CLC":C=0
    elif n=="SEC":C=1
    else:raise Exception(n+hex(at))
lo,hi=min(wr),max(wr);print("steps",steps,"wrote",len(wr),hex(lo),hex(hi),"ppu",len(ppu))
open(S+"ram.bin","wb").write(bytes([0]*(0x6a00-0x6000))[:0]+m[0x6000:0x8000])
for t in(0x6a40,0x6bc9,0x76dc,0x7413,0x741c,0x7649):print(hex(t),bytes(m[t-3:t]).hex(' '),"|",bytes(m[t:t+16]).hex(' '))
