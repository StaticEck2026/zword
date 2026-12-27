# dis.py ADDRESS [N]: read the program there
import sys,pefile,capstone
pe=pefile.PE('./exe/PUN.EXE'); img=pe.get_memory_mapped_image()
C=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32); a=int(sys.argv[1],16); n=int(sys.argv[2]) if len(sys.argv)>2 else 40
imp={i.address:i.name.decode() for e in pe.DIRECTORY_ENTRY_IMPORT for i in e.imports if i.name}
import re
for i in list(C.disasm(img[a-0x400000:a-0x400000+16*n],a))[:n]:
    t=''
    for h in re.findall(r'0x([0-9a-f]{6})',i.op_str):
        v=int(h,16)
        if v in imp: t+=' ; '+imp[v]
        elif 0x5f5000<=v<0x67b000:
            s=img[v-0x400000:v-0x400000+60].split(b'\0')[0]
            if len(s)>3 and all(32<=c<127 or c in(9,10,13) for c in s): t+=' ; %r'%s.decode()
    print('%x  %-7s %s%s'%(i.address,i.mnemonic,i.op_str,t))
