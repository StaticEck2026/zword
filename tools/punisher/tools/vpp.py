"vpp.py PATH [list]: a Volition package inside the disc; version 3, 2048 byte blocks"
import struct,sys,collections,zlib
sys.path.insert(0,"./tools")
from iso import Iso
I=Iso("./iso/game.iso")
def head(q):
    d=I.read(q,0,2048);return struct.unpack_from("<8I",d),d
if __name__=="__main__":
    q=sys.argv[1];h,d=head(q);print(q,I.files[q][1],[hex(x) for x in h]);d=I.read(q,0,8192)
    for a in range(0,64,32):print(d[a:a+32].hex(" "))
    for a in range(2048,2048+320,32):print(a,d[a:a+32].hex(" "),d[a:a+32].decode("latin1").__repr__())
