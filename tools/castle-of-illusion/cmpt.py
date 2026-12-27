import sys,os,pickle,ctypes as C,numpy as np,shutil,tempfile,time
import sms
EV=int(os.environ.get("EV","997"));ALLS=[]
_0=sms.SMS.__init__
def init(s,rom=sms.ROM):
    cp=shutil.copy
    def c2(a,b):return cp(a.replace("libsms",os.environ.get("CMPLIB","libcmp")),b)
    shutil.copy=c2
    try:
        # the emulator's reset has another name in this library
        o=C.CDLL
        def dl(n):
            l=o(n);l.reset=l.emu_reset;return l
        C.CDLL=dl;_0(s,rom)
    finally:shutil.copy=cp;C.CDLL=o
    s.l.cinit(s.rom);C.memmove(C.addressof((C.c_uint8*0x40000).in_dll(s.l,'codemap')),open('codemap.bin','rb').read(),0x40000);s.l.limit(int(os.environ.get("LIM","12")));ALLS.append(s)
def run(s,n=1,pad=0,draw=False):
    s.l.pads(0xff&~pad,0xff)
    for i in range(n):s.frame=s.l.cframe(EV)
    return s
sms.SMS.__init__=init;sms.SMS.run=run
def results(s):
    from z2c import E_
    n=len(E_);g=lambda f:np.ctypeslib.as_array((C.c_uint32*n).from_address(getattr(s.l,f)())).copy()
    for f in("p_nt","p_ok","p_sk"):getattr(s.l,f).restype=C.c_void_p
    s.l.p_why.restype=C.c_char_p
    return g("p_nt"),g("p_ok"),g("p_sk"),[s.l.p_why(i).decode() for i in range(n)]
if __name__=="__main__":
    job=int(sys.argv[1]);src=open("harvest.py").read();h,m=src.split('if __name__=="__main__":\n')
    ns={"__name__":"h"};exec(h,ns);ns["log"]=lambda *a:None
    import textwrap
    m=textwrap.dedent(m);m=m[:m.index("pickle.dump(")]
    T=float(os.environ.get("T","50"));t1=time.time()
    m=m.replace("        rnd=random.Random(j)","        if time.time()-T1>TT:break\n        rnd=random.Random(j)") if "        rnd" in m else m.replace("    rnd=random.Random(j)","    if time.time()-T1>TT:break\n    rnd=random.Random(j)")
    ns["T1"]=t1;ns["TT"]=T
    if os.environ.get("SH"):m=m.replace("for j,J in enumerate(jobs):","for j,J in sorted(enumerate(jobs),key=lambda q:(q[0]//8*7919)%%1009):".replace("%%","%"))
    FZ=int(os.environ.get("FZ","0"))
    if FZ:
        # every now and then: routines from made-up register values
        from z2c import E_
        order=list(range(len(E_)));st=[0]
        def fz(*a):
            st[0]+=1
            if st[0]%int(os.environ.get("FE","200")):return
            s=ALLS[-1] if a[0] is None else a[0]
            for f in order:
                e=E_[f]
                if e in(0,0x10c):continue
                sty=1 if 0x2697<=e<0x4000 else 2 if 0x8000<=e<0xc000 else 0
                s.l.fuzz(f,st[0]*4+job,sty)
        ns["log"]=fz
    exec(m,ns)
    os.makedirs('dcov',exist_ok=True);np.save('dcov/t%d_%s_%s.npy'%(job,os.environ.get('FZ','0'),os.environ.get('LIM','12')),np.bitwise_or.reduce([np.array(s.cov) for s in ALLS]))
    r=[results(s) for s in ALLS];pickle.dump([sum(x[0] for x in r),sum(x[1] for x in r),sum(x[2] for x in r),[next((x[3][i] for x in r if x[3][i]),"") for i in range(len(r[0][3]))]],open("cmpr%d.pkl"%job,"wb"));print(job,time.time()-t1,ns.get("k"),"jobs of",len(ns["jobs"])/8)
