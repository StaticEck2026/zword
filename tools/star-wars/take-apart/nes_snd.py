import lr,os,sys,struct,wave,subprocess,numpy as np,hashlib
from nesl import S,P
O=S+"pkg/star-wars-nes/sound/";os.makedirs(O+"mp3",exist_ok=True)
def asm(s):return bytes.fromhex(s.replace(" ",""))
# INIT(A=song-1), 6502 at $8000: clear $0700-$07FF, enable channels, request the song
def init(n_imm=None):
    # tax; lda #0; tay; l: sta $700,y; iny; bne l; lda #0f; sta 4015; lda #40; sta 4017 ; inx; txa; ora #80; cpx #28?; 
    return asm("AA A9 00 A8 99 00 07 C8 D0 FA A9 0F 8D 15 40 A9 C0 8D 17 40 E8 8A 09 80")
MUSIC=[1,2,3,4]+list(range(28,37))
import nesl
bk7=P[7*8192:8*8192];w=lambda a:bk7[a&8191]|bk7[(a&8191)+1]<<8
ok=lambda p:0xa000<=p<0xe000
def rb(p):return P[11*8192+(p&8191)] if p<0xc000 else bk7[p&8191]
used={}
for s in range(1,37):
    t=[w(0xd91d+2*c) for c in range(4)];u=[]
    for x in range(6):
        base=w(0xd91d+2*x if x<4 else 0xd91d+2*(x-4))+2*s
        u.append(rb(base)|rb(base+1)<<8)
    used[s]=u
print([(s,[hex(x) for x in used[s][:4]]) for s in (1,3,5,6,28,31)])
# choose: a song is music when it is requested through $0779
code=init()
# table at $8060: 0 = $0778, 1 = $0779
init_=code+asm("BC 60 80 99 78 07 60");play=asm("4C 3F D8")
import re
z=open(S+"export/star-wars-nes-code/disassembly.asm").read()
bg=set(int(x,16)&127 for x in re.findall(r"LDA #\$([89A][0-9A-F])\n[0-9A-F]{4}  [0-9A-F ]+ +STA \$0779",z))|{x&127 for x in P[13*8192+0x1ef5:13*8192+0x1ef5+40]}
fx=set(int(x,16)&127 for x in re.findall(r"LDA #\$([89A][0-9A-F])\n[0-9A-F]{4}  [0-9A-F ]+ +STA \$0778",z))
bg.discard(0);print("via 779",sorted(bg),"via 778",sorted(fx))
MUS=bg|set(range(28,35))
MUS={s for s in MUS if s not in fx or s>=28}
print("music",sorted(MUS))
tab=bytes(1 if s in MUS else 0 for s in range(40))
stub=(init_+bytes(0x40-len(init_))+play).ljust(0x60,b"\0")+tab
def rom(s):
    """a mapper-4 image that only plays song s"""
    prg=bytearray(P);b15=15*8192;st=bytearray()
    # at $8000 (bank 14): the NSF routines; at $8100: reset loop
    prg[14*8192:14*8192+len(stub)]=stub
    m=asm("78 D8 A2 FF 9A A9 00 8D 00 20 8D 01 20 8D 00 E0")
    for r,v in((0x46,7),(0x47,11)):m+=bytes((0xa9,r,0x8d,0,0x80,0xa9,v,0x8d,1,0x80))
    m+=asm("2C 02 20 10 FB 2C 02 20 10 FB")+bytes((0xa9,s-1))+asm("20 00 80")
    m+=asm("A9 80 8D 00 20");L=0x8100+len(m);m+=bytes((0x4c,L&255,L>>8))
    prg[14*8192+0x200:14*8192+0x20a]=asm("48 AD 02 20 20 40 80 68 40 EA");prg[b15+0x1ffa:b15+0x1ffc]=b"\x00\x82"
    prg[14*8192+0x100:14*8192+0x100+len(m)]=m
    rs=0xfff0;prg[b15+0x1ff0:b15+0x1ffa]=asm("A9 40 8D 00 80 4C 00 81 EA EA");prg[b15+0x1ffc:b15+0x1ffe]=bytes((0xf0,0xff))
    return b"NES\x1a\x08\x10\x41\x00"+bytes(8)+bytes(prg)+nesl.CHR
