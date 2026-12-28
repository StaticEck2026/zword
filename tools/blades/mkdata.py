"""The game's data: the cartridge without its program. Where the game reads parts of its program as numbers, the surroundings stay."""
import numpy as np,pickle,glob,os
from rom import prg
r=np.frombuffer(prg,"u1");I=pickle.load(open("trace.pkl","rb"))["ins"]
k=np.zeros(0x40000,bool);z=k.copy()
for f in glob.glob("cov/check*.bin"):k|=(np.fromfile(f,"u1")[:0x40000]&2)>0
for f in glob.glob("cov/h*.pkl"):k|=(pickle.load(open(f,"rb"))[0][:0x40000]&2)>0
for (b,a),v in I.items():p=b*0x8000+(a&0x7fff);z[p:p+v[3]]=True
print("read as numbers though program",[hex(x) for x in np.flatnonzero(k&z)][:40])
for a in np.flatnonzero(k&z):k[max(0,a-32):a+64]=True
o=r.copy();o[z&~k]=0
o=np.concatenate([o[b*0x8000:b*0x8000+0x4000] for b in range(7)]+[o[7*0x8000+0x4000:]]);o.tofile("rs/game/data/blades.dat");print("program bytes",z.sum())
