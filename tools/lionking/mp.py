import numpy as np,struct,glob,os
from PIL import Image
def load(f):
    d=open(f,"rb").read();h=struct.unpack_from("<42I",d);pal=np.frombuffer(d,"u1",768,168).reshape(256,3);pal=(pal<<2|pal>>4).astype("u1")
    L=[];i=2
    while i+2<34 and h[i]: L.append(h[i:i+3]);i+=3
    end=[l[2] for l in L[1:]]+[len(d)];first=L[0][2]
    tiles=np.frombuffer(d,"u1",(first-936)//64*64,936).reshape(-1,8,8)
    out=[]
    for (w,hh,o),e in zip(L,end):
        n=(e-o)/(w*hh);out.append((w,hh,int(n),np.frombuffer(d,"<u2",w*hh*int(n)//2,o).reshape(hh,w,-1)))
    return pal,tiles,out,h[34:],(first-936)%64
if __name__=="__main__":
    for f in sorted(glob.glob("raw/*.MAP")):
        pal,t,L,ex,r=load(f);print(os.path.basename(f),"tiles",len(t),r,"extra",[hex(x) for x in ex])
        for w,h,n,a in L: print("   ",w,h,n,[(int(a[:,:,k].min()),int(a[:,:,k].max()),len(np.unique(a[:,:,k])),hex(int(np.bitwise_or.reduce(a[:,:,k],axis=None)))) for k in range(a.shape[2])])
