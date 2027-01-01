import sys,struct
from capstone import *
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_BIG_ENDIAN);md.skipdata=True
def dis(b,o,n,a):
    for i in md.disasm(b[o:o+n],a): yield i.address,i.mnemonic,i.op_str.replace('$','')
if __name__=="__main__":
    f,o,n,a=sys.argv[1],*[int(x,16) for x in sys.argv[2:5]]
    b=open(f,'rb').read(); l=[]
    for a,m,o in dis(b,o,n,a):
        l.append(("%x %s %s"%(a&0xffffff,m,o)).strip())
        if m=='jr' and 'ra' in o: l.append('\n')
    print('|'.join(l))
