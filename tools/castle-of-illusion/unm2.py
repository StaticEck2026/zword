import sys
from unm import raw,pal,np,Image
import os
out=sys.argv[1]+"/characters/00_Mickey_Mouse/unused_frames";os.makedirs(out,exist_ok=True);F=[]
for a,h,x0 in((0xdaa0,3,4),(0xdbf0,4,0),(0xdd70,3,4),(0xdec0,4,0)):
    t=raw(a,2*(h+4));im=np.zeros((32,32,4),"u1")
    for i in range(h+4):
        g=np.vstack([t[2*i],t[2*i+1]]);x=(x0+8*i) if i<h else 8*(i-h);y=0 if i<h else 16
        k=g>0;im[y:y+16,x:x+8][k]=np.dstack([pal[g+16],np.full(g.shape,255)])[k]
    F.append(Image.fromarray(im));F[-1].save("%s/unused_%d.png"%(out,len(F)))
C=Image.new("RGB",(4*36,32),(96,96,112));[C.paste(f,(36*i,0),f) for i,f in enumerate(F)];C.resize((4*36*6,192),0).save("unm.png")
C=Image.new("RGBA",(4*68,64));[C.paste(f.resize((64,64),0),(68*i,0)) for i,f in enumerate(F)];C.save(out+"/sheet.png")
