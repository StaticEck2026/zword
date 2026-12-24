from t2 import R,N,W,L,SW
import numpy as np
def unpack(a):
    """tile pack at a -> (tile bytes, end address). count<0: compressed"""
    n=W(a)
    if n<0x8000:return R[a+2:a+2+n*32],a+2+n*32
    o=bytearray();a+=2
    while 1:
        c=R[a];a+=1;h=c>>4
        if h<2:k=(c&31)+1;o+=R[a:a+k];a+=k
        elif h==2:o+=bytes((c&15)+1)
        elif h==3:o+=bytes([R[a]])*((c&15)+3);a+=1
        else:
            if h<8:k=(c&7)+2;d=((c>>3)&7)+2-1;st=1
            elif h==8:k=(c&15)+3;d=R[a];st=1;a+=1
            elif h==9:k=(((c<<1)|(R[a]>>7))&31)+3;d=(R[a]&127)+1;st=1;a+=1
            elif h==10:k=(((c<<8|R[a])>>6)&63)+3;d=(R[a]&63)+1;st=1;a+=1
            elif h==11:k=(((c<<8|R[a])>>5)&127)+3;d=(R[a]&31)+1;st=1;a+=1
            elif h<14:k=(c&3)+2;d=((c>>2)&7)+1;st=-1
            elif h==14:
                k=(c&15)+3;d=R[a];a+=1;st=-1
                if d==0:break
            else:k=(((c<<1)|(R[a]>>7))&31)+3;d=(R[a]&127)+1;st=-1;a+=1
            p=len(o)-d
            if p<0:raise ValueError("back %x"%a)
            for _ in range(k):o.append(o[p]);p+=st
    return bytes(o),a
def pal(a,n=64):
    r=[]
    for i in range(n):
        v=W(a+2*i);r.append(tuple(((v>>s)&14)*255//14 for s in(1,5,9)) if 0 else tuple((((v>>s)&7)*36) for s in(1,5,9)))
    return np.array(r,np.uint8)
