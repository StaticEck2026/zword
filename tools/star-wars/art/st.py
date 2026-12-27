"""a dumped screen state: background colour numbers, sprites"""
from scn import *
class St:
    def __init__(s,f):
        d=open(f,"rb").read();s.map=d[:2048];s.col=d[2048:2080];s.oam=np.frombuffer(d[2080:2336],"u1").reshape(64,4).astype(int);s.set,s.shown=d[2336],d[2337];s.tiles=d[2338:2344];s.choice=d[2344];s.lines=[(d[2345+5*i]|d[2346+5*i]<<8,*d[2347+5*i:2350+5*i]) for i in range(240)];s.ram=d[2345+1200:]
    def tile(s,a):
        if s.choice&0x80:a^=0x1000
        k=a>>10;b=[s.tiles[0]&254,s.tiles[0]|1,s.tiles[1]&254,s.tiles[1]|1][k] if k<4 else s.tiles[k-2]
        return b*64+((a&1023)>>4)
    def bg(s,n=0):
        im=np.zeros((240,256),"u1");m=s.map[n*1024:n*1024+1024]
        for y in range(30):
            for x in range(32):p=m[960+y//4*8+x//4]>>((y%4//2)*4+(x%4//2)*2)&3;q=T[s.tile((s.set&0x10)<<8|m[y*32+x]*16)];im[y*8:y*8+8,x*8:x*8+8]=np.where(q,q+4*p,0)
        return im
    def spr(s):
        o=np.zeros((256,272),"u1");tall=s.set&0x20;pri=np.zeros((256,272),bool)
        for y,t,a,x in s.oam[::-1]:
            if y>=239:continue
            q=np.concatenate([T[s.tile((t&1)<<12|(t&0xfe)*16)],T[s.tile((t&1)<<12|(t|1)*16)]]) if tall else T[s.tile((s.set&8)<<9|t*16)]
            if a&0x40:q=q[:,::-1]
            if a&0x80:q=q[::-1]
            h=len(q);y=int(y)+1;h=min(h,256-y);q=q[:h];z=o[y:y+h,x:x+8];z[q>0]=q[q>0]+4*(a&3)+16;pri[y:y+h,x:x+8][q>0]=bool(a&32)
        return o[:240,:256],pri[:240,:256]
    def rgb(s,im):return PALN[np.array([c&63 for c in s.col])][im]
