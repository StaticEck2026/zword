"""The game's data: the cartridge without its program. Where the game reads past the end of a table into its program, the surroundings stay."""
import numpy as np,glob,os
from z2c import I
r=np.fromfile("ast.sms","u1");k=np.zeros(0x80000,bool)
for f in glob.glob("dcov/*.npy"):k|=(np.load(f)&4)>0
z=np.zeros(0x80000,bool)
for p in I:z[p:p+I[p][0]]=True
for a in np.flatnonzero(k&z):k[max(0,a-32):a+64]=True
o=r.copy();o[z&~k]=0;o.tofile("rs/game/data/asterix.dat");print("program bytes",z.sum(),"kept because read as data",(z&k).sum())
