from fmt import *
out=[];a=0x200
while a<N-16:
    p,q=L(a),L(a+4);ok=None
    if 10<=q<0x12000 and (p==0xffffffff or q-p in(0x20,0x40,0x80)):
        n=W(a+8);m=(p if p!=0xffffffff else q)
        try:
            if n<0x8000 and n:ok=(10+n*32==m or 0<=m-10-n*32<=2) and ("raw",n)
            elif n>0x8000:
                d,e=unpack(a+8);ok=len(d)==(n&0x7fff)*32 and 0<=a+m-e<=2 and ("packed",n&0x7fff)
        except Exception as x:ok=None
    if ok:
        b=a+q;w,h=W(b),W(b+2);kind="map" if w and w<=128 and h and h<=256 and h*w*2+b+4<=N else "frames"
        e=b+4+w*h*2 if kind=="map" else b
        out.append((a,p,q,*ok,kind,w,h,e));a=b if kind!="map" else e
    else:a+=2
if __name__=="__main__":
    for x in out:print("%06x"%x[0],"pal" if x[1]!=0xffffffff else "-  ",*x[3:8],"end %x"%x[8],W(x[0]+x[2]))
