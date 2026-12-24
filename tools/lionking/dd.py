import sys;sys.path.insert(0,".")
from le import *
D=imgs[1];B=0x50000;fx=dict(fix)
def dump(a,n,w=20):
    for q in range(a,a+n,w):
        o=[];k=0
        while k<w:
            if q+k in fx: o.append(f"[{fx[q+k]:x}]");k+=4
            else: o.append(f"{D[q+k-B]:02x}");k+=1
        print(hex(q)," ".join(o),"".join(chr(c) if 32<=c<127 else "." for c in D[q-B:q-B+w]))
if __name__=="__main__":
    for x in sys.argv[1:]:
        p=x.split(",");dump(int(p[0],16),int(p[1],16),int(p[2]) if len(p)>2 else 20);print()
