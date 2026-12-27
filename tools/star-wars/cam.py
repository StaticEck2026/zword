"camera range and figure facts from the reference, while it plays"
from sw import *
import numpy as np
B=boot(True)
ims=[]
from PIL import Image,ImageDraw
for k in [k for k in range(1,0x4d) if SEQ[k]]:
    n=B.clone();to(n,k,True)
    for i in range(3000):
        n.ideal(STA if i%60<2 and k>=0 and n.m(0x319)!=0x84 else 0)
        if (n.m(0x318)|n.m(0x319)<<8) in(0x8460,0xa1c4) and i>200:break
    for i in range(90):n.ideal(0)
    f=n.m
    print(k,"now",f(0x300),"level",f(0x31c),"cam",f(0x7d32)|f(0x7d33)<<8,f(0x7d35)|f(0x7d36)<<8,"mask",hex(f(0x7d37)),hex(f(0x7d39)),"hero",f(0x345)|f(0x36a)<<8,f(0x423)|f(0x448)<<8,"nmi",hex(f(0x318)|f(0x319)<<8),"after",i,"objs",[(i,f(0x7ac8+i),hex(f(0x7aa3+i))) for i in range(36) if f(0x7ac8+i)][:6])
    im=Image.fromarray(n.image());ImageDraw.Draw(im).text((2,2),"%d L%d"%(k,f(0x31c)),fill="white");ims.append(im)
W=10;im=Image.new("RGB",(W*256,-(-len(ims)//W)*240))
for i,q in enumerate(ims):im.paste(q,(i%W*256,i//W*240))
im.save("v/stages.png");print(im.size)
