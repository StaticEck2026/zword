# draws the app's icon, a castle by moonlight; makes the vector drawing and the pictures for older Android versions
import os,sys
from PIL import Image,ImageDraw
here=os.path.dirname(os.path.abspath(__file__));os.chdir(here)
box=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def teeth(x,y,w,n):
    t=w/(2*n-1);p=[(x,y)]
    for i in range(n):p+=[(x+2*i*t,y-4),(x+(2*i+1)*t,y-4),(x+(2*i+1)*t,y)]+([(x+(2*i+2)*t,y)] if i<n-1 else [])
    return p
S=[("#b9a6f2",box(38,52,32,26)),("#b9a6f2",teeth(38,52.2,32,4)),("#9d88e0",box(30,46,12,32)),("#9d88e0",box(66,46,12,32)),("#d3c6ff",box(47,38,14,40)),
   ("#e0567f",[(28,46),(36,30),(44,46)]),("#e0567f",[(64,46),(72,30),(80,46)]),("#f0719a",[(44.5,38),(54,20),(63.5,38)]),
   ("#ffd66b",box(34.5,52,3,6)),("#ffd66b",box(70.5,52,3,6)),("#ffd66b",box(52,43,4,8)),("#3a2a70",[(49,78),(49,67),(51,63.5),(54,62),(57,63.5),(59,67),(59,78)])]
v='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
v+='<path android:fillColor="#fff2c4" android:pathData="M76,32 m-7,0 a7,7 0 1,0 14,0 a7,7 0 1,0 -14,0"/>\n'
for c,p in S:v+='<path android:fillColor="%s" android:pathData="M%sZ"/>\n'%(c," L".join("%g,%g"%q for q in p))
open("res/drawable/castle.xml","w").write(v+"</vector>\n")
Z=16;im=Image.new("RGBA",(108*Z,108*Z),(0,0,0,0));d=ImageDraw.Draw(im)
d.rounded_rectangle([14*Z,14*Z,94*Z,94*Z],14*Z,fill="#241a4a");d.ellipse([69*Z,25*Z,83*Z,39*Z],fill="#fff2c4")
for c,p in S:d.polygon([(x*Z,y*Z) for x,y in p],fill=c)
im=im.crop((12*Z,12*Z,96*Z,96*Z))
for n,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):os.makedirs("res/mipmap-"+n,exist_ok=True);im.resize((s,s),Image.LANCZOS).save("res/mipmap-%s/icon.png"%n)
