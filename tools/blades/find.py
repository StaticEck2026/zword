import sys;from op import *;from rom import prg
from d import show
# every instruction that touches the picture, sound or pad registers, wherever decoding could start
pat=[bytes([o,r&255,r>>8]) for o in (0xad,0x2c,0xae,0xac) for r in (0x2002,0x2007,0x4015,0x4016,0x4017,0x2004)]
raw=[prg[b*0x8000:b*0x8000+0x4000] for b in range(7)]+[prg[7*0x8000+0x4000:]]
for b,p in enumerate(raw):
    for q in pat:
        i=p.find(q)
        while i>=0:
            a=(0x8000 if b<7 else 0xc000)+i;print(b,hex(a),dec(prg,b,a)[:3],[ (x[1],hex(x[3] or 0)) for x in show(b,a+3,a+8)]);i=p.find(q,i+1)
    for r in range(0x4010,0x4014):
        i=p.find(bytes([0x8d,r&255,0x40]))
        while i>=0:print(b,hex((0x8000 if b<7 else 0xc000)+i),"STA",hex(r));i=p.find(bytes([0x8d,r&255,0x40]),i+1)
