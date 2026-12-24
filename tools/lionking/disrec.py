import pickle,struct
from banks import *
SNDL={}
for a in (0x62f30,0x62f8c,0x62fb0,0x62fd4,0x62ff8,0x63004,0x63018,0x63034,0x63048,0x63064,0x63070,0x63094):
    b,n=struct.unpack_from("<HH",D,a-0x50000)
    for i in range(n): SNDL[b+i]=D[a-0x50000+4+8*i:a-0x50000+12+8*i].decode().strip()
SND=SNDL
_L=[l.rstrip("\n").split("  ",1) for l in open("code.asm") if l[:1].isalnum() and "  " in l and not l.startswith("sub")]
_ix={int(a,16):i for i,(a,b) in enumerate(_L)}
_c={}
def callsnd(t):
    """names of samples a native routine called from an animation starts"""
    if t in _c: return _c[t]
    r=[];i=_ix.get(t);v=None
    if i is not None:
        for a,o in _L[i:i+30]:
            if o.startswith("mov eax, 0x") or o.startswith("mov eax, ") and o[9:].isdigit(): v=int(o[9:],0)
            if o.startswith("call 0x186a3") and v is not None and v in SND and SND[v] not in r: r.append(SND[v])
            if o.startswith(("ret","jmp")): break
    _c[t]=r;return r
