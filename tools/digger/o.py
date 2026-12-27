# the shots of act 0: new above, the console's below
import numpy as np,re,sys
from PIL import Image
s=open("rs/look/src/view.rs").read();i=s.index("pub const TV");c=[int(x,0) for x in re.findall(r"0x[0-9a-f]{6}|\b0\b",s[i:i+1500].split("= [")[1].split("]")[0])];p=np.array([(v>>16,v>>8&255,v&255) for v in c],"u1")
F=sys.argv[1].split(",");n=len(F);k=min(n,4);h=(n+k-1)//k;S=Image.new("RGB",(k*388,h*460))
for i,f in enumerate(F):
    x,y=i%k*388,i//k*460;S.paste(Image.fromarray(np.fromfile("v/act0/v/s%s.raw"%f,"u1").reshape(432,768,3)[::2,::2]),(x,y));S.paste(Image.fromarray(p[np.fromfile("v/act0/v/s%s.old"%f,"u1").reshape(240,256)&63]),(x+64,y+217))
S.save("v/a.png")
