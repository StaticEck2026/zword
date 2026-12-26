import sys,os;os.chdir(os.path.dirname(os.path.abspath(__file__))+"/../hd2");sys.path.insert(0,".")
from pack2 import *
from PIL import Image,ImageDraw
from multiprocessing import Pool
def comp(b,cam=0):
    o=b["sky"][:180,:320].copy()
    for f,a,*d in b["layers"]:
        x=int(cam*f);q=a[:180];w=q.shape[1]
        ii=(np.arange(320)+x)%w;q=q[:,ii];k=q[...,3]>0;o[k]=q[k]
    return o
def f(W):
    w=world(W);r=[]
    for n,g_ in w.B.items():
        try:r.append((n,comp(g_())))
        except Exception as e:print(n,e)
    return r
if __name__=="__main__":
    with Pool(4) as p:R=dict(sum(p.map(f,range(1,9),1),[]))
    L=list(R.items());C=Image.new("RGB",(6*322,((len(L)+5)//6)*194));D=ImageDraw.Draw(C)
    for i,(n,a) in enumerate(L):C.paste(Image.fromarray(a[...,:3]),(i%6*322,i//6*194+12));D.text((i%6*322,i//6*194),n,fill="yellow")
    C.save("../hd3/a.png")
