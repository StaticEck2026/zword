import os,sys,struct,re
from capstone import *
D=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"r.z64"),"rb").read()
SEG={"m":(0x80000400,0x1000,0x3c770),"a":(0x80090000,0x3c770,0x834a0),"b":(0x80090000,0x834a0,0xdac50)}
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_BIG_ENDIAN);md.skipdata=True
def seg(ram,s=None):
    if ram<0x80090000:return "m"
    return s or "a"
def r2o(ram,s):b=SEG[s];return ram-b[0]+b[1]
def dis(ram,s,n):
    o=r2o(ram,s);return [(i.address,i.mnemonic,i.op_str.replace("$","")) for i in md.disasm(D[o:o+n],ram)]
def func(ram,s):
    out=[];mx=ram
    for a,m,o in dis(ram,s,0x4000):
        out.append((a,m,o))
        t=re.search(r"0x([0-9a-f]{8})$",o)
        if m[0]=="b" and t:mx=max(mx,int(t[1],16))
        if m=="j" and t and ram<int(t[1],16)<a+0x2000:mx=max(mx,int(t[1],16))
        if len(out)>1 and out[-2][1]=="jr" and out[-2][2]=="ra" and a>=mx:break
    return out
def show(f):print("%08X: "%f[0][0]+"|".join("%s %s %s"%(("%x"%a)[-5:],m,o) for a,m,o in f))
def words(s):
    b=SEG[s];return struct.unpack(">%dI"%((b[2]-b[1])//4),D[b[1]:b[2]])
if __name__=="__main__":
    for x in sys.argv[2:]:show(func(int(x,16),sys.argv[1]))
