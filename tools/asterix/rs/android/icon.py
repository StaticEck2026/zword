# draws the app's icon, a helmet with two wings; makes the vector drawing and the pictures for older Android versions
import os,math
from PIL import Image,ImageDraw
here=os.path.dirname(os.path.abspath(__file__));os.chdir(here)
def arc(cx,cy,rx,ry,a,b,n=24):return [(cx+rx*math.cos(math.radians(a+(b-a)*i/n)),cy+ry*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def wing(s):
    f=lambda x:54+s*x
    o=[]
    for (x0,y0,x1,y1,x2,y2,c) in((13,62,17,25,25,24,"#ffffff"),(13,63,25,31,32,32,"#e8eef7"),(13,64,31,40,37,42,"#cfdcec")):
        o.append((c,[(f(x0),y0),(f(x0+1),y0-12),(f(x1),y1+6),(f((x1+x2)/2),y1-1),(f(x2),y2+4),(f(x2-2),y2+16),(f(x0+9),y0-3),(f(x0+6),y0+3)]))
    return o[::-1]
S=wing(-1)+wing(1)+[("#f2b632",arc(54,70,21,30,180,360)),("#ffd766",arc(48,66,7,20,190,350)),("#b9771a",[(31,68),(77,68),(78,76),(30,76)]),("#f7d98a",arc(38,72,2.2,2.2,0,360,12)),("#f7d98a",arc(54,72,2.2,2.2,0,360,12)),("#f7d98a",arc(70,72,2.2,2.2,0,360,12)),("#b9771a",[(51.5,41),(56.5,41),(57,68),(51,68)])]
v='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
for c,p in S:v+='<path android:fillColor="%s" android:pathData="M%sZ"/>\n'%(c," L".join("%.2f,%.2f"%q for q in p))
open("res/drawable/helmet.xml","w").write(v+"</vector>\n")
Z=16;im=Image.new("RGBA",(108*Z,108*Z),(0,0,0,0));d=ImageDraw.Draw(im)
d.rounded_rectangle([14*Z,14*Z,94*Z,94*Z],14*Z,fill="#1f5fa8")
for c,p in S:d.polygon([(x*Z,y*Z) for x,y in p],fill=c)
im=im.crop((12*Z,12*Z,96*Z,96*Z))
for n,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):os.makedirs("res/mipmap-"+n,exist_ok=True);im.resize((s,s),Image.LANCZOS).save("res/mipmap-%s/icon.png"%n)