def play_(s):
    c=lr.Core(lr.NES,rom(s));c.run(4);r=c.mem(2);seen={};c.rec=True;fr=0;loop=None;idle=0
    while fr<60*240:
        c.run();fr+=1;st=bytes(r[0x778:0x800])
        if not any(st[:2]) or not any(st[0xb:0x11]):
            idle+=1
            if idle>40:break
            continue
        idle=0;h=st+bytes(r[0:17])
        if h in seen and fr-seen[h]>30:loop=(seen[h],fr);break
        seen.setdefault(h,fr)
    end=fr
    if loop:c.run(min(60*200,max(0,(fr-loop[0])))+240)
    a=np.concatenate(c.audio);
    if loop or fr>=60*240:n=240*800;a=a.astype(np.float32);a[-n:]*=np.linspace(1,0,n)[:,None];a=a.astype(np.int16)
    f=O+"%s_%02d"%("music" if s in MUS else "effect",s);pk=int(np.abs(a.astype(int)).max())
    with wave.open(f+".wav","wb") as wv:wv.setnchannels(2);wv.setsampwidth(2);wv.setframerate(int(c.sr));wv.writeframes(a.tobytes())
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f+".wav","-ac","1","-b:a","96k",O+"mp3/"+os.path.basename(f)+".mp3"]);os.remove(f+".wav")
    return s,"music" if s in MUS else "effect",round(len(a)/c.sr,1),"loops from %.1f s to %.1f s"%(loop[0]/60,loop[1]/60) if loop else "cut after 4 minutes, does not end" if fr>=60*240 else "ends",pk
if __name__=="__main__":
    if len(sys.argv)>1:print(play_(int(sys.argv[1])));sys.exit()
    ld=stub.ljust(0x2000,b"\0")+P[11*8192:12*8192]+bk7
    h=b"NESM\x1a\x01"+bytes((36,29))+struct.pack("<HHH",0x8000,0x8000,0x8040)+b"Star Wars".ljust(32,b"\0")+b"Beam Software".ljust(32,b"\0")+b"1991 Lucasfilm Ltd.".ljust(32,b"\0")+struct.pack("<H",16639)+bytes(8)+struct.pack("<H",19997)+bytes(2)+bytes(4)
    assert len(h)==128;open(O+"star_wars.nsf","wb").write(h+ld)
    import concurrent.futures as cf
    rr=[]
    NN="C C# D D# E F F# G G# A A# B".split();sc=open(O+"score.txt","w")
    sc.write("Every track as the game stores it (bank 11, tables at bank 7 $D5AB, $D5F5 and $D91D).\nEach part is a list of patterns. Lengths are in driver ticks. ~ is a tie, > is a slide to a note.\n")
    def ch(p,s):
        base=w(0xd5f5+2*s);tb=w(0xd5ab+2*s);o=[];pats=[];
        for _ in range(300):
            c=rb(p)
            if c==1:o.append("p%d"%rb(p+1));pats.append(rb(p+1));p+=2
            elif c==2:o.append("goto %d"%rb(p+1));break
            elif c==3:o.append("repeat(from %d, %d times)"%(rb(p+1),rb(p+2)));p+=3
            else:o.append("end");break
        return o,pats
    def pat(q):
        o=[]
        for _ in range(400):
            b=rb(q);q+=1
            if b==0xff:break
            if b&0x80:o.append("[i%d]"%(b&127));continue
            l=rb(q);q+=1;n="rest" if b==0 else "%d"%b
            t="%s:%d%s"%(n,bk7[0x1925+(l&31)],"~" if l&64 else "")
            if l&32:t+=">%d"%rb(q)
            o.append(t)
        return " ".join(o)
    for s in range(1,37):
        sc.write("\n== track %d (%s) tempo %d ==\n"%(s,"music" if s in MUS else "effect",rb(0xa000+s)));al=[]
        for c in range(4):
            if not ok(used[s][c]):continue
            o,q=ch(used[s][c],s);sc.write("channel %d: %s\n"%(c," ".join(o)));al+=q
        base=w(0xd5f5+2*s);tb=w(0xd5ab+2*s)
        for n in sorted(set(al)):q=base+(rb(tb+2*n)|rb(tb+2*n+1)<<8);sc.write("  p%d $%04X: %s\n"%(n,q,pat(q)))
    sc.write("\nInstruments (i): transpose $D63F, channel $D67F, volume/duty $D6BF, sweep/length $D6FF, detune $D73F, flags $D7FF\n")
    for i in range(64):sc.write("i%d: transpose %d channel %d volume $%02X detune %d flags $%02X\n"%(i,(bk7[0x163f+i]^128)-128,bk7[0x167f+i]&3,bk7[0x16bf+i],bk7[0x173f+i],bk7[0x17ff+i]))
    sc.close()
    with cf.ThreadPoolExecutor(4) as p:
        for l in p.map(lambda s:subprocess.run([sys.executable,__file__,str(s)],capture_output=True,text=True),range(1,37)):rr.append(l.stdout.strip().split("\n")[-1] or l.stderr[-300:])
    print("\n".join(rr));open(O+"tracks.txt","w").write("\n".join(rr))
