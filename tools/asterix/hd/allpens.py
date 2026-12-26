# every pose of the two runs in the three line styles, kept for the video: 4 at a time
import sys;sys.path[:0]=["../hd","."]
from up import *;import pickle,time,concurrent.futures as cf
V=pickle.load(open("../hd/poses.pkl","rb"))
def f(j):
    a,P=V[j%len(V)][:2];st="ABC"[j//len(V)];return (st,a.shape,a.tobytes(),P.tobytes()),np.clip(drawn(a,P,st),0,255).round().astype("u1")
if __name__=="__main__":
    t=time.time()
    with cf.ProcessPoolExecutor(4) as x:M=dict(x.map(f,range(3*len(V)),chunksize=2))
    pickle.dump(M,open("../hd/pens.pkl","wb"));print(len(M),round(time.time()-t))
    from PIL import Image
    C=np.zeros((1500,2300,4),"f4")+np.array([150,205,215,255],"f4");x=y=6;hh=0
    for a,P,*_ in V:
        if a.shape[0]<20:continue
        g=M["B",a.shape,a.tobytes(),P.tobytes()].astype("f4");h,w=g.shape[:2]
        if x+w>2290:x=6;y+=hh;hh=0
        v=C[y:y+h,x:x+w]
        if v.shape!=g.shape:break
        v[...]=g+v*(1-g[...,3:]/255);x+=w-8;hh=max(hh,h)
    Image.fromarray(C[...,:3].astype("u1")).save("../hd/pens.png")
