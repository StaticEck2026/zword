from sms import *
w=lambda p:ROM[p]|ROM[p+1]<<8
def tiles(vram,cram,pal=0,n=512,base=0):
    v=np.asarray(vram[base:base+n*32]).reshape(n,8,4);b=np.unpackbits(v,axis=2).reshape(n,8,4,8);px=(b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3);return px
def rgbpal(cram):c=np.asarray(cram).astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("u1")
starts=[]
for i in range(32):
    p=w(0x20bc+2*i);starts.append((i,[hex(x) for x in ROM[p:p+9]]))
MT=[w(0x1d01+2*i) for i in range(11)]
nar=[(MT[i+1]-MT[i])//2 for i in range(10)]+[0]
_base=None
def boot():
    global _base
    s=SMS()
    if _base is None:
        for i in range(20):s.run(120,B1 if i>8 and i%2 else 0)
        _base=s.save()
    s.load(_base);return s
def loadroom(s,L,A):
    c=lambda a:s.l.call(a,0,0,0,0,0xc200,0xc200,20000000)
    s.ram[0x6d]=L;r=[c(0x14fe)];s.ram[0x90]=A;s.ram[0xab]=s.ram[0xac]=0;r+=[c(0x1520),c(0x191b),c(0x1b64),c(0x1b84)]
    s.l.call(0x1b84,0,0,0,0,0,0,10**6)
    bank=int(s.ram[0xaa])
    # the patches are read from the bank in C0AA
    import ctypes
    s.ram[0x1fff]=bank;s.map[3]=bank
    for a in(0x1bc0,0x1bcc,0x1bd9):r.append(c(a))
    return r
def roompic(s,cols=None):
    m=s.ram[0xa00:0x1000].reshape(-1,12);mt=s.ram[0x1000:0x1400].reshape(-1,4,2);t=tiles(s.vram,s.cram)
    m=m[:cols] if cols else m;H=m.shape[1]*16;W=m.shape[0]*16;o=np.zeros((H,W),int)
    for x in range(m.shape[0]):
        for y in range(12):
            b=mt[m[x,y]&127]
            for k in range(4):
                lo,hi=int(b[k,0]),int(b[k,1]);g=t[lo|(hi&1)<<8]
                if hi&2:g=g[:,::-1]
                if hi&4:g=g[::-1]
                o[y*16+(k>>1)*8:y*16+(k>>1)*8+8,x*16+(k&1)*8:x*16+(k&1)*8+8]=g+(16 if hi&8 else 0)
    pal=rgbpal(s.ram[0x40:0x60]);return Image.fromarray(pal[o])
if __name__=="__main__":
    for x in starts:print(x)
    print(nar)
    s=boot();b=s.save()
    for L in range(9):
        for A in range(nar[L]):
            s.load(b);r=loadroom(s,L,A);im=roompic(s);im.save(f"room_{L}_{A}.png");n=[w for w in r];print(L,A,r,hex(w(0x1d01+2*L)),"map",hex(w(MT[L]+2*A)),"bank",s.ram[0x9e],s.ram[0xa0:0xab].tobytes().hex())
