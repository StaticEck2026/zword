# Moves the game's 68000 logic to its Amiga addresses. Work variables go to low chip memory, tables that were in the way go to LOWD.
import sys,re,struct,pickle,bisect,collections
import os;N=os.environ["NHL_WORK"]+"/nhl/"
rom=bytearray(open(N+"rom/nhl94.bin","rb").read())
ins,subs,refs,inl,calls=pickle.load(open(N+"t4.pkl","rb"))
W=lambda a:struct.unpack(">H",rom[a:a+2])[0];L=lambda a:struct.unpack(">I",rom[a:a+4])[0]
def pw(a,v):struct.pack_into(">H",rom,a,v&0xffff)
def pl(a,v):struct.pack_into(">I",rom,a,v&0xffffffff)
LOW0,LOW1,LOWD=0x37e,0x76b2,0x1b000          # tables moved up by LOWD
REPLAY=0x23000                               # replay recording (0xaf54 bytes)
STACK=0x7600
def ram(v):
    v&=0xffffffff
    if v>=0xffffaf55:return v-0xffff8000
    if v>=0xffff0000 and v<=0xffffaf54:return REPLAY+(v-0xffff0000)
    raise ValueError(hex(v))
SPL=re.compile(r",\s*(?![^()]*\))")
def layout(a):
    size,op,arg=ins[a];o=SPL.split(arg) if arg else [];p=2;r=[]
    b=op.split(".")[0];sz=op.split(".")[1] if "." in op else ""
    if b.startswith("movem"):p=4
    if b in("dbra","dbt","dbf") or b.startswith("db"):return []
    if b in("bra","bsr") or (len(b)==3 and b[0]=="b" and b not in("btst",)):return []
    for t in o:
        t=t.strip()
        if t.startswith("#"):
            if b in("moveq","addq","subq") or (b in("asl","asr","lsl","lsr","rol","ror","roxl","roxr")) or b=="trap":continue
            n=4 if sz=="l" else 2;r.append(("imm",p,n,int(t[1:].replace("$",""),16) if "$" in t else int(t[1:])));p+=n
        elif re.fullmatch(r"\$[0-9a-f]+\.w",t):r.append(("absw",p,2,int(t[1:-2],16)));p+=2
        elif re.fullmatch(r"\$[0-9a-f]+\.l",t):r.append(("absl",p,4,int(t[1:-2],16)));p+=4
        elif re.fullmatch(r"\$[0-9a-f]+",t):r.append(("absl",p,4,int(t[1:],16)));p+=4
        elif re.search(r"\((a\d|pc)",t) and not re.fullmatch(r"-?\(a\d\)\+?",t):r.append(("disp",p,2,0));p+=2
    if p!=size:raise ValueError((hex(a),size,op,arg,p))
    return r
RAMW={"subi.w"}
stat=collections.Counter();odd=[]
def relocate():
    for a in sorted(ins):
        size,op,arg=ins[a]
        if a<0x306:continue
        try:lay=layout(a)
        except ValueError as e:odd.append(e.args[0]);continue
        for k,p,n,v in lay:
            q=a+p
            if k=="absw":
                assert W(q)==(v&0xffff),(hex(a),op,arg)
                if W(q)>=0x8000:pw(q,ram(0xffff0000|W(q)));stat["absw"]+=1
                elif LOW0<=W(q)<LOW1:odd.append((hex(a),op,arg,"low absw"))
            elif k=="absl":
                x=L(q)
                if x>=0xffff0000:pl(q,ram(x));stat["ram absl"]+=1
                elif LOW0<=x<LOW1:pl(q,x+LOWD);stat["low absl"]+=1
            elif k=="imm" and n==4:
                x=L(q)
                if x>=0xffff0000 and not op.startswith(("andi",)) and x!=0xffffffff:pl(q,ram(x));stat["ram imml"]+=1
                elif op.startswith(("movea","cmpa")) and LOW0<=x<LOW1:pl(q,x+LOWD);stat["low imml"]+=1
                elif op.startswith(("move.l","cmp","add")) and LOW0<=x<LOW1:odd.append((hex(a),op,arg,"maybe low"))
            elif k=="imm" and n==2:
                x=W(q)
                if op in("movea.w","cmpa.w","suba.w"):
                    if x==0xfffe:pw(q,STACK);stat["sp"]+=1
                    elif x>=0xaf54:pw(q,ram(0xffff0000|x));stat["ram a.w"]+=1
                    elif LOW0<=x<LOW1 or x>=0xa000:odd.append((hex(a),op,arg,"low a.w"))
                elif op=="subi.w" and arg.endswith(" d0") and x in(0xc01e,0xc017,0xc008,0xcf36,0xbfa4):pw(q,x-0x8000);stat["ram subi"]+=1
                elif op=="move.w" and arg.endswith("$22(a2)") and x in(0xb04a,0xb34a):pw(q,x-0x8000);stat["ram ptr"]+=1
    for a in range(0x98e6,0x990e,2):
        if 0xcd00<=W(a)<0xcf00:pw(a,W(a)-0x8000);stat['ram table']+=1
    for i in range(28):pl(0x30e+4*i,L(0x30e+4*i)+LOWD)
if __name__=="__main__":
    O=bytes(rom);relocate();print(stat);print("look at:",*odd,sep="\n  ")
    inside=bytearray(len(rom))
    for a in ins:
        for k in range(ins[a][0]):inside[a+k]=1
    LL=lambda a:struct.unpack(">I",O[a:a+4])[0]
    c=[(hex(a),hex(LL(a))) for a in list(range(0x300,0x76b2,2))+list(range(0x76b2,0x1ad90,2))+list(range(0x4b7a0,0x5b000,2))+list(range(0xf600e,0xffb20,2)) if not inside[a] and not inside[a+3] and (LOW0<=LL(a)<LOW1) and LL(a)%2==0]
    print("data longs into low:",len(c),c[:60]);
    d=[(hex(a),hex(LL(a))) for a in range(0,len(O)-3,2) if not inside[a] and not inside[a+3] and LL(a)>=0xffffaf00 and LL(a)<0xffffdf00 and not 0x1b000<=a<0x4b7a0 and not 0x5de84<=a<0x9e6a4 and not 0xc63f8<=a<0xe6632];print("data longs into RAM",len(d),d[:40])
    # pc-relative refs from code into the moved area or from data
    print("pcrel into low",[ (hex(a),ins[a][1],ins[a][2]) for a in ins if "(pc" in ins[a][2] and re.search(r"\$([0-9a-f]+)\(pc",ins[a][2]) and LOW0<=int(re.search(r"\$([0-9a-f]+)\(pc",ins[a][2])[1],16)<LOW1][:20])
    print("lea w",sorted({ins[a][2] for a in ins if ins[a][1]=="lea.l" and ".w" in ins[a][2] and "(" not in ins[a][2]})[:40])
    print("words in tables like RAM:",[(hex(a),hex(struct.unpack('>H',O[a:a+2])[0])) for a in range(0x76b2,0x1ad90,2) if not inside[a] and 0xb000<=struct.unpack('>H',O[a:a+2])[0]<0xdf00 and a not in inl][:80])
