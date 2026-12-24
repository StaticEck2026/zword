import sys,numpy as np
from PIL import Image
GREY=[(i*17,)*3 for i in range(16)]
def planes(b,w,h,n=4,mode="line"):
    B=np.unpackbits(np.frombuffer(b[:w//8*h*n],np.uint8))
    if mode=="line":B=B.reshape(h,n,w).transpose(1,0,2)
    elif mode=="plane":B=B.reshape(n,h,w)
    elif mode=="word":B=B.reshape(h,w//16,n,16).transpose(2,0,1,3).reshape(n,h,w)
    elif mode=="byte":B=B.reshape(h,w//8,n,8).transpose(2,0,1,3).reshape(n,h,w)
    return sum(B[i].astype(np.uint8)<<i for i in range(n))
def img(a,pal=GREY):
    i=Image.fromarray(a.astype(np.uint8),"P");i.putpalette([v for c in pal for v in c]);return i
