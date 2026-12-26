import sys;sys.path[:0]=["../w"]
from lev import *
import collections
rooms=[tuple(map(int,l.split())) for l in open("../hd2/rooms.txt")]
def kinds(W,r):return (blocks(W,r)>>13&7).astype("u1")
def used(W,r):
    c=collections.Counter();R=collections.defaultdict(set)
    for w_,A,q,*_ in rooms:
        if (w_,q)==(W,r):
            for b,n in zip(*np.unique(np.frombuffer(mapof(W,A),"u1")&127,return_counts=True)):c[int(b)]+=int(n);R[int(b)].add(A)
    return c,R
def sheet(W,r,out,cols=20):
    c,R=used(W,r);o,bad=blkpix(W,r);col,_=tset(W,r);pal=rgb(col+col);K=kinds(W,r);B_=sorted(c);h=-(-len(B_)//cols)
    im=Image.new("RGB",(cols*76,h*84),(60,0,60));d=ImageDraw.Draw(im)
    for i,b in enumerate(B_):
        x,y=i%cols*76,i//cols*84;im.paste(Image.fromarray(pal[o[b]]).resize((64,64),0),(x+4,y+2));d.text((x+4,y+68),"%d  %s"%(b,"".join(map(str,K[b])) if K[b].any() else "."),fill="white")
    im.save(out);return im.size
if __name__=="__main__":
    for W in range(1,9):
        for r in range(nstyles(W)):
            if (W,r) in((3,3),(6,3)):continue
            print(W,r,sheet(W,r,"../hd2/b%d_%d.png"%(W,r)))
