# plays everywhere and notes every picture of every figure: olog.py JOB OF SEED SECONDS
import sys,hashlib,pickle,time,collections
from jobs import *
w=lambda p:ROM[p]|ROM[p+1]<<8
B7=lambda a:a if a<0x8000 else a-0x8000+7*0x4000
def smap(a):
    p=B7(a);n=ROM[p];q=p+2;s=lambda v:v-256 if v>127 else v
    return ROM[p+1],[(s(ROM[q+3*i]),s(ROM[q+3*i+1]),ROM[q+3*i+2]) for i in range(n)]
def okmap(a):
    if not 0x400<=a<0xc000:return False
    n=ROM[B7(a)];return 0<n<=60 and all(ROM[B7(a)+2+3*i]<0x60 or ROM[B7(a)+2+3*i]>0x80 for i in range(n))
OB={};PL={};SN={}
def slots(R):
    for b in list(range(0x240,0x340,32))+list(range(0x340,0x680,32)):
        if R[b]:yield b,(0x100 if b<0x340 else 0)+int(R[b])
def log(s,ctx=None):
    R=s.ram;vr=None
    ctx=(int(R[0x60]),int(R[0x90]),int(R[0x92]),int(R[0x91]))
    if R[0x200] or R[0x60]==3:
        t2=int(R[0x80])|int(R[0x81])<<8;pt=int(R[0x202])|int(R[0x203])<<8;f=int(R[0x205]);c=int(R[0x208])
        k=(int(R[0x200]),t2,pt,int(R[0x204]),int(R[0x206]),f,c,int(R[0x87]),int(R[0xb7])if 0 else 0)
        e=PL.get(k)
        if e is None:e=PL[k]=[0,bytes(s.cram),bytes(R[0x82:0x87]),ctx,set()]
        e[0]+=1
        if len(e[4])<30:e[4].add(int(R[0x224]))
    for b,t in slots(R):
        ptr=int(R[b+2])|int(R[b+3])<<8
        if not 0x400<=ptr<0xc000:continue
        fr=int(R[b+5]);c=int(R[b+8]);
        if c>1 or R[b+1]&1:continue
        a=w(B7(ptr)+4*fr+2*c)
        if not okmap(a):continue
        k=(t,ptr,fr,c);e=OB.get(k)
        if e is None:e=OB[k]=dict(map=a,n=0,ctx=set(),last=int(R[b+4]),spd=int(R[b+6]),img={},steps=set(),att=set())
        e["n"]+=1;e["last"]=max(e["last"],int(R[b+4]))
        if R[b+6]:e["spd"]=int(R[b+6])
        if len(e["ctx"])<40:e["ctx"].add(ctx)
        if len(e["steps"])<40:e["steps"].add(int(R[b+24]))
        if e["n"]>400 and e["n"]%37:continue
        on=1 if R[b+0x12]==0 and R[b+0x13]==0 else 0
        if vr is None:vr=s.vram;cr=bytes(s.cram)
        base=0x2000 if s.vr[6]&4 else 0
        ts=sorted({q for y,x,z in smap(a)[1] for q in((z&~1,z|1))})
        tb=b"".join(vr[base+32*q:base+32*q+32].tobytes() for q in ts);h=hashlib.md5(tb+cr[16:]).digest()[:8];im=e["img"].get(h)
        if im is None:
            if len(e["img"])<40:e["img"][h]=[1,on,dict(zip(ts,[tb[32*j:32*j+32] for j in range(len(ts))])),cr,ctx]
        else:im[0]+=1;im[1]+=on
NF=[0]
def each(s):
    NF[0]+=1;log(s)
    if NF[0]%60==1:
        R=s.ram;ctx=(int(R[0x60]),int(R[0x90]),int(R[0x92]),int(R[0x91]));c=bytes(s.cram);d=SN.setdefault(ctx,{})
        if len(d)<6 or c in d:d.setdefault(c,[0,bytes(s.vram)]);d[c][0]+=1
if __name__=="__main__":
    job,of,seed,LIM=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);t0=time.time();n=0
    s=boot();b=s.save()
    for k,j in enumerate(alljobs(seed)):
        if k%of!=job:continue
        if time.time()-t0>LIM:break
        n+=1;s.load(b);restore(s);play(s,j,random.Random(k*3+seed),each)
    pickle.dump((OB,PL,SN),open("ob_%d_%d.pkl"%(seed,job),"wb"));print(job,n,len(OB),len(PL),len({k[0] for k in OB}),NF)
