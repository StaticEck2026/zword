import ctypes as C,numpy as np,ast,os
H=os.path.dirname(os.path.abspath(__file__));L=C.CDLL(H+"/nes/target/release/libnes.so")
for f in("n_new","n_clone","n_mem"):getattr(L,f).restype=C.c_void_p
L.n_get.restype=C.c_int64;L.n_text.restype=C.c_size_t
A_,B_,SEL,STA,UP,DN,LT,RT=1,2,4,8,16,32,64,128
PAL=np.array([tuple(bytes.fromhex(x)) for x in """626262 001fb2 2404c8 5200b2 730076 800024 730b00 522800 244400 005700 005c00 005324 003c76 000000 000000 000000 ababab 0d57ff 4b30ff 8a13ff bc08d6 d21269 c72e00 9d5400 607b00 209800 00a300 009942 007db4 000000 000000 000000 ffffff 53aeff 9085ff d365ff ff57ff ff5dcf ff7757 fa9e00 bdc700 7ae700 43f611 26ef7e 2cd5f6 4e4e4e 000000 000000 ffffff b6e1ff ced1ff e9c3ff ffbcff ffbdf4 ffc6c3 ffd59a e9e681 cef481 b6fb9a a9fac3 a9f0f4 b8b8b8 000000 000000""".split()],np.uint8)
class Nes:
    def __init__(s,rom=None,p=None):
        if p is None:
            r=open(rom or H+"/rom/blades.nes","rb").read();p=L.n_new(r,C.c_size_t(len(r)))
        s.p=C.c_void_p(p);v=lambda k,n:np.ctypeslib.as_array(C.cast(L.n_mem(s.p,k),C.POINTER(C.c_uint8)),(n,))
        s.ram,s.wram,s.nt,s.pal,s.oam,s.pic,s.cov,s.bank,s.chr,s.prg=v(0,2048),v(1,8192),v(2,2048),v(3,32),v(4,256),v(5,61440),v(6,0x42000),v(7,8),v(8,8192),v(9,0x40000)
    def clone(s):return Nes(p=L.n_clone(s.p))
    def free(s):L.n_free(s.p)
    def real(s,pad=0,n=1):
        for _ in range(n):L.n_real(s.p,C.c_uint8(pad))
    def ideal(s,pad=0,n=1):
        for _ in range(n):
            r=L.n_ideal(s.p,C.c_uint8(pad))
            if r:return r
        return 0
    def g(s,k):return L.n_get(s.p,k)
    pc=property(lambda s:s.g(0));jam=property(lambda s:s.g(1));frame=property(lambda s:s.g(2))
    def text(s,k):
        b=C.create_string_buffer(1<<24);n=L.n_text(s.p,k,b,C.c_size_t(1<<24));assert n<1<<24;return ast.literal_eval(b.raw[:n].decode()) if k!=1 else b.raw[:n].decode()
    def m(s,a):return int(s.ram[a]) if a<0x2000 else int(s.wram[a-0x6000])
    def image(s):return PAL[s.pic.reshape(240,256)&63]
