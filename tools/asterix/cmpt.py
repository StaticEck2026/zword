# every routine, C against original, from the states that come up while playing. cmpt.py JOB OF SEED SECONDS ; FZ=1: also from made-up register values
import sys,os,pickle,ctypes as C,numpy as np,shutil,time,random
import sms
EV=int(os.environ.get("EV","997"));ALLS=[]
_0=sms.SMS.__init__;NOD=False
def init(s,rom=sms.ROM):
    cp=shutil.copy
    def c2(a,b):return cp(a.replace("libsms",os.environ.get("CMPLIB","libcmp")),b)
    shutil.copy=c2
    try:
        o=C.CDLL
        def dl(n):
            l=o(n);l.reset=l.emu_reset;return l   # the emulator's reset has another name in this library
        C.CDLL=dl;_0(s,rom)
    finally:shutil.copy=cp;C.CDLL=o
    s.l.cinit(s.rom);C.memmove(C.addressof((C.c_uint8*0x80000).in_dll(s.l,'codemap')),open('codemap.bin','rb').read(),0x80000);s.l.limit(int(os.environ.get("LIM","12")));ALLS.append(s)
def fast(s,n=1,pad=0):
    s.l.pads(0xff&~pad&~((pad&3)<<6),0xff&~(pad>>2&15))
    for i in range(n):s.frame=s.l.cframe(EV)
    return s
sms.SMS.__init__=init;sms.SMS.fast=fast;sms.SMS.run=lambda s,n=1,pad=0,draw=False:fast(s,n,pad)
def results(s):
    n=C.c_int.in_dll(s.l,"fcount").value;g=lambda f:np.ctypeslib.as_array((C.c_uint32*n).from_address(getattr(s.l,f)())).copy()
    for f in("p_nt","p_ok","p_sk"):getattr(s.l,f).restype=C.c_void_p
    s.l.p_why.restype=C.c_char_p
    return g("p_nt"),g("p_ok"),g("p_sk"),[s.l.p_why(i).decode() for i in range(n)]
if __name__=="__main__":
    job,of,seed,LIM=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);FZ=int(os.environ.get("FZ","0"));t0=time.time()
    from jobs import *
    s=boot();b=s.save();J=alljobs(seed);n=0;addr=None
    if FZ:addr=list((C.c_uint32*results(s)[0].size).in_dll(s.l,"faddr"))
    fz=[0]
    def each(s):
        fz[0]+=1
        if not FZ or fz[0]%FZ:return
        for f,e in enumerate(addr):
            if e in(0,0x6d,0x87,0xae,0x7dd) or 0x100<=e<0x600:continue
            s.l.fuzz(f,fz[0]*4+job,1 if 0x2c000<=e<0x30000 or 0x2990<=e<0x3400 else 2 if 0x8000<=e<0xc000 else 0)
    for k,j in enumerate(J):
        if k%of!=job:continue
        if time.time()-t0>LIM:break
        s.load(b);restore(s);n+=1;play(s,j,random.Random(seed*7+k),each)
    if not FZ:os.makedirs("dcov",exist_ok=True);np.save("dcov/t%d_%d.npy"%(seed,job),np.array(s.cov))
    r=results(s);pickle.dump(r,open("cmpr%d_%d_%d.pkl"%(seed,job,FZ>0),"wb"));print(job,n,"of",len(J)//of,round(time.time()-t0),"tested",int((r[0]>0).sum()),"equal",int(((r[0]>0)&(r[0]==r[1])).sum()))
