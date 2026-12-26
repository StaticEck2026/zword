import struct,math,numpy as np
from numba import njit
from fs import D,get
U=lambda a:struct.unpack(">I",D[a:a+4])[0]
S8=lambda b:b-256 if b&128 else b
@njit(cache=True)
def adpcm(d,book,order,npred):
    n=len(d)//9;o=np.zeros(n*16,np.int16);p=np.zeros(8,np.int64)
    k=0
    for f in range(n):
        h=d[9*f];sc=h>>4;pr=min(h&15,npred-1)
        for g in range(2):
            e=np.zeros(8,np.int64)
            for i in range(8):
                b=d[9*f+1+g*4+i//2];v=(b>>4) if i%2==0 else b&15
                if v>7:v-=16
                e[i]=v<<sc
            q=np.zeros(8,np.int64)
            for i in range(8):
                a=book[pr*order*8+i]*p[6]+book[pr*order*8+8+i]*p[7]+e[i]*2048
                for j in range(i):a+=book[pr*order*8+8+(i-1-j)]*e[j]
                a>>=11
                q[i]=32767 if a>32767 else -32768 if a<-32768 else a
            for i in range(8):p[i]=q[i];o[k]=q[i];k+=1
    return o
class Bank:
    def __init__(s,a,wb):
        s.n=U(a+0x20);A,B,C=[a+U(a+0x24+4*k) for k in range(3)];s.w=[];s.det=[];s.raw=[]
        for i in range(s.n):
            t=a+U(C+4*i);base,ln=U(t),U(t+4);ty=D[t+8];lp,bk=U(t+12),U(t+16)
            d=np.frombuffer(D[wb+base:wb+base+ln],np.uint8).astype(np.int64)
            if ty==0:
                q=a+bk;od,npd=U(q),U(q+4);book=np.frombuffer(D[q+8:q+8+16*od*npd],">i2").astype(np.int64);pcm=adpcm(d,book,od,npd)
                L=(U(a+lp),U(a+lp+4),struct.unpack(">i",D[a+lp+8:a+lp+12])[0]) if lp else None
            else:pcm=np.frombuffer(D[wb+base:wb+base+ln//2*2],">i2").astype(np.int16);L=(U(a+bk),U(a+bk+4),struct.unpack(">i",D[a+bk+8:a+bk+12])[0]) if bk else ((U(a+lp),U(a+lp+4),-1) if lp else None)
            s.w.append((pcm,L));s.det.append(S8(D[B+4*i])/100+S8(D[A+i]-0x30&255));s.raw.append((ty,base,ln))
M=0xCE9F00;SE=0xE35070
RATE=28800;TICK=480
@njit(cache=True)
def mix(out,pos0,n,pcm,ls,le,loop,ph,step,vl0,vl1,vr0,vr1):
    N=len(pcm)
    for i in range(n):
        k=int(ph)
        if loop:
            while k>=le:ph-=le-ls;k=int(ph)
        elif k>=N-1:return -1.
        f=ph-k;k1=k+1
        if loop and k1>=le:k1=ls
        km=k-1 if k>0 else 0;k2=k1+1
        if loop and k2>=le:k2=ls+k2-le
        if k2>=N:k2=N-1
        a,b,c,d=float(pcm[km]),float(pcm[k]),float(pcm[k1]),float(pcm[k2])
        v=b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)));t=i/n
        out[pos0+i,0]+=v*(vl0+(vl1-vl0)*t);out[pos0+i,1]+=v*(vr0+(vr1-vr0)*t);ph+=step
    return ph
