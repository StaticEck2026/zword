# takes the rink's layout out of the game: a colour number and an in-front mark for every dot
import numpy as np,sys
R=open("rom.bin","rb").read();h4=lambda a:int.from_bytes(R[a:a+4],"big");h2=lambda a:int.from_bytes(R[a:a+2],"big")
S={n:open(p,"rb").read() for n,p in(("front","out/front.bin"),("back","out/back12.bin"))};col=S["front"][0x20000:0x20080]
pal=np.array([[(c>>1&7)*255//7,(c>>5&7)*255//7,(c>>9&7)*255//7] for c in (int.from_bytes(col[i:i+2],"big") for i in range(0,128,2))],np.uint8)
out={}
for nm,a in(("front",0x5605a),("back",0xb5180)):
    vr=S[nm][0x10000:0x20000];m=a+h4(a+4);w,h=h2(m),h2(m+2);print(nm,hex(m),w,h)
    I=np.zeros((h*8,w*8),np.uint8);P=np.zeros((h*8,w*8),bool);T=np.zeros((h,w),np.uint16)
    for y in range(h):
        for x in range(w):
            t=h2(m+4+(y*w+x)*2);T[y,x]=t;d=np.frombuffer(vr[(t&0x7ff)*32:(t&0x7ff)*32+32],np.uint8).reshape(8,4);g=np.zeros((8,8),np.uint8);g[:,::2]=d>>4;g[:,1::2]=d&15
            if t&0x800:g=g[:,::-1]
            if t&0x1000:g=g[::-1]
            I[y*8:y*8+8,x*8:x*8+8]=g|(t>>9&48);P[y*8:y*8+8,x*8:x*8+8]=t>>15
    out[nm]=I;out[nm+"_p"]=P;out[nm+"_t"]=T
out["pal"]=pal;np.savez("art/rink0.npz",**out)
if __name__=="__main__":
    from PIL import Image
    I=out["front"];Image.fromarray(np.concatenate([pal[I],np.where(out["front_p"][...,None],255,pal[I]//3)],1)).save("out/a.png")
    print([(int(k),int((I==k).sum()),pal[k].tolist()) for k in np.unique(I)])
