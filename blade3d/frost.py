"""python frost.py -> app/frost.png: the skin of the ice, how it leans to and fro (red, green): old scratches of skates, drops of water that froze. Repeats at the edges."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as G
N=512;K=2;rng=np.random.default_rng(7);h=np.zeros((N,N))
for s,a in((26,1.0),(9,.42),(3,.10)):
    n=G(rng.standard_normal((N,N)),s,mode="wrap");h+=a*n/n.std()
im=Image.new("L",(N*K,N*K),0);d=ImageDraw.Draw(im)
for i in range(210):
    r=rng.uniform(140,1500);a=rng.uniform(0,2*np.pi);l=rng.uniform(.10,.5);cx,cy=rng.uniform(-r,N*K+r,2);v=int(rng.uniform(60,255))
    for ox in(-N*K,0,N*K):
        for oy in(-N*K,0,N*K):d.arc((cx-r+ox,cy-r+oy,cx+r+ox,cy+r+oy),np.degrees(a),np.degrees(a+l),fill=v,width=2)
c=np.asarray(im.resize((N,N),3),float)/255;h-=c*1.3
x=(np.roll(h,-1,1)-np.roll(h,1,1));y=(np.roll(h,-1,0)-np.roll(h,1,0));k=4*max(x.std(),y.std())
o=np.stack([np.clip(.5+x/k*.5,0,1),np.clip(.5+y/k*.5,0,1),np.clip(c,0,1)],2);Image.fromarray((o*255).astype("u1")).save("app/frost.png")
