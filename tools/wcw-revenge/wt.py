from fs import *
o=lambda a:a-0x80000400+0x1000
def u32(a):return struct.unpack(">I",D[o(a):o(a)+4])[0]
def u16(a):return struct.unpack(">H",D[o(a):o(a)+2])[0]
def s16(a):return struct.unpack(">h",D[o(a):o(a)+2])[0]
def s8(a):return struct.unpack(">b",D[o(a):o(a)+1])[0]
isp=lambda p:0x80000400<=p<0x80090000
SLOT=[s8(0x80031088+i) for i in range(0x14)]
def heads(wid):
    g=wid>>8&0x1f;i=(wid&0x1f)-1
    p=u32(u32(0x80032b44+4*g)+4*i);L=[]
    while u32(p):L.append([s16(u32(p)+2*k) for k in range(12)]);p+=4
    return L
def body(wid):return u16(u32(0x80031998+4*(wid>>8&0x1f))+2*((wid&0x1f)-1))&0x7f
def ncost(b):return s16(0x8003673c+2*b)
def cost(b,c,skin):
    p=u32(u32(u32(0x800360f0+4*b)+4*c)+4*skin)
    n=max(SLOT)+1
    return s16(p)&0x7f,[(s16(p+2+4*k),s16(p+4+4*k)) for k in range(n)]
def modelset(m):
    p=u32(0x800317f0+4*m);return [s16(p+2*k) for k in range(max(SLOT)+1)]
