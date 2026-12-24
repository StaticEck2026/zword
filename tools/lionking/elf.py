import struct,pickle
from le import *
import re
subs=sorted({int(l[4:-2],16) for l in open("code.asm") if l.startswith("sub_")})
c,d=open("obj1.bin","rb").read(),open("obj2.bin","rb").read()
o1=0x1000;o2=0x1000+((len(c)+0xfff)&~0xfff)
sym=b"\0"*16;st=b"\0"
for s in subs: sym+=struct.pack("<IIIBBH",len(st),s,0,0x12,0,1);st+=b"sub_%x\0"%s
shs=b"\0.text\0.data\0.symtab\0.strtab\0.shstrtab\0"
b=bytearray(o2+len(d));b[o1:o1+len(c)]=c;b[o2:]=d
so=len(b);b+=sym;sto=len(b);b+=st;sho=len(b);b+=shs
while len(b)%4:b+=b"\0"
sh=len(b);S=lambda *a:struct.pack("<10I",*a)
b+=S(*[0]*10)+S(1,1,6,0x10000,o1,len(c),0,0,16,0)+S(7,1,3,0x50000,o2,len(d),0,0,16,0)+S(13,2,0,0,so,len(sym),4,1,4,16)+S(21,3,0,0,sto,len(st),0,0,1,0)+S(29,3,0,0,sho,len(shs),0,0,1,0)
b[:52]=b"\x7fELF\1\1\1"+b"\0"*9+struct.pack("<HHIIIIIHHHHHH",2,3,1,0x45ad4,52,sh,0,52,32,2,40,6,5)
b[52:116]=struct.pack("<8I",1,o1,0x10000,0x10000,len(c),len(c),5,0x1000)+struct.pack("<8I",1,o2,0x50000,0x50000,len(d),len(d),6,0x1000)
open("w.elf","wb").write(b);print(len(subs),len(b))
