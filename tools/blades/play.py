"""random play for coverage: play.py seed pictures"""
from see import *;import random,pickle
seed,k=map(int,sys.argv[1:3]);r=random.Random(seed);n=Nes();rt=seed%3==0;held=0;more=0
for i in range(k):
    if more==0:
        held=r.choice((1,2,1,2,3,UP,DN,LT,RT,RT,LT,RT|1,LT|1,UP|1,DN|2,RT|2,LT|2,UP|RT,DN|LT,0,0,STA if r.random()<.5 else 0));more=r.choice((2,4,9,20,40,60))
        if i<2500:held=r.choice((STA,STA,0,DN,UP,1,RT,SEL));more=r.choice((3,3,20,40))
    more-=1
    p=held if not(i<1500 and seed%4==0) else 0
    (n.real if rt else n.ideal)(p)
    if n.jam:print("jam",seed,i,hex(n.jam));break
pickle.dump((n.cov.copy(),n.text(1)and eval(n.text(1))),open("cov/h%d.pkl"%seed,"wb"))
