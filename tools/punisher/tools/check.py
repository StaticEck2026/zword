# check.py LIB TRIALS PART PARTS [address…]: every routine here against the same routine in an emulator
import sys,ctypes,mmap,os,random,struct,re,time
import numpy as np
from unicorn import *; from unicorn.x86_const import *
sys.path.insert(0,os.path.dirname(__file__))
import pefile
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lib,trials,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
L=[int(x,16) for x in re.findall(r'^\(0x([0-9a-f]+)',open(P+'/rs/gen/table/src/lib.rs').read(),re.M)]
only=[int(x,16) for x in sys.argv[5:]]
L=only or L[part::parts]
pe=pefile.PE(P+'/exe/PUN.EXE'); img=np.frombuffer(pe.get_memory_mapped_image(),np.uint8)
IM=(len(img)+4095)&~4095
libc=ctypes.CDLL(None,use_errno=True); libc.mmap.restype=ctypes.c_void_p; libc.mmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_long]
A=libc.mmap(None,1<<32,3,0x4022,-1,0); B=libc.mmap(None,1<<32,3,0x4022,-1,0)
view=lambda b,a,n:np.ctypeslib.as_array(ctypes.cast(b+a,ctypes.POINTER(ctypes.c_uint8)),(n,))
H,HS=0x20000000,0x40000; T,TS=0x30000000,0x20000; F=0x7ff00000
REG=[(0x400000,IM),(H,HS),(T,TS),(F,0x1000)]
uc=Uc(UC_ARCH_X86,UC_MODE_32)
for a,n in REG: uc.mem_map_ptr(a,n,UC_PROT_ALL,A+a)
uc.mem_map(0x10000,0x1000)
view(A,0x400000,len(img))[:]=img; view(B,0x400000,len(img))[:]=img
clean=np.zeros(IM,np.uint8); clean[:len(img)]=img
D0=0x61e000-0x400000
R=[UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_EBX,UC_X86_REG_ESP,UC_X86_REG_EBP,UC_X86_REG_ESI,UC_X86_REG_EDI]
seen=set(); now=set()
uc.hook_add(UC_HOOK_BLOCK,lambda u,a,n,_:now.add((a,n)))
# hooks to give the same processor as ours, and stop at anything outside
def cpu(u,_):
    a=u.reg_read(UC_X86_REG_EAX); v=(1,0x756e6547,0x6c65746e,0x49656e69) if a==0 else (0x673,0,0,0x8111) if a==1 else (0,0,0,0)
    for q,x in zip((UC_X86_REG_EAX,UC_X86_REG_EBX,UC_X86_REG_ECX,UC_X86_REG_EDX),v): u.reg_write(q,x)
    return 1
