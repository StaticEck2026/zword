"iso.py IMAGE [PATH OUT]: the files on an ISO 9660 disc; or takes one out"
import struct,sys
class Iso:
    def __init__(s,p):
        s.f=open(p,"rb");v=s.at(16*2048,2048);assert v[1:6]==b"CD001";s.sys=v[8:40];s.vol=v[40:72];s.date=v[813:830];s.files={};r=v[156:190];s.walk(struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0],"")
    def at(s,o,n):s.f.seek(o);return s.f.read(n)
    def walk(s,l,n,p):
        d=s.at(l*2048,n);i=0
        while i<n:
            k=d[i]
            if k==0:i=(i//2048+1)*2048;continue
            e=d[i:i+k];name=e[33:33+e[32]];i+=k
            if name in(b"\0",b"\1"):continue
            a,m=struct.unpack_from("<I",e,2)[0],struct.unpack_from("<I",e,10)[0];q=p+"/"+name.decode("latin1").split(";")[0]
            if e[25]&2:s.walk(a,m,q)
            else:s.files[q]=(a*2048,m)
    def read(s,q,o=0,n=None):a,m=s.files[q];return s.at(a+o,min(m-o,n if n is not None else m))
if __name__=="__main__":
    I=Iso(sys.argv[1])
    if len(sys.argv)>2:open(sys.argv[3],"wb").write(I.read(sys.argv[2]))
    else:
        print(I.sys,I.vol,I.date,len(I.files),"files",sum(m for _,m in I.files.values()))
        for q,(a,m) in sorted(I.files.items(),key=lambda x:x[1][0]):print("%11d %10d %s  %s"%(a,m,q,I.at(a,16).hex(" ")))
