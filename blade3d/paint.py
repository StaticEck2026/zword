"""Pictures for the arena: the ice with its lines, the netting, the screens. All drawn here. 1 metre = K dots."""
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from math import *
L,W,R=30.48,12.95,8.53
FT=.3048
RED=(200,28,46);BLUE=(24,74,168);CREASE=(120,190,232);NAVY=(18,34,78)
def ice(px=8192,out="tex/ice.png"):
    K=px/(2*L);w,h=px,int(round(2*W*K));r=np.random.default_rng(4)
    im=Image.new("RGB",(w,h),(236,244,250));d=ImageDraw.Draw(im);X=lambda x:(x+L)*K;Y=lambda y:(W-y)*K
    box=lambda x0,y0,x1,y1,c:d.rectangle([X(min(x0,x1)),Y(max(y0,y1)),X(max(x0,x1)),Y(min(y0,y1))],fill=c)
    def ring(x,y,rad,c,t=.05):d.ellipse([X(x-rad),Y(y+rad),X(x+rad),Y(y-rad)],outline=c,width=max(2,int(round(t*K))))
    def disc(x,y,rad,c):d.ellipse([X(x-rad),Y(y+rad),X(x+rad),Y(y-rad)],fill=c)
    gl=L-11*FT
    for s in(-1,1):
        # crease: the light blue half round in front of each goal
        cr=6*FT;g=s*gl;p=[(g,4*FT)]
        a0=asin(4/6)
        p+=[(g-s*cr*cos(a),cr*sin(a)) for a in np.linspace(a0,-a0,40)]+[(g,-4*FT)];q=[(X(x),Y(y)) for x,y in p];d.polygon(q,fill=CREASE);d.line(q,fill=RED,width=int(.05*K),joint="curve")
        box(g-.025,-W,g+.025,W,RED)
        # the keeper's area behind the goal
        for t in(-1,1):d.line([(X(g),Y(t*11*FT)),(X(s*L),Y(t*14*FT))],fill=RED,width=int(.05*K))
        box(s*25*FT-.15,-W,s*25*FT+.15,W,BLUE)
    box(-.15,-W,.15,W,RED)
    for y in np.arange(-W,W,.62):box(-.05,y,.05,y+.3,(244,238,242))
    # emblem in the middle: two crossed sticks over a puck, under the paint of the circle
    disc(0,0,4.45,(226,236,246));disc(0,0,3.3,NAVY);disc(0,0,3.12,(240,246,250));disc(0,0,2.95,BLUE)
    for s in(-1,1):
        c,n=cos(radians(52)),sin(radians(52));P=lambda u,v:(X(s*(u*c-v*n)),Y(u*n+v*c));d.polygon([P(-2.1,-.13),P(2.45,-.13),P(2.45,.13),P(-2.1,.13)],fill=(250,252,254))
        d.polygon([P(-2.12,.13),P(-1.86,-.16),P(-2.15,-1.0),P(-2.5,-1.0)],fill=(250,252,254))
    disc(0,-1.75,.48,(14,18,30));ring(0,-1.75,.48,(250,252,254),.06)
    ring(0,0,15*FT,BLUE);box(-.15,-W,.15,-3.3,RED);box(-.15,3.3,.15,W,RED);disc(0,0,.15,(250,252,254))
    d.arc([X(-10*FT),Y(-W+10*FT),X(10*FT),Y(-W-10*FT)],180,360,fill=RED,width=int(.05*K))
    for s in(-1,1):
        for t in(-1,1):
            x,y=s*(gl-20*FT),t*22*FT;ring(x,y,15*FT,RED);disc(x,y,.305,RED);disc(x,y,.24,(240,220,226));box(x-.24,y-.075,x+.24,y+.075,RED)
            for a in(-1,1):
                for b in(-1,1):
                    x0,y0=x+a*2*FT,y+b*.75*FT;box(x0,y0,x0+a*4*FT,y0+b*.05,RED);box(x0,y0,x0+a*.05,y0+b*3*FT,RED)
                    box(x+a*(5.6/2)*FT-.025,y+b*15*FT,x+a*(5.6/2)*FT+.025,y+b*17*FT,RED)
            disc(s*20*FT,t*22*FT,.305,RED)
    a=np.asarray(im).astype("f4")
    # paint lies under ice: a little paler and never quite even
    n=lambda s,k:np.asarray(Image.fromarray((r.random((max(2,int(h/s)),max(2,int(w/s))))*255).astype("u1")).resize((w,h),3)).astype("f4")[...,None]/255-.5
    white=np.array((238,246,252),"f4");a=a*.90+white*.10;a+=n(K*5,1)*9+n(K*1.2,1)*5
    # the marks of skates, long thin curves, and the damp lanes of the ice machine
    m=Image.new("L",(w,h),0);q=ImageDraw.Draw(m)
    for _ in range(2600):
        x,y=r.uniform(0,w),r.uniform(0,h);an=r.uniform(0,2*pi);l=r.uniform(.5,3.5)*K;b=r.normal(0,.5);pts=[(x,y)]
        for i in range(14):x+=cos(an)*l/14;y+=sin(an)*l/14;an+=b/14;pts.append((x,y))
        q.line(pts,fill=int(r.integers(30,120)),width=max(1,int(K*.012)))
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(.6))).astype("f4")[...,None]/255;a=a+(255-a)*m*.55
    im=Image.fromarray(a.clip(0,255).astype("u1"));im.save(out);im.resize((4096,int(4096*h/w)),1).save("tex/ice4k.png");print(im.size)
def net():
    n=128;a=np.zeros((n,n,4),"u1");a[...,:3]=236;im=Image.fromarray(a);d=ImageDraw.Draw(im)
    for o in(-n,0,n):d.line([(o,0),(o+n,n)],fill=(240,244,250,255),width=9);d.line([(o+n,0),(o,n)],fill=(224,230,240,255),width=9)
    im.save("tex/net.png")
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def screens():
    f=lambda s:ImageFont.truetype(F,s)
    im=Image.new("RGB",(1024,576),(8,16,44));d=ImageDraw.Draw(im)
    for i in range(-10,24):d.polygon([(i*90,576),(i*90+40,576),(i*90+260,0),(i*90+220,0)],fill=(12,26,66))
    d.rectangle([0,0,1024,96],fill=(20,60,150));d.text((512,48),"PERIOD 1",font=f(56),fill=(255,255,255),anchor="mm");d.text((512,300),"20:00",font=f(190),fill=(255,214,70),anchor="mm")
    for x,t,c in((190,"HOME",(200,28,46)),(834,"AWAY",(24,74,168))):d.rectangle([x-160,440,x+160,540],fill=c);d.text((x-60,490),t,font=f(52),fill="white",anchor="mm");d.text((x+110,490),"0",font=f(84),fill="white",anchor="mm")
    im.save("tex/screen.png")
    im=Image.new("RGB",(2048,64),(10,24,74));d=ImageDraw.Draw(im)
    for i in range(0,2048,256):d.polygon([(i,0),(i+90,0),(i+60,64),(i-30,64)],fill=(24,84,190));d.polygon([(i+110,0),(i+130,0),(i+100,64),(i+80,64)],fill=(210,36,54))
    im.save("tex/ribbon.png")
if __name__=="__main__":ice();net();screens()
