"""chapter 62: how the game's own screens are recognised, and which painting belongs to them"""
import os
import struct,zlib
from st import *
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
def first(d,test):
    import glob
    for f in sorted(glob.glob(R+"dump/%s/*.bin"%d)):
        s=St(f)
        if test(s):return s
def build():
    _,scr=all_();D={n:(d+bytes(1024))[:1024] for n,_,_,d in scr};o=[]
    # name in the data, colour numbers when fully lit, painting, and how it is treated: 1 portrait (text beside it), 2 space, 3 sign (nothing but letters), 4 cockpit, 5 whole picture, 6 panel, 7 lettering that moves with the screen
    pal=lambda h:bytes.fromhex(h.replace(" ",""))
    P0="0f 02 1a 1c 0f 27 38 30 0f 13 2a 2c 0f 00 10 30";P1="0f 02 1a 1c 0f 02 1a 1c 0f 13 2a 2c 0f 00 10 30"
    scrpal={n:p for n,_,p,_ in scr if p}
    L=[("p10_DDA0",8,None,71,1),("p12_DDD7",6,None,72,1),("p12_DAE3",14,None,73,1),("p12_DF15",22,None,74,1),("p7_DF44",22,None,75,1),("p3_DE95",64,None,76,6),("p6_DC1A",64,None,77,6),("p6_DDA3",10,None,78,5),
       ("s0 cb26",26,P0,79,2),("s1 cb26",26,P0,80,2),("s1 cb26",26,P1,81,2),("s2 cb20",20,"0f 00 10 30"*4,82,2),("s3 cb64",64,"0f 22 33 11 0f 36 26 17 0f 27 30 11 0f 00 23 11",83,5),("s4 cb26",26,"0f 01 11 21 0f 27 38 30 0f 00 10 20 0f 0f 00 10",84,5),("s5 cb18",18,"0f 38 28 18 0f 31 21 01 0f 00 00 00 0f 00 00 00",85,7),("s6 cb16",16,"0f 32 22 12 0f 36 26 16 0f 22 33 11 0f 36 26 17",0,3),
       ("s7 cb68",68,"0f 12 21 30 0f 08 18 10 0f 18 30 10 0f 12 21 10",87,5),("s8 cb68",68,"0f 12 21 30 0f 08 18 38 0f 0f 08 18 0f 0f 0f 08",88,5),("status",12,None,86,6)]
    for n,cb,p,ch,kind in L:o.append((D[n],cb,pal(p) if p else bytes(scrpal[n]),ch,kind))
    for d,ch in(("a",89),("b",90),("c",91)):s=St(R+"dump/%s/%06d.bin"%(d,1920 if d=="a" else 2448));m=bytearray(s.map[:1024]);r=17 if d=="c" else 2;m[r*32+12:r*32+20]=bytes(8);o.append((bytes(m),s.tiles[0]&254,s.col[:16],ch,4))
    return o
if __name__=="__main__":
    o=build();b=bytes([len(o)])+b"".join(bytes([cb,ch,kind])+p+d for d,cb,p,ch,kind in o);q=zlib.compressobj(9,zlib.DEFLATED,-15);z=q.compress(b)+q.flush();open("out/l62.z","wb").write(z);print(len(o),len(z))
