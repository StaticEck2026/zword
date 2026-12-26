"""The game's data: the cartridge without its program. Where the game reads past the end of a table into its program, the surroundings stay."""
import numpy as np,glob,os
from z2c import I
r=np.fromfile("coi.sms","u1");k=np.zeros(0x40000,bool)
for f in glob.glob("cov*.npy")+glob.glob("dcov/w*.npy")+glob.glob("dcov/t?_0_*.npy"):k|=(np.load(f)&4)>0
z=np.zeros(0x40000,bool)
for p in I:z[p:p+I[p][0]]=True
for a in np.flatnonzero(k&z):k[max(0,a-128):a+256]=True
k[0x272c:0x282c]=True
o=r.copy();o[z&~k]=0;os.makedirs('rust/game/data',exist_ok=True);o.tofile("rust/game/data/castle.dat");print("program bytes",z.sum(),"kept because read as data",(z&k).sum())
