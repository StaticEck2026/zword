import sys;from men import *;from PIL import Image,ImageDraw
ids=[int(x,16) for x in sys.argv[1].split()];z=11;W_=6;cw,ch=33*z,31*z
S=Image.new("RGB",(W_*cw,-(-len(ids)//W_)*ch),(211,233,246));d=ImageDraw.Draw(S)
for i,n in enumerate(ids):
    o,x0,y0=draw(n);p=palette(0x12,0x16);x,y=i%W_*cw,i//W_*ch;im=Image.fromarray(p[o]).resize((o.shape[1]*z,o.shape[0]*z),0);m=Image.fromarray(((o>0)*255).astype("u1")).resize(im.size,0);S.paste(im,(x+z,y+12),m);d.text((x,y),"%x %dx%d at %d,%d"%(n,o.shape[1],o.shape[0],x0,y0),fill=(0,0,0))
S.save("v/a.png");print(S.size)
