"""Data formats of the game, in plain Python (no emulator needed)."""
import os
ROM=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"coi.sms"),"rb").read()
def rle(p,planes):
    """routines 0x016C (4 planes, tiles) and 0x0316 (n planes, maps). returns (interleaved data, end position)"""
    out=[]
    for k in range(planes):
        o=bytearray()
        while True:
            n=ROM[p];p+=1
            if n==0:break
            if n&0x80:n&=0x7f;o+=ROM[p:p+n];p+=n
            else:o+=bytes([ROM[p]])*n;p+=1
        out.append(o)
    L=max(map(len,out));r=bytearray(L*planes)
    for k,o in enumerate(out):r[k:k+planes*len(o)]=o if planes==1 else r[k:k+planes*len(o)]
    for k,o in enumerate(out):r[k::planes]=o+bytes(L-len(o))
    return bytes(r),p
w=lambda p:ROM[p]|ROM[p+1]<<8
LEV=[dict(pal=w(p),tiles=w(p+2),blocks=w(p+4),map0=w(p+6),room=ROM[p+8],bank=ROM[p+9]) for p in range(0x16ad,0x16ad+100,10)]
NR=[4,4,6,7,5,8,1,2,1,2]
def phys(b,a):return a if a<0x8000 else b*0x4000+a-0x8000
def roommap(L,A):
    t=w(0x1d01+2*L);a=w(t+2*A)
    d,e=rle(phys(LEV[L]["bank"],a),12);return a,d,e
if __name__=="__main__":
    print(LEV)
    for L in range(10):
        print(L,hex(w(0x1d01+2*L)),[(hex(a),len(d)//12,len(d)%12) for a,d,e in(roommap(L,A) for A in range(NR[L]))])
