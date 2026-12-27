"""new.py OUT COLUMNS STAGE:N,N,N ...  the new pictures at these moments (no buttons; stage 9999: from the start)"""
import sys,subprocess,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__));out,W=sys.argv[1],int(sys.argv[2])
def run(a):
    st,k=a.split(":");k=list(map(int,k.split(",")));f="/tmp/nw%s_%d.old.raw"%(st,k[0]);e=dict(os.environ,SURVEY="6",NEW="1")
    if st=="9999":e["PASSIVE"]=os.environ.get("PV","2")
    r=subprocess.run([H+"/rs/target/release/bench",st,str(max(k)+8),os.environ.get("KEYS","e1"),f,"1000000",""],capture_output=True,text=True,env=e);a=np.memmap(f,"u1",mode="r").reshape(-1,216,384,3) if os.path.getsize(f) else [];o=[(st+":%d"%q,np.array(a[q//6-1])) for q in k if q//6-1<len(a)];os.remove(f)
    if r.returncode:print(st,r.stderr[-300:])
    return o
with ThreadPoolExecutor(4) as p:R=sum(p.map(run,sys.argv[3:]),[])
z=2 if W<=2 else 1;im=Image.new("RGB",(W*384*z,-(-len(R)//W)*216*z));d=ImageDraw.Draw(im)
for i,(n,q) in enumerate(R):x,y=i%W*384*z,i//W*216*z;im.paste(Image.fromarray(q).resize((384*z,216*z),0),(x,y));d.text((x+2,y+2),n,fill=(255,255,0))
im.save(out)
