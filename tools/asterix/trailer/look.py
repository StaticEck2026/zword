"look.py OUT FROM TO STEP: moments of the finished film"
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw
f,o,a,b,s=sys.argv[1:6];a,b,s=int(a),int(b),int(s);T=list(range(a,b,s))
r=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf","select='between(n,%d,%d)*not(mod(n-%d,%d))',scale=480:270:flags=area"%(a,b-1,a,s),"-vsync","0","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
v=np.frombuffer(r,"u1").reshape(-1,270,480,3);C=Image.new("RGB",(1920,270*-(-len(v)//4)))
for i,p in enumerate(v):
    m=Image.fromarray(p);ImageDraw.Draw(m).text((3,3),str(T[i]),fill="white",stroke_width=2,stroke_fill="black");C.paste(m,(i%4*480,i//4*270))
C.save(o);print(len(v),C.size)
