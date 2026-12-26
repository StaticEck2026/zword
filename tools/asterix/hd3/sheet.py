# sheet.py OUT COLS ZOOM file.bin [first:step:many]
import sys,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,"/tmp/claude-0/s/646528821162/scratchpad/ast/hd3")
out,cols,z=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);F=[]
for q in sys.argv[4:]:
    f,_,s=q.partition(":");b=np.fromfile(f,"u1").reshape(-1,57606);ix=range(len(b))
    if s:a,st,m=map(int,s.split(":"));ix=range(a,min(len(b),a+st*m),st)
    for i in ix:F.append((int.from_bytes(b[i,:4].tobytes(),"little"),b[i,4],b[i,5],b[i,6:].reshape(180,320)))
w,h=int(320*z),int(180*z);C=Image.new("RGB",(cols*(w+2),-(-len(F)//cols)*(h+2)),(255,0,255));d=ImageDraw.Draw(C)
for i,(n,st,wi,a) in enumerate(F):
    a=np.stack([(a&3)*85,(a>>2&3)*85,(a>>4&3)*85],-1).astype("u1");x,y=i%cols*(w+2),i//cols*(h+2);C.paste(Image.fromarray(a).resize((w,h),0),(x,y));d.text((x+2,y+h-11),"%d %x %s"%(n,st,"" if wi else "OLD"),fill=(255,0,255))
C.save(out)
