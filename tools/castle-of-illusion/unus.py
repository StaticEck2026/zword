import numpy as np
from fmt import *
c=np.load("covall.npy");R=np.frombuffer(ROM,"u1");p=0;tot=0
# mickey frames used by his list
u=np.zeros(len(R),bool)
for st in range(67):
    q=w(0x32bd+8*st+6);n=ROM[0x32bd+8*st+2]
    for i in range(n+1 if st!=21 else 3):
        e=w(q+2*i);a=(4 if ROM[e]&128 else 3)*0x4000+(w(e+1)&0x3fff);u[a:a+384]=1
print("mickey used frames bytes",u.sum(),"read in play",((c[0xc000:0x14000]&6)>0).sum())
while p<len(R):
    if c[p]&7 or u[p]:p+=1;continue
    q=p
    while q<len(R) and not c[q]&7 and not u[q]:q+=1
    s=R[p:q];nz=((s!=255)&(s!=0)).sum()
    if nz>40:print(hex(p),"bank %d:%04x"%(p>>14,0x8000|p&0x3fff if p>=0x8000 else p),q-p,"nonfiller",nz,bytes(s[:16]).hex())
    p=q
