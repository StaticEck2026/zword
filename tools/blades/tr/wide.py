import subprocess,sys,os
from PIL import Image
# wide.py OUT COLUMNS SCALE SIZE KEYS pictures... : whole pictures side by side
out,n,z,size,keys=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5];Q=sys.argv[6:]
e=dict(os.environ);subprocess.run(["rs/target/release/blades_bench",size,os.environ.get("TO","v/w_"),keys,",".join(Q)],stdout=subprocess.DEVNULL)
I=[Image.open(os.environ.get("TO","v/w_")+"%s.ppm"%p) for p in Q if os.path.exists(os.environ.get("TO","v/w_")+"%s.ppm"%p)];w,h=I[0].size;R=Image.new("RGB",(w*n,h*-(-len(I)//n)))
for k,i in enumerate(I):R.paste(i,(w*(k%n),h*(k//n)))
R.resize((int(R.width*z),int(R.height*z)),0 if z>=1 else 1).save(out)
