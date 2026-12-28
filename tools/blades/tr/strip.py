import subprocess,os,sys,numpy as np
from PIL import Image,ImageDraw
# strip.py WHO FROM STEP COUNT OUT KEYS
who,f0,st,n,out,keys=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
e=dict(os.environ,NEAR=who);b=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z",keys,str((f0+st*n)//1000*1000+999)],env=e,stdout=subprocess.PIPE).stdout
K=8+60*72*3;P={}
for i in range(len(b)//K):
    q=b[i*K:i*K+K];P[int.from_bytes(q[:4],"little")]=(int.from_bytes(q[4:8],"little"),np.frombuffer(q,"u1",offset=8).reshape(60,72,3))
z=3;S=Image.new("RGB",(8*74*z,((n+7)//8)*62*z));d=ImageDraw.Draw(S)
for i in range(n):
    if f0+i*st in P:m,a=P[f0+i*st];x,y=i%8*74*z,i//8*62*z;S.paste(Image.fromarray(a).resize((72*z,60*z),0),(x,y));d.text((x+3,y+3),"%d %s"%(f0+i*st,m if m<99 else ""),fill=(200,0,0))
S.save(out)
