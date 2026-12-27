"""The game's data: the cartridge without its program. Where the game reads parts of its program as numbers, the surroundings stay."""
import numpy as np,pickle,glob,os
r=np.fromfile("sw.nes","u1")[16:];I=pickle.load(open("trace.pkl","rb"))["ins"]
k=np.zeros(0x20000,bool);z=k.copy()
for f in glob.glob("cov/check*.bin"):k|=(np.fromfile(f,"u1")[:0x20000]&2)>0
for (b,a),v in I.items():
    if b<16:p=b*0x2000+(a&0x1fff);z[p:p+v[3]]=True
for a in np.flatnonzero(k&z):k[max(0,a-128):a+256]=True
o=r.copy();o[:0x20000][z&~k]=0;os.makedirs("rs/game/data",exist_ok=True);o.tofile("rs/game/data/sw.dat");print("program bytes",z.sum(),"kept because read as numbers",(z&k).sum())
