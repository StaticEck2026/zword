# sprite table reader: every sprite has a number, a place in a picture file, a size and an anchor point
from d import s,B
import struct
p=s.p
def name(a):return p[a-B:a-B+40].split(b"\0")[0].decode("latin1")
def table(a):
    out=[];f=None
    def b():
        nonlocal a;a+=1;return p[a-1-B]
    def w():
        nonlocal a;a+=2;return s.W(a-2)
    sb=lambda v:v-256 if v>127 else v
    while 1:
        o=w()
        if o==0xffff:return out,a
        k,n=o>>12,o&0xfff
        if k in(7,8):
            f=s.L(a);a+=4;f=("@%x"%f) if k==8 else name(f);continue
        if k==9:out.append(dict(n=n,file=None,x=0,y=0,w=w(),h=w(),ox=0,oy=0,k=k,m=0xffff));continue
        assert k in(0xc,1,5,0xd,2,0xe,3,0xa,0xf,0xb),(hex(a),k)
        x,y=(b(),b()) if k in(0xc,0xd,0xe,0xf) else (w(),w())
        W,H=b(),b();ox=oy=0;m=0xffff
        if k in(0xd,2,0xe,3,0xa,0xf,0xb):ox,oy=sb(b()),sb(b())
        if k in(0xe,3,0xf,0xb):m=w()
        if k==5:m=0xfffe
        out.append(dict(n=n,file=f,x=x,y=y,w=W,h=H,ox=ox,oy=oy,k=k,m=m))
T1,e1=table(0x118374);T2,e2=table(0x118622)
if __name__=="__main__":
    import itertools
    print(len(T1),hex(e1),len(T2),hex(e2))
    for f,g in itertools.groupby(T1+T2,key=lambda x:(x["file"],x["k"],x["m"])):
        g=list(g);print(f,len(g),g[0]["n"],"-",g[-1]["n"],"size",g[0]["w"],g[0]["h"],"max",max(q["x"]+q["w"] for q in g),max(q["y"]+q["h"] for q in g),"anchor",g[0]["ox"],g[0]["oy"])
