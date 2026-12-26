import living as L,sys
from kit import *
from PIL import Image
C=np.zeros((230,700,4),'u1');C[:]=[0,85,170,255];x=y=2;hh=0
for n in L.ORDER[int(sys.argv[1]):]:
    for s in L.SP[n]:
        if x+s.shape[1]>696:x=2;y+=hh+3;hh=0
        put(C,s,x,y);x+=s.shape[1]+3;hh=max(hh,s.shape[0])
C=C[:y+hh+3];Image.fromarray(C[...,:3]).resize((2100,C.shape[0]*3),0).save('a.png');print(len(L.ALL),len(L.ORDER))
