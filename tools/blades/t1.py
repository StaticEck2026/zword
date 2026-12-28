from see import *
import time
for mode in("ideal","real"):
    n=Nes();P=[];t=time.time()
    for i in range(3000):
        pad=0
        if i in(1500,1501,1502,1800,1801,1802,2100,2101,2102):pad=STA
        r=(n.ideal if mode=="ideal" else n.real)(pad)
        if i%125==60:P.append(n.image())
        if n.jam:print("jam",i,hex(n.jam));break
    print(mode,time.time()-t,"late",n.g(9));sheet(P,"v_%s.png"%mode,6)
