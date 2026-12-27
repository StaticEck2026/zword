# draws the app's icon, a round of ammunition in a sight; the vector drawing and the pictures for older Android versions
import os,math
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
box=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def ring(r,w,n=64): return [(54+r*math.cos(2*math.pi*i/n),54+r*math.sin(2*math.pi*i/n)) for i in range(n+1)]+[(54+(r-w)*math.cos(2*math.pi*i/n),54+(r-w)*math.sin(2*math.pi*i/n)) for i in range(n,-1,-1)]
tip=[(46,48)]+[(54-8*math.cos(t)*(1 if t<math.pi/2 else 1),48-19*math.sin(t)**.8) for t in [math.pi*i/24 for i in range(1,24)]]+[(62,48)]
S=[("#b01c1c",ring(29,3.4)),("#b01c1c",box(52.6,19,2.8,10)),("#b01c1c",box(52.6,79,2.8,10)),("#b01c1c",box(19,52.6,10,2.8)),("#b01c1c",box(79,52.6,10,2.8)),
   ("#c98a4a",tip),("#e3b06a",[(49,47),(50.5,37),(53,31.5),(53,47)]),("#d8d2c2",box(45,49,18,22)),("#f4efe2",box(48,49,4,22)),("#a39c8c",box(46.5,71.6,15,2.4)),("#d8d2c2",box(44.5,74.4,19,3.4))]
v='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
for c,p in S:v+='<path android:fillColor="%s" android:pathData="M%sZ"/>\n'%(c," L".join("%.4g,%.4g"%q for q in p))
for d in("drawable","mipmap-anydpi-v26"):os.makedirs("res/"+d,exist_ok=True)
open("res/drawable/round.xml","w").write(v+"</vector>\n")
open("res/mipmap-anydpi-v26/icon.xml","w").write('<?xml version="1.0" encoding="utf-8"?><adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/night"/><foreground android:drawable="@drawable/round"/></adaptive-icon>\n')
Z=16;im=Image.new("RGBA",(108*Z,108*Z),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([14*Z,14*Z,94*Z,94*Z],14*Z,fill="#141416")
for c,p in S:d.polygon([(x*Z,y*Z) for x,y in p],fill=c)
im=im.crop((12*Z,12*Z,96*Z,96*Z))
for n,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):os.makedirs("res/mipmap-"+n,exist_ok=True);im.resize((s,s),Image.LANCZOS).save("res/mipmap-%s/icon.png"%n)
