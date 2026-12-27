"""each stage number that is a scene: what is shown from there on, no buttons"""
import sys,subprocess,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__));sts=list(map(int,sys.argv[2:]))
def run(st):
    f="/tmp/sw%d.old.raw"%st;e=dict(os.environ,SURVEY="24");r=subprocess.run([H+"/rs/target/release/bench",str(st),"3600","e1",f,"1000000",""],capture_output=True,text=True,env=e);a=np.fromfile(f,"u1");a=a[:len(a)//184320*184320].reshape(-1,240,256,3);os.remove(f);L=r.stdout.split("\n");k=[];last=None;on=False
    for i,q in enumerate(a):
        w=L[i].split();on=on or w[2]==str(st)
        if on and w[1]!="8460" and q.max()>150 and (last is None or (q!=last).any(2).mean()>.01):k.append((L[i],q));last=q
    return st,k[:22]
with ThreadPoolExecutor(4) as p:R=list(p.map(run,sts))
R=[x for x in R if x[1]];rows=sum(-(-len(k)//11) for _,k in R);im=Image.new("RGB",(11*200,rows*200));d=ImageDraw.Draw(im);y=0
for st,k in R:
    for j,(l,q) in enumerate(k):x,yy=j%11*200,y+j//11;im.paste(Image.fromarray(q).resize((196,184)),(x,yy*200+12));d.text((x,yy*200),"%d: %s"%(st,l),fill=(255,255,0))
    y+=-(-len(k)//11)
im.save(sys.argv[1]);print([(s,len(k)) for s,k in R])
