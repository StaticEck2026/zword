# cmp.py K,x,y ...  (fine dots of my picture): mine above, the original below, 600x360 pieces
import sys;from cv import *
L=[tuple(map(int,a.split(","))) for a in sys.argv[1:]];n=len(L);S=Image.new("RGB",(n*604,724))
for i,(k,x,y) in enumerate(L):
    a=whole(k);C=cave(k);b=np.asarray(render(C) if not isinstance(render(C),tuple) else render(C)[0]);b=b[...,:3].repeat(2,0).repeat(2,1)
    for j,q in enumerate((a,b)):S.paste(Image.fromarray(q[y:y+360,x:x+600].astype("u1")),(i*604,j*364))
S.save("v/cmp.png")
