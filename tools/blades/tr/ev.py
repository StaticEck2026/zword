
import subprocess,os,sys,numpy as np;from PIL import Image
# ev.py OUT ZOOM COLUMNS x,y,w,h EVENT|- pictures...
out,z,n,world,ev=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5];P=sys.argv[6:];w,h=map(int,world.split(",")[2:])
e=dict(os.environ,WORLD=world);e.setdefault("BOT","1") if "K" not in e else 0
if ev!="-":e["EVENT"]=ev
b=subprocess.run(["rs/target/release/blades_bench",os.environ.get("SIZE","640x290"),"v/q_","0:S 700:",",".join(P)],env=e,stdout=subprocess.PIPE).stdout
A=list(np.frombuffer(b[:len(P)*w*h*3],"u1").reshape(len(P),h,w,3))
while len(A)%n:A.append(A[-1]*0)
R=np.concatenate([np.concatenate(A[i:i+n],1) for i in range(0,len(A),n)]);Image.fromarray(R).resize((R.shape[1]*z,R.shape[0]*z),0).save(out)
