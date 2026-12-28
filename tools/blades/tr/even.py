# how evenly things run: jumps of speed from picture to picture, for the picture as it is shown (parts), new against old positions
import subprocess,os,numpy as np
e=dict(os.environ,EVEN="1",BOT="1");b=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z","0:S 700:","6000"],env=e,stdout=subprocess.PIPE,text=True).stdout
R=np.array([[float(v) for v in l.split()[1:]] for l in b.splitlines() if l.startswith("even")]);print(R.shape)
f,cam,x=R[:,0],R[:,1],R[:,2];ok=np.diff(f)==1
for n,v in(("camera now",cam),("camera of the old game",R[:,3]),("one man in the picture",x-cam),("the same before",np.floor(x)-R[:,3])):
    d=np.diff(v);a=np.diff(d)[ok[1:]&ok[:-1]];a=a[abs(a)<12];print("%-24s mean jump of speed %.3f dots, over half a dot in %.1f %% of the pictures"%(n,abs(a).mean(),(abs(a)>.5).mean()*100))
