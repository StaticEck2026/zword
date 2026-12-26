from t11 import *
import random,pickle,sys,time,hashlib
NR=[4,4,6,7,5,8,1,2,1]
SN={}
OB={} # key (type, table, frame, facing) -> dict
def log(s,ctx):
    R=bytes(s.ram[:0x600]);vr=None
    for i in range(20):
        b=0x300+32*i;t=R[b]
        if not t or t>0x81:continue
        ptr=R[b+2]|R[b+3]<<8
        if not 0x4000<=ptr<0xc000:continue
        fr=R[b+5];last=R[b+4];fc=R[b+9]&1;spd=R[b+6]
        a=w(B7(ptr)+4*fr+2*fc) if B7(ptr)+4*fr+4<0x20000 else 0
        if not okmap(a):continue
        k=(t,ptr,fr,fc)
        e=OB.get(k)
        if e is None:
            if vr is None:
                vr=s.vram.copy() if hasattr(s.vram,"copy") else np.frombuffer(bytes(s.vram),"u1").copy();cr=np.frombuffer(bytes(s.cram),"u1").copy()
            # only if visible on screen
            e=OB[k]=dict(map=a,n=0,ctx=ctx,last=last,spd=spd,vis=0,img={})
        e["n"]+=1;e["last"]=max(e["last"],last) if last<64 else e["last"]
        if spd:e["spd"]=spd
        scx=R[b+0xd]*0+1
        att,parts=smap(a)
        ts=sorted({q for y,x,c in parts for q in((c&~1,c|1))})
        if vr is None:vr=np.frombuffer(bytes(s.vram),"u1").copy();cr=np.frombuffer(bytes(s.cram),"u1").copy()
        base=0x2000 if s.vr[6]&4 else 0
        tb=b"".join(vr[base+32*q:base+32*q+32].tobytes() for q in ts)
        on=1 if R[b+0x12]==0 and R[b+0x13]==0 else 0
        h=hashlib.md5(tb+cr[16:].tobytes()).digest()[:8]
        im=e["img"].get(h)
        if im is None:
            if len(e["img"])<40:e["img"][h]=[1,on,dict(zip(ts,[tb[64*j//2:64*j//2+32] for j in range(len(ts))])),cr.copy(),ctx]
        else:im[0]+=1;im[1]+=on
def play(s,n,ctx,rnd,mode):
    pad=0
    for f in range(n):
        if f%17==0:
            pad=0
            if mode==1:pad=rnd.choice([0,RIGHT,LEFT,RIGHT|B1,LEFT|B1,B1,DOWN,B2,B2|RIGHT,B2|LEFT,DOWN|B1,UP])
            if mode==2:pad=LEFT if ctx==('boss',5) and f<400 else rnd.choice([B1,B1|RIGHT,B1|LEFT,B2,B1|B2])
        s.run(1,pad)
        if s.ram[0x60]!=3 and mode<3:
            for q in range(300):
                s.run(1)
                if s.ram[0x60]==3:break
            else:break
        s.ram[0x222]&=0x9f
        if s.ram[0x0c8]<0x50 :s.ram[0xc8]=9
        log(s,ctx)
        if f%50==40:
            c=bytes(s.cram);d=SN.setdefault(ctx,{});d.setdefault(c,[0,bytes(s.vram)]);d[c][0]+=1
if __name__=="__main__":
    job=int(sys.argv[1]);s=s0=boot();b=s.save();t0=time.time();k=0
    jobs=[("r",L,A,x) for L in range(9) for A in range(NR[L]) for x in range(128,WID[L,A]*16-100,176)]+[("b",L,j) for L in range(6) for j in range(8)]+[("w",q) for q in range(8)]+[("x",q) for q in range(18,26)]+[("i",q) for q in range(4)]+[("s",q,z) for q in range(7) for z in range(4)]
    for j,J in enumerate(jobs):
        if j%8!=job:continue
        rnd=random.Random(j);s=s0;s.load(b);
        if J[0]=="r":
            _,L,A,x=J
            enter(s,L,A,x);
            if s.ram[0x60]!=3:continue
            sv=s.save()
            for m in(0,1,2):s.load(sv);play(s,260,J[:3],rnd,m)
        elif J[0]=="b":
            goboss(s,J[1]);play(s,900,("boss",J[1]),rnd,1+J[2]%2)
        elif J[0]=="w":
            if J[1]%2:witch(s)
            else:dragon(s)
            play(s,1200,("dragon",) if J[1]%2==0 else ("witch",),rnd,1)
        elif J[0]=="x":
            restore(s);s.ram[0x60]=J[1];play(s,6000 if J[1]==18 else 1200,("state",J[1]),rnd,3)
        elif J[0]=="i":
            s=SMS();
            for f in range(4000):
                s.run(1,B1 if J[1] and f%(150*J[1])<4 else 0);log(s,("intro",J[1]))
            continue
        else:
            s.ram[0xc5]=J[2]&1;sc(s,J[1],J[2]*3,0x80 if J[1]==2 else 0,0)
            for f in range(1500):
                s.run(1,(RIGHT if J[2]&2 else UP if f>700 else 0)|(B1 if f%200<4 and J[2]&2 else 0))
                if s.ram[0x60] in(0,1,8,9):break
                log(s,("scene",J[1]))
                if f%50==40:
                    c=bytes(s.cram);d=SN.setdefault(("scene",J[1]),{});d.setdefault(c,[0,bytes(s.vram)]);d[c][0]+=1
        k+=1
    pickle.dump((OB,{k:sorted(v.items(),key=lambda q:-q[1][0])[:3] for k,v in SN.items()}),open("ob%d.pkl"%job,"wb"));print(job,k,len(OB),time.time()-t0)
    np.save("covh%d.npy"%job,s0.cov.copy()|s.cov)
