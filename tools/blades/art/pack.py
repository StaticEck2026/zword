"""Everything drawn -> rs/look/data/art.dat"""
import zlib,struct,os,sys
from stands import *;import men
CH={}
def u16(*v):return struct.pack("<%dH"%len(v),*[int(x)&65535 for x in v])
def write(f=D+"/../rs/look/data/art.dat"):
    n=max(CH)+1;p=2+8*n;o=[];e=b""
    for i in range(n):
        c=zlib.compressobj(9,wbits=-15);z=c.compress(CH[i])+c.flush() if i in CH else b"";e+=struct.pack("<II",p if z else 0,len(z));p+=len(z);o.append(z)
    open(f,"wb").write(struct.pack("<H",n)+e+b"".join(o));print("art",p//1024,"KB",{i:len(CH[i]) for i in CH})
g=finish();S=g["seat"]|(g["ice"]&~nd.binary_dilation(np.isin(g["o"],[N[k] for k in("net","net_l","net_s","net_k","net_d")]),iterations=1)).astype("u1")*16
B=np.load(D+"/../basemap.npz");bm=np.where(B["q"]>.95,B["B"],0)[:30];bq=(B["q"]>.95)[:30].astype("u1")
CH[0]=u16(W,H)+bytes([len(PAL)])+np.array(PAL,"u1").tobytes()+g["o"].tobytes()+S.astype("u1").tobytes()+g["over"].tobytes()+bm.astype("u1").tobytes()+bq.tobytes()
L=seats(g);CH[1]=u16(len(L))+b"".join(u16(x,y)+bytes([h,s,c,k]) for x,y,h,s,c,k in L)
KEY=".hsctdemwag"
Q=people();ORDER="sit sit2 up clap shout cap back backup bench flag sideS sideU sideC".split()
CH[2]=b"".join(bytes(KEY.index(v) for v in Q[n].ravel()) for n in ORDER)+b"".join(np.concatenate([hexc(c) for c in q]).astype("u1").tobytes() for q in(HAIR,SKIN,CLOTH))
def fig(o,x0,y0):return u16(o.shape[1],o.shape[0],x0,y0)+o.astype("u1").tobytes()
ids=sorted(men.O);CH[3]=bytes([len(ids)])+b"".join(bytes([n])+fig(*men.draw(n)) for n in ids)
P0=men.palette(0x16,0x12);CH[4]=P0.tobytes()
CH[5]=bytes([len(FONT)])+b"".join(bytes([ord(c),m.shape[1]])+m.astype("u1").tobytes() for c,m in FONT.items())
bw=g["bowl"];CH[13]=bytes([len(bw.stairs)])+b"".join(struct.pack("<4f",*bw.place(i,0),*bw.D[i]) for i in bw.stairs)
CH[14]=g["pane"].tobytes()+g["bare"].astype("u1").tobytes()+g["bseat"].astype("u1").tobytes()+bytes([len(g["info"])])+b"".join(struct.pack("<B4f",*v) for v in g["info"])
import extra;extra.add(CH,u16,fig,g)
import poses;poses.add(CH,u16)
import brawl;brawl.add(CH,u16)
import room;room.add(CH,u16,fig)
write()
