# the app's icon: a puck on the centre spot of the new ice, two sticks behind it
import os,sys;sys.path.insert(0,"art")
import numpy as np;from PIL import Image
n=108;y,x=np.mgrid[:n,:n];B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
L=np.clip(1.05-np.hypot(x-46,y-40)/70,0,.999)*4+(B4[y%4,x%4]-.5)*.5
o=np.array([(130,186,218),(156,206,230),(182,224,241),(208,240,250),(236,252,255)],np.uint8)[np.clip(np.floor(L+.5),0,4).astype(int)]
rng=np.random.default_rng(3)
for _ in range(16):
    a,b,t,c=rng.uniform(0,n),rng.uniform(0,n),rng.uniform(0,6.3),rng.normal(0,.03)
    for i in range(int(rng.uniform(14,40))):
        if 0<=int(b)<n and 0<=int(a)<n:o[int(b),int(a)]=(240,252,255)
        a+=np.cos(t);b+=np.sin(t);t+=c
r=np.hypot(x-54,y-54);k=np.abs(r-36)<1.6;o[k]=(40,84,184);o[(np.abs(y-54)<1.6)&(r>37)]=(196,40,58);o[(np.abs(y-54)<1.6)&(r>37)&(x%6<2)]=(230,110,120)
def stick(m):
    X=x if not m else n-1-x
    def seg(x0,y0,x1,y1,w):
        dx,dy=x1-x0,y1-y0;q=np.clip(((X-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1);return np.hypot(X-x0-q*dx,y-y0-q*dy)<=w
    e=seg(74,24,38,76,3.6)|seg(38,76,27,79,4.4);i=seg(74,24,38,76,2.2);b=seg(38,76,27,79,3)
    sh=np.roll(np.roll(e,3,0),2,1);o[sh]=o[sh]*.72;o[e]=(20,18,30);o[i]=(222,150,72);o[seg(73,23,37,75,.7)]=(250,204,130);o[b]=(40,42,60);o[i&(y<36)]=(236,240,248)
stick(0);stick(1)
def el(cx,cy,a,b,c):o[((x-cx)/a)**2+((y-cy)/b)**2<=1]=c
q=((x-55)/21)**2+((y-66)/12)**2<=1;o[q]=o[q]*.6
for d in range(8,-1,-1):el(54,55+d,20,12,(14,16,28))
for d in range(7,-1,-1):el(54,55+d,18.6,10.8,(38,44,68))
e=(((x-54)/18.6)**2+((y-62)/10.8)**2<=1)&~(((x-54)/18.6)**2+((y-54)/10.8)**2<=1)&(x%3==0);o[e]=(70,80,112)
el(54,54.5,18.6,10.8,(92,102,136));el(54,55,17.6,9.8,(52,60,88));el(54,55,11,5.8,(206,38,54));el(54,55.6,10,5,(230,70,84))
for s in range(-1,2):o[52:59,54+s]=(250,252,255) if s else (250,252,255)
i=Image.fromarray(o)
for q,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):
    os.makedirs("rs/android/res/mipmap-"+q,exist_ok=True);i.resize((432,432),0).resize((s*108//48,)*2,Image.BOX).save("rs/android/res/mipmap-%s/puck.png"%q)
    i.crop((14,14,94,94)).resize((960,960),0).resize((s,s),Image.LANCZOS).save("rs/android/res/mipmap-%s/icon.png"%q)
i.resize((648,648),0).save("out/a.png")
