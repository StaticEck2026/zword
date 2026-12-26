import sys,os;W=os.path.abspath("../w");os.chdir(W);sys.path.insert(0,W);from shots import *;import pickle
from PIL import Image
s=boot();b=s.save();R=s.ram;C=Image.new("RGB",(4*512,2*384));O={}
for W_ in range(8):
    s.load(b);R[0x90]=W_;R[0x91]=0;R[0x87]=0;R[0x60]=8;R[0x8f]=3
    o=[]
    for f in range(330):
        if f%8==0:s.run(1,0,True);o.append((f,int(R[0x60]),np.asarray(s.img().convert("RGB")).copy()))
        else:s.fast(1)
    a=o[-1][2].astype(int)
    for q in o[-6:]:a=np.maximum(a,q[2])
    C.paste(Image.fromarray(a.astype("u1")).resize((512,384),0),(W_%4*512,W_//4*384));O[W_]=o
C.save("../hd3/a.png");print([(f,st,int(i.max())) for f,st,i in O[3]])
