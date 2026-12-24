"""Turns recordings of the test tune into Paula instruments: per pitch zone a level sample with a loop, plus a volume curve per frame."""
import sys,os,struct,wave,numpy as np
H=os.environ["NHL_WORK"]+"/";sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.signal import resample_poly,butter,sosfiltfilt
from fractions import Fraction
import importlib
from songs import *
FR=59.9227
def hz(n):return 326*7670453/144/2**20*2**(n/12-1)*2**0
def seqs():
    argv=sys.argv
    for p in range(4):
        sys.argv=["rec",str(p)];import rec;importlib.reload(rec);yield p,rec.L
    sys.argv=argv
def load(p):
    w=wave.open(H+f"nhl/snd/ins/d{p}/s.wav");return np.frombuffer(w.readframes(w.getnframes()),"<i2").reshape(-1,2).mean(1).astype(float)
def notes():
    for p,L in seqs():
        x=load(p);x=x-np.median(x);m=np.abs(x);on=None
        g=int(44100*20/FR);th=30
        k0=np.nonzero(m[44100//2:]>th)[0][0]+44100//2
        for i,(pr,n) in enumerate(L):
            a=int(k0+i*260*44100/FR);s=x[max(0,a-600):a+int(255*44100/FR)]
            yield pr,n,s

REF=2771/64.0                     # raw level that is full volume
ONE={20,22,23,24,25,27,28,29}     # short bangs and clicks: played once, as recorded
CLK=3579545
def period(s,f):                  # samples per cycle, near f or a fraction of it
    seg=s[int(44100*.35):int(44100*.35)+16384];seg=seg-seg.mean();n=len(seg);F=np.fft.rfft(seg*np.hanning(n),4*n);ac=np.fft.irfft(np.abs(F)**2);best=None
    for d in(1,2,.5,1/3,.25):
        c=44100/f*d;lo,hi=int(c*.97),int(c*1.03)+2;k=lo+np.argmax(ac[lo:hi]);v=ac[k]/ac[0]
        if best is None or v>best[0]*1.08:best=(v,k)
    k=best[1];
    for m in(8,16,32,64):         # sharpen with many cycles
        c=k*m;w=max(2,int(c*.004));lo=int(c-w)
        if c+w>n//2:break
        k=(lo+np.argmax(ac[lo:int(c+w)+1]))/m
    return k
def build():
    Z=[];data=b"";curves=b""
    L=list(notes());by={}
    for pr,n,s in L:by.setdefault(pr,[]).append(n)
    for pr in by:by[pr].sort()
    hp=butter(2,25,"high",fs=44100,output="sos")
    for pr,n,s in L:
        s=sosfiltfilt(hp,s);on=np.nonzero(np.abs(s)>25)[0];on=max(0,on[0]-8) if pr not in(31,) else 600;s=s[on:]
        ns=by[pr];i=ns.index(n);lo=0 if i==0 else (ns[i-1]+n)//2+1;hi=127 if i==len(ns)-1 else (n+ns[i+1])//2
        f=int(44100/FR)
        if pr in ONE:
            R=11025 if pr!=20 else 8000;y=resample_poly(s,R,44100);m=np.abs(y).max();e=np.nonzero(np.abs(y)>m*.02)[0][-1]+1;e=min(e,int(R*.8));y=y[:e];k=min(200,e);y[-k:]*=np.linspace(1,0,k)
            y=np.round(y/m*127).astype("i1");y=np.concatenate([np.zeros(2,"i1"),y,np.zeros(-len(y)%2,"i1")]);cur=[min(64,round(m/REF))];rel=[1,.5,.2,0];lp=-1;rate=R
        else:
            # level curve
            w=f;pk=np.array([np.abs(s[max(0,j*f-f//3):j*f+f+f//3]).max() for j in range(0,len(s)//f)]);off=180
            pk=np.maximum(pk,1);t=np.arange(len(s))/f-.5;env=np.interp(t,np.arange(len(pk)),pk);fl=s/env
            fr=hz(n);c=period(s,fr)
            top=max(13000,min(20000,44100/c*40));span=.10 if pr==11 else .07
            cyc=max(1,round(span*44100/c));ln=cyc*c                                # loop length at 44100
            ls=int(round(ln/44100*top/2)*2);ls=max(ls,2);rate=ls*44100/ln
            if rate*2**((hi if hi<127 else n+4)-n+0)>0 and rate*2**(((hi if hi<127 else n+3)-n)/12)>28500:
                q=28500/(rate*2**(((hi if hi<127 else n+3)-n)/12));ls=int(ls*q/2)*2;rate=ls*44100/ln
            at=int(44100*(.03 if pr not in(9,31,26,30) else .05))
            xs=(np.arange(int(at*rate/44100)//2*2+ls+8))*44100/rate
            from scipy.interpolate import interp1d
            lpf=butter(6,min(.45*rate,20000),"low",fs=44100,output="sos");fz=sosfiltfilt(lpf,fl[:int(44100*1.2)]) if rate<44000 else fl
            st0=0 if pr!=31 else 60*f                                    # the wail starts from silence
            yy=interp1d(np.arange(len(fz)),fz)(st0+xs) if st0+xs[-1]<len(fz) else interp1d(np.arange(len(fl)),fl)(st0+xs)
            a=int(at*rate/44100)//2*2;y=yy[:a+ls].copy();nx=min(a,ls)//2*2
            r=np.linspace(0,1,nx);y[a+ls-nx:a+ls]=y[a+ls-nx:a+ls]*np.sqrt(1-r)+y[a-nx:a]*np.sqrt(r) if False else y[a+ls-nx:a+ls]*(1-r)+y[a-nx:a]*r
            y=y[:a+ls];g=np.abs(y).max();y=np.round(y/g*127).astype("i1");lp=a
            rl=np.sqrt((y[a:].astype(float)**2).mean())/127;fw=range(4,100);rq=np.median([np.sqrt((s[j*f:j*f+f]**2).mean())/pk[j] for j in fw]);g=rq/rl     # same loudness as the recording
            cur=[min(64,int(round(v*g/REF))) for v in pk[:176]]
            while len(cur)>2 and cur[-1]==cur[-2]:cur.pop()
            base=pk[178];rel=[min(1,v/base) if v>40 else 0 for v in pk[181:221]]
        data+=b"\0"*(len(data)&1);co=len(curves);curves+=bytes([len(cur)])+bytes(int(v) for v in cur)
        ro=len(curves);rb=[min(255,int(v*255)) for v in rel];rb=rb[:next((j+1 for j,v in enumerate(rb) if v==0),len(rb))];curves+=bytes([len(rb)])+bytes(rb)
        Z.append((pr,lo,hi,n,int(round(CLK/rate*16)),len(data),len(y)//2,(lp//2) if lp>=0 else 0xffff,co,ro));data+=y.tobytes()
    Z.sort(key=lambda z:(z[0],z[3]));return Z,data,curves
V={1:30,3:48,4:40,5:45,9:14,10:20,11:35,13:60,14:30}
TL=[0x1a,0x18,0x16,0x14,0x12,0x10,14,12,10,8,6,4,3,2,1,0]
def TLV(v):return TL[(v*127>>7)>>3]
def songs_pack(rom):
    T=struct.unpack('>123I',rom[TAB:TAB+N*4]);out=b"";off=[]
    for i in range(N):
        ev,t,l,e=parse(rom,T[i]);L=[];on={};vel={}
        for k,(t_,c,ch,a,b) in enumerate(ev):
            if c==12:L.append([t_,k,0x10|ch,a,0])
            elif c==14:L.append([t_,k,0x20|ch,a,b])
            elif c==9 and b or c==9:
                if vel.get(ch)!=b:vel[ch]=b;L.append([t_,k-.5,0x30|ch,b,0])
                if (ch,a) in on:on.pop((ch,a))
                q=[t_,k,ch,a,0];L.append(q);on[ch,a]=q
            elif c==8 and (ch,a) in on:
                q=on.pop((ch,a));d=t_-q[0]
                if d>255:q[2]|=0x40;d=min(255,(d+4)//8)
                q[4]=max(1,d)
        L.sort(key=lambda q:q[:2]);b=b"";p=0;loop=None
        for q in L:
            if l and l[1] is not None and loop is None and q[1]>=l[1]:loop=len(b)
            dt=q[0]-p;p=q[0]
            while dt>255:b+=bytes([255,0xe0,0,0]);dt-=255
            b+=bytes([dt,q[2],q[3],q[4]])
        dt=t-p
        while dt>255:b+=bytes([255,0xe0,0,0]);dt-=255
        b+=bytes([dt,0xf1,loop>>10,loop>>2&255]) if loop is not None else bytes([dt,0xf0,0,0])
        off.append(len(out));out+=b
    return off,out
def dac(rom):
    r=[]
    for i in range(15):
        a=struct.unpack('>I',rom[0x1b01c+i*8:0x1b020+i*8])[0]
        if not a:r.append((0,0));continue
        e=a
        while rom[e]:e+=1
        r.append((a-0x1b094,(e-a)//2))
    return r,bytes((v-128)&255 if v else 0 for v in rom[0x1b094:0x2c248])
def make(out,E=">",nm="snd_h.bin"):
    """head: counts, song offsets, zones, drum table, curves, songs | drums | instruments"""
    rom=open(H+"nhl/rom/nhl94.bin","rb").read();Z,data,cur=build();off,sg=songs_pack(rom);D,dd=dac(rom)
    cur+=b"\0"*(-len(cur)%4);h=struct.pack(E+"I",len(Z))+struct.pack(E+"192H",*[int(round(32768*2**(-k/192))) for k in range(192)])+struct.pack(E+"32B",*[TLV(V.get(p,127)) for p in range(32)])+struct.pack(E+"32B",*[rom[0x2c248+32*p+0x1e] for p in range(32)])+b"".join(struct.pack(E+"I",o) for o in off)
    h+=b"".join(struct.pack(E+"BBBBHHIHHHH",z[0],z[1],z[2],z[3],z[4]>>4 if 0 else 0,0,z[5],z[6],z[7],z[8],z[9])[:0]+struct.pack(E+"4BIIHHHH",z[0],z[1],z[2],z[3],z[4],z[5],z[6],z[7],z[8],z[9]) for z in Z)
    h+=b"".join(struct.pack(E+"II",a,n) for a,n in D)+struct.pack(E+"I",len(cur))+cur+sg
    open(out+"/"+nm,"wb").write(h);open(out+"/snd_d.bin","wb").write(dd);open(out+"/snd_i.bin","wb").write(data)
    print("zones",len(Z),"songs",len(sg),"curves",len(cur),"head",len(h),"drums",len(dd),"instruments",len(data))
    return Z
if __name__=="__main__":
    make(H+"nhlami/out","<","snd_le.bin")
    for z in make(H+"nhlami/out"):print(z[:4],"rate %.0f"%(CLK*16/z[4]),"len",z[6]*2,"loop",z[7]*2 if z[7]<65535 else "-",end="; ")
