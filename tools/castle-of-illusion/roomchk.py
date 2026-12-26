from visit import *
import rooms as R
bad=0;s=boot();b=s.save()
for L in range(9):
    for A in range(fmt.NR[L]):
        W=WID[L,A];tot=dif=0;cells=0
        for x in range(128,W*16-100,240):
            s.load(b);enter(s,L,A,x);s.run(3)
            v=bytes(s.vram);im,m,bp=R.room(L,A)
            cam=int(s.ram[0x70])|int(s.ram[0x71])<<8
            # compare the drawn tile pixels: screen background rebuilt from the name table against the ROM picture
            T=R.tiles(v);pl=R.pal(bytes(s.cram)) if any(s.cram) else None
            nt=np.frombuffer(v[0x3800:0x3800+1792],"<u2").reshape(28,32)
            pal0=R.pal(ROM[R.phys(R.LEV[L]["bank"],R.LEV[L]["pal"]):][:32])
            for ty in range(20):
                for sx in range(1,31):
                    wx=(cam//8+sx)
                    if wx*8+8>im.shape[1]:continue
                    e=int(nt[ty,wx%32]);t=T[e&511]
                    if e&512:t=t[:,::-1]
                    if e&1024:t=t[::-1]
                    g=pal0[t+(16 if e&2048 else 0)];q=im[ty*8:ty*8+8,wx*8:wx*8+8]
                    cells+=1;dif+=not (g==q).all()
        print("R",L,A,W,"cells",cells,"different",dif)
