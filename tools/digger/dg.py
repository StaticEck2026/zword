"""Digger T. Rock: caves, blocks, figures straight from the cartridge."""
import numpy as np;from PIL import Image,ImageDraw
from nes import PAL
P=open("rom/digger.nes","rb").read()[16:]
def pr(b,a,n):o=b*0x8000+a-0x8000;return P[o:o+n]
def w(b,a):x=pr(b,a,2);return x[0]|x[1]<<8
def tiles(raw):
    a=np.frombuffer(raw,np.uint8).reshape(-1,2,8,1);b=np.unpackbits(a,axis=3);return b[:,0]+2*b[:,1]
PALS=[list(pr(0,0x8ae7+32*i,32)) for i in range(13)]
CP=[pr(0,0x8d66,9)[i] for i in range(9)]
def cave(k):
    p=w(2,0xc36b+2*k);h=pr(2,p,25);W=h[14];n=h[8]|h[9]<<8;H=-(-n//W)
    m=np.zeros(W*H,np.uint8);m[:n]=np.frombuffer(pr(2,h[2]|h[3]<<8,n),np.uint8)
    base=tiles(pr(0,0xd44d,0x800));own=tiles(pr(0,w(0,0x8d49+2*min(k,7)),0x800))
    return dict(w=W,h=H,map=m.reshape(H,W),tiles=np.concatenate([base,own]),pal=PALS[CP[k]],head=h)
NB=(0xc132-0xb542)//16
BL=np.frombuffer(pr(2,0xb542,NB*16),np.uint8).reshape(NB,4,4)
def block(C,b):
    t=C["tiles"][BL[b]] if b<NB else np.zeros((4,4,8,8),np.uint8)
    return t.transpose(0,2,1,3).reshape(32,32)
def render(C):
    B=np.array([block(C,b) for b in range(256)]);q=B[C["map"]].transpose(0,2,1,3).reshape(C["h"]*32,C["w"]*32)
    return PAL[np.array(C["pal"][:4])&63][q]
if __name__=="__main__":
    print("palettes per cave",CP)
    for k in range(9):
        C=cave(k);im=render(C);Image.fromarray(im).save("out/cave%d.png"%k);u=np.unique(C["map"]);print(k,im.shape,"blocks used",len(u),max(u),[hex(c) for c in C["pal"][:4]])
    for v in(0,3):
        C=cave(v);S=Image.new("RGB",(16*68,-(-NB//16)*78),(40,40,60));d=ImageDraw.Draw(S)
        for b in range(NB):
            x,y=b%16*68,b//16*78;S.paste(Image.fromarray(PAL[np.array(C["pal"][:4])&63][block(C,b)]).resize((64,64),0),(x,y+12));d.text((x,y),"%02x"%b,fill=(255,255,0))
        S.save("out/blocks%d.png"%v)
