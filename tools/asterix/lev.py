# the rooms as pictures, straight from the ROM
from rooms import *
from PIL import Image,ImageDraw
def tiles(b):
    b=np.unpackbits(np.frombuffer(bytes(b),"u1")[:len(b)//32*32].reshape(-1,8,4),axis=2).reshape(-1,8,4,8);return b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3
def rgb(c):c=np.frombuffer(bytes(c),"u1").astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("u1")
STS=[w(0x27d0+2*W) for W in range(9)]
def style(W,r):
    p=STS[W]+7*r;b=ROM[p];return b,w(p+1),w(p+3),w(p+5)      # bank, colours, packed tiles, blocks
NST=[2,3,2,3,2,3,3,1,1]
def nstyles(W):return (min([x for x in STS if x>STS[W]] or [0x288a])-STS[W])//7
from functools import lru_cache
@lru_cache(None)
def tset(W,r):
    b,pal,tl,bl=style(W,r);t=unpack(B(b,tl));return ROM[B(b,pal):B(b,pal)+16],t
def rle(p,planes=4):
    """0x625: each bit plane by itself; a byte 1..127: repeat the next byte, 128+n: n bytes as they are, 0: end"""
    P=[]
    for k in range(planes):
        o=bytearray()
        while 1:
            c=ROM[p];p+=1
            if c==0:break
            n=c&127
            if c&128:o+=ROM[p:p+n];p+=n
            else:o+=ROM[p:p+1]*n;p+=1
        P.append(o)
    n=max(map(len,P));a=np.zeros((n,planes),"u1")
    for k,o in enumerate(P):a[:len(o),k]=np.frombuffer(bytes(o),"u1")
    return a.tobytes(),p
def unpack(p):return rle(p)[0]
def blocks(W,r,n=128):
    b,pal,tl,bl=style(W,r);return np.frombuffer(ROM[B(b,bl):B(b,bl)+8*n],"<u2").reshape(-1,4)
def blkpix(W,r,n=128):
    c,t=tset(W,r);T=np.zeros((512,8,8),"u1");x=tiles(t);T[256:256+len(x)]=x[:256];bl=blocks(W,r,n);o=np.zeros((n,16,16),"u1");bad=[]
    for i,b in enumerate(bl):
        for k,e in enumerate(b):
            e=int(e);g=T[e&511]
            if (e&511)>=256+len(x) or e&511<256:bad.append(i)
            if e&0x200:g=g[:,::-1]
            if e&0x400:g=g[::-1]
            o[i,(k>>1)*8:(k>>1)*8+8,(k&1)*8:(k&1)*8+8]=g+(16 if e&0x800 else 0)
    return o,sorted(set(bad))
def room(W,A,r=None):
    r=rnd_of(W,A) if r is None else r;m=np.frombuffer(mapof(W,A),"u1");m=m[:len(m)//10*10].reshape(-1,10).T
    o,bad=blkpix(W,r);c,_=tset(W,r);pal=rgb(c+c);n=m&127
    im=o[n].transpose(0,2,1,3).reshape(160,-1);return pal[im],m,sorted(set(bad)&set(np.unique(n).tolist()))
if __name__=="__main__":
    import inspect
    print([nstyles(W) for W in range(9)])
    for W in range(9):
        rows=[]
        for A in range(NR[W]):
            im,m,bad=room(W,A);rows.append(im);print(W,A,rnd_of(W,A),m.shape,"bad",bad[:9],end="; ")
        H=len(rows)*82;C=Image.new("RGB",(1160,H))
        for i,x in enumerate(rows):C.paste(Image.fromarray(x).resize((x.shape[1]//2,80)),(0,i*82))
        C.save("lev%d.png"%W);print()
