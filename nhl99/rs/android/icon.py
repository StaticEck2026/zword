# draws the app's icon: a stick and a puck on the ice, with the red line and a face-off circle
import os,math
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def oval(x,y,a,b,n=48):return [(x+a*math.cos(t*2*math.pi/n),y+b*math.sin(t*2*math.pi/n)) for t in range(n)]
def ring(x,y,a,b,w,wb):
    o=oval(x,y,a,b);i=oval(x,y,a-w,b-wb);return [[o[k],o[(k+1)%48],i[(k+1)%48],i[k]] for k in range(48)]
S=[("#e9f1f6",[(8,50),(100,50),(100,100),(8,100)]),("#c8202c",[(8,50),(100,50),(100,53.5),(8,53.5)]),("#e8b21c",[(8,53.5),(100,53.5),(100,56),(8,56)])]
S+=[("#8fb0dc",q) for q in ring(54,80,30,11,2.4,1.5)]
S+=[("#0b0d10",oval(67,79,10.5,5.4)+[]),("#0b0d10",[(56.5,75),(77.5,75),(77.5,79),(56.5,79)]),("#3a4049",oval(67,75,10.5,5.2))]
S+=[("#b9804a",[(36.4,20),(41,18.6),(51.5,70),(46.5,72.2)]),("#8a5a2e",[(36.4,20),(37.8,19.6),(48.3,71.5),(46.5,72.2)]),("#15171b",[(36.4,20),(41,18.6),(43,28.4),(38.4,29.7)]),("#15171b",[(46,68),(51,66.5),(55,73.2),(66,72),(68.4,74.5),(67,79),(53,81.5),(48.2,78)]),("#e9f1f6",[(56,74),(58.4,73.7),(57.4,80.4),(55,80.8)]),("#e9f1f6",[(61,73.4),(63.4,73.1),(62.6,79.5),(60.2,79.9)])]
v='<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
def grow(p,bg):return [(x,y) if not bg else (-2 if x==8 else 110 if x==100 else x,110 if y==100 else y) for x,y in p]
for k,(c,p) in enumerate(S):v+='<path android:fillColor="%s" android:pathData="M%sZ"/>\n'%(c," L".join("%.4g,%.4g"%q for q in grow(p,k<3)))
for d in("drawable","mipmap-anydpi-v26"):os.makedirs("res/"+d,exist_ok=True)
open("res/drawable/front.xml","w").write(v+"</vector>\n")
open("res/mipmap-anydpi-v26/icon.xml","w").write('<?xml version="1.0" encoding="utf-8"?><adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/night"/><foreground android:drawable="@drawable/front"/></adaptive-icon>\n')
Z=16;im=Image.new("RGBA",(108*Z,108*Z),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([14*Z,14*Z,94*Z,94*Z],14*Z,fill="#14284b")
for c,p in S:d.polygon([(x*Z,y*Z) for x,y in p],fill=c)
m=Image.new("L",im.size,0);ImageDraw.Draw(m).rounded_rectangle([14*Z,14*Z,94*Z,94*Z],14*Z,fill=255);im.putalpha(m)
im=im.crop((12*Z,12*Z,96*Z,96*Z))
for n,s in(("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):os.makedirs("res/mipmap-"+n,exist_ok=True);im.resize((s,s),Image.LANCZOS).save("res/mipmap-%s/icon.png"%n)
