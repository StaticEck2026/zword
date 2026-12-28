"""which tiles the game's own map has where, for the whole rink"""
import os,sys;D=os.path.dirname(os.path.abspath(__file__));os.chdir(D+"/..");sys.path.insert(0,".")
from views import *;from collections import Counter
n=4+61440+8192+2048+32+2048
def base():
    T=[[Counter() for _ in range(105)] for _ in range(36)]
    for f in sorted(glob.glob("cov/view*.bin")):
        for r in np.fromfile(f,"u1").reshape(-1,n):
            ram=r[-2048:]
            if r[3]==5 and r[2]in(6,7,8) and ram[0x32]==0:
                m=r[4+61440+8192:][:2048];cx=(int(ram[0x40])+256*int(ram[0x41]))//8+1;cy=int(ram[0x42])//8+1
                for y in range(cy,min(cy+28,30)):
                    for x in range(cx,min(cx+30,105)):
                        q=x%64;T[y][x][int(m[(q>>5)*1024+y*32+(q&31)])]+=1
    return np.array([[(c.most_common(1)[0][0] if c else 0) for c in l] for l in T],"u1"),np.array([[(c.most_common(1)[0][1]/sum(c.values()) if c else 0) for c in l] for l in T])
if __name__=="__main__":
    B,q=base();print((q>.95).sum(),(q==0).sum());np.savez("basemap.npz",B=B,q=q)
    for l,p in zip(B,q):print("".join("." if c<.95 else "%x"%(v&15) for v,c in zip(l,p)))
