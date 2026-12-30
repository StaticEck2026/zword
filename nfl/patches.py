import os,glob,sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/')
import capstone,rd
from units import U,d
rd.seed();rd.run()
W=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/w/'
LOAD=0x1b0
def rel(n):
    # file image with relocation applied for load segment
    b=bytearray(U[n]['img'])
    for o,s in U[n].get('rel',[]):
        a=(s-U[n]['seg'])*16+o
        if 0<=a<len(b)-1:v=(b[a]|b[a+1]<<8)+LOAD;b[a]=v&255;b[a+1]=v>>8&255
    return bytes(b)
def base(n):return 0x2a00 if n==0 else 0x4b810 if n==13 else U[n]['pos']+(len(U[n]['rel'])+3)//4*16
if __name__=='__main__':
    for n in range(14):
        t=base(n);ims=[('file',rel(n) if n<13 else U[13]['img'])]
        for r in ('c4','c5'):
            for k in ('snap','last'):
                f=W+'%s-%x.%s'%(r,t,k)
                if os.path.exists(f):ims.append((r+k,open(f,'rb').read()))
        L=min(len(x[1]) for x in ims);ref=ims[0][1]
        print('==',U[n]['name'],hex(t),[(a,len(b),sum(1 for i in range(L) if b[i]!=ref[i])) for a,b in ims])
