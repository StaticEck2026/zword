import sys,numpy as np
from snd import *
i=int(sys.argv[1]);one(i,True);_,b=load("out/q%d.wav"%i);_,a=load("../nhl/snd/r/%d/s.wav"%i)
def sp(x):
    f,t,Z=stft(x.sum(1),44100,nperseg=2048,noverlap=2048-441);return np.log(np.abs(Z)[2:300]+50)
A=sp(a);B=sp(b)
for t in range(0,min(B.shape[1]-300,2400),200):
    w=B[:,t:t+300]-B[:,t:t+300].mean(1,keepdims=True);best=(-1,0)
    for l in range(-150,350,1):
        if t+l<0 or t+l+300>A.shape[1]:continue
        v=A[:,t+l:t+l+300];v=v-v.mean(1,keepdims=True);c=(v*w).sum()/np.sqrt((v*v).sum()*(w*w).sum())
        if c>best[0]:best=(c,l)
    print("t=%.1f lag %.2f corr %.2f"%(t/100,best[1]/100,best[0]),end="; ")
