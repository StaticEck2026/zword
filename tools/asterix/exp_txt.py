import csv,os
from maps import *
os.makedirs("pkg/text",exist_ok=True)
CH={0:" ",1:"O",0x21:"X",0x22:"Y",0x25:"'",0x2e:'"',0x2f:"©",0x2d:"&",0x26:"!",0x27:".",0x30:"/",0x28:",",0x2a:"?",0x2b:"-",0x29:":"}
for i in range(1,10):CH[1+i]=str(i)
for i,c in enumerate("ABCDEFGHIJKLMNPQRSTUVW"):CH[0xb+i]=c
def cells(p,wd):v=np.frombuffer(MAPS[p][0],"<u2");return v[:len(v)//wd*wd].reshape(-1,wd)&0x1ff
if __name__=="__main__":
    un={}
    for p in [0x5d491,0x5d5c0]+[q for q in sorted(MAPS) if 0x5f42f<=q<0x5fc00]:
        v=cells(p,29 if p>=0x5f42f else 28)-(0x100 if p>=0x5f42f else 0)
        print(hex(p))
        for r in v:
            t="".join(CH.get(int(x),"{%x}"%x) for x in r).rstrip()
            if t:print("  ",t)
    s=SMS()
    for t in(1802,2959-1802,4116-2959):
        s.fast(t);v=np.array(s.vram[0x3800:0x3f00]).reshape(28,32,2);v=v[:,:,0]+256*(v[:,:,1]&1)
        for r in v:
            t="".join(CH.get(int(x),"{%x}"%x) for x in r).rstrip()
            if t:print("  ",t)
