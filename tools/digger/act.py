import sys,os,subprocess,numpy as np;from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def run(a):
    i,a=a;poke=dict(POKE=a[5]) if len(a)>5 else {};give,cave,spot,script,shots=a[:5];d="v/act%d"%i;os.makedirs(d+"/v",exist_ok=True)
    r=subprocess.run([os.path.abspath("rs/target/release/bench"),"play",cave,spot,script,shots],cwd=d,capture_output=True,text=True,env=dict(os.environ,GIVE=give,**poke),timeout=50);print(i,r.stdout.strip()[-80:],r.stderr[-200:]);return [np.fromfile(d+"/v/s%s.raw"%f,"u1").reshape(432,768,3) for f in shots.split(",")]
A=[tuple(a.split("|")) for a in sys.argv[1:]]
with ThreadPoolExecutor(3) as p:L=[x for l in p.map(run,enumerate(A)) for x in l]
S=Image.new("RGB",(4*388,-(-len(L)//4)*220))
for i,a in enumerate(L):S.paste(Image.fromarray(a[::2,::2]),(i%4*388,i//4*220))
S.save("v/a.png")
