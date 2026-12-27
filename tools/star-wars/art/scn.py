"""every full-screen picture of the game, from its data: scene scripts, screens, cockpits"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nesl import *
from PIL import ImageDraw
import nesl
g=lambda b,a:pr(b,a,1)[0]
LEN=pr(0,0xa07b,14);OPS="newline palette cursor timer wait tile_bank show_picture hide show clear print end call return".split()
def nums(d,cb,c2=None):
    "colour numbers 0..15 of a screen"
    t=np.concatenate([T[c*64:c*64+64] for c in(cb,cb+1)+((c2,c2+1) if c2 is not None else(cb+2,cb+3))]);d=bytes(d)+bytes(1024-len(d));im=np.zeros((240,256),np.uint8)
    for y in range(30):
        for x in range(32):
            p=d[960+y//4*8+x//4]>>((y%4//2)*4+(x%4//2)*2)&3;q=t[d[y*32+x]];im[y*8:y*8+8,x*8:x*8+8]=np.where(q,q+4*p,0)
    return im
def rgb(im,pal):return PALN[np.array([x&63 for x in pal])][im]
def walk(a,log,pics,depth=0):
    for _ in range(400):
        o=g(0,a)
        if o>13:log.append("%04X ?%02X"%(a,o));return
        x=pr(0,a+1,8);s="%04X %s"%(a,OPS[o])
        if o in(1,2,3,4,5):s+=" "+x[:max(1,LEN[o]-1)].hex(" ")
        if o==6:
            src=x[2]|x[3]<<8;sz=x[4]|x[5]<<8;pp=x[6]|x[7]<<8;s+=" bank=%d tiles=%d data=%04X size=%d palette=%04X"%(x[0],x[1],src,sz,pp);pics.setdefault((x[0],src),(x[1],sz,pr(0,pp,16)))
        if o==10:
            p=x[1]|x[2]<<8;t=""
            while not g(0,p)&0x80:t+=chr(g(0,p)) if g(0,p) else "/";p+=1
            s+=" %d %r"%(x[0],t)
        log.append(s)
        if o==12 and depth<4:walk(x[0]|x[1]<<8,log,pics,depth+1)
        if o in(11,13):return
        a+=LEN[o]
def all_():
    log=[];pics={}
    for n,a in [("%02X"%(0x40+i),w16(0,0xa9eb+2*i)) for i in range(30)]+[("logo_1",0xa468),("logo_2",0xa4ba)]:log.append("== scene "+n);walk(a,log,pics)
    out=[]
    for (b,src),(cb,sz,pal) in pics.items():d,_=unpack(b,src,sz);out.append(("p%d_%04X"%(b,src),nums(d,cb,cb+2),pal,bytes(d)))
    for i in range(9):
        b,cb,src,sz=g(0,0xb69a+i),g(0,0xb6a3+i),g(0,0xb6ac+i)|g(0,0xb6b5+i)<<8,g(0,0xb6be+i)|g(0,0xb6c7+i)<<8;d,_=unpack(b,src,sz);out.append(("s%d cb%d"%(i,cb),nums(d,cb),None,bytes(d)))
    d,_=unpack(7,0xd39e,0x400);out.append(("status",nums(d,12),pr(0,0xbcbf,16),bytes(d)))
    return log,out
if __name__=="__main__":
    from PIL import ImageDraw
    log,o=all_();open("../v/scripts.txt","w").write("\n".join(log))
    W=6;im=Image.new("RGB",(W*260,-(-len(o)//W)*254));dr=ImageDraw.Draw(im)
    for i,(n,q,pal,_) in enumerate(o):
        x,y=i%W*260,i//W*254;im.paste(Image.fromarray(rgb(q,pal or b"\x0f\x00\x10\x30"*4)),(x,y+12));dr.text((x,y),n,fill="yellow")
    im.save("../v/scr.png");print(len(o))
