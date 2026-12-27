"""The rooms of the Castle for the painting tools: maps (the 10 rows that are seen), blocks, colours."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[1:1]=[HERE+"/..",HERE+"/../../asterix/hd2",HERE+"/../../asterix/hd"]
import numpy as np,collections
from PIL import Image,ImageDraw
import rooms as RM,fmt
from fmt import ROM,LEV,NR,phys
rooms=[(L,A) for L in range(10) for A in range(NR[L])]
_m={}
def full(L,A):
    if (L,A) not in _m:_m[L,A]=np.frombuffer(fmt.roommap(L,A)[1],"u1")
    return _m[L,A]
def mapof(L,A):return (full(L,A).reshape(-1,12)[:,:10]&127).tobytes()
def rgb(c):
    c=np.frombuffer(bytes(c),"u1").astype(int);return np.stack([(c&3)*85,(c>>2&3)*85,(c>>4&3)*85],1).astype("u1")
def tset(L,r):lv=LEV[L];return ROM[phys(lv["bank"],lv["pal"]):][:16],None
def pal32(L):lv=LEV[L];return ROM[phys(lv["bank"],lv["pal"]):][:32]
def blocks(L,r=0):
    b=RM.blocks(L);o=np.zeros((128,4),"<u2");o[:min(128,len(b))]=b[:128];return o
def kinds(L,r=0):return (blocks(L)>>13&7).astype("u1")
STYLEROOM={}                                              # which room's tiles a style is drawn with
def blkpix(L,r):
    "colour numbers (0..15; blocks in the figures' colours +16) of every block"
    A=STYLEROOM.get((L,r),0);v,_=RM.vram(L,A,r>=10);T=RM.tiles(v);o=np.zeros((128,16,16),"u1")
    for i,b in enumerate(blocks(L)):
        for k,e in enumerate(b):
            t=T[e&511]
            if e&512:t=t[:,::-1]
            if e&1024:t=t[::-1]
            o[i,(k>>1)*8:(k>>1)*8+8,(k&1)*8:(k&1)*8+8]=t+(16 if e&2048 else 0)
    return o,None
def used(L,As=None):
    c=collections.Counter()
    for l,A in rooms:
        if l==L and (As is None or A in As):
            for b,n in zip(*np.unique(np.frombuffer(mapof(l,A),"u1"),return_counts=True)):c[int(b)]+=int(n)
    return c
def sheet(L,r,out,cols=20,As=None):
    c=used(L,As);o,_=blkpix(L,r);pal=rgb(pal32(L));K=kinds(L);B_=sorted(c);h=-(-len(B_)//cols);im=Image.new("RGB",(cols*76,h*84),(60,0,60));d=ImageDraw.Draw(im)
    for i,b in enumerate(B_):
        x,y=i%cols*76,i//cols*84;im.paste(Image.fromarray(pal[o[b]]).resize((64,64),0),(x+4,y+2));d.text((x+4,y+68),"%d %s"%(b,"".join(map(str,K[b])) if K[b].any() else "."),fill="white")
    im.save(out);print(out,im.size,len(B_))
if __name__=="__main__":
    for L in range(10):sheet(L,0,"b%d.png"%L)
