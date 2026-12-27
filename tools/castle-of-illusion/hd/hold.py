import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import blk
from blk import *
sys.path.insert(0,H+"/..");os.chdir(H+"/..")
from spr import smap,w,B7
import subprocess
from PIL import ImageDraw
im=Image.new("RGB",(1400,900),(90,90,110));D=ImageDraw.Draw(im);y=0;seen={}
for L,A in rooms:
    subprocess.run([H+"/ht","%d.%d@%d@60"%(L,A,200),"5","-","-","god","plain","log"],cwd=H+"/v",capture_output=True);v=open(H+"/v/vram.bin","rb").read();pal=rgb(pal32(L))[16:]
    for li in(0x55a9,0x55b5,0x55c1):
        s=smap(li);parts=s[1];o=np.zeros((16,16),"u1")
        for q in parts:
            dy,dx,t=q[0],q[1],q[2];t=((t if isinstance(t,int) else int(t)))&~1
            for j in range(16):
                b=v[t*32+j*4:t*32+j*4+4]
                for i in range(8):
                    c=sum((b[k]>>(7-i)&1)<<k for k in range(4))
                    if c:o[(dy+16+j)%16 if dy<0 else j,(dx+8+i)%16]=c
        t0=(parts[0][2])&~1;h=0
        for z in v[t0*32:t0*32+64]:h=(h*31+z)&0xffff
        if h in seen:seen[h].append((L,A,hex(li)));continue
        seen[h]=[(L,A,hex(li))];n=len(seen)-1;X,Yy=n%14*98,n//14*100;p=Image.fromarray(pal[o]).resize((64,64),0);im.paste(p,(X,Yy+24));D.text((X,Yy),"%x %d.%d"%(li,L,A),fill="white");D.text((X,Yy+11),"%04x"%h,fill="yellow")
im.save(H+"/v/o4.png")
for h,k in seen.items():print("%04x"%h,k)
