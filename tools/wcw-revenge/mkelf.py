import struct,re
from mips import *
# find end of code per segment: last 'jr ra'
def fnstarts(s):
    w=words(s);b=SEG[s][0];F=set()
    for t in SEG:
        for x in words(t):
            if x>>26==3:
                a=0x80000000|(x&0x3ffffff)<<2
                if SEG[s][0]<=a<SEG[s][0]+4*len(w) and (s!="b" or t!="a") and (s!="a" or t!="b"):F.add(a)
    return F
def end(s):
    w=words(s);return max(SEG[s][0]+4*i+8 for i,x in enumerate(w) if x==0x03e00008)
def elf(name,ss):
    segs=[(SEG[s][0],D[SEG[s][1]:SEG[s][2]],end(s)-SEG[s][0]) for s in ss]
    sh=[];blob=b"";syms=[b"\0"*16];st=b"\0"
    names=b"\0";off=0x1000;secs=[(0,)*10]
    def nm(x):
        nonlocal names;r=len(names);names+=x.encode()+b"\0";return r
    ph=[]
    for k,(va,data,te) in enumerate(segs):
        while len(blob)%0x1000!=va%0x1000:blob+=b"\0"
        o=off+len(blob);blob+=data
        ph.append((1,o,va,va,len(data),len(data),7,0x10))
        secs.append((nm(".text%d"%k),1,6,va,o,te,0,0,16,0));ti=len(secs)-1
        secs.append((nm(".data%d"%k),1,3,va+te,o+te,len(data)-te,0,0,16,0))
        F=sorted(f for f in fnstarts(ss[k]) if f<va+te)
        for i,f in enumerate(F):
            e=F[i+1] if i+1<len(F) else va+te
            n=len(st);st+=b"f_%08X\0"%f;syms.append(struct.pack(">IIIBBH",n,f,e-f,0x12,0,ti))
    sy=off+len(blob);S=b"".join(syms);blob+=S;so=sy+len(S);blob+=st
    si=len(secs);secs.append((nm(".symtab"),2,0,0,sy,len(S),si+1,1,4,16));secs.append((nm(".strtab"),3,0,0,so,len(st),0,0,1,0))
    a=nm(".shstrtab");secs.append((a,3,0,0,off+len(blob),len(names),0,0,1,0));blob+=names
    while len(blob)%4:blob+=b"\0"
    sho=off+len(blob)
    h=b"\x7fELF\x01\x02\x01"+b"\0"*9+struct.pack(">HHIIIIIHHHHHH",2,8,1,0x80000400,52,sho,0x20000001,52,32,len(ph),40,len(secs),len(secs)-1)
    h+=b"".join(struct.pack(">8I",*p) for p in ph);h=h.ljust(off,b"\0")
    open(name,"wb").write(h+blob+b"".join(struct.pack(">10I",*x) for x in secs));print(name,len(syms),[hex(end(s)) for s in ss])
if __name__=="__main__":
    elf("ra.elf",["m","a"]);elf("rb.elf",["m","b"])
