import sys,gzip,struct,glob,os,pickle,shutil,random
src=open("harvest.py").read();h,m=src.split('if __name__=="__main__":\n');ns={"__name__":"h"};exec(h,ns);globals().update(ns)
G=int(sys.argv[1]);H="medh%d"%G
T=bytearray(gzip.decompress(open(glob.glob("med/.mednafen/mcs/*.mc0")[0],"rb").read()));name=os.path.basename(glob.glob("med/.mednafen/mcs/*.mc0")[0])[:-1]
w_,h_=struct.unpack("<II",T[24:32]);IX={}
p=32+w_*h_*3
while p<len(T):
    n=T[p:p+32].split(b"\0")[0].decode();e=p+36+struct.unpack("<I",T[p+32:p+36])[0];q=p+36
    while q<e:
        l=T[q];k=T[q+1:q+1+l].decode("latin1");z=struct.unpack("<I",T[q+1+l:q+5+l])[0];IX[n,k]=(q+5+l,z);q+=5+l+z
    p=e
jobs=[("r",L,A,400) for L in range(9) for A in range(NR[L])]+[("b",L) for L in range(6)]+[("w",0),("w",1)]+[("s",q) for q in range(5)]
import ctypes
class St(ctypes.Structure):
    _fields_=[("r",ctypes.c_uint8*8),("r2",ctypes.c_uint8*8),("ix",ctypes.c_uint16),("iy",ctypes.c_uint16),("sp",ctypes.c_uint16),("pc",ctypes.c_uint16),("i",ctypes.c_uint8),("rr",ctypes.c_uint8),("iff1",ctypes.c_uint8),("iff2",ctypes.c_uint8),("im",ctypes.c_uint8),("halt",ctypes.c_uint8),("eiwait",ctypes.c_uint8),("ram",ctypes.c_uint8*8192),("map",ctypes.c_uint8*4),("cart",ctypes.c_uint8*32768),("vram",ctypes.c_uint8*16384),("cram",ctypes.c_uint8*32),("vr",ctypes.c_uint8*16),("va",ctypes.c_uint16),("vc",ctypes.c_uint8),("vlat",ctypes.c_uint8),("vbuf",ctypes.c_uint8),("vfirst",ctypes.c_uint8),("vst",ctypes.c_uint8),("lcnt",ctypes.c_uint8),("lirq",ctypes.c_uint8),("hlat",ctypes.c_uint8)]
def put(b,k,v):
    o,z=IX[k];assert len(v)<=z,(k,z,len(v));b[o:o+len(v)]=v
shutil.rmtree(H,ignore_errors=True);os.makedirs(H+"/.mednafen/mcs")
s=boot();b0=s.save();me=[]
for j,J in enumerate(jobs):
    if j%5!=G or len(me)>=10+0:continue
    s.load(b0);rnd=random.Random(j)
    if J[0]=="r":enter(s,*J[1:])
    elif J[0]=="b":goboss(s,J[1])
    elif J[0]=="w":(witch if J[1] else dragon)(s)
    else:sc(s,J[1],0,0,0)
    for f in range(80):s.run(1,rnd.choice([RIGHT,RIGHT|B1]) if f%10 else 0)
    restore(s);s.ram[0xc8]=9
    raw=s.save();t=St.from_buffer_copy(raw);b=bytearray(T)
    B2=lambda v:struct.pack("<H",v)
    P=lambda k,v:put(b,("Z80",k),v)
    r=t.r;r2=t.r2
    P("AF",B2(r[7]<<8|r[6]));P("BC",B2(r[0]<<8|r[1]));P("DE",B2(r[2]<<8|r[3]));P("HL",B2(r[4]<<8|r[5]))
    P("AF_",B2(r2[7]<<8|r2[6]));P("BC_",B2(r2[0]<<8|r2[1]));P("DE_",B2(r2[2]<<8|r2[3]));P("HL_",B2(r2[4]<<8|r2[5]))
    P("IX",B2(t.ix));P("IY",B2(t.iy));P("SP",B2(t.sp));P("PC",B2(t.pc));P("IFF1",bytes([t.iff1]));P("IFF2",bytes([t.iff2]));P("R",bytes([t.rr&127]))
    put(b,("MAIN","RAM"),bytes(t.ram));put(b,("CART","fcr"),bytes([0x80,t.map[1],t.map[2],t.map[3]]))
    put(b,("VDP","vram"),bytes(t.vram));put(b,("VDP","cram"),bytes(t.cram));put(b,("VDP","reg"),bytes(t.vr[:11]))
    put(b,("VDP","addr"),B2(t.va&0x3fff));put(b,("VDP","code"),bytes([t.vc]));put(b,("VDP","latch"),bytes([t.vfirst]));put(b,("VDP","pending"),bytes([t.vlat]));put(b,("VDP","buffer"),bytes([t.vbuf]))
    open("%s/.mednafen/mcs/%s%d"%(H,name,len(me)),"wb").write(bytes(b))
    fr=[]
    for f in range(140):s.run(1,0,True);fr.append(s.fb.copy() if 0 else s.rgb.copy())
    me.append((J,fr))
pickle.dump(me,open("me%d.pkl"%G,"wb"));print(G,len(me),[x[0] for x in me])
