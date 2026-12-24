import struct,sys,itertools
d=open("in/lionking/LIONKING.EPF","rb").read(); fat,=struct.unpack_from("<I",d,4); n,=struct.unpack_from("<H",d,9)
E=[];p=fat;o=11
for i in range(n):
    nm=d[p:p+13].split(b"\0")[0].decode(); c=d[p+13]; cs,ds=struct.unpack_from("<II",d,p+14); p+=22; E.append((nm,c,d[o:o+cs],ds)); o+=cs
def lzw(s,ds,msb,first,late,mode):
    r=bytearray();bits=nb=p=0;w=9;tab=[bytes([i]) for i in range(256)]+[b""]*(first-256);prev=None
    while len(r)<=ds:
        while nb<w:
            if p>=len(s): return bytes(r)
            if msb: bits=(bits<<8)|s[p]
            else: bits|=s[p]<<nb
            p+=1;nb+=8
        if msb: c=(bits>>(nb-w))&((1<<w)-1);nb-=w;bits&=(1<<nb)-1
        else: c=bits&((1<<w)-1);bits>>=w;nb-=w
        top=(1<<w)-1
        if mode==0:      # top = eof, top-1 = reset (or grow)
            if c==top: return bytes(r)
            if c==top-1: tab=tab[:first];prev=None;continue
        elif mode==1:    # 256 eof 257 reset
            if c==256: return bytes(r)
            if c==257: tab=tab[:first];w=9;prev=None;continue
        elif mode==2:    # 256 end 257 grow 258 reset
            if c==256: return bytes(r)
            if c==257: w+=1;continue
            if c==258: tab=tab[:first];w=9;prev=None;continue
        elif mode==3:
            if c==top: w=9;tab=tab[:first];prev=None;continue
            if c==top-1: return bytes(r)
        if prev is None: e=tab[c] if c<len(tab) else b"?"
        else:
            if c>len(tab): raise ValueError(len(r))
            e=tab[c] if c<len(tab) else prev+prev[:1]
            if len(tab)<(1<<14): tab.append(prev+e[:1])
        r+=e;prev=e
        if mode!=2 and len(tab)+late>=(1<<w) and w<14:w+=1
    return bytes(r)
if __name__=="__main__":
    T=[e for e in E if e[1]][:12]
    for msb,first,late,mode in itertools.product((1,0),(256,257,258,259),(-1,0,1,2,3),(0,1,2,3)):
        ok=0;best=0
        for nm,c,s,ds in T:
            try:r=lzw(s,ds,msb,first,late,mode);ok+=len(r)==ds
            except ValueError as e: best=max(best,e.args[0])
        if ok>1: print(msb,first,late,mode,"ok",ok,"of",len(T))
    print({c for _,c,_,_ in E},len(T))