uc.hook_add(UC_HOOK_INSN,cpu,None,1,0,UC_X86_INS_CPUID)
so=ctypes.CDLL(lib); so.run.argtypes=[ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
def heap(r,mode):
    n=HS//4; w=np.zeros(n,np.uint32); k=r.integers(0,100,n)
    p=np.uint32(H)+(r.integers(0,HS//2//16,n)*16).astype(np.uint32)
    i=r.integers(0,8,n).astype(np.uint32); f=(r.normal(0,1,n)*r.choice([.01,1,1,100],n)).astype(np.float32).view(np.uint32)
    if mode==0: w=np.where(k<40,p,np.where(k<70,i,f))
    elif mode==1: w=np.where(k<10,p,np.where(k<30,i,f))
    elif mode==2: w=np.where(k<20,p,np.where(k<90,i,r.integers(0,1<<32,n).astype(np.uint32)))
    else: w=np.where(k<80,p,np.uint32(0))
    return w.view(np.uint8)
def close(a,b):
    d=np.nonzero(a!=b)[0]
    if not len(d): return []
    q=np.unique(d//4); x=a[:len(a)//4*4].view(np.uint32)[q]; y=b[:len(b)//4*4].view(np.uint32)[q]
    with np.errstate(all='ignore'):
        u=x.view(np.float32); v=y.view(np.float32); ok=(np.abs(u-v)<=1e-5*np.maximum(np.abs(u),np.abs(v))+1e-7)|(np.isnan(u)&np.isnan(v))
    ok&=((x>>23&255)>60)&((y>>23&255)>60)|(np.abs(u)<1e-7)&(np.abs(v)<1e-7)&(np.abs(x.astype(np.int64)-y.astype(np.int64))<4)
    # doubles: two neighbours, the low one may differ
    r=[]
    for j,g in zip(q,ok):
        if g: continue
        w=False
        for s in (j,j-1):
            if s>=0 and s*4+8<=len(a):
                e=a[s*4:s*4+8].copy().view(np.float64)[0]; h=b[s*4:s*4+8].copy().view(np.float64)[0]
                if np.isfinite(e) and np.isfinite(h) and 1e-30<abs(e)<1e30 and abs(e-h)<=1e-9*abs(e): w=True
        if not w: r.append(int(j))
    return r
def one(f,t):
    r=np.random.default_rng(f*131+t); h=heap(r,t%4)
    st=heap(r,(t//4)%4)[:TS]
    for b in (A,B): view(b,H,HS)[:]=h; view(b,T,TS)[:]=st; view(b,F,0x1000)[:]=0
    v=[]
    for k in range(8):
        c=r.integers(0,10); v.append(int(H+r.integers(0,HS//2//16)*16) if c<6 else int(r.integers(0,40)) if c<9 else int(r.integers(0,1<<32)))
    v[4]=T+TS-0x4000
    if t%3==0: v[1]=int(H+r.integers(0,HS//2//16)*16)
    for b in (A,B):
        view(b,v[4],4)[:]=np.frombuffer(struct.pack('<I',0x10000),np.uint8)
    for q,x in zip(R,v): uc.reg_write(q,x)
    uc.reg_write(UC_X86_REG_FPCW,0x27f); uc.reg_write(UC_X86_REG_FPSW,0); uc.reg_write(UC_X86_REG_FPTAG,0xffff); uc.reg_write(UC_X86_REG_EFLAGS,0x202)
    now.clear(); how='ok'
    try: uc.emu_start(f,0x10000,count=20000,timeout=200000)
    except UcError as e: how='fault'
    if how=='ok' and uc.reg_read(UC_X86_REG_EIP)!=0x10000: how='long'
    d=view(A,0x400000,IM); 
    if how!='ok':
        d[D0:]=clean[D0:]; 
        return how
    x=[uc.reg_read(q) for q in R]; top=uc.reg_read(UC_X86_REG_FPSW)>>11&7
    depth=(8-top)&7
    st0=[]
    for k in range(depth):
        m,e=uc.reg_read(UC_X86_REG_FP0+(top+k)%8)
        st0.append((-1. if e&0x8000 else 1.)*m*2.**max(-1200,min(900,(e&0x7fff)-16383-63)) if (e&0x7fff)!=0x7fff else float('nan'))
    rr=(ctypes.c_uint32*8)(*v); fp=(ctypes.c_double*4)()
    print('at',hex(f),t,file=log,flush=True)
    n=so.run(f,rr,fp,B)
    bad=[]
    for q,(a,b) in enumerate(zip(x,rr)):
        if a!=b and not (q==0 and (a^b)&~0x3800==0): bad.append('%s %x≠%x'%('eax ecx edx ebx esp ebp esi edi'.split()[q],a,b))
    if n!=depth: bad.append('stack %d≠%d'%(depth,n))
    for a,b in list(zip(st0,fp))[:1]:
        if abs(a-b)>1e-6*max(1,abs(a)): bad.append('st %r≠%r'%(a,b))
    e=view(B,0x400000,IM)
    for nme,p,q in (('heap',view(A,H,HS),view(B,H,HS)),('data',d[D0:],e[D0:]),('stack',view(A,x[4],TS-(x[4]-T)),view(B,x[4],TS-(x[4]-T)))) :
        if not np.array_equal(p,q):
            c=close(p,q)
            if c: bad.append('%s+%x %x≠%x (%d)'%(nme,c[0]*4,p[c[0]*4:c[0]*4+4].copy().view(np.uint32)[0],q[c[0]*4:c[0]*4+4].copy().view(np.uint32)[0],len(c)))
    if not np.array_equal(d[D0:],clean[D0:]): d[D0:]=clean[D0:]
    if not np.array_equal(e[D0:],clean[D0:]): e[D0:]=clean[D0:]
    seen.update(now)
    return bad or 'ok'

name=P+'/check%d.log'%part; t0=time.time(); from_=0; tot=dict(good=0,fail=0,none=0,crash=0); cov=set()
while from_<len(L):
    r,w=os.pipe(); pid=os.fork()
    if pid==0:
        os.close(r); out=os.fdopen(w,'w'); log=open(name,'w')
        for i in range(from_,len(L)):
            f=L[i]; res='none'; print('go',i,file=out,flush=True)
            for t in range(trials):
                q=one(f,t)
                if only: print(t,q,file=sys.stderr)
                if isinstance(q,list): res='fail #%d '%t+' '.join(q); break
                if q=='ok': res='good'
            print('done',i,res,file=out,flush=True)
        for a,n in seen: print('seen',a,n,file=out)
        out.flush(); os._exit(0)
    os.close(w); last=None
    for l in os.fdopen(r):
        k=l.split(None,2)
        if k[0]=='go': last=int(k[1])
        elif k[0]=='done':
            tot[k[2].split()[0]]+=1
            if k[2].startswith('fail'): print('%x'%L[int(k[1])],k[2].strip())
            from_=int(k[1])+1; last=None
        else: cov.update(range(int(k[1]),int(k[1])+int(k[2])))
    os.waitpid(pid,0)
    if last is not None: print('%x crash'%L[last]); tot['crash']+=1; from_=last+1
print('part %d: %d routines, %s, %d bytes of program seen, %.0f s'%(part,len(L),tot,len(cov),time.time()-t0))
