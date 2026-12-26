# plays the situations of rs/game/src/fixes.rs in the native version; FIXES=1: with the fixes, otherwise as the original does it
import os,sys;os.environ["DIFFOK"]="1";os.environ["CMPLIB"]=os.environ.get("CMPLIB","libfix");os.environ["EV"]="4000000000";os.environ["LIM"]="0"
import cmpt,ctypes as C,numpy as np,random
from jobs import *;from collections import Counter
s=boot();b=s.save();RR=np.ctypeslib.as_array((C.c_uint8*8192).in_dll(s.l,'ram'));O=s.ram
def st(V):return int(V[0x92]),int(V[0x200]),int(V[0x20b]),(int(V[0x20d])+int(V[0x71])+256*int(V[0x72])+256*int(np.int8(V[0x213])))
def frame(pad):return s.l.g_frame(0xff&~pad&0xff,0)
def arrive(W,A,z,p,press,side=0):
    "down a well, a jump at picture `press` after arriving; what happens"
    s.load(b);restore(s);enter(s,W,A,z[2],max(20,z[3]-60),p);put(O,z[2],z[3]-20)
    for i in range(4):s.fast(1,DOWN)
    if not s.l.g_start():return "nostart"
    T=[];a=None
    for f in range(190):
        V=RR;v=st(V)
        if a is None and T and v[0]!=T[-1][0]:a=f
        T.append(v);pad=0
        if a is None:pad=DOWN
        if a is not None and press is not None and 0<=f-a-press<6:pad=B2|side
        alive(V);frame(pad)
    if a is None:return "not entered"
    T.append(st(RR));back=any(t[0]==T[0][0] for t in T[a:]);air=[t for t in T[a:a+60] if t[1]==4]
    return "back above" if back else "jumped" if air and air[0][2]<60 else "falls"
if __name__=="__main__":
    c=Counter();ex=[]
    for W in range(9):
        for A in range(NR[W]):
            for z in zones(W,A):
                if z[4]!=1 or z[1]!=2:continue
                for p in(0,1)[:1]:
                    for q in range(18,34):
                        r=arrive(W,A,z,p,q);c[r]+=1
                        if r in("nostart","not entered"):break
                        if r in("back above","jumped"):ex.append((W+1,A+1,z[2],p,q,r))
    print("wells:",dict(c),"first",ex[:3])
