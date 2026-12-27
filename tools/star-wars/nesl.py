import os
import numpy as np;from PIL import Image
S=os.path.dirname(os.path.abspath(__file__))+"/"
rom=open(S+"sw.nes","rb").read()[16:];P=rom[:131072];CHR=rom[131072:]
NESPAL=[tuple(bytes.fromhex(x)) for x in """626262 001fb2 2404c8 5200b2 730076 800024 730b00 522800 244400 005700 005c00 005324 003c76 000000 000000 000000 ababab 0d57ff 4b30ff 8a13ff bc08d6 d21269 c72e00 9d5400 607b00 209800 00a300 009942 007db4 000000 000000 000000 ffffff 53aeff 9085ff d365ff ff57ff ff5dcf ff7757 fa9e00 bdc700 7ae700 43f611 26ef7e 2cd5f6 4e4e4e 000000 000000 ffffff b6e1ff ced1ff e9c3ff ffbcff ffbdf4 ffc6c3 ffd59a e9e681 cef481 b6fb9a a9fac3 a9f0f4 b8b8b8 000000 000000""".split()]
def pr(b,a,n):o=b*8192+(a&8191);return P[o:o+n]
def w16(b,a):x=pr(b,a,2);return x[0]|x[1]<<8
def unpack(b,a,size,base=0):
    d=P[b*8192+(a&8191):(b+1)*8192] if b<14 else P[b*8192+(a&8191):];pos=[0]
    def bit():
        i=pos[0];pos[0]+=1;return d[i>>3]>>(7-(i&7))&1
    # bits needed for an offset: table at $60D5 (E EAC3)
    t=[0];v=1;x=1
    while x<256:
        n=x
        for _ in range(n):
            t.append(v);x+=1
            if x==256:break
        v+=1
    o=bytearray()
    while len(o)<size:
        if not bit():
            v=0
            for _ in range(8):v=v<<1|bit()
            o.append(v)
        else:
            p=len(o);n=t[p>>8]+8 if p>>8 else t[p&255];v=0
            for _ in range(n):v=v<<1|bit()
            l=1
            while not bit():l=(l<<1|bit())&255
            for i in range(l+2):o.append(o[v+i] if v+i<len(o) else 0)
    return bytes(o[:size]),(pos[0]+7)//8
def tiles(raw):
    a=np.frombuffer(raw,np.uint8).reshape(-1,2,8);b=np.unpackbits(a.reshape(-1,1),axis=1).reshape(-1,2,8,8);return b[:,0]+2*b[:,1]
T=tiles(CHR)
PALN=np.array(NESPAL,np.uint8)
lv=lambda t,l:pr(13,t+l,1)[0];lw=lambda t,l:w16(13,t+2*l)
def level(l):
    bk=lv(0xd9f5,l);h=pr(bk,lw(0xdb35,l),4);w,hh=h[0]<<8|h[1],h[2]<<8|h[3]
    m,mc=unpack(lv(0xda1d,l),lw(0xdb85,l),lw(0xdbd5,l))
    ob,oc=unpack(lv(0xda45,l),lw(0xdc25,l),lw(0xdc75,l))
    n=lw(0xdd15,l);cb=None
    col=unpack(bcol(l),lw(0xdcc5,l),n)[0];at,_=unpack(lv(0xda95,l),lw(0xdd65,l),lw(0xddb5,l))
    return dict(w=w,h=hh,map=m,obj=ob,col=col,attr=at,blocks=pr(bk,lw(0xd9a5,l),16*n),pal=pr(bk,lw(0xdae5,l),16),chr=lv(0xdabd,l),bank=bk,packed=(mc,oc))
def bcol(l):return lv(0xda6d,l)
def draw(L,c2=None):
    if c2 is None and L['chr'] in(44,46):L=dict(L,chr=48);c2=[44,46][L['w']==64]
    ch=[L["chr"],L["chr"]+1]+([c2,c2+1] if c2 else [L["chr"]+2,L["chr"]+3])
    t=np.concatenate([T[c*64:c*64+64] for c in ch]);n=len(L["attr"]);B=np.zeros((256,32,32),np.uint8)
    for b in range(min(n,len(L["blocks"])//16)):
        for i in range(16):
            y,x=divmod(i,4);pal=L["attr"][b]>>((y//2*2+x//2)*2)&3
            q=t[L["blocks"][b*16+i]];B[b,y*8:y*8+8,x*8:x*8+8]=np.where(q,q+pal*4,0)
    m=np.frombuffer(L["map"],np.uint8)[:L["w"]*L["h"]].reshape(L["h"],L["w"])
    return PALN[np.array([c&63 for c in L["pal"]])][B[m].transpose(0,2,1,3).reshape(L["h"]*32,L["w"]*32)]
if __name__=="__main__":
    ims=[]
    for l in range(1,40):
        if l in(7,20):continue
        try:
            L=level(l);im=draw(L);Image.fromarray(im).save(S+"assets/lv%02d.png"%l);print(l,L["w"],L["h"],len(L["map"]),max(L["map"]),len(L["attr"]),L["packed"],"obj",len(L["obj"]),L["obj"][:2].hex(),L["pal"].hex(' '))
        except Exception as e:print(l,repr(e))