class Ch:pass
class Song:
    def __init__(s,data,bank,kind="song",start=0,pan=0x80,vol=0x80,rnd=1):
        """kind song: whole MUS file; fx: single command stream inside `data` at `start`"""
        s.d=data;s.bank=bank;s.ch=[];s.ev=[];s.rnd=0x12345678 if rnd else 0
        if kind=="song":
            n,cl,vl,pl,env,drum=struct.unpack(">6I",data[:24]);s.envt=env;s.drum=drum
            for i in range(n):
                f=[struct.unpack(">I",data[x+4*i:x+4*i+4])[0] for x in(cl,vl,pl)]
                if f[0]:s.ch.append(s.new(i,*f))
        else:s.envt=s.drum=0;c=s.new(0,start,0,0);c.fx=1;s.ch.append(c)
    def new(s,i,p,v,b):
        c=Ch();c.i=i;c.p=c.p0=p;c.vp=c.v0=v;c.bp=c.b0=b;c.wave=None;c.t=0;c.frame=0;c.len=1;c.end=0;c.st=0;c.vt=c.bt=0;c.vc=c.bc=1
        c.dc=0x7f;c.pan=0x40;c.db=0;c.f2=0;c.f3=0x7f;c.df=1;c.e6=1;c.e0=0;c.e1=c.e2=0x7f;c.e7=0xff;c.e8=15;c.sl=[1.,1/255,1/15];c.sp=0;c.rate=0x6000//60
        c.k84=0;c.d2=c.d4=0;c.d6=0;c.f5=0;c.fc=0.;c.dep=0.;c.vib=0.;c.cc=0;c.d7=0;c.d9=0;c.da=0;c.ac=0.;c.p44=0.;c.f6=c.f7=0;c.stk=[];c.f8=c.ee=c.ef=0;c.f0=0;c.f1=0;c.dr=0;c.ce=0
        c.bend=0.;c.br=1/32;c.b90=0.;c.d8=0;c.cur=0.;c.from_=0.;c.tgt=0.;c.e3=0;c.e4=0;c.e5=1;c.rel=(1<<62);c.ed=0;c.f4=0;c.f9=0;c.fa=0;c.bz=0;c.act=0;c.pend=None;c.ph=-1.;c.lv=(0.,0.);c.on=1;c.loops=0;c.fx=0;c.lastw=None;c.amp=0;c.cut=1;c.step=0;c.ea=0
        return c
    def rand(s,n):
        for _ in range(8):
            a=s.rnd;s.rnd=(a<<1)&0xffffffff;m=a&0x48000000
            if m==0x48000000 and 0 or m in(0x40000000,0x08000000):s.rnd|=1
        return int(n*(struct.unpack(">i",struct.pack(">I",s.rnd))[0]/65536/65536)) if 1 else 0
    def envset(s,c,v):
        c.df=v[0] or 1;c.k84=0x400//c.df;c.e0,c.e6,c.e1,c.e7,c.e2,c.e8=v[1:7];q=lambda a:1/a if a else float("inf");c.sl=[(c.e1-c.e0)*(1/c.e6 if c.e6 else 0),(c.e2-c.e1)*(1/c.e7 if c.e7 else 0),1/c.e8 if c.e8 else 0]
    def cmd(s,c,op):
        d=s.d
        def b():v=d[c.p];c.p+=1;return v
        def w():
            v=b();return (v&127)<<8|b() if v&128 else v
        if op==0:c.p=None;c.vp=c.bp=0;return
        if op==1:c.ce=w()
        elif op==2:
            c.d8=b()
            if c.d8:c.cur=c.tgt
        elif op==3:c.d8=0
        elif op==4:s.envset(c,[b() for _ in range(7)])
        elif op==5:
            r=(b()*3*8192//120)//60
            for x in(s.ch if not c.fx else [c]):x.rate=r
        elif op==6:c.d4=0;c.d2=b()<<8|b()
        elif op==7:c.d2=0;c.d4=b()
        elif op in(8,9):
            c.d6=b();c.f5=b();x=b();c.fc=6.2831852/c.f5 if c.f5 else 0.;c.dep=(x if op==8 else -x)/50
        elif op==10:c.f5=0;c.vib=0.
        elif op==11:c.cc=w()
        elif op==12:c.d7=1
        elif op==13:c.d9=b()
        elif op==14:c.da=1
        elif op==15:x=S8(b())/100;c.p44+=x-c.ac;c.ac=x
        elif op==16:i=w();s.envset(c,d[s.envt+7*i:s.envt+7*i+7])
        elif op==17:c.f6=1
        elif op==18:c.f6=0
        elif op==19:c.f7=1
        elif op==20:c.f7=0
        elif op==21:n=b();c.stk.append([n,c.p,c.vp,c.bp,c.dc,c.b90,c.vc,c.bc])
        elif op==22:
            if c.stk:
                k=c.stk[-1]
                if k[0]!=255:k[0]=k[0]-1&255
                else:c.loops+=1
                if k[0]==0:c.stk.pop()
                else:c.p,c.vp,c.bp,c.dc=k[1:5];c.b90=float(int(k[5])&255);c.vc,c.bc=k[6:8];c.bend=c.b90*c.br
            c.br=1/32;c.pan=0x40
        elif op==23:c.f8=b();c.ee=b();c.ef=b()
        elif op==24:c.ee=0
        elif op==25:c.f2=1
        elif op==26:c.f2=0
        elif op==27:c.f3=b();c.f2=0
        elif op==28:c.pan=b()>>1
        elif op==29:c.p+=2
        elif op==30:c.dr=b()+1
        elif op==31:c.dr=0
        elif op==32:c.p+=1
        elif op==33:
            a=b()<<8|b();v=b()<<8|b();e=b()<<8|b();c.vc=c.bc=1;c.vp=c.v0+v;c.bp=c.b0+e;c.p=c.p0+a;c.loops+=1
        elif op==34:c.ea=b()
        elif op==35:n=b();c.d9=(s.rand(n)+b())&255
        elif op==36:n=b();c.dc=(s.rand(n)+b())&255
        elif op==37:n=b();c.pan=(s.rand(n)+b())&255
        elif op==38:c.dc=b()
        elif op==39:s.link=getattr(s,"link",[]);s.link.append((getattr(s,"f",0),w()))
        elif op==40:c.bend=c.b90*c.b90;c.br=b()/64
        elif op==41:c.f4=b()
        elif op==42:c.p+=1
        else:raise Exception("cmd %x at %x"%(op+128,c.p))
    def note(s,c):
        d=s.d;n0=0
        while c.p is not None and d[c.p]>=0x80:
            op=d[c.p];c.p+=1;s.cmd(c,op-0x80);n0+=1
            if n0>5000:raise Exception("runaway")
        if c.p is None:
            c.ph=-1.;c.act=0;c.on=0;c.pend=None;return
        c.from_=c.cur;n=d[c.p];c.p+=1
        if c.f2:c.db=d[c.p];c.p+=1
        else:c.db=c.f3
        def ln():
            v=d[c.p];c.p+=1
            if v&128:v=(v&127)<<8|d[c.p];c.p+=1
            return v
        if c.cc:
            if c.d7:c.d7=0;c.len=ln()
            else:c.len=c.cc
        else:c.len=ln()
        c.vtk=0;c.f1=0;c.st=c.end;c.f0=c.ef;c.end+=c.len<<8
        if n==0x60:
            if c.e3<4:c.e3=4;c.e5=1;c.rel=c.t;c.ed=c.e4
            return
        if c.dr:
            q=s.drum+[0][0];q=struct.unpack(">I",d[s.drum+4*(c.dr-1):s.drum+4*(c.dr-1)+4])[0]+4*n;c.ce=d[q];c.pan=d[q+2]>>1;s.envset(c,d[s.envt+7*d[q+1]:s.envt+7*d[q+1]+7]);n=d[q+3]
        if not c.f6:
            c.rel=(1<<61) if c.len==0x7fff else c.st+(c.d2<<8) if c.d2 else c.end-(c.d4<<8);c.e3=1;c.e4=c.e0;c.e5=c.df
        if c.f4:c.f9=0;c.fa=c.pan&0x40;c.bz=c.st
        if not c.f7:c.act=1;c.ph=0.;c.wave=c.ce;c.fresh=1
        c.tgt=n+(s.bank.det[c.ce] if c.ce<s.bank.n else 0)+(0 if c.da else S8(c.d9));c.da=0 if 0 else c.da
        s.ev.append((s.f,c.i,n,c.ce,c.db,c.len))
    def env(s,c):
        if c.rel<c.t and c.e3<4:c.e3=4;c.e5=1;c.ed=c.e4
        c.e5=c.e5-1&255
        if c.e5:return
        c.e5=c.df
        if c.e3==1:
            v=((c.t-c.st>>8)*c.k84)>>10
            if v<c.e6:c.e4=c.e0+int(c.sl[0]*v)&255
            else:c.e4=c.e1;c.e3=2
        elif c.e3==2:
            v=(((c.t-c.st>>8)-c.e6)*c.k84)>>10
            if v<c.e7:c.e4=c.e1+int(c.sl[1]*v)&255
            else:c.e3=3;c.e4=c.e2
        elif c.e3==4:
            v=((c.t-c.rel>>8)*c.k84)>>10
            if v<c.e8:c.e4=c.ed-int(c.sl[2]*v*c.ed)&255
            else:c.e3=5;c.e4=0
    def tick(s,out,pos):
        d=s.d
        for c in s.ch:
            if not c.on:continue
            if c.k84==0:c.k84=0x400
            c.t+=c.rate;c.fresh=0
            if c.len!=0x7fff:
                while c.on and c.end<c.t:s.note(c)
            if not c.on:continue
            if c.vp:
                while c.vt<c.t:
                    c.vc=c.vc-1&0xffff;c.vt+=256
                    if c.vc==0:
                        v=d[c.vp];c.vp+=1
                        if v<128:c.dc=v;c.vc=1
                        else:
                            c.dc=v&127;v=d[c.vp];c.vp+=1
                            if v<128:c.vc=v+2
                            else:c.vc=((v&127)<<8)+2+d[c.vp];c.vp+=1
            if c.bp:
                while c.bt<c.t:
                    c.bc=c.bc-1&0xffff;c.bt+=256
                    if c.bc==0:
                        v=d[c.bp];c.bp+=1
                        if v<128:c.b90=float(v-64);c.bend=c.b90*c.br;c.bc=1
                        else:
                            c.b90=float((v&127)-64);c.bend=c.b90*c.br;v=d[c.bp];c.bp+=1
                            if v<128:c.bc=v+2
                            else:c.bc=((v&127)<<8)+2+d[c.bp];c.bp+=1
            if c.e3:s.env(c)
            if c.f4:
                while c.bz<c.t:
                    a=c.f9+c.f4;c.bz+=256
                    if a<64:c.f9=a;continue
                    k=a>>6;c.f9=a&63
                    if c.fa:
                        c.pan-=k
                        if c.pan<=0:c.pan=0;c.fa=0
                    else:
                        c.pan+=k
                        if c.pan>=128:c.pan=127;c.fa=1
            f=c.p44
            ca=c.t0ca if hasattr(c,"t0ca") else 0
            if c.f5:
                k=ca-c.d6
                if k>0:c.vib=math.sin(k*c.fc)*c.dep
                f+=c.vib if k>0 or 1 else 0
            if c.ee:
                c.f0=c.f0-1&255
                if c.f0==0:
                    if c.f1==0:c.f1=c.f8;c.f0=c.ee
                    else:c.f1=0;c.f0=c.ef
                f+=S8(c.f1)
            p=c.tgt
            if c.d8 and c.d8>=ca:p=c.from_+(p-c.from_)/c.d8*ca
            c.cur=p
            x=2**((p+f+c.bend)/12);x=2. if x>2 else x
            if 2**((p+f+c.bend)/12)>2:c.db=0
            c.step=x;v=(c.dc*c.e4*c.db*0x80)>>13;v=min(v,0x7fff);c.amp=v
            c.t0ca=(c.t-c.st)>>8&0xffff
            if c.act and c.wave is not None and c.wave<s.bank.n and c.ph>=0:
                a=min(c.pan,127)/127*math.pi/2;l,r=v/32768*math.cos(a),v/32768*math.sin(a);l0,r0=(l,r) if c.fresh and 0 else c.lv
                pcm,L=s.bank.w[c.wave]
                if out is not None:c.ph=mix(out,pos,TICK,pcm,L[0] if L else 0,L[1] if L else 0,bool(L),c.ph,x,l0,l,r0,r)
                c.lv=(l,r)
    f=0
    def render(s,maxs=240,loops=2,fade=6):
        n=int(maxs*60);out=np.zeros((n*TICK,2),np.float64);stop=None
        for f in range(n):
            s.f=f;s.tick(out,f*TICK);a=[c for c in s.ch if c.on]
            if not a:
                q=out[:(f+1)*TICK];return q,False
            if stop is None and a and all(c.loops>=loops for c in a):stop=f+fade*60
            if stop is not None and f>=stop:break
        out=out[:(f+1)*TICK];k=min(len(out),fade*RATE);out[-k:]*=np.linspace(1,0,k)[:,None];return out,True
