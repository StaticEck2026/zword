import struct
d=open("in/lionking/LIONKING.EXE","rb").read()
p=0;le=None
import re
for m in re.finditer(b"LE\0\0\0\0\0\0",d):
    b=m.start()
    if struct.unpack_from("<H",d,b+8)[0] in(1,2,3,4): le=b;break
H=lambda o:struct.unpack_from("<I",d,le+o)[0]
# base of the bound exe: MZ whose e_lfanew points at LE
mz=[i.start() for i in re.finditer(b"MZ",d) if i.start()+0x40<len(d) and i.start()+struct.unpack_from("<I",d,i.start()+0x3c)[0]==le]
base=mz[0] if mz else 0
npages,eipo,eip,espo,esp,psz,last=[H(x) for x in(0x14,0x18,0x1c,0x20,0x24,0x28,0x2c)]
ot,on,pm=H(0x40),H(0x44),H(0x48);fpt,frt=H(0x68),H(0x6c);dp=H(0x80)
objs=[]
for i in range(on):
    vs,rb,fl,pi,pc,_=struct.unpack_from("<6I",d,le+ot+i*24);objs.append([vs,rb,fl,pi,pc])
mem={}
imgs=[]
for vs,rb,fl,pi,pc in objs:
    im=bytearray((vs+4095)//4096*4096)
    for k in range(pc):
        pg=pi+k;src=base+dp+(pg-1)*psz;n=last if pg==npages else psz
        im[k*psz:k*psz+n]=d[src:src+n]
    imgs.append(im)
fix=[]
for oi,(vs,rb,fl,pi,pc) in enumerate(objs):
    for k in range(pc):
        a,b=struct.unpack_from("<II",d,le+fpt+(pi+k-1)*4);q=le+frt+a;e=le+frt+b
        while q<e:
            st,fg=d[q],d[q+1];q+=2;so=[]
            if st&0x20: cnt=d[q];q+=1
            else: so=[struct.unpack_from("<h",d,q)[0]];q+=2
            assert fg&3==0,(hex(fg))
            if fg&0x40: ob=struct.unpack_from("<H",d,q)[0];q+=2
            else: ob=d[q];q+=1
            t=0
            if st&15!=2:
                if fg&0x10: t=struct.unpack_from("<I",d,q)[0];q+=4
                else: t=struct.unpack_from("<H",d,q)[0];q+=2
            if st&0x20: so=list(struct.unpack_from("<%dh"%cnt,d,q));q+=2*cnt
            for s in so:
                at=k*psz+s;v=objs[ob-1][1]+t
                if st&15==7 and 0<=at<len(imgs[oi])-3: struct.pack_into("<I",imgs[oi],at,v);fix.append((rb+at,v))
                elif st&15==8: struct.pack_into("<I",imgs[oi],at,(v-(rb+at+4))&0xffffffff)
def rd(a,n):
    for (vs,rb,*_),im in zip(objs,imgs):
        if rb<=a<rb+len(im): return bytes(im[a-rb:a-rb+n])
    return b""
entry=objs[eipo-1][1]+eip
if __name__=="__main__":
    print("LE",hex(le),"base",hex(base),"pages",npages,"entry",hex(entry))
    for o in objs: print([hex(x) for x in o])
    print("fixups",len(fix))
    for i,im in enumerate(imgs): open(f"obj{i+1}.bin","wb").write(im)
