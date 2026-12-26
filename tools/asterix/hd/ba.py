import sys;sys.path[:0]=["../hd","."]
from hdcommon import *
import pickle
from PIL import Image,ImageDraw,ImageFont
s=boot();b=s.save();O=[];F=ImageFont.truetype("../hd/LuckiestGuy.ttf",44)
for run,at in(("run0_2",170),("run1_1",300)):
    s.load(b);pl,h,x=pickle.load(open("../hd/%s.pkl"%run,"rb"));restore(s);enter(s,0,1,0x30,0x80,pl);s.fast(30,0);t=0
    for a,n in h:
        for k in range(n):
            if t==at+1:s.l.runframe(1);o=s.img()
            s.fast(1,a if k<n-3 else a&~B2);t+=1
        if t>at+30:break
    O.append((o.resize((1440,1080),0),Image.open("../hd/still_%s_%d.png"%(run,at)).convert("RGB")))
G=Image.new("RGB",(1440+1920+60,2*1080+20+70),(20,24,38));D=ImageDraw.Draw(G)
D.text((20,14),"MASTER SYSTEM",font=F,fill=(255,226,122));D.text((1480,14),"ASTERIX HD PREVIEW",font=F,fill=(255,226,122))
for i,(a,c) in enumerate(O):G.paste(a,(0,70+i*1100));G.paste(c,(1460,70+i*1100))
G.resize((G.width*2//3,G.height*2//3),Image.LANCZOS).save("../../asterix-hd-before-after.png")
