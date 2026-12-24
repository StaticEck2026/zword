# sw.py prefix.. : pictures taken while the camera moves dot by dot: every column of every picture must agree with one long strip of rink
import sys,glob,numpy as np
from PIL import Image
from collections import Counter
ICE=np.array([136,238,238])
for p in sys.argv[1:]:
    A=[]
    for f in sorted(glob.glob(p+"_*.png"))[20:]:
        a=np.array(Image.open(f).convert("RGB")).astype(int)
        if (np.abs(a[60:480]-ICE).sum(2)<20).mean()>.35:A.append(a)
    on=np.max([a.sum(2)>40 for a in A],0);c=np.where(on[60:480].mean(0)>.3)[0];x0,x1=c[0],c[-1]+1;sc=(x1-x0)/256
    X=(x0+(np.arange(256)+.5)*sc).astype(int);G=np.array([a[60:480:4][:,X] for a in A])
    ice=[(np.abs(g-ICE).sum(2)<20).mean() for g in G];r=G[int(np.argsort(ice)[len(ice)*3//4])]
    S=[]
    for g in G:
        S.append(min(((np.abs(g[:,max(0,-s):256-max(0,s)]-r[:,max(0,s):256+min(0,s)]).sum(2)>90).mean(),s) for s in range(-18,19)))
    w=np.array([m[0] for m in S]);S=np.array([m[1] for m in S]);lo=S.min();n=S.max()-lo
    W=np.full((G.shape[1],256+n,len(G),3),-1)
    for i,s in enumerate(S):W[:,s-lo:s-lo+256,i]=G[i]
    M=np.ma.median(np.ma.masked_less(W,0),axis=2).filled(0)
    E=np.array([(np.abs(g-M[:,s-lo:s-lo+256]).sum(2)>90).mean(0) for g,s in zip(G,S)])
    print(p,"box",int(x0),int(x1),"dot",round(float(sc),3),"pictures",len(G),"positions",len(set(S.tolist())),"of",n+1,"| left",np.median(E[:,:3],0).round(3),"mid",round(float(np.median(E[:,5:-5])),3),"right",np.median(E[:,-3:],0).round(3),"| worst picture",round(float(E.mean(1).max()),3))
