# draws the app's icon: crossed beams of light over a planet; makes the vector drawing and the pictures for older Android versions
import os
from PIL import Image,ImageDraw
here=os.path.dirname(os.path.abspath(__file__));os.chdir(here);Z=16
C=[("#1c3c78",54,92,40),("#2f6cc0",54,96,40),("#58b0f0",54,101,40)]
STARS=[(30,30,1.1),(76,28,1.4),(44,24,.8),(84,46,1),(25,50,.9),(66,20,.8),(54,34,.7),(36,42,.6),(72,40,.6)]
BEAMS=[("#ff5a3c","#ffe0d0",(33,70),(75,28)),("#4cb8ff","#e8f8ff",(75,70),(33,28))]
def quad(a,b,w):
    dx,dy=b[0]-a[0],b[1]-a[1];n=(dx*dx+dy*dy)**.5;px,py=-dy/n*w/2,dx/n*w/2;return [(a[0]+px,a[1]+py),(b[0]+px,b[1]+py),(b[0]-px,b[1]-py),(a[0]-px,a[1]-py)]
S=[]
for g,l,a,b in BEAMS:
    ux,uy=(b[0]-a[0])/59.4,(b[1]-a[1])/59.4;h=(a[0]-ux*11,a[1]-uy*11);S+=[(g,quad(a,b,5)),(l,quad(a,b,2)),("#9cb0c8",quad(h,a,5.6)),("#40506c",quad((a[0]-ux*8,a[1]-uy*8),(a[0]-ux*3,a[1]-uy*3),5.8))]
v='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
disc=lambda c,x,y,r:'<path android:fillColor="%s" android:pathData="M%g,%g m-%g,0 a%g,%g 0 1,0 %g,0 a%g,%g 0 1,0 -%g,0"/>\n'%(c,x,y,r,r,r,2*r,r,r,2*r)
for x,y,r in STARS:v+=disc("#ffffff",x,y,r)
for c,x,y,r in C:v+=disc(c,x,y+18,r)
for c,p in S:v+='<path android:fillColor="%s" android:pathData="M%sZ"/>\n'%(c," L".join("%g,%g"%q for q in p))
open("res/drawable/station.xml","w").write(v+"</vector>\n")
im=Image.new("RGBA",(108*Z,108*Z),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle([0,0,108*Z,108*Z],fill="#070a18")
for x,y,r in STARS:d.ellipse([(x-r)*Z,(y-r)*Z,(x+r)*Z,(y+r)*Z],fill="#fff")
for c,x,y,r in C:d.ellipse([(x-r)*Z,(y+18-r)*Z,(x+r)*Z,(y+18+r)*Z],fill=c)
for c,p in S:d.polygon([(x*Z,y*Z) for x,y in p],fill=c)
m=Image.new("L",im.size,0);ImageDraw.Draw(m).rounded_rectangle([14*Z,14*Z,94*Z,94*Z],14*Z,fill=255);im.putalpha(m);im=im.crop((12*Z,12*Z,96*Z,96*Z))
for n,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):os.makedirs("res/mipmap-"+n,exist_ok=True);im.resize((s,s),Image.LANCZOS).save("res/mipmap-%s/icon.png"%n)
