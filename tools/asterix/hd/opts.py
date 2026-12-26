# the three line styles next to each other, cut from the same two moments at full size
from PIL import Image,ImageDraw,ImageFont
import sys
F=ImageFont.truetype("../hd/LuckiestGuy.ttf",40);N=[("old","BEFORE"),("A","OPTION A   HAIRLINE"),("B","OPTION B   FINE PEN"),("C","OPTION C   FINE EDGE, HAIRLINE INSIDE")]
w,h=840,640;G=Image.new("RGB",(2*w+60,2*(h+70)+20),(20,24,38));D=ImageDraw.Draw(G)
for i,(s,t) in enumerate(N):
    x,y=20+i%2*(w+20),10+i//2*(h+70);D.text((x+6,y+8),t,font=F,fill=(255,226,122))
    G.paste(Image.open("../hd/o_%s_a.png"%s).convert("RGB").crop((840,330,1260,970)),(x,y+58));G.paste(Image.open("../hd/o_%s_b.png"%s).convert("RGB").crop((800,580,1220,1080)).resize((420,500)).crop((0,0,420,500)) if 0 else Image.open("../hd/o_%s_b.png"%s).convert("RGB").crop((820,330,1240,970)),(x+420,y+58))
G.save("../../asterix-hd-line-options.png")
