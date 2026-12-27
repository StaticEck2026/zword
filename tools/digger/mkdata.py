"""The game's data: the cartridge without its program. Where the game reads parts of its program as numbers, the surroundings stay."""
import numpy as np,pickle,glob,os
r=np.fromfile("rom/digger.nes","u1")[16:];I=pickle.load(open("trace.pkl","rb"))["ins"]
k=np.zeros(0x20000,bool);z=k.copy()
for f in glob.glob("cov/check*.bin"):k|=(np.fromfile(f,"u1")[:0x20000]&2)>0
for f in glob.glob("cov/h*.pkl"):k|=(pickle.load(open(f,"rb"))[0][:0x20000]&2)>0
for (b,a),v in I.items():p=b*0x8000+(a&0x7fff);z[p:p+v[3]]=True
for a in np.flatnonzero(k&z):k[max(0,a-128):a+256]=True
o=r.copy();o[z&~k]=0;os.makedirs("rs/game/data",exist_ok=True);o.tofile("rs/game/data/digger.dat");print("program bytes",z.sum(),"kept because read as numbers",(z&k).sum())
