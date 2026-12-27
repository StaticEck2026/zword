# the untouched game on a processor model, with the same waiting rule as the Rust version, compared picture by picture
import sys,os
from unicorn import *
from unicorn.m68k_const import *
import ctypes,mmap
rom=open("rom.bin","rb").read();end=int(sys.argv[1]);_k=[l.split() for l in open(sys.argv[2]) if l.strip()];keys=[tuple(map(int,l)) for l in _k if l[0]!='p'];pokes={}
for l in _k:
    if l[0]=='p':pokes.setdefault(int(l[1]),[]).append((int(l[2],16)&0xffff,int(l[3],16)))
other=open(sys.argv[3],"rb")
from gen_wait import WAIT
uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);uc.ctl_set_cpu_model(UC_CPU_M68K_M68000)
R=[UC_M68K_REG_D0+i for i in range(8)]+[UC_M68K_REG_A0+i for i in range(8)]
uc.mem_map(0,0x100000);uc.mem_write(0,rom)
buf=mmap.mmap(-1,0x10000);p=ctypes.addressof(ctypes.c_char.from_buffer(buf))
uc.mem_map_ptr(0xff0000,0x10000,UC_PROT_ALL,p);uc.mem_map_ptr(0xffff0000,0x10000,UC_PROT_ALL,p)
save=bytearray(0x2000);snd=bytearray(0x2000)
vram=bytearray(0x10000);cram=[0]*64;vs=[0]*40;st=dict(half=None,at=0,kind=0,seed=1);reg=[0]*32
def rd(a):
    a&=0xffffff
    return int.from_bytes(buf[a&0xffff:(a&0xffff)+2] if a>=0xff0000 else rom[a:a+2],"big")
def put(a,v):
    k=st["kind"]&15
    if k==1:a&=0xffff;vram[a]=v>>8;vram[a^1]=v&255
    elif k==3:cram[a>>1&63]=v&0xeee
    elif k==5 and (a>>1&63)<40:vs[a>>1&63]=v&0x7ff
def ctl(v):
    if st["half"] is not None:
        q=st["half"];st["half"]=None;st["at"]=q&0x3fff|(v&3)<<14;st["kind"]=q>>14|v>>2&0x3c
        if v&0x80:
            n=reg[19]|reg[20]<<8;s=reg[21]|reg[22]<<8|reg[23]<<16
            if s>>22==3:
                f=s&0xffff
                for i in range(n):vram[st["at"]&0xffff]=vram[f+i&0xffff];st["at"]+=reg[15]
            elif s>>22==2:raise Exception("fill")
            else:
                for i in range(n):put(st["at"],rd((s<<1)+i*2));st["at"]+=reg[15]
        return
    if v>>14==2:reg[v>>8&31]=v&255
    else:st["half"]=v
def chance():
    st["seed"]=st["seed"]*1103515245+12345&0xffffffff;s=st["seed"];l=(s>>16&255)%235;q=(s>>24&255)%210
    return l<<8|(q+0x2d if q>0xb6 else q)
def r16(a):
    if a<4:
        st["half"]=None;t=st["at"];st["at"]+=reg[15];k=st["kind"]&15
        return vram[t&0xfffe]<<8|vram[t&0xfffe|1] if k==0 else cram[t>>1&63] if k==8 else vs[t>>1&63] if k==4 and (t>>1&63)<40 else 0
    return 0x3400 if a<8 else chance()
def vr(u,off,n,d):
    if n==4:return r16(off)<<16|r16(off+2)
    if n==2:return r16(off)
    v=r16(off&~1);return v>>8 if off&1==0 else v&255
def w16(a,v):
    if a<4:st["half"]=None;put(st["at"],v);st["at"]+=reg[15]
    elif a<8:ctl(v)
def vw(u,off,n,v,d):
    if n==4:w16(off,v>>16);w16(off+2,v&0xffff)
    else:w16(off,v if n==2 else v*257)
uc.mmio_map(0xc00000,0x1000,vr,None,vw,None)
def sr(u,o,n,d):
    if n==1:return save[o>>1] if (o>>1)<0x2000 else 0
    return save[o>>1]*257
def sw(u,o,n,v,d):
    if (o>>1)<0x2000:save[o>>1]=v&255
uc.mmio_map(0x200000,0x10000,sr,None,sw,None)
def zr(u,o,n,d):return snd[o&0x1fff]
def zw(u,o,n,v,d):
    snd[o&0x1fff]=v&255
    if o&0x1fff==0x97:snd[0x97]=0;snd[0x96]=0x7d
uc.mmio_map(0xa00000,0x10000,zr,None,zw,None)
uc.mmio_map(0xa10000,0x2000,lambda u,o,n,d:0,None,lambda u,o,n,v,d:None,None)
frame=0;last=0;bad=0
g=lambda r:uc.reg_read(r)
def deliver(ret):
    for a,v in pokes.get(frame,[]):buf[a]=v>>8;buf[a+1]=v&255
    sp=g(UC_M68K_REG_A7)-6&0xffffffff
    uc.mem_write(sp,(0x2000|g(UC_M68K_REG_SR)&0xff).to_bytes(2,"big")+ret.to_bytes(4,"big"))
    uc.reg_write(UC_M68K_REG_A7,sp);return int.from_bytes(buf[0xb03a:0xb03e],"big")
