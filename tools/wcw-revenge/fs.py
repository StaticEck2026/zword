import ctypes,struct,os,pickle
R=os.path.dirname(os.path.abspath(__file__))+"/"
D=open(R+"r.z64","rb").read()
L=ctypes.CDLL(R+"lz.so")
N=0x1de9;BASE=0xdac50;TAB=0xce2752
T=struct.unpack(">%dI"%(N+1),D[TAB:TAB+4*N+4])
def raw(i):  # i is 1-based as used by the game
    a,b=T[i-1]&~1,T[i]&~1;return D[BASE+a:BASE+b]
def unlz(s):
    n=struct.unpack(">I",s[:4])[0];o=ctypes.create_string_buffer(n+64);u=L.unlz(s,len(s),o,n);return u,o.raw[:n]
_c={}
def get(i):
    if i not in _c:
        r=raw(i);_c[i]=unlz(r)[1] if T[i-1]&1 else r
    return _c[i]
def packed(i):return T[i-1]&1
