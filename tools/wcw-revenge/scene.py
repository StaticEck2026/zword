# whole scene from the game's own node list in RAM (every node, on or off camera) -> triangles
from dl import *
def nodes(m):
    U=lambda a:struct.unpack(">I",m[a:a+4])[0];r=[];N=len(m);w=np.frombuffer(m,">u4")
    for a in range(0x50000,0x3f0000,4):
        p=w[(a+0x14)>>2]
        if 0x80200000<=p<0x80400000 and p&7==0:
            v=w[(a+0xc)>>2]
            q=int(p)&0x7fffff
            L=w[(a+0x10)>>2]
            if not 0x80100000<=v<0x80400000 or not(w[(q+0x30)>>2]==v or 0x80100000<=L<0x80400000 and (w[q>>2]==0 or w[(q+0x34)>>2]==L)):continue
            M=np.frombuffer(m[a+0x5c:a+0x9c],">f4").reshape(4,4)
            if not np.isfinite(M).all() or abs(M[:3,3]).max()>1e-6 or abs(M[3,3]-1)>1e-6 or abs(np.linalg.det(M[:3,:3])) <1e-6:continue
            dv=w[(q+0x30)>>2] if w[q>>2]==1 and 0x80100000<=w[(q+0x30)>>2]<0x80400000 else 0
            r.append((a,int(dv or v)&0x7fffff,(0 if not dv else struct.unpack(">h",m[q+0x2c:q+0x2e])[0],m[a+0x18]),(int(L) or U(q+0x34))&0x7fffff,M.astype(float),int(w[q>>2]),m[a+0x18:a+0x1c].hex()))
    return r
def files(m):
    U=lambda a:struct.unpack(">I",m[a:a+4])[0];p=U(0x307a4);r={}
    while p:
        p&=0x7fffff;r[struct.unpack(">H",m[p+8:p+10])[0]]=(U(p+4)&0x7fffff);p=U(p)
    return r
if __name__=="__main__":
    import sys,collections
    for f in sys.argv[1:]:
        m=open(f,"rb").read();n=nodes(m);print(f,len(n),"files",len(files(m)),collections.Counter((x[5],x[2][1]) for x in n))
        for x in n[:12]:print(hex(x[0]),hex(x[1]),x[2],hex(x[3]),x[4][3].round(1),x[5],x[6])
