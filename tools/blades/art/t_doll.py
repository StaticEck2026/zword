"""The jointed skater of the game against the drawings he was made from: how many dots differ."""
from poses import *
import subprocess,os
T=[];Q=[]
for name,_,_,F in ALL:
    for i,(t,q) in enumerate(F):
        for a in(0,pi/4,pi/2,3*pi/4,pi,5*pi/4,-pi/2,-pi/4,.3,2.0,4.1):Q.append((name,i,a,q));T+=flat(q)+[a]
np.array(T,"<f4").tofile("v/poses.bin")
b=subprocess.run([D+"/../rs/target/release/blades_bench"],env=dict(os.environ,DOLL="v/poses.bin"),stdout=subprocess.PIPE).stdout;p=0;bad=[]
for name,i,a,q in Q:
    w,h,ox,oy,foot=np.frombuffer(b,"<i4",5,p);p+=20;g=np.frombuffer(b,"u1",w*h,p).reshape(h,w);p+=w*h
    o=np.zeros((92,112),int);o[64+oy:64+oy+h,56+ox:56+ox+w]=g;e=Doll({**q,"fx":[]},a).picture(112,92,56,64);n=(o!=e).sum();bad.append((n,name,i,round(a,2)))
    if n>25:S=np.hstack([o,e])
bad.sort(key=lambda z:-z[0]);print("poses",len(bad),"the same",sum(b[0]==0 for b in bad),"up to 3 dots",sum(b[0]<4 for b in bad),bad[:8])
import collections
C=collections.Counter();p=0
for name,i,a,q in Q:
    w,h,ox,oy,foot=np.frombuffer(b,"<i4",5,p);p+=20;g=np.frombuffer(b,"u1",w*h,p).reshape(h,w);p+=w*h
    o=np.zeros((92,112),int);o[64+oy:64+oy+h,56+ox:56+ox+w]=g;e=Doll({**q,"fx":[]},a).picture(112,92,56,64)
    for y,x in np.argwhere(o!=e):C[int(o[y,x]),int(e[y,x])]+=1
print("mine, drawing",C.most_common(16))
