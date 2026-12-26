from visit import *
import hashlib,sys
def still(s,n,pre,pad=lambda f:0,hold=30,stop=lambda s:False,keep=None):
    seen=set();last=None;c=0;o=[]
    for f in range(n):
        s.fast(1,pad(f)) if c!=hold-1 else s.run(1,pad(f),True)
        h=hashlib.md5(bytes(s.vram[0x3800:0x3f00])+bytes(s.cram)+bytes(s.vr[8:10])).digest()
        c=c+1 if h==last else 0;last=h
        if c==hold and h not in seen and max(s.cram)>=30:
            seen.add(h);s.run(1,pad(f),True);im=s.img()
            if im.getcolors(1) is None:o.append((pre,f,im))
        if stop(s):break
    return o
if __name__=="__main__":
    j=int(sys.argv[1]);O=[]
    if j==0:
        s=SMS();O+=still(s,9000,"start")
        s=SMS();O+=still(s,3000,"title",lambda f:B1 if f>300 and f%90<4 else 0,20)
    s=boot() if j else s;b=s.save();R=s.ram
    if j==1:
        for L in(0,1):
            for W in range(8):
                s.load(b);R[0xb8]=L;R[0x90]=W;R[0x91]=0;R[0x60]=4;O+=still(s,700,"map L%d W%d"%(L,W),stop=lambda s:R[0x60] not in(4,5))
    if j==2:
        for st in(6,7,8,10,12,13,16):
            for L in(0,1):
                s.load(b);R[0xb8]=L;R[0x8f]=1;R[0x60]=st;O+=still(s,2500 if st in(12,13) else 900,"state%d L%d"%(st,L),stop=lambda s:R[0x60] in(0,3) or R[0x60]==1 and st not in(12,13))
    print(j,[(a,f) for a,f,i in O]);C=Image.new("RGB",(6*260,(len(O)+5)//6*208));D=__import__("PIL.ImageDraw").ImageDraw.Draw(C)
    for i,(a,f,im) in enumerate(O):C.paste(im.resize((256,192)),(i%6*260,i//6*208+12));D.text((i%6*260,i//6*208),"%s %d"%(a,f))
    C.save("sh%d.png"%j)
