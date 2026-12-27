import sys,subprocess,numpy as np;from PIL import Image
from concurrent.futures import ThreadPoolExecutor
OLD=0
def shot(a):
    k,spot,script,f=a;d="v/k%s_%s"%(k,spot.replace(",","_"));import os;os.makedirs(d+"/v",exist_ok=True)
    r=subprocess.run([os.path.abspath("rs/target/release/bench"),"play",str(k),spot,script,str(f)],cwd=d,capture_output=True,text=True);print(k,spot,r.stdout.strip(),r.stderr[-200:]);a=np.fromfile(d+"/v/s%s.raw"%f,"u1").reshape(432,768,3)
    if not OLD:return a
    from dg import PAL;o=np.fromfile(d+"/v/s%s.old"%f,"u1");o=PAL[o&63].reshape(240,256,3) if o.size==61440 else np.zeros((240,256,3),"u1");c=np.zeros((432,768+514,3),"u1");c[:,:768]=a;q=o[:216].repeat(2,0).repeat(2,1);c[:432,770:770+512]=q;return c
def sheet(L,out="v/all.png",cols=2,z=1):
    with ThreadPoolExecutor(3) as p:I=list(p.map(shot,L));W=I[0].shape[1]
    S=Image.new("RGB",(cols*(W*z+4),-(-len(I)//cols)*(432*z+4)))
    for i,a in enumerate(I):S.paste(Image.fromarray(a).resize((W*z,432*z),0),(i%cols*(W*z+4),i//cols*(432*z+4)))
    S.save(out)
if __name__=="__main__":sheet([(k,sp,"0:",30) for k,sp in (a.split(":") for a in sys.argv[1:])])
