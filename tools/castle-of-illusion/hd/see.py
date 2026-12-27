"""Looks at places in the bench: see.py OUT ZOOM COLS PLACE[:PICTURES[:SCRIPT]] ..."""
import sys,subprocess,numpy as np,os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));out,z,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def one(a):
    a,*o=a.split(",");w,n,s=(a.split("/")+["40","-"][-(3-len(a.split("/"))):])[:3] if "/" in a else (a,"40","-");f="/tmp/see%d_%d.raw"%(os.getpid(),abs(hash(a+str(o))));r=subprocess.run([H+"/ht",w,n,f,s,"god",*o],capture_output=True,text=True)
    if r.returncode:print(a,r.stdout[-300:],r.stderr[-500:])
    d=open(f,"rb").read();os.remove(f);q=np.frombuffer(d[-320*180:],"u1").reshape(180,320)&63;return np.stack([q&3,q>>2&3,q>>4&3],-1).astype("u1")*85
P=list(ThreadPoolExecutor(4).map(one,sys.argv[4:]))
n=len(P);C=np.full(((n+cols-1)//cols*184,cols*324,3),60,"u1")
for i,p in enumerate(P):C[i//cols*184:i//cols*184+180,i%cols*324:i%cols*324+320]=p
Image.fromarray(C).resize((C.shape[1]*z,C.shape[0]*z),0).save(out)
