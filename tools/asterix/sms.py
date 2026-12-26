import ctypes as C,numpy as np,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+"/";ROM=open(D+"ast.sms","rb").read()
UP,DOWN,LEFT,RIGHT,B1,B2=1,2,4,8,16,32
psg_t=np.dtype([("f","<u4"),("c","<u4"),("v","u1"),("p","u1",3)]);bp_t=np.dtype([("f","<u4"),("pc","<u2"),("af","<u2"),("bc","<u2"),("de","<u2"),("hl","<u2"),("ix","<u2"),("iy","<u2"),("sp","<u2"),("bank","<u2"),("ret","<u2"),("x","<u2",6)]);w_t=np.dtype([("f","<u4"),("pc","<u4"),("a","<u2"),("v","u1"),("o","u1")])
class SMS:
    def __init__(s,rom=ROM):
        import shutil,tempfile
        t=tempfile.NamedTemporaryFile(suffix=".so",delete=False).name;shutil.copy(D+"libsms.so",t);s.l=l=C.CDLL(t);os.unlink(t)
        s.rom=C.create_string_buffer(rom,len(rom));l.setup(s.rom,len(rom));l.reset()
        for n in("p_ram","p_vram","p_cram","p_vr","p_map","p_cov","p_rdpc","p_psg","p_bp","p_w","p_slots","p_ed"):getattr(l,n).restype=C.c_void_p
        v=lambda n,c,t=C.c_uint8:np.ctypeslib.as_array((t*c).from_address(getattr(l,n)()))
        s.ram=v("p_ram",8192);s.vram=v("p_vram",16384);s.cram=v("p_cram",32);s.vr=v("p_vr",16);s.map=v("p_map",4);s.cov=v("p_cov",len(rom));s.slots=v("p_slots",len(rom));s.rdpc=v("p_rdpc",len(rom),C.c_uint32)
        s.rgb=np.ctypeslib.as_array((C.c_uint32*(192*256)).in_dll(l,"fbrgb")).reshape(192,256);s.fb=np.ctypeslib.as_array((C.c_uint8*(192*256)).in_dll(l,"fb")).reshape(192,256);s.frame=0
    def run(s,n=1,pad=0,draw=False):
        s.l.pads(0xff&~pad,0xff)
        for i in range(n):s.frame=s.l.runframe(1 if draw or i==n-1 else 0)
        return s
    def fast(s,n=1,pad=0):   # no picture
        s.l.pads(0xff&~pad,0xff)
        for i in range(n):s.frame=s.l.runframe(0)
        return s
    def img(s):
        a=s.rgb;return Image.fromarray(np.stack([a>>16&255,a>>8&255,a&255],-1).astype("u1"))
    def save(s):b=C.create_string_buffer(s.l.ssize());s.l.sget(b);return b.raw
    def load(s,b):s.l.sput(C.create_string_buffer(b,len(b)))
    def bp(s,L):s.l.setbp((C.c_uint32*max(1,len(L)))(*L),len(L));s.l.c_bp()
    def _log(s,p,n,t):n=getattr(s.l,n)();return np.frombuffer((C.c_char*(n*t.itemsize)).from_address(getattr(s.l,p)()),t).copy() if n else np.zeros(0,t)
    def bps(s):r=s._log("p_bp","n_bp",bp_t);s.l.c_bp();return r
    def psg(s):r=s._log("p_psg","n_psg",psg_t);s.l.c_psg();return r
    def edges(s):
        t=np.dtype([('a','<u4'),('b','<u4'),('n','<u4')]);r=np.frombuffer((C.c_char*(t.itemsize<<20)).from_address(s.l.p_ed()),t);return r[r['n']>0].copy()
    def watch(s,a,b):s.l.watch(a,b)
    def ws(s):r=s._log("p_w","n_w",w_t);s.l.c_w();return r
def sheet(ims,cols,out,k=1):
    w,h=ims[0].size;W=Image.new("RGB",(cols*w,-(-len(ims)//cols)*h))
    for i,m in enumerate(ims):W.paste(m,(i%cols*w,i//cols*h))
    if k!=1:W=W.resize((int(W.width*k),int(W.height*k)),0)
    W.save(out)
