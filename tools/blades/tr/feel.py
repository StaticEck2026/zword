import sys,os,subprocess,numpy as np
from st import s16
# keys for the steered man; per picture his speed and way
S=[(2330,"l"),(2390,""),(2450,"r"),(2510,"l"),(2560,"d"),(2600,"u"),(2650,"ur"),(2690,"r"),(2730,"")]
for old in(1,0):
    e=dict(os.environ,TRACE="1");e.update(OLD="1") if old else 0
    p=subprocess.run(["rs/target/release/blades_bench","426x240","tr/z","0:S 700: "+" ".join("%d:%s"%q for q in S),"2790"],env=e,stdout=subprocess.PIPE).stdout
    i=0;R={}
    while i+2053<=len(p):m=p[i+2052];R[int.from_bytes(p[i:i+4],"little")]=np.frombuffer(p,"u1",2048,i+4).astype(int);i+=2053+8*m
    print("old" if old else "new","phase %x"%R[2400][0x30])
    for f in range(2326,2788,6):
        if f not in R:continue
        r=R[f];w=r[0x602];vx,vy=s16(r[0x3f6+w]*256+r[0x3e9+w])/256,s16(r[0x410+w]*256+r[0x403+w])/256
        k=[q for t,q in S if t<=f][-1:];print("%d %-2s u%d%d keys %x m%d way %d v %.2f (%.2f %.2f)"%(f,k[0] if k else "",r[0x1c],r[0x1d],r[0x42a+w],w,r[0x38e+w],np.hypot(vx,vy),vx,vy),end=" | " if (f//6)%4 else "\n")
    print()
