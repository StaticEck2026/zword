# one picture of the middle of the rink from every script that gets there
import subprocess,os,sys;from PIL import Image
W=[]
for s in map(int,sys.argv[1:]):
    n=",".join(str(i) for i in range(500,9000,260))
    subprocess.run(["./rs/target/release/bench","rom.bin","9001","out/k%d.txt"%s,"-"],env=dict(os.environ,SHOTS=n,LOOK="rink.dat"),stdout=subprocess.DEVNULL)
    best=None
    for i in range(500,9000,260):
        im=Image.open("out/s%05d.ppm"%i).convert("RGB")
        if im.width==256:
            p=im.load();b=sum(1 for x in range(0,256,2) for y in range(0,224,2) if p[x,y]in((26,62,150),)or(p[x,y][2]>150 and p[x,y][0]<70 and p[x,y][1]<110))
            if best is None or b>best[0]:best=(b,im.copy())
    if best:W.append(best[1])
w=Image.new("RGB",(4*260,(len(W)+3)//4*228))
for i,im in enumerate(W):w.paste(im,(i%4*260,i//4*228))
w.resize((w.width*3//2,w.height*3//2),0).save("out/a.png")
