import subprocess,sys,os,numpy as np;from PIL import Image
# leds.py OUT FROM STEP COUNT [EVENT env..] : the strip of boards x 126..706 over time
out,a,st,n=sys.argv[1],*map(int,sys.argv[2:5]);x,y,w,h=map(int,os.environ.get("AT","126,48,580,17").split(","));P=[str(a+k*st) for k in range(n)]
b=subprocess.run(["rs/target/release/blades_bench","640x290","v/q_",os.environ.get("KEYS","0:S 700:"),",".join(P)],env=dict(os.environ,WORLD="%d,%d,%d,%d"%(x,y,w,h)),stdout=subprocess.PIPE).stdout
n=min(n,len(b)//(w*h*3));A=np.frombuffer(b[:n*w*h*3],"u1").reshape(-1,h,w,3);R=np.concatenate(A,0);Image.fromarray(R).resize((w*3,len(R)*3),0).save(out)
