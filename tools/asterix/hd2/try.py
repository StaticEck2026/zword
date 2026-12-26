import sys,importlib,time;W=int(sys.argv[1]);w=importlib.import_module("w%d"%W);from view import *;import blk
from multiprocessing import Pool
rn={(a[0],a[1]):a[2] for a in blk.rooms}
def one(A):
    st=getattr(w,"ROOMSTYLE",{}).get(A) or w.STYLES[rn[W,A]];c=build(st,A,post=w.DRESS.get(rn[W,A]));c.st=c.up=None;return A,c
if __name__=="__main__":
    zoom=int(sys.argv[3]);L=[tuple(map(int,q.split("@"))) for q in sys.argv[5:]];P=[]
    with Pool(4) as p:R_=dict(p.map(one,sorted({a for a,_ in L})))
    BK={}
    for A,cam in L:
        c=R_[A];b=w.BACKS[A]
        for n in b:
            if n not in BK:BK[n]=w.B[n]()
        q=scene(c,min(cam,c.w-320),[BK[n] for n in b])
        if hasattr(c,"hang"):v=c.hang[:,min(cam,c.w-320):][:,:320];k=v[...,3]>0;q[k]=v[k][:,:3]
        P.append(q)
    grid(P,int(sys.argv[4]),zoom,sys.argv[2])
