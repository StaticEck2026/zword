from lev import *
B7=lambda a:a-0x8000+7*0x4000
def lists(tab,parse):
    out={}
    for L in range(10):
        p=w(B7(tab)+2*L)
        out[L]=p
    return out
tabs={n:lists(t,None) for n,t in(("objects",0xa60d),("aa42",0xaa42),("a952",0xa952),("a254",0xa254))}
for n,t in tabs.items():print(n,{k:hex(v) for k,v in t.items()})
objs={}
for L in range(9):
    for A in range(nar[L]):
        p=B7(w(B7(tabs["objects"][L])+2*A));o=[]
        while ROM[p]!=0xff and len(o)<100:o.append((ROM[p],ROM[p+1],ROM[p+2],w(p+3)));p+=5
        objs[L,A]=o;print(L,A,len(o)," ".join("%02x/%02x@%d,%d"%(t,q,x,y) for t,q,y,x in o))
import collections
c=collections.Counter(t for o in objs.values() for t,*_ in o);print(sorted((hex(k),v) for k,v in c.items()))
print("--- enemies")
en={}
for L in range(9):
    for A in range(nar[L]):
        p=B7(tabs["aa42"][L])+3*A;q=w(p);n=ROM[p+2];o=[]
        for i in range(n):
            e=B7(q)+6*i;o.append((ROM[e+4],w(e),ROM[e+5],w(e+2)))
        en[L,A]=o;print(L,A,n,hex(q)," ".join("%02x@%d,%d"%(t,x,y) for t,x,y,s in o))
c=collections.Counter(t for o in en.values() for t,*_ in o);print(sorted((hex(k),v) for k,v in c.items()))
