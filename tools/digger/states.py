import glob,subprocess,sys,os;from look import *;from dg import PAL
for f in glob.glob("v/st_*"):os.remove(f)
print(subprocess.run(["rs/target/release/bench","states"],capture_output=True,text=True))
L=sorted(glob.glob("v/st_*.old"));print(len(L),L);S=[]
from PIL import ImageDraw
o=Image.new("RGB",(5*260,-(-len(L)//5)*256));d=ImageDraw.Draw(o)
for i,f in enumerate(L):a=np.fromfile(f,"u1");o.paste(Image.fromarray(PAL[a&63].reshape(240,256,3)),(i%5*260,i//5*256+12));d.text((i%5*260,i//5*256),f[5:-4],fill=(255,255,0))
o.save("v/states.png")
