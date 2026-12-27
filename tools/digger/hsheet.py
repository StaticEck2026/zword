import glob,os,sys;import numpy as np;from PIL import Image,ImageDraw
a,b=map(int,sys.argv[1:3]);T={}
only=sys.argv[3:]
for f in sorted(glob.glob("v/h/*[0-9]")):T.setdefault(os.path.basename(f)[:5],f)
L=sorted(t for t in T.items() if not only or t[0] in only);print(len(L));L=L[a:b];import re
s=open("rs/look/src/view.rs").read();i=s.index("pub const TV");c=[int(x,0) for x in re.findall(r"0x[0-9a-f]{6}|\b0\b",s[i:i+1500].split("= [")[1].split("]")[0])];p=np.array([(v>>16,v>>8&255,v&255) for v in c],"u1")
S=Image.new("RGB",(10*194,-(-len(L)//10)*156*2))
for i,(t,f) in enumerate(L):
    x,y=i%10*194,i//10*312;S.paste(Image.fromarray(p[np.fromfile(f+'.old','u1').reshape(72,96)&63]).resize((192,144),0),(x,y+156));S.paste(Image.fromarray(np.fromfile(f,"u1").reshape(72,96,3)).resize((192,144),0),(x,y+11));ImageDraw.Draw(S).text((x+2,y-1),os.path.basename(f),fill=(255,255,0))
S.save("v/a.png")
