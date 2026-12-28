import sys,numpy as np;from zoom import best
from scipy import ndimage as nd
O=best();ids=[int(x,16) for x in sys.argv[1:]]
def pic(n,v=0):
    A=O[n][v][0];on=A>0;ys,xs=np.nonzero(on);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();B=A[y0:y1+1,x0:x1+1];return B,x0-80,y0-80
for k in range(0,len(ids),5):
    T=[]
    for n in ids[k:k+5]:
        B,x0,y0=pic(n);T.append(["%-*s"%(B.shape[1]+3,"%x:%d"%(n,x0))]+["%-*s"%(B.shape[1]+3,"%3d"%0 and "".join(".ry#"[v&3] for v in r)) for r in B]+[y0])
    h=max(len(t) for t in T)-1;print("tops",[t[-1] for t in T])
    for i in range(h):print("%2d "%(i-1)+"".join(t[i] if i<len(t)-1 else " "*len(t[0]) for t in T))
