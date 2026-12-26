import glob,sys
from PIL import Image,ImageDraw
L=sorted(glob.glob("pkg/characters/%s*/**/sheet.png"%sys.argv[1],recursive=True)+glob.glob("pkg/items_and_effects/%s*/**/sheet.png"%sys.argv[1],recursive=True))
W=1560;C=Image.new("RGB",(W,9000),(100,100,120));D=ImageDraw.Draw(C);x=y=h=0
for f in L:
    i=Image.open(f).convert("RGBA");i=i.resize((max(1,i.size[0]//2*1),max(1,i.size[1]//2)),Image.NEAREST) if len(sys.argv)<3 else i
    if x+max(i.size[0],150)>W:x=0;y+=h+16;h=0
    D.text((x,y),f.split("/")[-2][:26],fill=(255,255,0));C.paste(i,(x,y+11),i);x+=max(i.size[0],150)+6;h=max(h,i.size[1])
C=C.crop((0,0,W,y+h+14));print(C.size);C.save("sh_%s.png"%sys.argv[1])
