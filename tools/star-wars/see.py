"""see.py STAGE PICTURES SCRIPT EVERY OUT [pokes] [old]: a sheet of pictures from the running game"""
import sys,subprocess,os,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
def run(stage,n,script,every,pokes="",old=False,tag="x"):
    f="/tmp/sw_%s_%d%s.raw"%("old" if old else "new",os.getpid(),tag);r=subprocess.run([H+"/rs/target/release/bench",str(stage),str(n),script,f,str(every),pokes],capture_output=True,text=True)
    a=np.fromfile(f,"u1") if os.path.exists(f) else np.zeros(0,"u1");os.path.exists(f) and os.remove(f);s=r.stderr.strip()[-300:]
    if old:k=(256*240+384*216)*3;a=a[:len(a)//k*k].reshape(-1,k);return a[:,:256*240*3].reshape(-1,240,256,3),a[:,256*240*3:].reshape(-1,216,384,3),s
    return None,a.reshape(-1,216,384,3),s
if __name__=="__main__":
    st,n,sc,ev,out=sys.argv[1:6];pk=sys.argv[6] if len(sys.argv)>6 else "";old=len(sys.argv)>7
    o,a,s=run(int(st),int(n),sc,int(ev),pk,old);print(s,len(a));k=1 if len(a)>4 else 2;W=4 if len(a)>4 else 2
    cw=384*k+(256*k if old else 0);im=Image.new("RGB",(W*cw,-(-len(a)//W)*(240 if old else 216)*k))
    for i,q in enumerate(a):
        x,y=i%W*cw,i//W*(240 if old else 216)*k
        if old:im.paste(Image.fromarray(o[i]).resize((256*k,240*k),0),(x,y));x+=256*k
        im.paste(Image.fromarray(q).resize((384*k,216*k),0),(x,y))
    im.save(out)
