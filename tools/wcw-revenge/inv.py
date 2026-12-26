from w3 import *
import collections
def kind(i):
    g=get(i)
    if len(g)>=11 and g[2] and (g[1]&127)>=3 and 0<=len(g)-(8+8*(g[1]&127)+3*g[2])<4:
        f=g[8+8*(g[1]&127):8+8*(g[1]&127)+3*g[2]]
        if max(f)<(g[1]&127):return "model"
    if len(g)>8 and g[2] in(0,1) and g[6]<=8 and g[7]<=8:
        n=(1<<g[6]+g[7])>>(1-g[2])
        if 0<=len(g)-8-n<4:return "tex"
    if len(g) in(32,64,96,128,512,1024) or len(g)%32==0 and len(g)<=2048:return "pal"
    return "?"
K={i:kind(i) for i in range(549,3641)}
if __name__=="__main__":
    print(collections.Counter(K.values()),[(i,len(get(i))) for i in K if K[i]=="?"][:40])
    s="";p=None;st=549
    runs=[]
    for i in range(549,3642):
        k=K.get(i)
        if k!=p:
            if p:runs.append((st,i-1,p))
            p=k;st=i
    big=[r for r in runs if r[1]-r[0]>8];print(len(runs),big)
    used=set()
