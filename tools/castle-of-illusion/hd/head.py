"""Mickey as the game draws him, cut out of the console's memory: head.py -> v/head.png (all the poses), head.pkl (the one for the shield)"""
import subprocess,os,sys,pickle;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+"/..");import numpy as np
from PIL import Image
os.chdir(H+"/..");from spr import smap,w,ROM
def pose(place,n,script="-"):
    subprocess.run([H+"/ht",place,str(n),"-",script,"god","plain","log"],cwd=H+"/v",capture_output=True)
    m=open(H+"/v/mem.bin","rb").read();v=open(H+"/v/vram.bin","rb").read();a=m[0x202]|m[0x203]<<8;q=a+4*m[0x205]+2*m[0x209]
    g=lambda x:ROM[7*0x4000+(x&0x3fff)] if x>=0x8000 else ROM[x]
    li=g(q)|g(q+1)<<8;P=[((g(li+2+3*k)^128)-128,(g(li+3+3*k)^128)-128,g(li+4+3*k)) for k in range(g(li))]
    x0=min(p[1] for p in P);y0=min(p[0] for p in P);o=np.zeros((max(p[0] for p in P)-y0+16,max(p[1] for p in P)-x0+8),"u1")+255
    for dy,dx,t in P[::-1]:
        t=t&~1
        for y in range(16):
            for x in range(8):
                b=v[(t*32+y*4)&0x3fff:][:4];c=sum((b[k]>>(7-x)&1)<<k for k in range(4))
                if c:o[dy-y0+y,dx-x0+x]=m[0x50+c]&63
    return o
if __name__=="__main__":
    im=Image.new("RGB",(1500,420),(90,120,90));x=5
    for a in(("0.0@200@80",60),("0.0@200@80",300),("0.0@200@80",420),("0.0@200@80",520),("0.0@200@80",640),("5.3@300@100",260)):
        o=pose(*a);p=np.stack([(o&3)*85,(o>>2&3)*85,(o>>4&3)*85,(o<64)*255],-1).astype("u1");q=Image.fromarray(p).resize((o.shape[1]*8,o.shape[0]*8),0);im.paste(q,(x,5),q);x+=o.shape[1]*8+20
        print(a,o.shape)
    im.save(H+"/v/head.png")
    o=pose("0.0@200@80",300)[1:17,4:22].copy();o[13:,:]=np.where(np.arange(18)[None]<4,255,o[13:,:]);o[15]=255;pickle.dump(o,open(H+"/head.pkl","wb"))
