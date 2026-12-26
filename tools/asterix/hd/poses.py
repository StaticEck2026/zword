import sys;sys.path[:0]=["../hd","."]
from figs import *
from PIL import Image,ImageDraw
import concurrent.futures as cf,hashlib
D={}
for n in("run0_2","run1_1"):
    r=pickle.load(open("../hd/rec_%s.pkl"%n,"rb"))
    for i in range(len(r)-1):
        for fx,fy,a,ix in figs((r[i][0],r[i+1][1],*r[i][2:])):
            P=pal(r[i][2])[16:];D.setdefault((a.shape,a.tobytes(),P.tobytes()),(a,P,n,i,ix))
V=list(D.values());pickle.dump(V,open("../hd/poses.pkl","wb"));print("poses",len(V))
W=2200;C=Image.new("RGB",(W,1500),(150,205,215));d=ImageDraw.Draw(C);x=y=4;hh=0;k=8
for j,(a,P,n,i,ix) in enumerate(V):
    if a.shape[0]<20:continue
    im=np.zeros(a.shape+(3,),"u1")+np.array([150,205,215],"u1");im[a!=255]=P[a[a!=255]];m=Image.fromarray(im[:26]).resize((a.shape[1]*k,min(26,a.shape[0])*k),0)
    if x+m.width>W:x=4;y+=hh+4;hh=0
    C.paste(m,(x,y));d.text((x,y),str(j),fill=(0,0,0));x+=m.width+6;hh=max(hh,m.height)
C.save("../hd/eyes.png")
