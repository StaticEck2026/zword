from blk import *;from PIL import ImageDraw
for l in map(int,sys.argv[1:]):
    L=lev(l);ids,c=np.unique(L["m"],return_counts=True);n=len(ids);W=16;im=Image.new("RGB",(W*76,-(-n//W)*92),(60,60,60));d=ImageDraw.Draw(im)
    B=draw(dict(L,w=16,h=16,map=bytes(range(256))))
    for i,b in enumerate(ids):
        y,x=divmod(int(b),16);q=Image.fromarray(B[y*32:y*32+32,x*32:x*32+32]).resize((64,64),0);im.paste(q,(i%W*76,i//W*92+12));d.text((i%W*76,i//W*92),"%02x:%x n%d"%(b,L["col"][b],c[i]),fill="white")
    im.convert("RGB").save("v/blk%02d.png"%l);print(l,L["w"],L["h"],n,"col values",np.unique(L["col"][ids]))
