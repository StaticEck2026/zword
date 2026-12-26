from visit import *
import ctypes,struct,wave,json,sys
P=ctypes.CDLL("./libpsg.so")
RATE=44100;CLK=3546893;FPS=CLK/(313*228);SPF=RATE/FPS   # the European machine: 49.70 pictures a second
def frames(num,limit):
    s=boot();r=s.ram;r[2]=0
    # a clean driver: call its own reset routine, then ask for the sound
    s.map[3]=2 if s.map[3]!=2 else s.map[3]
    s.l.call(0x841a,0,0,0,0,0,0,10**6);s.psg()
    r[0x1c04]=num;out=[];seen={};loop=None;act=0
    for f in range(limit):
        n=s.l.call(0x8000,0,0,0,0,0,0,10**6)
        if n<0:raise SystemExit("driver hangs %02x"%num)
        out.append([int(q["v"]) for q in s.psg()])
        st=bytes(r[0x1c00:0x1d60])
        on=any(r[0x1c40+48*i]&0x80 for i in range(6))
        if f>2 and not on:out+=[[]]*20;break
        if st in seen:loop=(seen[st],f);break
        seen[st]=f
    return out,loop
def vgm(fr,loop,name):
    d=bytearray();lo=0;t=0;tl=0;ts=[]
    for i,f in enumerate(fr):
        if loop and i==loop[0]+1:lo=len(d);tl=t
        for v in f:d+=bytes([0x50,v])
        n=round((i+1)*SPF)-t;t+=n;d+=b"\x61"+struct.pack("<H",n)
    d+=b"\x66";h=bytearray(0x40);h[0:4]=b"Vgm "
    struct.pack_into("<I",h,8,0x150);struct.pack_into("<I",h,0xc,CLK);struct.pack_into("<I",h,0x18,t)
    if loop:struct.pack_into("<I",h,0x1c,0x40+lo-0x1c);struct.pack_into("<I",h,0x20,t-tl)
    struct.pack_into("<I",h,0x24,50);struct.pack_into("<HBB",h,0x28,9,16,0);struct.pack_into("<I",h,0x34,0xc)
    t="".join(x+"\0" for x in(name,"","Asterix","","Sega Master System","","","","1991","",""));g=t.encode("utf-16le");tag=b"Gd3 "+struct.pack("<II",0x100,len(g))+g
    struct.pack_into("<I",h,0x14,0x40+len(d)-0x14);o=h+d+tag;struct.pack_into("<I",o,4,len(o)-4);return bytes(o)
def wav(fr,loop,path,loops=2):
    fr=list(fr)
    if loop:
        a,b=loop;body=fr[a+1:b+1];fr=fr[:b+1]+body*(loops-1);fade=250;fr+=(body*(fade//len(body)+1))[:fade]
    P.reset();ph=ctypes.c_double(0);P.gen.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.c_double,ctypes.c_double];E=[round(i*SPF) for i in range(len(fr)+1)];o=np.zeros(E[-1],"<i2")
    for i,f in enumerate(fr):
        for v in f:P.wr(v)
        P.gen(o[E[i]:].ctypes.data,E[i+1]-E[i],ctypes.byref(ph),float(CLK),44100.0)
    if loop:n=round(SPF*250);o[-n:]=(o[-n:]*np.linspace(1,0,n)).astype("<i2")
    with wave.open(path,"wb") as W:W.setnchannels(1);W.setsampwidth(2);W.setframerate(RATE);W.writeframes(o.tobytes())
    return len(o)/RATE,int(np.abs(o.astype(int)).max())
if __name__=="__main__":
    for n in [int(a,16) for a in sys.argv[1:]]:
        fr,lp=frames(n,50*1800);print("S %02x frames %d loop %s writes %d"%(n,len(fr),lp,sum(map(len,fr))))
        if n==0x81:print("S",[["%02x"%v for v in f] for f in fr[:6]])
