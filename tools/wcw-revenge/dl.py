# F3DEX2 display-list reader: RDRAM -> list of textured triangles in model-view space
import struct,numpy as np
class DL:
    def __init__(s,m):
        s.m=m;s.seg=[0]*16;s.P=np.eye(4);s.MV=[np.eye(4)];s.v=[None]*64;s.tmem=bytearray(4096);s.tiles=[dict(fmt=0,siz=0,line=0,tmem=0,pal=0,cms=0,cmt=0,ms=0,mt=0,uls=0,ult=0,lrs=0,lrt=0) for _ in range(8)]
        s.timg=0;s.tw=1;s.tsiz=0;s.geo=0;s.texs=(0,0,1,1);s.on=0;s.prim=(255,)*4;s.env=(255,)*4;s.out=[];s.mats=[];s.lights={};s.cache={};s.comb=0;s.om=0;s.projs=[];s.srcs={};s.src=None;s.ntask=0
    def a(s,x):return ((s.seg[(x>>24)&15] if x<0x80000000 else 0)+(x&0xffffff))&0x7fffff
    def mtx(s,a):
        i=np.frombuffer(s.m[a:a+32],">i2").astype(np.int64);f=np.frombuffer(s.m[a+32:a+64],">u2").astype(np.int64);return ((i<<16)+f).reshape(4,4)/65536.
    def tex(s):
        t=s.tiles[s.tl];w=((t["lrs"]-t["uls"])>>2)+1;h=((t["lrt"]-t["ult"])>>2)+1
        if t["ms"]:w=min(w,1<<t["ms"]) if t["cms"]&2==0 else 1<<t["ms"]
        if t["mt"]:h=min(h,1<<t["mt"]) if t["cmt"]&2==0 else 1<<t["mt"]
        k=(t["fmt"],t["siz"],t["line"],t["tmem"],t["pal"],w,h,s.om>>14&3,hash(bytes(s.tmem)))
        if k in s.cache:return s.cache[k]
        T=np.frombuffer(bytes(s.tmem),np.uint8);o=np.zeros((h,w,4),np.uint8);L=t["line"]*8;b=t["tmem"]*8
        def c16(v):return np.stack([(v>>11&31)*255//31,(v>>6&31)*255//31,(v>>1&31)*255//31,(v&1)*255],-1).astype(np.uint8)
        y=np.arange(h)[:,None];x=np.arange(w)[None]
        if t["siz"]==0:
            q=T[(b+y*L+(x>>1))&4095];q=np.where(x&1,q&15,q>>4).astype(int)
            if t["fmt"]==2 or s.om>>14&3:p=2048+(t["pal"]*16+q)*2;o=c16(T[p].astype(int)<<8|T[p+1])   # tlut stored unquadrupled
            elif t["fmt"]==3:i=(q>>1)*255//7;o=np.stack([i,i,i,(q&1)*255],-1).astype(np.uint8)
            else:i=q*17;o=np.stack([i]*4,-1).astype(np.uint8)
        elif t["siz"]==1:
            q=T[(b+y*L+x)&4095].astype(int)
            if t["fmt"]==2 or s.om>>14&3:p=2048+q*2;o=c16(T[p].astype(int)<<8|T[p+1])
            elif t["fmt"]==3:i=(q>>4)*17;o=np.stack([i,i,i,(q&15)*17],-1).astype(np.uint8)
            else:o=np.stack([q]*4,-1).astype(np.uint8)
        elif t["siz"]==2:
            p=(b+y*L+x*2)&4095;q=T[p].astype(int)<<8|T[(p+1)&4095];o=c16(q) if t["fmt"]==0 else np.stack([q>>8]*3+[q&255],-1).astype(np.uint8)
        r=(len(s.cache),o,t["cms"],t["cmt"],s.srcs.get(t["tmem"]));s.cache[k]=r;return r
    def tri(s,a,b,c):
        t=s.tiles[s.tl] if s.on else None
        if s.on:
            tx=s.tex();h,w=tx[1].shape[:2]
            sh=lambda x:1/(1<<x) if x<11 else 1<<(16-x)
            uv=[((s.v[i][4]*s.texs[0]*sh(t["shs"])-t["uls"]/4.)/w,(s.v[i][5]*s.texs[1]*sh(t["sht"])-t["ult"]/4.)/h) for i in(a,b,c)]
        else:tx=None;uv=[(0,0)]*3
        s.out.append((tx[0] if tx else -1,[s.v[i][:3] for i in(a,b,c)],uv,[s.v[i][6:10] for i in(a,b,c)],[s.v[i][10] for i in(a,b,c)],s.geo,s.prim,s.env,s.comb,s.om,len(s.projs)-1,s.cur))
    tl=0;cur=0
    def run(s,a,dep=0):
        n=0
        while n<20000 and dep<18:
            w0,w1=struct.unpack(">II",s.m[a:a+8]);a+=8;n+=1;c=w0>>24
            if c==0xdf:return
            if c==0xde:
                if w0>>16&255:a=s.a(w1)
                else:s.run(s.a(w1),dep+1)
            elif c==1:
                k=w0>>12&255;e=(w0>>1)&127;p=s.a(w1);s.cur=p;M=s.MV[-1]
                for j in range(k):
                    x,y,z,f,u,v=struct.unpack(">6h",s.m[p+16*j:p+16*j+12]);cc=tuple(s.m[p+16*j+12:p+16*j+16]);q=np.array([x,y,z,1.])@M
                    s.v[e-k+j]=(q[0],q[1],q[2],0,u/32.,v/32.,*cc,(x,y,z))
            elif c==5:s.tri(*[(w0>>k&255)//2 for k in(16,8,0)])
            elif c in(6,7):s.tri(*[(w0>>k&255)//2 for k in(16,8,0)]);s.tri(*[(w1>>k&255)//2 for k in(16,8,0)])
            elif c==0xd9:s.geo=s.geo&(w0&0xffffff)|w1
            elif c==0xda:
                f=(w0&255)^1;M=s.mtx(s.a(w1))
                if f&4:
                    s.P=M if f&2 else M@s.P;s.projs.append(s.P.copy())
                else:
                    if f&1:s.MV.append(s.MV[-1])
                    s.MV[-1]=M if f&2 else M@s.MV[-1]
            elif c==0xd8:
                for _ in range(w1>>6):
                    if len(s.MV)>1:s.MV.pop()
            elif c==0xd7:s.on=w0>>1&127;s.tl=w0>>8&7;s.texs=((w1>>16)/65536.,(w1&65535)/65536.)
            elif c==0xdb and w0>>16&255==6:s.seg[(w0&0xffff)//4&15]=w1&0xffffff
            elif c==0xdc:s.lights[w0&0xffffff]=s.m[s.a(w1):s.a(w1)+16]
            elif c==0xfd:s.timg=s.a(w1);s.tw=(w0&0xfff)+1;s.tsiz=w0>>19&3
            elif c==0xf5:
                t=s.tiles[w1>>24&7];t.update(fmt=w0>>21&7,siz=w0>>19&3,line=w0>>9&511,tmem=w0&511,pal=w1>>20&15,cmt=w1>>18&3,mt=w1>>14&15,sht=w1>>10&15,cms=w1>>8&3,ms=w1>>4&15,shs=w1&15)
            elif c==0xf2:t=s.tiles[w1>>24&7];t.update(uls=w0>>12&4095,ult=w0&4095,lrs=w1>>12&4095,lrt=w1&4095)
            elif c==0xf3:
                t=s.tiles[w1>>24&7];k=((w1>>12&4095)+1)<<t["siz"]>>1;b=t["tmem"]*8;d=bytearray(s.m[s.timg:s.timg+k]);dx=w1&4095
                if dx:   # odd lines are word-swapped in TMEM; loads from RAM are straight so keep straight
                    pass
                s.tmem[b:b+k]=d[:4096-b];s.srcs[t["tmem"]]=s.timg;del s.tmem[4096:]
            elif c==0xf4:
                t=s.tiles[w1>>24&7];x0,y0,x1,y1=(w0>>12&4095)>>2,(w0&4095)>>2,(w1>>12&4095)>>2,(w1&4095)>>2;b=t["tmem"]*8;bp=(1<<s.tsiz)/2
                for y in range(y0,y1+1):
                    p=int(s.timg+(y*s.tw+x0)*bp);r=int((x1-x0+1)*bp);o=b+(y-y0)*t["line"]*8;s.tmem[o:o+r]=s.m[p:p+r];del s.tmem[4096:]
                s.srcs[t["tmem"]]=s.timg
            elif c==0xf0:
                t=s.tiles[w1>>24&7];k=((w1>>14&1023)+1)*2;b=2048+(t["tmem"]-256)*2;s.tmem[b:b+k]=s.m[s.timg:s.timg+k];del s.tmem[4096:]
            elif c==0xfa:s.prim=tuple(struct.pack(">I",w1))
            elif c==0xfb:s.env=tuple(struct.pack(">I",w1))
            elif c==0xfc:s.comb=(w0&0xffffff)<<32|w1
            elif c==0xef:s.om=w0&0xffffff
            elif c==0xe3:sh=32-(w0>>8&255)-(w0&255)-1;L=(w0&255)+1;s.om=s.om&~(((1<<L)-1)<<sh)|w1&0xffffff
def tasks(m):
    U=lambda a:struct.unpack(">I",m[a:a+4])[0];r=[]
    for a in range(0,len(m)-64,8):
        if U(a)==1 and U(a+0x10)==0x8002dd00 or U(a)==1 and U(a+8)==0x8002bc40:r.append((U(a+0x10),U(a+0x30)&0x7fffff,U(a+0x34)))
    return r
