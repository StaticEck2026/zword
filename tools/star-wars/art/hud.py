"""the status bar: metal plate, the three heroes' own small portraits, energy pieces, spare shields.  Chapter 96"""
import os
import numpy as np,struct,zlib,sys
from PIL import Image
from metal import *
from pack import rgba,OUT
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/";rom=open(D+"sw.nes","rb").read()[16:]
ch=np.frombuffer(rom[0x20000:],"u1").reshape(-1,16);b_=np.unpackbits(ch,axis=1).reshape(-1,2,8,8);T=b_[:,0]+2*b_[:,1]
def face(n):
    o=np.zeros((32,32),int)
    for i in range(16):v=rom[7*0x2000+0x133e+16*n+i];o[i//4*8:i//4*8+8,i%4*8:i%4*8+8]=T[(12 if v<128 else 16)*64+(v&127)]
    return o
def portrait(n,cx,cy,cols):
    f=face(n);L=np.array([.05,.24,.62,.92])[f];s=gauss(L,.7);l=L*.62+s*.38;l=l[cy:cy+24,cx:cx+24];R=ramp(*cols,n=12);y,x=np.mgrid[:24,:24];l=np.clip(l+.05*(1-y/24)-.03*(x/24),.01,.99)
    q=np.zeros((24,24,4),"u1");q[...,:3]=tone(l,R,dith=.35);q[...,3]=255;return q
def sprite(rows,cols):
    q=np.zeros((len(rows),len(rows[0]),4),"u1")
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!=".":h=cols[c];q[y,x]=(int(h[:2],16),int(h[2:4],16),int(h[4:],16),255)
    return q
W_,H_=122,32
M=Metal(W_,H_,77);A=M.mat("06080e","182034","34486c","607ca8","9cb8dc","e0f0ff",n=9);B=M.mat("04060a","0e141e","1c2838","344860","586c88",n=8);K=M.mat("020306","080a12","10141e",n=4);Y=M.mat("180c02","6c3c04","d89018","ffd860",n=7)
M.fill(0,0,W_,H_,A,.42);M.plate(0,0,34,32,A,.50,.24);M.plate(34,2,88,17,A,.46,.22);M.plate(34,19,82,12,B,.40,.2);M.sunk(3,3,28,26,K,.1);M.sunk(36,4,84,13,K,.1);M.sunk(37,20,77,10,K,.1)
for x,y in((1,1),(32,1),(1,30),(32,30),(119,3),(119,16)):M.l[y,x]=.95
M.grime(k=.05);p=Pic(W_,H_);M.paint(p,.5);pl=np.zeros((H_,W_,4),"u1");pl[...,:3]=p.c;pl[...,3]=255
for y,x0,x1 in((0,34,W_),(1,34,W_),(H_-1,34,W_),(H_-1,0,1),(0,0,1),(2,W_-1,W_),(18,W_-1,W_)):pl[y,x0:x1,3]=0
pl[19:,116:,3]=0;pl[30,115,3]=0
warm=("0c0608","3c1c14","8c4c28","d8945c","f8d0a0","fff4e0");dark=("08060c","2c1a1c","6c4030","b87c58","ecbc94","fff0dc");cool=("0a060a","381c1c","885040","d89c78","fcd4b8","fffaf0")
faces=[portrait(1,4,2,warm),portrait(3,6,3,dark),portrait(5,2,2,cool)]
def seg(c):
    q=np.zeros((9,4,4),"u1");q[...,3]=255
    for y in range(9):
        k=(.55,.95,1,.9,.8,.7,.6,.5,.38)[y]
        for x in range(4):v=k*(1.08 if x==0 else .8 if x==3 else 1);q[y,x,:3]=[min(255,int(i*v+ (60 if y==2 else 0))) for i in c]
    return q
full,low,empty=seg((255,96,40)),seg((255,40,40)),seg((40,26,30));good=seg((70,220,110));mid=seg((250,190,50))
v=rom[0x20000+0:0];h=None
head=sprite(["..kkkk..",".kaabbk.","kaabbbbk","kabffffk","kafkfkek","kbffffek",".kfeeek.","..kkkk.."],dict(k="140808",a="fff0b0",b="d8a040",f="f8c898",e="b87048"))
L=[pl]+faces+[good,mid,low,empty,head]
b=bytes([len(L)])+b"".join(rgba(q) for q in L);q=zlib.compressobj(9,zlib.DEFLATED,-15);z=q.compress(b)+q.flush();open(OUT+"/l96.z","wb").write(z);print("hud",len(z))
