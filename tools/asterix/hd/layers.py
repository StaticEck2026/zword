import sys,time;sys.path.insert(0,"../hd")
from art import *
t=time.time();SPAN=(2304-320)*6
F=[("sky",0),("clouds",.05),("coast",.10),("village",.22),("woods",.42),("thicket",.7)]
import art,pickle,concurrent.futures as cf
def mk(a):
    n,f=a;L=art.sky() if n=="sky" else getattr(art,n)(int(SPAN*f)+VW+(1400 if n=="clouds" else 0));np.save("L_%s.npy"%n,L.a);return n,L.w,art.SMOKE,round(time.time()-t,1)
if __name__=="__main__":
    with cf.ProcessPoolExecutor(4) as x:r=list(x.map(mk,F))
    print([q[:2]+q[3:] for q in r]);pickle.dump([q[2] for q in r if q[2]][0],open("smoke.pkl","wb"))
    for k,cx in enumerate((300,5200)):
        o=Layer(VW)
        for n,f in F:
            a=np.load("L_%s.npy"%n);d=int(cx*f);o.c.drawImage(skia.Image.fromarray(a[:,d:d+VW].copy()),0,0)
        skia.Image.fromarray(o.a).save("bg%d.png"%k,skia.kPNG)
