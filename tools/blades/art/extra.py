"""the scenes seen close: chapter 6 the shot, 7 the fight (picture, what, over, seats), 8 their figures, 9 the people of the fight"""
from near import *
ORDER2="stand cheer fist clap cap".split()
def add(CH,u16,fig):
    KEY=".hsctdemwag"
    for ch,(o,w,L) in((6,front()),(7,ring())):CH[ch]=u16(W2,H2)+o.tobytes()+w.tobytes()+u16(len(L))+b"".join(u16(x,y)+bytes([h,s,c,k]) for x,y,h,s,c,k in L)
    A={n:fighter(n) for n in BOX};A.update({n:goalie(n) for n in(1,2,3,4,5,6,7,8,9,0x14)});A.update({n:puck(n) for n in(0xa,0xb,0xc,0x15,0x16,0x17,0x19,0x1a,0x1b)})
    CH[8]=bytes([len(A)])+b"".join(bytes([n])+fig(*A[n]) for n in sorted(A))
    Q=big_people();CH[9]=b"".join(bytes(KEY.index(v) for v in Q[n].ravel()) for n in ORDER2)
    CH[10]=open(D+"/../shotmap.bin","rb").read()
