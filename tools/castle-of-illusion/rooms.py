"""draw every room straight from the ROM data (no emulator)"""
import numpy as np
from PIL import Image
from fmt import *
LV=np.array([0,85,170,255],"u1")
def pal(b):b=np.frombuffer(bytes(b),"u1");return np.stack([LV[b&3],LV[b>>2&3],LV[b>>4&3]],-1)
def tiles(b):
    b=np.frombuffer(bytes(b[:len(b)//32*32]),"u1").reshape(-1,8,4);b=np.unpackbits(b,axis=2).reshape(-1,8,4,8);return b[:,:,0]|b[:,:,1]<<1|b[:,:,2]<<2|b[:,:,3]<<3
PATCH=0x1be9
def patches(L,A,boss=False):
    if boss:p=0x2293 if L==9 else 0x2272+11*L
    elif L==7 or L<3:p=w(PATCH+2*L)+11*A
    else:p=w(PATCH+2*L) if L<9 else 0x2293
    return dict(v900=w(p),a=w(p+2),v4900=w(p+4),dst=w(p+6),len=w(p+8),bank=ROM[p+10],p=p)
def vram(L,A,boss=False,full=False):
    v=bytearray(0x4000);lv=LEV[L];b=lv["bank"];d,_=rle(phys(b,lv["tiles"]),4);o=0x18c0 if L==9 else 0x2000;v[o:o+len(d)]=d;P=patches(L,A,boss)
    pb=P["bank"]
    if P["v900"]:d,_=rle(phys(pb,P["v900"]),4);v[0x900:0x900+len(d)]=d
    return v,P
def blocks(L):
    lv=LEV[L];d,_=rle(phys(lv["bank"],lv["blocks"]),2);return np.frombuffer(d,"<u2").reshape(-1,4) if len(d)%8==0 else np.frombuffer(d[:len(d)//8*8],"<u2").reshape(-1,4)
def blkpix(v,bl,pl):
    T=tiles(v);o=np.zeros((len(bl),16,16,3),"u1")
    for i,b in enumerate(bl):
        for k,e in enumerate(b):
            t=T[e&511]
            if e&512:t=t[:,::-1]
            if e&1024:t=t[::-1]
            o[i,(k>>1)*8:(k>>1)*8+8,(k&1)*8:(k&1)*8+8]=pl[t+(16 if e&2048 else 0)]
    return o
def room(L,A,boss=False,v=None,pl=None):
    if v is None:v,_=vram(L,A,boss)
    lv=LEV[L]
    if pl is None:pl=pal(ROM[phys(lv["bank"],lv["pal"]):][:32]) 
    bp=blkpix(v,blocks(L),pl);_,m,_=roommap(L,A);m=np.frombuffer(m,"u1").reshape(-1,12).T
    im=np.zeros((192,m.shape[1]*16,3),"u1")
    for y in range(12):
        for x in range(m.shape[1]):
            k=m[y,x]&0x7f
            if k<len(bp):im[y*16:y*16+16,x*16:x*16+16]=bp[k]
    return im,m,bp
if __name__=="__main__":
    for L in range(10):print(L,hex(w(PATCH+2*L)),len(blocks(L)),[{k:hex(x) for k,x in patches(L,A).items()} for A in range(NR[L])][:3])
    r=[room(9,0,False)[0],room(9,0,True)[0],room(0,0)[0][:,:768],room(9,1)[0]]
    o=np.zeros((192*4,768,3),"u1")
    for i,a in enumerate(r):o[192*i:192*i+192,:a.shape[1]]=a[:,:768]
    Image.fromarray(o).save("l9.png")
