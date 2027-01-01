"""python chewed.py -> app/chewed.png: what skates do to ice. Red: the first cuts, green: the many later ones, blue: where the scraped-off snow lies. Repeats at the edges, 8 m wide."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
N=1024;S=2;rng=np.random.default_rng(99)
def cuts(n,lo,hi,wide,bright):
    im=Image.new("L",(N*S,N*S),0);d=ImageDraw.Draw(im)
    for _ in range(n):
        # strokes come in pairs, long and hardly bent; now and then a tight turn
        x,y=rng.random(2)*N*S;a=rng.random()*6.283;l=rng.uniform(lo,hi)*N*S/8;k=rng.normal(0,.16) if rng.random()<.75 else rng.choice([-1,1])*rng.uniform(.5,1.3);m=int(l/7)+3;step=l/m;p=[(x,y)];v=rng.uniform(*bright)
        for i in range(m):a+=k*step/(N*S/8);x+=np.cos(a)*step;y+=np.sin(a)*step;p.append((x,y))
        for q in range(2 if rng.random()<.35 else 1):
            o=q*rng.uniform(6,16)*S;pp=[(u-np.sin(a)*o,w+np.cos(a)*o) for u,w in p];r=max(1,int(round(rng.uniform(*wide)*S)))
            for i,(e,f) in enumerate(zip(pp,pp[1:])):
                c=int(255*v*np.sin(np.pi*(i+.5)/m)**.4)
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        g=[(e[0]+dx*N*S,e[1]+dy*N*S),(f[0]+dx*N*S,f[1]+dy*N*S)]
                        if max(g[0][0],g[1][0])>-9 and min(g[0][0],g[1][0])<N*S+9 and max(g[0][1],g[1][1])>-9 and min(g[0][1],g[1][1])<N*S+9:d.line(g,fill=c,width=r)
    return np.asarray(im.resize((N,N),Image.BOX)).astype(float)/255
r=cuts(150,1.2,4.5,(.5,1.),(.5,1.));g=cuts(760,.5,3.2,(.5,1.3),(.35,1.))
w=lambda s:gaussian_filter(rng.standard_normal((N,N)),s,mode="wrap");n=w(9);n/=n.std();m=w(34);m/=m.std();f=w(1.1);f/=f.std()
b=np.clip(.42+.20*n+.17*m,0,1)*np.clip(.72+.26*f,0,1.3)+.35*gaussian_filter(g,2.2,mode="wrap");b=np.clip(b,0,1)
Image.fromarray((np.stack([r,g,b],2)*255).astype("u1")).save("app/chewed.png");print([round(float(q.mean()),3) for q in(r,g,b)])