STACK=int(os.environ.get("STACK","0xf000"),16)
def check():
    global bad
    o=other.read(0x20000+128+80)
    if len(o)<0x20000:print('no more pictures from the new version after',frame);bad+=99;return
    mine=bytes(buf)
    for nm,x,y,b in(("ram",mine,o[:0x10000],0xff0000),("vram",bytes(vram),o[0x10000:0x20000],0),("col",b"".join(c.to_bytes(2,"big") for c in cram),o[0x20000:0x20080],0),("vs",b"".join(c.to_bytes(2,"big") for c in vs),o[0x20080:],0)):
        if nm=="ram":x=x[:STACK];y=y[:STACK]
        if x!=y:
            d=[i for i in range(len(x)) if x[i]!=y[i]]
            print("picture %d: %s differs in %d places, first %s"%(frame,nm,len(d)," ".join("%x:%02x/%02x"%(b+i,x[i],y[i]) for i in d[:12])));bad+=1
state=dict(goto=None,prev=0,inint=None)
cov=set()
if os.environ.get("COV"):uc.hook_add(UC_HOOK_BLOCK,lambda u,a,n,d:cov.add((a,n)))
def code(u,a,n,d):
    global frame
    prev=state["prev"];state["prev"]=a
    if a==0x1a370:
        k=(0,0)
        for q in keys:
            if q[0]<=frame:k=q[1:]
        buf[0xbef6]=~k[0]&255;buf[0xbef7]=~k[1]&255
        sp=g(UC_M68K_REG_A7);state["goto"]=int.from_bytes(u.mem_read(sp,4),"big");u.reg_write(UC_M68K_REG_A7,sp+4&0xffffffff);u.emu_stop();return
    if prev in WAIT and a==WAIT[prev]:
        state["prev"]=0;state["back"]=a;state["goto"]=deliver(a);state["inint"]=1;u.emu_stop();return
    if a in AFTERDIV:
        if state.get("fixed")==a:state["fixed"]=None
        else:
            v=g(UC_M68K_REG_SR)
            if v&2 and prev==AFTERDIV[a]:state["sr"]=(v|8)&~4;state["goto"]=a;state["fixed"]=a;u.emu_stop()
            return
    if a in RTE:
        sp=g(UC_M68K_REG_A7);b=u.mem_read(sp,6);u.reg_write(UC_M68K_REG_A7,sp+6&0xffffffff);state["goto"]=int.from_bytes(b[2:],"big");state["prev"]=0
        frame+=1;state["done"]=1;u.emu_stop()
RTE={0x15e28,0x15e6c,0x176dc,0x17c70,0x1a14c,0xff3ae}
exec(open("l.py").read().split("if __name__")[0])
AFTERDIV={a+i[0]:a for a,i in ins.items() if i[1][:3]=="div"}
assert not set(AFTERDIV)&(set(WAIT)|set(WAIT.values())|RTE)
import re
ASR={}
for a,i in ins.items():
    if i[1][:3]=="asr" and not re.search(r"d\d$",i[2]):
        m=re.fullmatch(r"(?:(-?\$[0-9a-f]+)?\(a(\d)\)|\$([0-9a-f]+)\.w)",i[2].split(", ")[-1] if i[2][0]=="#" else i[2]);ASR[a]=(m,a+i[0])
def asr(u,a,n,d):
    m,nx=ASR[a];st0=g(UC_M68K_REG_SR)
    if m[3]:p=0xffff0000|int(m[3],16)
    else:
        o=m[1] or "$0";o=-int(o[2:],16) if o[0]=="-" else int(o[1:],16);p=g(UC_M68K_REG_A0+int(m[2]))+o&0xffffffff
    v=int.from_bytes(u.mem_read(p,2),"big");r=v>>1|v&0x8000;u.mem_write(p,r.to_bytes(2,"big"))
    state["sr"]=st0&~31|(17 if v&1 else 0)|(8 if r&0x8000 else 0)|(4 if r==0 else 0);state["goto"]=nx;state["prev"]=0;u.emu_stop()
for a in ASR:uc.hook_add(UC_HOOK_CODE,asr,None,a,a)
for a in list(AFTERDIV)+list(AFTERDIV.values())+list(WAIT)+list(WAIT.values())+list(RTE)+[0x1a370]:uc.hook_add(UC_HOOK_CODE,code,None,a,a)
uc.reg_write(UC_M68K_REG_SR,0x2700)
if os.environ.get("W"):
    lo,hi,fr=int(os.environ["W"],16),int(os.environ["W"],16)+3,int(os.environ["AT"])
    def wr(u,t,a,n,v,d):
        if frame>=fr-1:print("write %x=%x at %x frame %d d0-7 %s"%(a,v,g(UC_M68K_REG_PC),frame," ".join("%x"%g(R[i]) for i in range(16))))
    for b in(0,0xff000000):uc.hook_add(UC_HOOK_MEM_WRITE,wr,None,(lo|b),(hi|b))
pc=0x76b8
while frame<end and bad<int(os.environ.get("MAX","6")):
    state["goto"]=None;state["done"]=0
    try:uc.emu_start(pc,0xfffffff0)
    except UcError as e:print(e,hex(g(UC_M68K_REG_PC)),frame);break
    if state["goto"] is None:print("stopped at",hex(g(UC_M68K_REG_PC)));break
    pc=state["goto"]
    if state.get("sr") is not None:uc.reg_write(UC_M68K_REG_SR,state["sr"]);state["sr"]=None
    if state["done"]:check()
if os.environ.get("COV"):
    import pickle;pickle.dump(cov,open("out/cov%s.pkl"%os.path.basename(sys.argv[2]),"wb"))
print("compared",frame,"pictures; differing",bad)
