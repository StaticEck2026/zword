import sys;from op import *;from rom import prg
def show(b,a,e):
    while a<e:
        m,k,v,l,raw=dec(prg,b,a);yield a,m,k,v,l,raw;a+=max(l,1)
if __name__=="__main__":
    for q in sys.argv[1:]:
        b,r=q.split(":");a,e=[int(x,16) for x in r.split("-")]
        for a,m,k,v,l,raw in show(int(b),a,e):print("%04X %-9s %s %s"%(a,raw.hex(" "),m,"" if k=="imp" else F[k]%v))
        print("--")
