from pic import *
from d import s,B
import struct,os
p=s.p
def pal(a):return [((v>>8&15)*17,(v>>4&15)*17,(v&15)*17) for v in struct.unpack(">16H",p[a-B:a-B+32])]
PAL=dict(menu=0x15355c,fade=0x101762,match=0x1016b2,title=0x1017a2,credits2=0x1017e2,credits=0x1017c2,first=0x101782)
GRASS=[struct.unpack(">3H",p[0x10a3f0-B+6*i:0x10a3f6-B+6*i]) for i in range(7)]
def rgb(v):return ((v>>8&15)*17,(v>>4&15)*17,(v&15)*17)
def grass(i):
    q=pal(PAL["match"]);q[0],q[7],q[9]=map(rgb,GRASS[i]);return q
def pitch(n):
    b=open("un/grafs/SWCPICH%d.MAP"%n,"rb").read()
    m=struct.unpack(">%dI"%(42*55),b[:42*55*4]);t=b[42*55*4:]
    tiles=[planes(t[i:i+128],16,16) for i in range(0,len(t),128)]
    o=np.zeros((880,672),np.uint8);bad=0
    for i,v in enumerate(m):
        if v%128 or v//128>=len(tiles):bad+=1;continue
        o[i//42*16:i//42*16+16,i%42*16:i%42*16+16]=tiles[v//128]
    return o,tiles,m,bad
if __name__=="__main__":
    for a in range(0x101692,0x101824,32):print(hex(a),p[a-B:a-B+32].hex(" ",2),[k for k in PAL if PAL[k]==a])
    print("menu",p[0x15355c-B:0x15355c-B+32].hex(" ",2));print("grass",[["%03x"%x for x in g] for g in GRASS])
    im=Image.new("RGB",(6*340,444))
    for n in range(1,7):
        o,t,m,bad=pitch(n);print(n,len(t),"tiles",len(set(m)),"used bad",bad);im.paste(img(o,grass(n%7)).convert("RGB").resize((336,440)),((n-1)*340,0))
    im.save("w/pitch.png")
    f=sorted(os.listdir("un/grafs"));f=[x for x in f if x.endswith("RAW")];print(f)
    im=Image.new("RGB",(6*356,5*276),(60,0,60))
    for i,x in enumerate(f):
        b=open("un/grafs/"+x,"rb").read();w,h=(320,256) if len(b)==40960 else (352,272)
        P="match" if x.startswith("CJC") else "menu" if x.startswith(("MENU","CHARSET","SOCCER")) else "title" if x=="LOADER1.RAW" else "first" if x in("LOADER00.RAW","LOADER01.RAW") else "credits"
        im.paste(img(planes(b,w,h),pal(PAL[P])).convert("RGB"),(i%6*356,i//6*276))
    im.save("w/pics.png")
