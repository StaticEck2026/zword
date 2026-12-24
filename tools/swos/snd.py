# plays the game's songs and effects with its own 68000 player code; the four sound channels are modelled here
import machine68k as mk,struct,numpy as np,sys
PROG=open("un/SWOS2","rb").read();CLK=3546895.0;FPS=3546895.0*2/ (227*2*313) if 0 else 49.9204;SR=44100
class Player:
    def __init__(s,sng,ins):
        s.m=mk.Machine(mk.CPUType.M68000,16384);s.mem=s.m.mem;s.cpu=s.m.cpu
        s.mem.w_block(0x100000,PROG);s.mem.w_block(0x3000,b"\x60\xfe")
        s.a0,s.a1=0x8ca5a,0x20000;s.ins=ins
        s.mem.w_block(s.a0,sng);s.mem.w_block(s.a1,ins)
        s.log=[]
        s.mem.set_trace_func(s.tr);s.mem.set_trace_mode(0)
        s.call(0x107460);s.call(0x10744c,a0=s.a0,a1=s.a1);s.call(0x10745c,d0=0xffff,d1=0x40)
        s.ch=[dict(lc=0,ln=1,per=300,vol=0,on=0,pos=0.0,b=0,n=0) for _ in range(4)];s.used=set()
    def tr(s,*a):
        s.log.append(a)
    def call(s,pc,**r):
        c=s.cpu
        for k,v in r.items():c.w_reg(getattr(mk.Register,k.upper()),v)
        sp=0x2f00;s.mem.w32(sp-4,0x3000);c.w_sr(0x2700);c.w_sp(sp-4);c.w_reg(mk.Register.A7,sp-4);c.w_pc(pc)
        for _ in range(4000):
            c.execute(2000)
            if c.r_pc() in(0x3000,0x3002):return
        raise Exception("no return pc=%x"%c.r_pc())
    def tick(s):
        s.log.clear();s.mem.set_trace_mode(1);s.call(0x107448);s.mem.set_trace_mode(0)
        for m,w,a,v in s.log:
            if m!="W" or not 0xdff000<=a<0xdff200:continue
            if w==2:s.reg(a,v>>16);s.reg(a+2,v&0xffff)
            else:s.reg(a,v)
    def reg(s,a,v):
        r=a&0x1ff
        if r==0x96:
            for i in range(4):
                if v>>i&1:
                    c=s.ch[i];on=v>>15
                    if on and not c["on"]:c.update(b=c["lc"],n=max(1,c["ln"])*2,pos=0.0);s.used.add(i)
                    c["on"]=on
        elif 0xa0<=r<0xe0:
            c=s.ch[(r-0xa0)>>4];k=r&15
            if k==0:c["lc"]=(v<<16)|c["lc"]&0xffff
            elif k==2:c["lc"]=c["lc"]&0xffff0000|v
            elif k==4:c["ln"]=v or 65536
            elif k==6:c["per"]=max(124,v)
            elif k==8:c["vol"]=64 if v&64 else v&63
    def mix(s,n):
        """n output samples per channel, as floats; the sample restarts from the latched address when it ends"""
        out=np.zeros((4,n))
        for i,c in enumerate(s.ch):
            if not c["on"]:continue
            step=CLK/c["per"]/SR;k=0
            while k<n:
                m=min(n-k,int(np.ceil((c["n"]-c["pos"])/step)));
                if m>0:
                    ix=(c["pos"]+step*np.arange(m)).astype(int);b=np.frombuffer(s.mem.r_block(c["b"],c["n"]+2),np.int8)
                    out[i,k:k+m]=b[ix]*(c["vol"]/64/128);c["pos"]+=step*m;k+=m
                if c["pos"]>=c["n"]:
                    c["pos"]-=c["n"];c["b"],c["n"]=c["lc"],max(1,c["ln"])*2
                    if c["pos"]>=c["n"]:c["pos"]=0.0
        return out
    def state(s):return bytes(s.mem.r_block(0x107f08,0x1081f6-0x107f08))
def stereo(o):  # Amiga: channels 1 and 4 left, 2 and 3 right; softened a little for headphones
    l,r=o[0]+o[3],o[1]+o[2];return np.stack([l*.8+r*.2,r*.8+l*.2],1)*.5
def save(name,x):
    import wave
    w=wave.open(name,"wb");w.setnchannels(x.shape[1] if x.ndim>1 else 1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes());w.close()
