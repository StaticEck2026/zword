import sys;sys.path.insert(0,"art")
import men,numpy as np;from PIL import Image
P=np.vstack([np.array(men.palette(0x16,0x12)),np.zeros((40,3),int)]).astype("u1") if np.array(men.palette(0x16,0x12)).ndim==2 else None
S=Image.new("RGB",(1200,900),(200,225,240));x=10;C4=np.array([(200,225,240),(0,0,0)]) 
for n in(0x3a,0x3b,0x54):
    o,a,b=men.draw(n);print(hex(n),o.shape,a,b)
    r=P[o];r[o==0]=(200,225,240);S.paste(Image.fromarray(r).resize((o.shape[1]*12,o.shape[0]*12),0),(x,10))
    A,_,_=men.clip(n);print(np.unique(A>>2),np.unique(A&3));q=np.array([(200,225,240),(60,80,220),(230,160,110),(0,0,0)],"u1")[A&3]
    q2=np.array([(0,0,0),(90,0,0),(0,90,0),(90,90,0)],"u1")[(A>>2)&3];q=np.clip(q.astype(int)+0*q2,0,255).astype("u1");q[A==0]=(200,225,240)
    S.paste(Image.fromarray(q).resize((o.shape[1]*12,o.shape[0]*12),0),(x,450));x+=o.shape[1]*12+30
S.save("v/s.png")
