"""survey.py STAGE N EVERY OUT [nobuttons]: what the original shows, picture after picture, only when it changed"""
import sys,subprocess,os,numpy as np
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__))
st,n,ev,out=sys.argv[1:5];f="/tmp/sv%d.old.raw"%os.getpid();e=dict(os.environ,SURVEY=ev)
r=subprocess.run([H+"/rs/target/release/bench",st,n,"r1",f,"1000000",""],capture_output=True,text=True,env=e);a=np.fromfile(f,"u1").reshape(-1,240,256,3);os.remove(f);L=r.stdout.split("\n");k=[];last=None
for i,q in enumerate(a):
    if last is None or (q!=last).any(2).mean()>.004:k.append(i);last=q
W=9;im=Image.new("RGB",(W*258,-(-len(k)//W)*252));d=ImageDraw.Draw(im)
for j,i in enumerate(k):x,y=j%W*258,j//W*252;im.paste(Image.fromarray(a[i]),(x,y+11));d.text((x,y),L[i],fill=(255,255,0))
im.save(out);print(len(a),len(k),r.stderr[-200:])
