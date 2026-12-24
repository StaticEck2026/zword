import sys,struct,json
import os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P=int(sys.argv[1]) # part 0..3
Z={11:[26,33,40,47,54,61,68,75],13:[30,38,46,55],1:[42,52,62,72],3:[45,54,63,72,87],4:[55,65,75],5:[74,85,95],9:[52,62],10:[60,70,80,88],14:[58,70,80],
 20:[21],22:[60],23:[10,20],24:[22],25:[28],26:[62],27:[8],28:[60],29:[73],30:[74],31:[73]}
V={1:30,3:48,4:40,5:45,9:14,10:20,11:35,13:60,14:30}
L=[(p,n) for p in sorted(Z) for n in Z[p]][P::4]
if __name__=="__main__":
    ev=b"";d=20
    def e(dl,c,a,b=0):
        global ev
        while dl>255:ev+=bytes([255,0xf0,255,255]);dl-=255
        ev+=bytes([dl,c,a,b])
    for p,n in L:
        e(d,0xc0,p);e(0,0x90,n,V.get(p,127));e(180,0x80,n,0);d=80
    e(200,0xf0,255,255);ev+=bytes([1,0,255,255,255,255])
    R=bytearray(open("rom/nhl94.bin","rb").read());p=bytearray(open("snd/p.bin","rb").read());p[-2:]=(48).to_bytes(2,"big")
    R[0x300:0x306]=b"\x4e\xf9\x00\x0f\xfb\x20";R[0xffb20:0xffb20+len(p)]=p
    R[0x2cef2:0x2cef2+len(ev)]=ev;open(f"snd/ins/s{P}.bin","wb").write(R);print(len(L)*260//60+8)
