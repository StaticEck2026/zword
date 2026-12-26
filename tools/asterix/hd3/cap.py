import sys,os;W=os.path.abspath("../w");os.chdir(W);sys.path.insert(0,W);from shots import *;import pickle
job=int(sys.argv[1]);O={}
def sn(s,n):
    s.run(1,0,True);O[n]=dict(v=bytes(s.vram),c=bytes(s.cram),r=bytes(s.vr),m=bytes(s.ram[:0x800]),im=np.asarray(s.img().convert("RGB")).copy())
if job==0:
    s=SMS()
    for f in range(6300):
        if f and f%100==0 or f in(5380,5450,5520,5590,5660,5730,5800,5870,5940,6010,6080,6200):sn(s,"t%d"%f)
        else:s.fast(1)
    s=SMS()
    for f in range(1000):s.fast(1,B1 if f%130==129 and s.ram[0x710]<7 and f<900 else 0)
    sn(s,"menu")
if job==1:
    s=boot();b=s.save();R=s.ram
    for W_ in range(8):s.load(b);R[0x90]=W_;R[0x91]=0;R[0x60]=4;s.fast(200);sn(s,"card%d"%W_)
    for W_ in (0,3,6):
        for P in(0,1):s.load(b);R[0x90]=W_;R[0x91]=0;R[0x87]=P;R[0x60]=8;R[0x8f]=3;s.fast(330);sn(s,"map%d_%d"%(W_,P))
    s.load(b);R[0x8f]=1;R[0x60]=10;s.fast(300);sn(s,"over");s.load(b);R[0x8f]=3;R[0x60]=16;s.fast(120);sn(s,"points")
if job==2:
    s=boot();b=s.save();R=s.ram;s.load(b);R[0x90]=7;R[0x91]=2;R[0x60]=12
    for f in range(8600):
        if f%60==59:sn(s,"e%04d"%f)
        else:s.fast(1)
        if R[0x60] in(0,1):break
pickle.dump(O,open("../hd3/cap%d.pkl"%job,"wb"));print(job,len(O))
